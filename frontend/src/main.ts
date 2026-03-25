import { bootstrapApplication } from '@angular/platform-browser';

import { App } from './app/app';
import { appConfig } from './app/app.config';

// Preserve session_id from URL before Angular routing processes it
// This is needed for Emergent Auth social login callback
(function preserveSessionId() {
  const fullUrl = window.location.href;
  const hash = window.location.hash;
  
  // Check if we're on the social callback page with session_id
  if (fullUrl.includes('social-callback') && (fullUrl.includes('session_id=') || hash.includes('session_id='))) {
    let sessionId = null;
    
    // Try to extract from hash
    if (hash && hash.includes('session_id=')) {
      const match = hash.match(/session_id=([^&]+)/);
      if (match) sessionId = match[1];
    }
    
    // Try to extract from full URL
    if (!sessionId) {
      const hashIndex = fullUrl.indexOf('#');
      if (hashIndex !== -1) {
        const hashPart = fullUrl.substring(hashIndex + 1);
        const match = hashPart.match(/session_id=([^&]+)/);
        if (match) sessionId = match[1];
      }
    }
    
    // Try query params
    if (!sessionId) {
      const urlParams = new URLSearchParams(window.location.search);
      sessionId = urlParams.get('session_id');
    }
    
    // Save to sessionStorage for the callback component to use
    if (sessionId) {
      console.log('Preserving session_id:', sessionId);
      sessionStorage.setItem('emergent_session_id', sessionId);
    }
  }
})();

bootstrapApplication(App, appConfig)
  .catch((err) => console.error(err));
