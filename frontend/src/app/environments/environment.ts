// Dynamic socket URL that works in both development and production
const getSocketUrl = (): string => {
  if (typeof window !== 'undefined') {
    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
    return `${protocol}//${window.location.host}`;
  }
  return 'ws://localhost:8001';
};

export const environment = {
  production: false,
  apiUrl: '/api',
  socketUrl: getSocketUrl(),
  // These are read from .env at build time or fallback to defaults
  googleMapsApiKey: (typeof process !== 'undefined' && process.env?.['GOOGLE_MAPS_API_KEY']) || 'AIzaSyDLKlYQvbqx9x2BUDmsl2rsjWug21mNrkU',
  googleClientId: (typeof process !== 'undefined' && process.env?.['GOOGLE_CLIENT_ID']) || '67043395373-rh7bu2jjk62n62d7p5ckhrcid9vvv70j.apps.googleusercontent.com',
  facebookAppId: (typeof process !== 'undefined' && process.env?.['FACEBOOK_APP_ID']) || '1418428369505882',
};
