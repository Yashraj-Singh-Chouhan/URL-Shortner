import axios from 'axios';

/**
 * Get API base URL from environment or browser location
 * Supports both Docker and local development environments
 */
const getApiBaseUrl = () => {
  const envUrl = import.meta.env.VITE_API_URL;
  if (envUrl) {
    console.log(`Using VITE_API_URL: ${envUrl}`);
    return envUrl;
  }
  
  if (typeof window !== 'undefined' && window.location.hostname !== 'localhost') {
    const url = `http://${window.location.hostname}:8000`;
    console.log(`Using dynamic API URL: ${url}`);
    return url;
  }
  
  const fallbackUrl = 'http://localhost:8000';
  console.log(`Using fallback API URL: ${fallbackUrl}`);
  return fallbackUrl;
};

const API_BASE_URL = getApiBaseUrl();

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 10000, // 10 second timeout
});

/**
 * Response interceptor for consistent error handling
 */
api.interceptors.response.use(
  (response) => response,
  (error) => {
    const status = error.response?.status;
    const data = error.response?.data;
    
    if (status === 500) {
      console.error('Server error (500):', data?.detail || 'Internal Server Error');
    } else if (status === 400) {
      console.error('Bad request (400):', data?.detail || 'Invalid request');
    } else if (status === 404) {
      console.error('Not found (404):', data?.detail || 'Resource not found');
    } else if (status === 408 || error.code === 'ECONNABORTED') {
      console.error('Request timeout:', error.message);
    } else if (error.message === 'Network Error') {
      console.error('Network error: Cannot connect to API server');
    } else {
      console.error(`API error (${status}):`, error.message);
    }
    
    return Promise.reject(error);
  }
);

/**
 * Shorten a long URL
 */
export const shortenUrl = async (targetUrl) => {
  try {
    const response = await api.post('/api/v1/shorten', { target_url: targetUrl });
    return response.data;
  } catch (error) {
    throw error;
  }
};
