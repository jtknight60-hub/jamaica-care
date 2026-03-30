# Multi-Region Deployment Guide

## Overview

This document outlines the configuration and setup required to deploy Jamaica Care across multiple geographic regions (US, EU, Caribbean) for optimal performance and reliability.

## Architecture

```
                    ┌─────────────────────────────────────────┐
                    │           Global Load Balancer           │
                    │         (Cloudflare / AWS Route 53)      │
                    └──────────────┬───────────────────────────┘
                                   │
           ┌───────────────────────┼───────────────────────────┐
           │                       │                           │
           ▼                       ▼                           ▼
    ┌──────────────┐       ┌──────────────┐            ┌──────────────┐
    │   US Region   │       │  EU Region   │            │  Caribbean   │
    │  (us-east-1)  │       │ (eu-west-1)  │            │  (Primary)   │
    └──────────────┘       └──────────────┘            └──────────────┘
           │                       │                           │
           └───────────────────────┼───────────────────────────┘
                                   │
                    ┌──────────────▼───────────────┐
                    │     Primary Database          │
                    │   (Supabase - Caribbean)      │
                    │   + Read Replicas per Region  │
                    └──────────────────────────────┘
```

## Environment Configuration

### Required Environment Variables

```env
# Region Configuration
DEPLOYMENT_REGION=caribbean     # Options: us, eu, caribbean
REGION_CODE=cb                  # Short code for logging
PRIMARY_REGION=caribbean        # Primary database region

# Database Configuration
MONGO_URL=postgresql://...     # Primary Supabase connection
DB_READ_REPLICA_URL=           # Region-specific read replica (optional)
DB_POOL_SIZE=20                # Connection pool size
DB_MAX_OVERFLOW=10             # Max additional connections
DB_POOL_RECYCLE=3600           # Recycle connections after 1 hour

# CDN Configuration
STATIC_CDN_URL=https://cdn.jamaicacare.com
ASSET_VERSION=1.0.0

# Health Check
HEALTH_CHECK_PATH=/api/health
HEALTH_CHECK_INTERVAL=30

# Region-specific Feature Flags
ENABLE_REGIONAL_CACHING=true
CACHE_TTL_SECONDS=300
```

### Region-Specific Settings

| Region     | Code | Database Replica | CDN Edge | WebSocket Server |
|------------|------|------------------|----------|------------------|
| Caribbean  | cb   | Primary          | MIA/KIN  | ws-cb.jamaicacare.com |
| US         | us   | us-east-1        | NYC/LAX  | ws-us.jamaicacare.com |
| EU         | eu   | eu-west-1        | LHR/FRA  | ws-eu.jamaicacare.com |

## Database Configuration

### Connection Pooling (database.py updates)

```python
from sqlalchemy.pool import QueuePool
import os

# Production connection pooling
POOL_CONFIG = {
    'pool_size': int(os.environ.get('DB_POOL_SIZE', 20)),
    'max_overflow': int(os.environ.get('DB_MAX_OVERFLOW', 10)),
    'pool_recycle': int(os.environ.get('DB_POOL_RECYCLE', 3600)),
    'pool_pre_ping': True,
}

# Read replica for regional queries
READ_REPLICA_URL = os.environ.get('DB_READ_REPLICA_URL')
```

### Read Replica Usage

For read-heavy operations (analytics, search), use the regional read replica:

```python
# In routes that benefit from read replicas
from database import get_read_db

@router.get("/search")
async def search_requests(
    db: AsyncSession = Depends(get_read_db)  # Uses regional replica
):
    ...
```

## CDN Configuration

### Static Assets

All static assets should be served from the CDN:

```typescript
// environment.production.ts
export const environment = {
  production: true,
  apiUrl: 'https://api.jamaicacare.com',
  cdnUrl: 'https://cdn.jamaicacare.com',
  assetVersion: '1.0.0'
};
```

### Asset Paths

```html
<!-- Before -->
<img src="/assets/images/logo.png">

<!-- After (CDN-ready) -->
<img [src]="environment.cdnUrl + '/assets/images/logo.png?v=' + environment.assetVersion">
```

## Health Check Endpoints

