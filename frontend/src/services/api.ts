import axios, { AxiosInstance, AxiosRequestConfig, AxiosResponse } from 'axios';
import { auth } from '../firebase';

// API response wrapper interface
export interface ApiResponse<T = any> {
  data: T;
  message?: string;
  status: 'success' | 'error';
}

// API error interface
export interface ApiError {
  message: string;
  code?: string;
  details?: any;
}

// Helper to derive tenant slug from subdomain or query string
function getTenantSlug(): string | null {
  try {
    const { hostname, href } = window.location;
    if (hostname && hostname !== 'localhost' && hostname !== '127.0.0.1' && hostname.includes('.')) {
      const first = hostname.split('.')[0];
      if (first && first !== 'login' && first !== 'admin') {
        return first;
      }
    }
    const url = new URL(href);
    const qp = url.searchParams.get('tenant');
    return qp || null;
  } catch (e) {
    return null;
  }
}

class ApiClient {
  private client: AxiosInstance;

  constructor() {
    this.client = axios.create({
      baseURL: process.env.REACT_APP_API_BASE_URL || 'http://localhost:8000',
      timeout: 10000,
      headers: {
        'Content-Type': 'application/json',
      },
    });

    this.setupInterceptors();
  }

  private setupInterceptors() {
    // Request interceptor to add auth token
    this.client.interceptors.request.use(
      async (config) => {
        // Add mock auth token for development
        if (process.env.NODE_ENV === 'development') {
          config.headers.Authorization = 'Bearer mock-dev-token';
        } else {
          try {
            const user = auth.currentUser;
            if (user) {
              const token = await user.getIdToken();
              config.headers.Authorization = `Bearer ${token}`;
            } else {
              // Fallback to localStorage token if Firebase user is not available
              const storedToken = localStorage.getItem('firebase_token');
              if (storedToken) {
                config.headers.Authorization = `Bearer ${storedToken}`;
              }
            }
          } catch (error) {
            console.error('Error getting auth token:', error);
            const storedToken = localStorage.getItem('firebase_token');
            if (storedToken) {
              config.headers.Authorization = `Bearer ${storedToken}`;
            }
          }
        }

        // Always include tenant slug header if present and not already set
        const slug = getTenantSlug();
        if (slug && !config.headers['X-Tenant-Slug']) {
          config.headers['X-Tenant-Slug'] = slug;
        }
        return config;
      },
      (error) => {
        return Promise.reject(error);
      }
    );

    // Response interceptor for error handling
    this.client.interceptors.response.use(
      (response: AxiosResponse) => {
        return response;
      },
      (error) => {
        if (error.response?.status === 401) {
          // Handle unauthorized access
          console.error('Unauthorized access - redirecting to login');
          // You can dispatch a logout action here or redirect to login
        }

        const apiError: ApiError = {
          message: error.response?.data?.message || error.message || 'An error occurred',
          code: error.response?.data?.code || error.code,
          details: error.response?.data?.details,
        };

        return Promise.reject(apiError);
      }
    );
  }

  // Helper method to normalize responses
  private normalizeResponse<T>(response: AxiosResponse): ApiResponse<T> {
    // Our backend APIs return data directly, so we wrap it in the expected format
    return { data: response.data, status: 'success' };
  }

  // Generic HTTP methods
  async get<T>(url: string, config?: AxiosRequestConfig): Promise<ApiResponse<T>> {
    const response = await this.client.get(url, config);
    return this.normalizeResponse<T>(response);
  }

  async post<T>(url: string, data?: any, config?: AxiosRequestConfig): Promise<ApiResponse<T>> {
    const response = await this.client.post(url, data, config);
    return this.normalizeResponse<T>(response);
  }

  async put<T>(url: string, data?: any, config?: AxiosRequestConfig): Promise<ApiResponse<T>> {
    const response = await this.client.put(url, data, config);
    return this.normalizeResponse<T>(response);
  }

  async patch<T>(url: string, data?: any, config?: AxiosRequestConfig): Promise<ApiResponse<T>> {
    const response = await this.client.patch(url, data, config);
    return this.normalizeResponse<T>(response);
  }

  async delete<T>(url: string, config?: AxiosRequestConfig): Promise<ApiResponse<T>> {
    const response = await this.client.delete(url, config);
    return this.normalizeResponse<T>(response);
  }
}

// Export singleton instance
export const apiClient = new ApiClient();
export default apiClient;