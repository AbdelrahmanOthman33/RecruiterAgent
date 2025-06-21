// Default to the local backend during development. In production the
// container sets VITE_API_BASE=/api so requests are proxied through Nginx.
export const API_BASE = import.meta.env.VITE_API_BASE || 'http://localhost:8000';
export const GOOGLE_CLIENT_ID = import.meta.env.VITE_GOOGLE_CLIENT_ID || '';
export const REFETCH_INTERVAL_MS = 5 * 60 * 1000;
export const CONTACT_EMAIL = 'ahmedibrhm32@gmail.com';