### Backend Health Check

```python
@app.get("/api/health")
async def health_check():
    return {
        "status": "healthy",
        "service": "jamaica-care-api",
        "region": os.environ.get('DEPLOYMENT_REGION', 'unknown'),
        "version": os.environ.get('APP_VERSION', '1.0.0'),
        "timestamp": datetime.utcnow().isoformat()
    }

@app.get("/api/health/deep")
async def deep_health_check(db: AsyncSession = Depends(get_db)):
    """Deep health check including database connectivity"""
    try:
        await db.execute(text("SELECT 1"))
        db_status = "connected"
    except Exception as e:
        db_status = f"error: {str(e)}"
    
    return {
        "status": "healthy" if db_status == "connected" else "degraded",
        "database": db_status,
        "region": os.environ.get('DEPLOYMENT_REGION'),
        "timestamp": datetime.utcnow().isoformat()
    }
```

### Load Balancer Configuration

```yaml
# Example: AWS ALB health check
health_check:
  path: /api/health
  interval: 30
  timeout: 10
  healthy_threshold: 2
  unhealthy_threshold: 3
  matcher:
    http_code: "200"
```

## Deployment Steps

### 1. Prepare Regional Infrastructure

```bash
# Create regional Kubernetes clusters
kubectl create namespace jamaica-care-us
kubectl create namespace jamaica-care-eu
kubectl create namespace jamaica-care-cb
```

### 2. Configure Regional Secrets

```bash
# For each region
kubectl create secret generic jamaica-care-secrets \
  --namespace=jamaica-care-${REGION} \
  --from-literal=SUPABASE_URL=... \
  --from-literal=SUPABASE_KEY=... \
  --from-literal=SENDGRID_API_KEY=...
```

### 3. Deploy Application

```bash
# Deploy to all regions
for region in us eu cb; do
  helm upgrade --install jamaica-care ./helm-chart \
    --namespace jamaica-care-${region} \
    --set region=${region} \
    --values ./values-${region}.yaml
done
```

### 4. Configure Global Load Balancer

```bash
# Cloudflare/Route53 geo-routing configuration
# Route Caribbean IP ranges to cb region
# Route EU IP ranges to eu region
# Default to us region
```

## Monitoring & Observability

### Regional Metrics

```python
# Add region tag to all metrics
from prometheus_client import Counter, Histogram

REQUEST_COUNT = Counter(
    'jamaica_care_requests_total',
    'Total HTTP requests',
    ['method', 'endpoint', 'status', 'region']
)

REQUEST_LATENCY = Histogram(
    'jamaica_care_request_latency_seconds',
    'Request latency',
    ['method', 'endpoint', 'region']
)
```

### Logging

```python
import logging
import os

# Include region in all log entries
logging.basicConfig(
    format=f'[%(asctime)s] [{os.environ.get("DEPLOYMENT_REGION", "unknown")}] %(levelname)s - %(message)s'
)
```

## Failover Strategy

### Automatic Failover

1. Health check fails for region
2. Global load balancer detects unhealthy region
3. Traffic automatically routes to nearest healthy region
4. Alert sent to operations team

### Manual Failover

```bash
# Drain traffic from unhealthy region
kubectl scale deployment jamaica-care --replicas=0 -n jamaica-care-${REGION}

# Force DNS update (if needed)
cloudflare-cli dns update jamaica-care.com --failover=true
```

## Cost Considerations

| Component | US | EU | Caribbean | Notes |
|-----------|----|----|-----------|-------|
| Kubernetes | $200/mo | $200/mo | $200/mo | Per region |
| Database Replica | $50/mo | $50/mo | Primary | Read replicas |
| CDN | $50/mo | Included | Included | Cloudflare |
| Load Balancer | $20/mo | $20/mo | $20/mo | Per region |

**Estimated Multi-Region Cost**: ~$800/month

## Checklist

- [ ] Configure regional environment variables
- [ ] Set up database connection pooling
- [ ] Configure CDN for static assets
- [ ] Implement regional health checks
- [ ] Set up global load balancer
- [ ] Configure monitoring per region
- [ ] Test failover scenarios
- [ ] Document runbooks for operations
