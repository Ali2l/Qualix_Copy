import { apiClient, ApiResponse, ApiError } from './api';

// Project interfaces
export interface Project {
  id: string;
  name: string;
  description?: string;
  status: 'active' | 'draft' | 'archived';
  priority: 'low' | 'medium' | 'high' | 'critical';
  tenant_id: string;
  created_by: string;
  created_at: string;
  updated_at: string;
  updated_by?: string;
  archived_at?: string;
  archived_by?: string;
  
  // Computed fields for display
  total_stories?: number;
  total_test_cases?: number;
  team_size?: number;
}

export interface CreateProjectRequest {
  name: string;
  description?: string;
  status: 'active' | 'draft';
  priority: 'low' | 'medium' | 'high' | 'critical';
}

export interface UpdateProjectRequest {
  name?: string;
  description?: string;
  status?: 'active' | 'draft' | 'archived';
  priority?: 'low' | 'medium' | 'high' | 'critical';
}

export interface ProjectsListResponse {
  projects: Project[];
  total: number;
  page: number;
  limit: number;
}

// Enhanced filter parameters interface
export interface GetProjectsParams {
  page?: number;
  limit?: number;
  search?: string;
  status?: 'all' | 'active' | 'draft' | 'archived';
  sortBy?: 'name' | 'created_at' | 'updated_at' | 'priority';
  sortOrder?: 'asc' | 'desc';
}

// Retry configuration interface
export interface RetryConfig {
  maxAttempts: number;
  backoffDelay: number[];
  retryableErrors: string[];
}

// Cache entry interface
interface CacheEntry<T> {
  data: T;
  timestamp: number;
  ttl: number;
}

// Debounced function type
type DebouncedFunction<T extends (...args: any[]) => any> = {
  (...args: Parameters<T>): Promise<ReturnType<T>>;
  cancel: () => void;
}

// Projects API service
class ProjectsService {
  private readonly basePath = '/projects';
  private readonly cache = new Map<string, CacheEntry<any>>();
  private readonly defaultCacheTTL = 5 * 60 * 1000; // 5 minutes
  
  // Retry configuration
  private readonly retryConfig: RetryConfig = {
    maxAttempts: 3,
    backoffDelay: [1000, 2000, 4000], // Progressive backoff
    retryableErrors: ['NETWORK_ERROR', 'TIMEOUT', 'ECONNABORTED', 'ERR_NETWORK']
  };

  // Debounced search function
  private debouncedSearch: DebouncedFunction<typeof this.getProjects> | null = null;

  /**
   * Create a debounced version of a function
   */
  private debounce<T extends (...args: any[]) => any>(
    func: T,
    delay: number
  ): DebouncedFunction<T> {
    let timeoutId: NodeJS.Timeout;
    let resolvePromise: (value: ReturnType<T>) => void;
    let rejectPromise: (reason: any) => void;

    const debouncedFn = (...args: Parameters<T>): Promise<ReturnType<T>> => {
      return new Promise((resolve, reject) => {
        resolvePromise = resolve;
        rejectPromise = reject;

        clearTimeout(timeoutId);
        timeoutId = setTimeout(async () => {
          try {
            const result = await func.apply(this, args);
            resolve(result);
          } catch (error) {
            reject(error);
          }
        }, delay);
      });
    };

    debouncedFn.cancel = () => {
      clearTimeout(timeoutId);
      if (rejectPromise) {
        rejectPromise(new Error('Debounced function cancelled'));
      }
    };

    return debouncedFn as DebouncedFunction<T>;
  }

  /**
   * Check if an error is retryable
   */
  private isRetryableError(error: any): boolean {
    if (!error) return false;
    
    const errorCode = error.code || error.message || '';
    return this.retryConfig.retryableErrors.some(retryableError => 
      errorCode.includes(retryableError)
    );
  }

  /**
   * Execute a function with retry logic
   */
  private async executeWithRetry<T>(
    operation: () => Promise<T>,
    context: string = 'API call'
  ): Promise<T> {
    let lastError: any;

    for (let attempt = 1; attempt <= this.retryConfig.maxAttempts; attempt++) {
      try {
        return await operation();
      } catch (error) {
        lastError = error;
        
        console.warn(`${context} failed (attempt ${attempt}/${this.retryConfig.maxAttempts}):`, error);

        // Don't retry if it's the last attempt or error is not retryable
        if (attempt === this.retryConfig.maxAttempts || !this.isRetryableError(error)) {
          break;
        }

        // Wait before retrying with progressive backoff
        const delay = this.retryConfig.backoffDelay[attempt - 1] || 4000;
        await new Promise(resolve => setTimeout(resolve, delay));
      }
    }

    throw lastError;
  }

  /**
   * Get cache key for request parameters
   */
  private getCacheKey(method: string, params?: any): string {
    return `${method}_${JSON.stringify(params || {})}`;
  }

  /**
   * Get data from cache if valid
   */
  private getFromCache<T>(key: string): T | null {
    const entry = this.cache.get(key);
    if (!entry) return null;

    const now = Date.now();
    if (now - entry.timestamp > entry.ttl) {
      this.cache.delete(key);
      return null;
    }

    return entry.data;
  }

  /**
   * Store data in cache
   */
  private setCache<T>(key: string, data: T, ttl: number = this.defaultCacheTTL): void {
    this.cache.set(key, {
      data,
      timestamp: Date.now(),
      ttl
    });
  }

  /**
   * Clear cache entries matching a pattern
   */
  private clearCachePattern(pattern: string): void {
    for (const key of this.cache.keys()) {
      if (key.includes(pattern)) {
        this.cache.delete(key);
      }
    }
  }

