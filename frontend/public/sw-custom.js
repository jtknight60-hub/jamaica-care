// Custom Service Worker for Jamaica Care
// Handles push notifications and caching

const NOTIFICATION_ICONS = {
  default: '/assets/icons/icon-192x192.png',
  sos: '/assets/icons/icon-192x192.png',
  help: '/assets/icons/icon-192x192.png',
  badge: '/assets/icons/icon-192x192.png'
};

// Listen for push notifications
self.addEventListener('push', function(event) {
  if (!event.data) return;
  
  let data;
  try {
    data = event.data.json();
  } catch (e) {
    data = { title: 'Jamaica Care', body: event.data.text() };
  }
  
  // Determine icon based on notification type
  const notificationType = data.data?.type || 'default';
  let icon = NOTIFICATION_ICONS[notificationType] || NOTIFICATION_ICONS.default;
  
  // Custom styling based on notification type
  let vibrationPattern = [100, 50, 100];
  let requireInteraction = false;
  
  if (notificationType === 'sos_alert') {
    vibrationPattern = [200, 100, 200, 100, 200]; // More urgent vibration
    requireInteraction = true;
  } else if (notificationType === 'offer_accepted' || notificationType === 'task_completed') {
    requireInteraction = true;
  }
  
  const options = {
    body: data.body || 'You have a new notification',
    icon: data.icon || icon,
    badge: data.badge || '/assets/icons/icon-72x72.png',
    vibrate: vibrationPattern,
    data: {
      url: data.data?.url || '/',
      type: notificationType,
      ...data.data
    },
    actions: getActionsForType(notificationType),
    requireInteraction: data.requireInteraction || requireInteraction,
    tag: data.tag || notificationType,
    renotify: true,
    timestamp: data.timestamp ? new Date(data.timestamp).getTime() : Date.now()
  };
  
  event.waitUntil(
    self.registration.showNotification(data.title || 'Jamaica Care', options)
  );
});

// Get appropriate actions based on notification type
function getActionsForType(type) {
  switch (type) {
    case 'new_request':
      return [
        { action: 'view', title: 'View Request' },
        { action: 'dismiss', title: 'Dismiss' }
      ];
    case 'offer_accepted':
      return [
        { action: 'view', title: 'View Details' },
        { action: 'message', title: 'Message' }
      ];
    case 'task_completed':
      return [
        { action: 'view', title: 'See Impact' },
        { action: 'share', title: 'Share' }
      ];
    case 'milestone_achieved':
      return [
        { action: 'view', title: 'View Badge' },
        { action: 'share', title: 'Share Achievement' }
      ];
    case 'sos_alert':
      return [
        { action: 'respond', title: 'Respond Now' },
        { action: 'view', title: 'View Location' }
      ];
    case 'weekly_progress':
      return [
        { action: 'view', title: 'View Stats' },
        { action: 'dismiss', title: 'Dismiss' }
      ];
    case 'new_message':
      return [
        { action: 'reply', title: 'Reply' },
        { action: 'view', title: 'View' }
      ];
    default:
      return [
        { action: 'open', title: 'Open' },
        { action: 'close', title: 'Dismiss' }
      ];
  }
}

// Handle notification click
self.addEventListener('notificationclick', function(event) {
  event.notification.close();
  
  const data = event.notification.data;
  const action = event.action;
  let url = data.url || '/';
  
  // Handle specific actions
  if (action === 'dismiss' || action === 'close') {
    return; // Just close the notification
  }
  
  // Determine URL based on notification type and action
  switch (data.type) {
    case 'new_request':
      url = data.request_id ? `/requests/${data.request_id}` : '/requests';
      break;
    case 'offer_accepted':
      url = data.request_id ? `/my-offers` : '/volunteer-dashboard';
      break;
    case 'task_completed':
    case 'milestone_achieved':
    case 'weekly_progress':
      url = action === 'share' ? '/my-impact' : '/my-impact';
      break;
    case 'sos_alert':
      url = data.sos_id ? `/sos/${data.sos_id}` : '/sos';
      break;
    case 'new_message':
      url = data.conversation_id ? `/messages/${data.conversation_id}` : '/messages';
      break;
    case 'broadcast':
      url = data.url || '/';
      break;
  }
  
  event.waitUntil(
    clients.matchAll({ type: 'window', includeUncontrolled: true }).then(function(clientList) {
      // If a window is already open, focus it and navigate
      for (let client of clientList) {
        if (client.url.includes(self.location.origin) && 'focus' in client) {
          client.navigate(url);
          return client.focus();
        }
      }
      // Otherwise open a new window
      if (clients.openWindow) {
        return clients.openWindow(url);
      }
    })
  );
});

// Background sync for offline actions
self.addEventListener('sync', function(event) {
  if (event.tag === 'sync-requests') {
    event.waitUntil(syncRequests());
  }
});

async function syncRequests() {
  // Sync pending offline requests when back online
  const cache = await caches.open('offline-requests');
  const requests = await cache.keys();
  
  for (const request of requests) {
    try {
      const response = await fetch(request);
      if (response.ok) {
        await cache.delete(request);
      }
    } catch (e) {
      console.log('Sync failed for:', request.url);
    }
  }
}

// Install event - precache static assets
self.addEventListener('install', function(event) {
  console.log('Service Worker installing...');
  self.skipWaiting();
});

// Activate event - clean up old caches
self.addEventListener('activate', function(event) {
  console.log('Service Worker activating...');
  event.waitUntil(
    caches.keys().then(function(cacheNames) {
      return Promise.all(
        cacheNames.map(function(cacheName) {
          if (cacheName.startsWith('jamaica-care-') && cacheName !== 'jamaica-care-v1') {
            return caches.delete(cacheName);
          }
        })
      );
    })
  );
  return self.clients.claim();
});

// Fetch event - network first, fall back to cache
self.addEventListener('fetch', function(event) {
  // Skip non-GET requests
  if (event.request.method !== 'GET') return;
  
  // Skip API requests (handled by Angular service worker)
  if (event.request.url.includes('/api/')) return;
  
  // Skip external resources
  if (!event.request.url.startsWith(self.location.origin)) return;
  
  event.respondWith(
    fetch(event.request)
      .then(function(response) {
        // Clone the response for caching
        const responseClone = response.clone();
        caches.open('jamaica-care-v1').then(function(cache) {
          cache.put(event.request, responseClone);
        });
        return response;
      })
      .catch(function() {
        return caches.match(event.request);
      })
  );
});
