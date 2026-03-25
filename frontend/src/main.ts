import { bootstrapApplication } from '@angular/platform-browser';

import { App } from './app/app';
import { appConfig } from './app/app.config';

// Register custom service worker for push notifications
if ('serviceWorker' in navigator) {
  navigator.serviceWorker.register('/sw-custom.js')
    .then(registration => {
      console.log('Custom SW registered:', registration.scope);
    })
    .catch(error => {
      console.log('Custom SW registration failed:', error);
    });
}

// Preserve session_id from URL IMMEDIATELY before Angular routing processes it
// This is critical for Emergent Auth social login callback
(function preserveSessionId() {
  try {
    const fullUrl = window.location.href;
    const hash = window.location.hash;
    const pathname = window.location.pathname;
    
    // Check if we're on the social callback page
    if (pathname.includes('social-callback') || fullUrl.includes('social-callback')) {
      let sessionId: string | null = null;
      
      // Try to extract from hash (most common: #session_id=xxx)
      if (hash) {
        const hashMatch = hash.match(/session_id=([^&]+)/);
        if (hashMatch) {
          sessionId = hashMatch[1];
        }
      }
      
      // Try to extract from full URL (handles #session_id=xxx format)
      if (!sessionId && fullUrl.includes('session_id=')) {
        const hashIndex = fullUrl.indexOf('#');
        if (hashIndex !== -1) {
          const afterHash = fullUrl.substring(hashIndex + 1);
          const match = afterHash.match(/session_id=([^&]+)/);
          if (match) {
            sessionId = match[1];
          }
        }
        
        if (!sessionId) {
          const queryMatch = fullUrl.match(/[?&]session_id=([^&#]+)/);
          if (queryMatch) {
            sessionId = queryMatch[1];
          }
        }
      }
      
      if (sessionId) {
        sessionStorage.setItem('emergent_session_id', sessionId);
      }
    }
  } catch (e) {
    console.error('Error in session preservation:', e);
  }
})();

// Hide loading screen after Angular bootstraps
bootstrapApplication(App, appConfig)
  .then(() => {
    const loader = document.getElementById('initial-loader');
    if (loader) {
      loader.style.opacity = '0';
      loader.style.transition = 'opacity 0.3s ease';
      setTimeout(() => loader.remove(), 300);
    }
  })
  .catch((err) => console.error(err));
