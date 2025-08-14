import axios from 'axios';
import { auth } from '../firebase';

// Get the API base URL from environment variable or use default
const apiBaseUrl = process.env.REACT_APP_API_BASE_URL || 'http://localhost:8000';

// Create axios instance with custom config
export const axiosInstance = axios.create({
  baseURL: apiBaseUrl,
  timeout: 15000, // 15 seconds
  headers: {
    'Content-Type': 'application/json',
  },
});

function getTenantSlug(): string | null {
  try {
    const { hostname, href } = window.location;
    // Prefer subdomain-based slug if present
    if (hostname && hostname !== 'localhost' && hostname !== '127.0.0.1' && hostname.includes('.')) {
      // e.g., demo.qualix.local -> demo
      const first = hostname.split('.')[0];
      if (first && first !== 'login' && first !== 'admin') {
        return first;
      }
    }

    // Fallback: read from query param ?tenant=<slug>
    const url = new URL(href);
    const qp = url.searchParams.get('tenant');
    return qp || null;
  } catch (e) {
    return null;
  }
}

// Add a request interceptor to add auth token to every request
axiosInstance.interceptors.request.use(async (config) => {
  try {
    // Get the current user
    const user = auth.currentUser;
    
    // If there is a user, get their token and add it to the headers
    if (user) {
      const token = await user.getIdToken();
      config.headers['Authorization'] = `Bearer ${token}`;
    }
    // Always include tenant slug header in dev/prod to support backend tenant resolution
    const slug = getTenantSlug();
    if (slug && !config.headers['X-Tenant-Slug']) {
      config.headers['X-Tenant-Slug'] = slug;
    }
    
    return config;
  } catch (error) {
    console.error('Error getting auth token:', error);
    return config;
  }
}, (error) => {
  return Promise.reject(error);
});

// Add a response interceptor to handle common errors
axiosInstance.interceptors.response.use(
  (response) => {
    return response;
  },
  (error) => {
    // Handle authentication errors
    if (error.response && error.response.status === 401) {
      console.log('Authentication error - redirecting to login');
      // You could trigger a logout or redirect here
    }
    
    // Handle authorization errors
    if (error.response && error.response.status === 403) {
      console.log('Authorization error - user lacks permission');
    }
    
    return Promise.reject(error);
  }
);