  /**
   * Build query parameters for API requests
   */
  private buildQueryParams(params: GetProjectsParams): URLSearchParams {
    const queryParams = new URLSearchParams();
    
    if (params.page !== undefined) {
      queryParams.append('page', params.page.toString());
    }
    if (params.limit !== undefined) {
      queryParams.append('limit', params.limit.toString());
    }
    if (params.search && params.search.trim()) {
      queryParams.append('search', params.search.trim());
    }
    if (params.status && params.status !== 'all') {
      queryParams.append('status', params.status);
    }
    if (params.sortBy) {
      queryParams.append('sortBy', params.sortBy);
    }
    if (params.sortOrder) {
      queryParams.append('sortOrder', params.sortOrder);
    }
    
    return queryParams;
  }

  // Get all projects for current tenant with enhanced filtering
  async getProjects(params: GetProjectsParams = {}): Promise<ApiResponse<ProjectsListResponse>> {
    const cacheKey = this.getCacheKey('getProjects', params);
    
    // Check cache first (skip cache for search queries to ensure real-time results)
    if (!params.search) {
      const cachedData = this.getFromCache<ApiResponse<ProjectsListResponse>>(cacheKey);
      if (cachedData) {
        return cachedData;
      }
    }

    const operation = async () => {
      const queryParams = this.buildQueryParams(params);
      const url = `${this.basePath}${queryParams.toString() ? `?${queryParams.toString()}` : ''}`;
      
      const response = await apiClient.get<ProjectsListResponse>(url);
      
      // Cache the response (shorter TTL for search results)
      const cacheTTL = params.search ? 30000 : this.defaultCacheTTL; // 30 seconds for search
      this.setCache(cacheKey, response, cacheTTL);
      
      return response;
    };

    return this.executeWithRetry(operation, 'Get projects');
  }

  /**
   * Get projects with debounced search for real-time filtering
   */
  async getProjectsDebounced(params: GetProjectsParams = {}): Promise<ApiResponse<ProjectsListResponse>> {
    // Only debounce if there's a search term
    if (params.search && params.search.trim()) {
      if (!this.debouncedSearch) {
        this.debouncedSearch = this.debounce(this.getProjects.bind(this), 300);
      }
      return this.debouncedSearch(params);
    }
    
    // For non-search requests, use regular method
    return this.getProjects(params);
  }

  /**
   * Cancel any pending debounced search requests
   */
  cancelPendingSearches(): void {
    if (this.debouncedSearch) {
      this.debouncedSearch.cancel();
    }
  }

  // Get project by ID
  async getProject(projectId: string): Promise<ApiResponse<Project>> {
    const cacheKey = this.getCacheKey('getProject', { projectId });
    
    // Check cache first
    const cachedData = this.getFromCache<ApiResponse<Project>>(cacheKey);
    if (cachedData) {
      return cachedData;
    }

    const operation = async () => {
      const response = await apiClient.get<Project>(`${this.basePath}/${projectId}`);
      this.setCache(cacheKey, response);
      return response;
    };

    return this.executeWithRetry(operation, `Get project ${projectId}`);
  }

  // Create new project
  async createProject(projectData: CreateProjectRequest): Promise<ApiResponse<Project>> {
    const operation = async () => {
      const response = await apiClient.post<Project>(this.basePath, projectData);
      
      // Clear projects list cache since we added a new project
      this.clearCachePattern('getProjects');
      
      return response;
    };

    return this.executeWithRetry(operation, 'Create project');
  }

  // Update existing project
  async updateProject(projectId: string, projectData: UpdateProjectRequest): Promise<ApiResponse<Project>> {
    const operation = async () => {
      const response = await apiClient.put<Project>(`${this.basePath}/${projectId}`, projectData);
      
      // Clear related cache entries
      this.clearCachePattern('getProjects');
      this.clearCachePattern(`getProject_{"projectId":"${projectId}"}`);
      
      return response;
    };

    return this.executeWithRetry(operation, `Update project ${projectId}`);
  }

  // Delete project
  async deleteProject(projectId: string): Promise<ApiResponse<void>> {
    const operation = async () => {
      const response = await apiClient.delete<void>(`${this.basePath}/${projectId}`);
      
      // Clear related cache entries
      this.clearCachePattern('getProjects');
      this.clearCachePattern(`getProject_{"projectId":"${projectId}"}`);
      
      return response;
    };

    return this.executeWithRetry(operation, `Delete project ${projectId}`);
  }

  // Archive project (soft delete)
  async archiveProject(projectId: string): Promise<ApiResponse<Project>> {
    const operation = async () => {
      const response = await apiClient.patch<Project>(`${this.basePath}/${projectId}`, { status: 'archived' });
      
      // Clear related cache entries
      this.clearCachePattern('getProjects');
      this.clearCachePattern(`getProject_{"projectId":"${projectId}"}`);
      
      return response;
    };

    return this.executeWithRetry(operation, `Archive project ${projectId}`);
  }

  // Restore archived project
  async restoreProject(projectId: string): Promise<ApiResponse<Project>> {
    const operation = async () => {
      const response = await apiClient.patch<Project>(`${this.basePath}/${projectId}`, { status: 'active' });
      
      // Clear related cache entries
      this.clearCachePattern('getProjects');
      this.clearCachePattern(`getProject_{"projectId":"${projectId}"}`);
      
      return response;
    };

    return this.executeWithRetry(operation, `Restore project ${projectId}`);
  }

  /**
   * Clear all cached data
   */
  clearCache(): void {
    this.cache.clear();
  }

  /**
   * Get cache statistics for debugging
   */
  getCacheStats(): { size: number; keys: string[] } {
    return {
      size: this.cache.size,
      keys: Array.from(this.cache.keys())
    };
  }
}

// Export singleton instance
export const projectsService = new ProjectsService();
export default projectsService;