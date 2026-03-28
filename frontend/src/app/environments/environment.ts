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
  // API Keys - these are public client-side keys (not secrets)
  googleMapsApiKey: 'AIzaSyDLKlYQvbqx9x2BUDmsl2rsjWug21mNrkU',
  googleClientId: '67043395373-rh7bu2jjk62n62d7p5ckhrcid9vvv70j.apps.googleusercontent.com',
  facebookAppId: '1418428369505882',
};
