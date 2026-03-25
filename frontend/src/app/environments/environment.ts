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
  googleMapsApiKey: 'AIzaSyDLKlYQvbqx9x2BUDmsl2rsjWug21mNrkU',
};
