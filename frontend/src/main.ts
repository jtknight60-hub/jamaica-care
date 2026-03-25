import { bootstrapApplication } from '@angular/platform-browser';

import { App } from './app/app';
import { appConfig } from './app/app.config';

// Preserve session_id from URL IMMEDIATELY before Angular routing processes it
// This is critical for Emergent Auth social login callback
(function preserveSessionId() {
  try {
    const fullUrl = window.location.href;
    const hash = window.location.hash;
    const pathname = window.location.pathname;
    
    console.log('=== MAIN.TS SESSION CAPTURE ===');
    console.log('Pathname:', pathname);
    console.log('Full URL:', fullUrl);
    console.log('Hash:', hash);
    
    // Check if we're on the social callback page
    if (pathname.includes('social-callback') || fullUrl.includes('social-callback')) {
      let sessionId: string | null = null;
      
      // Try to extract from hash (most common: #session_id=xxx)
      if (hash) {
        const hashMatch = hash.match(/session_id=([^&]+)/);
        if (hashMatch) {
          sessionId = hashMatch[1];
          console.log('✓ Found session_id in hash:', sessionId);
        }
      }
      
      // Try to extract from full URL (handles #session_id=xxx format)
      if (!sessionId && fullUrl.includes('session_id=')) {
        // Check after hash
        const hashIndex = fullUrl.indexOf('#');
        if (hashIndex !== -1) {
          const afterHash = fullUrl.substring(hashIndex + 1);
          const match = afterHash.match(/session_id=([^&]+)/);
          if (match) {
            sessionId = match[1];
            console.log('✓ Found session_id after hash in URL:', sessionId);
          }
        }
        
        // Check query params
        if (!sessionId) {
          const queryMatch = fullUrl.match(/[?&]session_id=([^&#]+)/);
          if (queryMatch) {
            sessionId = queryMatch[1];
            console.log('✓ Found session_id in query params:', sessionId);
          }
        }
      }
      
      // Save to sessionStorage for the callback component to use
      if (sessionId) {
        console.log('✓ Saving session_id to sessionStorage:', sessionId);
        sessionStorage.setItem('emergent_session_id', sessionId);
      } else {
        console.log('✗ No session_id found to preserve');
      }
    }
  } catch (e) {
    console.error('Error in session preservation:', e);
  }
})();

bootstrapApplication(App, appConfig)
  .catch((err) => console.error(err));
