import os
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker

load_dotenv(Path(__file__).parent / '.env')

DATABASE_URL = os.environ.get('DATABASE_URL')
if not DATABASE_URL:
    raise ValueError("DATABASE_URL environment variable is not set")

ASYNC_DATABASE_URL = DATABASE_URL.replace('postgresql://', 'postgresql+asyncpg://')

# Multi-region connection pooling configuration
POOL_SIZE = int(os.environ.get('DB_POOL_SIZE', 20))
MAX_OVERFLOW = int(os.environ.get('DB_MAX_OVERFLOW', 10))
POOL_RECYCLE = int(os.environ.get('DB_POOL_RECYCLE', 3600))
DEPLOYMENT_REGION = os.environ.get('DEPLOYMENT_REGION', 'caribbean')

engine = create_async_engine(
    ASYNC_DATABASE_URL,
    pool_size=POOL_SIZE,
    max_overflow=MAX_OVERFLOW,
    pool_timeout=30,
    pool_recycle=POOL_RECYCLE,
    pool_pre_ping=True,  # Verify connections before use (important for multi-region)
    echo=False,
    connect_args={
        "statement_cache_size": 0,
        "command_timeout": 30,
    }
)

# Optional: Read replica for regional read-heavy queries
READ_REPLICA_URL = os.environ.get('DB_READ_REPLICA_URL')
read_engine = None
if READ_REPLICA_URL:
    READ_REPLICA_ASYNC_URL = READ_REPLICA_URL.replace('postgresql://', 'postgresql+asyncpg://')
    read_engine = create_async_engine(
        READ_REPLICA_ASYNC_URL,
        pool_size=POOL_SIZE,
        max_overflow=MAX_OVERFLOW,
        pool_timeout=30,
        pool_recycle=POOL_RECYCLE,
        pool_pre_ping=True,
        echo=False,
        connect_args={
            "statement_cache_size": 0,
            "command_timeout": 30,
        }
    )

AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False
)

# Read replica session (falls back to primary if no replica configured)
ReadAsyncSessionLocal = async_sessionmaker(
    bind=read_engine if read_engine else engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False
)

async def get_db():
    """Get primary database session for write operations"""
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()

async def get_read_db():
    """Get read replica session for read-heavy operations (analytics, search)"""
    async with ReadAsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()
