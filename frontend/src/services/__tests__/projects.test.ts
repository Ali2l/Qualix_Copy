import { projectsService, GetProjectsParams, Project, CreateProjectRequest, UpdateProjectRequest } from '../projects';
import { apiClient, ApiResponse } from '../api';

// Mock the API client
jest.mock('../api', () => ({
  apiClient: {
    get: jest.fn(),
    post: jest.fn(),
    put: jest.fn(),
    patch: jest.fn(),
    delete: jest.fn(),
  },
}));

const mockApiClient = apiClient as jest.Mocked<typeof apiClient>;

describe('ProjectsService', () => {
  beforeEach(() => {
    jest.clearAllMocks();
    // Clear cache before each test
    projectsService.clearCache();
    // Cancel any pending debounced searches
    projectsService.cancelPendingSearches();
    // Clear any timers
    jest.clearAllTimers();
  });

  afterEach(() => {
    jest.useRealTimers();
  });

  const mockProject: Project = {
    id: '1',
    name: 'Test Project',
    description: 'Test Description',
    status: 'active',
    priority: 'medium',
    tenant_id: 'tenant1',
    created_by: 'user1',
    created_at: '2024-01-01T00:00:00Z',
    updated_at: '2024-01-01T00:00:00Z',
    total_stories: 5,
    total_test_cases: 10,
    team_size: 3,
  };

  const mockProjectsResponse: ApiResponse<any> = {
    data: {
      projects: [mockProject],
      total: 1,
      page: 1,
      limit: 10,
    },
    status: 'success',
  };

  describe('getProjects', () => {
    it('should fetch projects with default parameters', async () => {
      mockApiClient.get.mockResolvedValue(mockProjectsResponse);

      const result = await projectsService.getProjects();

      expect(mockApiClient.get).toHaveBeenCalledWith('/projects');
      expect(result).toEqual(mockProjectsResponse);
    });

    it('should build correct query parameters', async () => {
      mockApiClient.get.mockResolvedValue(mockProjectsResponse);

      const params: GetProjectsParams = {
        page: 2,
        limit: 20,
        search: 'test project',
        status: 'active',
        sortBy: 'name',
        sortOrder: 'desc',
      };

      await projectsService.getProjects(params);

      expect(mockApiClient.get).toHaveBeenCalledWith(
        '/projects?page=2&limit=20&search=test+project&status=active&sortBy=name&sortOrder=desc'
      );
    });

    it('should handle empty search parameter', async () => {
      mockApiClient.get.mockResolvedValue(mockProjectsResponse);

      const params: GetProjectsParams = {
        search: '   ', // whitespace only
        status: 'all', // should be filtered out
      };

      await projectsService.getProjects(params);

      expect(mockApiClient.get).toHaveBeenCalledWith('/projects');
    });

    it('should cache successful responses', async () => {
      mockApiClient.get.mockResolvedValue(mockProjectsResponse);

      // First call
      await projectsService.getProjects({ page: 1 });
      expect(mockApiClient.get).toHaveBeenCalledTimes(1);

      // Second call with same parameters should use cache
      await projectsService.getProjects({ page: 1 });
      expect(mockApiClient.get).toHaveBeenCalledTimes(1);
    });

    it('should not cache search results', async () => {
      mockApiClient.get.mockResolvedValue(mockProjectsResponse);

      // First call with search
      await projectsService.getProjects({ search: 'test' });
      expect(mockApiClient.get).toHaveBeenCalledTimes(1);

      // Second call with same search should not use cache
      await projectsService.getProjects({ search: 'test' });
      expect(mockApiClient.get).toHaveBeenCalledTimes(2);
    });

    it('should retry on retryable errors', async () => {
      const networkError = { code: 'NETWORK_ERROR', message: 'Network failed' };
      
      mockApiClient.get
        .mockRejectedValueOnce(networkError)
        .mockRejectedValueOnce(networkError)
        .mockResolvedValueOnce(mockProjectsResponse);

      const result = await projectsService.getProjects();

      expect(mockApiClient.get).toHaveBeenCalledTimes(3);
      expect(result).toEqual(mockProjectsResponse);
    });

    it('should not retry on non-retryable errors', async () => {
      const validationError = { code: 'VALIDATION_ERROR', message: 'Invalid data' };
      
      mockApiClient.get.mockRejectedValue(validationError);

      await expect(projectsService.getProjects()).rejects.toEqual(validationError);
      expect(mockApiClient.get).toHaveBeenCalledTimes(1);
    });

    it('should fail after max retry attempts', async () => {
      const networkError = { code: 'NETWORK_ERROR', message: 'Network failed' };
      
      mockApiClient.get.mockRejectedValue(networkError);

      await expect(projectsService.getProjects()).rejects.toEqual(networkError);
      expect(mockApiClient.get).toHaveBeenCalledTimes(3); // max attempts
    });
  });

  describe('getProjectsDebounced', () => {
    beforeEach(() => {
      jest.useFakeTimers();
    });

    it('should debounce search requests', async () => {
      mockApiClient.get.mockResolvedValue(mockProjectsResponse);

      // Make a search call and advance time
      const promise = projectsService.getProjectsDebounced({ search: 'test' });
      
      // Fast-forward time to trigger debounced function
      jest.advanceTimersByTime(300);
      
      const result = await promise;

      expect(mockApiClient.get).toHaveBeenCalledTimes(1);
      expect(mockApiClient.get).toHaveBeenCalledWith('/projects?search=test');
      expect(result).toEqual(mockProjectsResponse);
    });

    it('should not debounce non-search requests', async () => {
      mockApiClient.get.mockResolvedValue(mockProjectsResponse);

      await projectsService.getProjectsDebounced({ page: 1 });
      await projectsService.getProjectsDebounced({ page: 2 });

      expect(mockApiClient.get).toHaveBeenCalledTimes(2);
    });

    it('should cancel pending debounced requests', async () => {
      mockApiClient.get.mockResolvedValue(mockProjectsResponse);

      const promise = projectsService.getProjectsDebounced({ search: 'test' });
      
      // Cancel before debounce timer fires
      projectsService.cancelPendingSearches();
      
      await expect(promise).rejects.toThrow('Debounced function cancelled');
      expect(mockApiClient.get).not.toHaveBeenCalled();
    });
  });

  describe('getProject', () => {
    it('should fetch single project by ID', async () => {
      const mockResponse: ApiResponse<Project> = {
        data: mockProject,
        status: 'success',
      };
      
      mockApiClient.get.mockResolvedValue(mockResponse);

      const result = await projectsService.getProject('1');

      expect(mockApiClient.get).toHaveBeenCalledWith('/projects/1');
      expect(result).toEqual(mockResponse);
    });

    it('should cache single project responses', async () => {
      const mockResponse: ApiResponse<Project> = {
        data: mockProject,
        status: 'success',
      };
      
      mockApiClient.get.mockResolvedValue(mockResponse);

      // First call
      await projectsService.getProject('1');
      expect(mockApiClient.get).toHaveBeenCalledTimes(1);

      // Second call should use cache
      await projectsService.getProject('1');
      expect(mockApiClient.get).toHaveBeenCalledTimes(1);
    });

    it('should retry on retryable errors', async () => {
      const networkError = { code: 'ERR_NETWORK', message: 'Network failed' };
      const mockResponse: ApiResponse<Project> = {
        data: mockProject,
        status: 'success',
      };
      
      mockApiClient.get
        .mockRejectedValueOnce(networkError)
        .mockResolvedValueOnce(mockResponse);

      const result = await projectsService.getProject('1');

      expect(mockApiClient.get).toHaveBeenCalledTimes(2);
      expect(result).toEqual(mockResponse);
    });
  });

  describe('createProject', () => {
    const createData: CreateProjectRequest = {
      name: 'New Project',
      description: 'New Description',
      status: 'active',
      priority: 'high',
    };

    it('should create a new project', async () => {
      const mockResponse: ApiResponse<Project> = {
        data: { ...mockProject, ...createData },
        status: 'success',
      };
      
      mockApiClient.post.mockResolvedValue(mockResponse);

      const result = await projectsService.createProject(createData);

      expect(mockApiClient.post).toHaveBeenCalledWith('/projects', createData);
      expect(result).toEqual(mockResponse);
    });

    it('should clear projects cache after creation', async () => {
      const mockResponse: ApiResponse<Project> = {
        data: { ...mockProject, ...createData },
        status: 'success',
      };
      
      mockApiClient.get.mockResolvedValue(mockProjectsResponse);
      mockApiClient.post.mockResolvedValue(mockResponse);

      // First, populate cache
      await projectsService.getProjects();
      expect(mockApiClient.get).toHaveBeenCalledTimes(1);

      // Create project (should clear cache)
      await projectsService.createProject(createData);

      // Next getProjects call should hit API again
      await projectsService.getProjects();
      expect(mockApiClient.get).toHaveBeenCalledTimes(2);
    });

    it('should retry on retryable errors', async () => {
      const timeoutError = { code: 'TIMEOUT', message: 'Request timeout' };
      const mockResponse: ApiResponse<Project> = {
        data: { ...mockProject, ...createData },
        status: 'success',
      };
      
      mockApiClient.post
        .mockRejectedValueOnce(timeoutError)
        .mockResolvedValueOnce(mockResponse);

      const result = await projectsService.createProject(createData);

      expect(mockApiClient.post).toHaveBeenCalledTimes(2);
      expect(result).toEqual(mockResponse);
    });
  });

  describe('updateProject', () => {
    const updateData: UpdateProjectRequest = {
      name: 'Updated Project',
      status: 'archived',
    };

    it('should update an existing project', async () => {
      const mockResponse: ApiResponse<Project> = {
        data: { ...mockProject, ...updateData },
        status: 'success',
      };
      
      mockApiClient.put.mockResolvedValue(mockResponse);

      const result = await projectsService.updateProject('1', updateData);

      expect(mockApiClient.put).toHaveBeenCalledWith('/projects/1', updateData);
      expect(result).toEqual(mockResponse);
    });

    it('should clear related cache entries after update', async () => {
      const mockResponse: ApiResponse<Project> = {
        data: { ...mockProject, ...updateData },
        status: 'success',
      };
      
      mockApiClient.get.mockResolvedValue(mockProjectsResponse);
      mockApiClient.put.mockResolvedValue(mockResponse);

      // Populate caches
      await projectsService.getProjects();
      await projectsService.getProject('1');
      expect(mockApiClient.get).toHaveBeenCalledTimes(2);

      // Update project (should clear caches)
      await projectsService.updateProject('1', updateData);

      // Next calls should hit API again
      await projectsService.getProjects();
      await projectsService.getProject('1');
      expect(mockApiClient.get).toHaveBeenCalledTimes(4);
    });
  });

  describe('deleteProject', () => {
    it('should delete a project', async () => {
      const mockResponse: ApiResponse<void> = {
        data: undefined,
        status: 'success',
      };
      
      mockApiClient.delete.mockResolvedValue(mockResponse);

      const result = await projectsService.deleteProject('1');

      expect(mockApiClient.delete).toHaveBeenCalledWith('/projects/1');
      expect(result).toEqual(mockResponse);
    });

    it('should clear related cache entries after deletion', async () => {
      const mockResponse: ApiResponse<void> = {
        data: undefined,
        status: 'success',
      };
      
      mockApiClient.get.mockResolvedValue(mockProjectsResponse);
      mockApiClient.delete.mockResolvedValue(mockResponse);

      // Populate caches
      await projectsService.getProjects();
      await projectsService.getProject('1');
      expect(mockApiClient.get).toHaveBeenCalledTimes(2);

      // Delete project (should clear caches)
      await projectsService.deleteProject('1');

      // Next calls should hit API again
      await projectsService.getProjects();
      await projectsService.getProject('1');
      expect(mockApiClient.get).toHaveBeenCalledTimes(4);
    });
  });

  describe('archiveProject', () => {
    it('should archive a project', async () => {
      const mockResponse: ApiResponse<Project> = {
        data: { ...mockProject, status: 'archived' },
        status: 'success',
      };
      
      mockApiClient.patch.mockResolvedValue(mockResponse);

      const result = await projectsService.archiveProject('1');

      expect(mockApiClient.patch).toHaveBeenCalledWith('/projects/1', { status: 'archived' });
      expect(result).toEqual(mockResponse);
    });
  });

  describe('restoreProject', () => {
    it('should restore an archived project', async () => {
      const mockResponse: ApiResponse<Project> = {
        data: { ...mockProject, status: 'active' },
        status: 'success',
      };
      
      mockApiClient.patch.mockResolvedValue(mockResponse);

      const result = await projectsService.restoreProject('1');

      expect(mockApiClient.patch).toHaveBeenCalledWith('/projects/1', { status: 'active' });
      expect(result).toEqual(mockResponse);
    });
  });

  describe('cache management', () => {
    it('should clear all cache entries', async () => {
      mockApiClient.get.mockResolvedValue(mockProjectsResponse);

      // Populate cache
      await projectsService.getProjects();
      expect(projectsService.getCacheStats().size).toBeGreaterThan(0);

      // Clear cache
      projectsService.clearCache();
      expect(projectsService.getCacheStats().size).toBe(0);
    });

    it('should provide cache statistics', async () => {
      mockApiClient.get.mockResolvedValue(mockProjectsResponse);

      const initialStats = projectsService.getCacheStats();
      expect(initialStats.size).toBe(0);
      expect(initialStats.keys).toEqual([]);

      // Add some cache entries
      await projectsService.getProjects({ page: 1 });
      await projectsService.getProject('1');

      const updatedStats = projectsService.getCacheStats();
      expect(updatedStats.size).toBe(2);
      expect(updatedStats.keys.length).toBe(2);
    });

    it('should expire cache entries after TTL', async () => {
      jest.useFakeTimers();
      mockApiClient.get.mockResolvedValue(mockProjectsResponse);

      // First call
      await projectsService.getProjects();
      expect(mockApiClient.get).toHaveBeenCalledTimes(1);

      // Fast-forward time beyond cache TTL (5 minutes)
      jest.advanceTimersByTime(5 * 60 * 1000 + 1000);

      // Second call should hit API again due to expired cache
      await projectsService.getProjects();
      expect(mockApiClient.get).toHaveBeenCalledTimes(2);
    });
  });

  describe('error handling', () => {
    it('should identify retryable errors correctly', async () => {
      // Test retryable error
      const networkError = { code: 'NETWORK_ERROR', message: 'Network failed' };
      mockApiClient.get.mockRejectedValue(networkError);
      
      await expect(projectsService.getProjects()).rejects.toEqual(networkError);
      expect(mockApiClient.get).toHaveBeenCalledTimes(3); // Should retry 3 times
      
      jest.clearAllMocks();

      // Test non-retryable error
      const validationError = { code: 'VALIDATION_ERROR', message: 'Invalid data' };
      mockApiClient.get.mockRejectedValue(validationError);
      
      await expect(projectsService.getProjects()).rejects.toEqual(validationError);
      expect(mockApiClient.get).toHaveBeenCalledTimes(1); // Should not retry
    }, 10000);

    it('should handle progressive backoff delays', () => {
      // This test verifies that the retry configuration is set up correctly
      const service = projectsService as any;
      
      expect(service.retryConfig.maxAttempts).toBe(3);
      expect(service.retryConfig.backoffDelay).toEqual([1000, 2000, 4000]);
      expect(service.retryConfig.retryableErrors).toContain('NETWORK_ERROR');
      expect(service.retryConfig.retryableErrors).toContain('TIMEOUT');
      expect(service.retryConfig.retryableErrors).toContain('ECONNABORTED');
      expect(service.retryConfig.retryableErrors).toContain('ERR_NETWORK');
    });

    it('should handle timeout errors', async () => {
      const timeoutError = { code: 'TIMEOUT', message: 'Request timeout' };
      mockApiClient.get.mockRejectedValue(timeoutError);
      
      await expect(projectsService.getProjects()).rejects.toEqual(timeoutError);
      expect(mockApiClient.get).toHaveBeenCalledTimes(3); // Should retry 3 times
    });

    it('should handle connection aborted errors', async () => {
      const abortedError = { code: 'ECONNABORTED', message: 'Connection aborted' };
      mockApiClient.get.mockRejectedValue(abortedError);
      
      await expect(projectsService.getProjects()).rejects.toEqual(abortedError);
      expect(mockApiClient.get).toHaveBeenCalledTimes(3); // Should retry 3 times
    });

    it('should handle different error message formats', async () => {
      // Test error with message property
      const errorWithMessage = { message: 'Network Error' };
      mockApiClient.get.mockRejectedValue(errorWithMessage);
      
      await expect(projectsService.getProjects()).rejects.toEqual(errorWithMessage);
      expect(mockApiClient.get).toHaveBeenCalledTimes(1); // Should not retry (no retryable code)
      
      jest.clearAllMocks();

      // Test error with ERR_NETWORK code
      const networkError = { code: 'ERR_NETWORK', message: 'Network failed' };
      mockApiClient.get.mockRejectedValue(networkError);
      
      await expect(projectsService.getProjects()).rejects.toEqual(networkError);
      expect(mockApiClient.get).toHaveBeenCalledTimes(3); // Should retry 3 times
    });

    it('should handle null or undefined errors', async () => {
      mockApiClient.get.mockRejectedValue(null);
      
      await expect(projectsService.getProjects()).rejects.toEqual(null);
      expect(mockApiClient.get).toHaveBeenCalledTimes(1); // Should not retry
      
      jest.clearAllMocks();

      mockApiClient.get.mockRejectedValue(undefined);
      
      await expect(projectsService.getProjects()).rejects.toEqual(undefined);
      expect(mockApiClient.get).toHaveBeenCalledTimes(1); // Should not retry
    });
  });

  describe('advanced filtering and search', () => {
    it('should handle complex filter combinations', async () => {
      mockApiClient.get.mockResolvedValue(mockProjectsResponse);

      const complexParams: GetProjectsParams = {
        page: 2,
        limit: 25,
        search: 'complex search term',
        status: 'active',
        sortBy: 'priority',
        sortOrder: 'asc'
      };

      await projectsService.getProjects(complexParams);

      expect(mockApiClient.get).toHaveBeenCalledWith(
        '/projects?page=2&limit=25&search=complex+search+term&status=active&sortBy=priority&sortOrder=asc'
      );
    });

    it('should handle special characters in search terms', async () => {
      mockApiClient.get.mockResolvedValue(mockProjectsResponse);

      const params: GetProjectsParams = {
        search: 'test & project with "quotes" and symbols!'
      };

      await projectsService.getProjects(params);

      expect(mockApiClient.get).toHaveBeenCalledWith(
        '/projects?search=test+%26+project+with+%22quotes%22+and+symbols%21'
      );
    });

    it('should handle unicode characters in search terms', async () => {
      mockApiClient.get.mockResolvedValue(mockProjectsResponse);

      const params: GetProjectsParams = {
        search: 'プロジェクト test émojis 🚀'
      };

      await projectsService.getProjects(params);

      expect(mockApiClient.get).toHaveBeenCalledWith(
        '/projects?search=%E3%83%97%E3%83%AD%E3%82%B8%E3%82%A7%E3%82%AF%E3%83%88+test+%C3%A9mojis+%F0%9F%9A%80'
      );
    });

    it('should handle empty string parameters correctly', async () => {
      mockApiClient.get.mockResolvedValue(mockProjectsResponse);

      const params: GetProjectsParams = {
        search: '',
        status: 'all',
        sortBy: undefined,
        sortOrder: undefined
      };

      await projectsService.getProjects(params);

      expect(mockApiClient.get).toHaveBeenCalledWith('/projects');
    });

    it('should handle boundary values for pagination', async () => {
      mockApiClient.get.mockResolvedValue(mockProjectsResponse);

      // Test minimum values
      await projectsService.getProjects({ page: 1, limit: 1 });
      expect(mockApiClient.get).toHaveBeenCalledWith('/projects?page=1&limit=1');

      jest.clearAllMocks();

      // Test large values
      await projectsService.getProjects({ page: 999, limit: 100 });
      expect(mockApiClient.get).toHaveBeenCalledWith('/projects?page=999&limit=100');
    });

    it('should handle all possible sort combinations', async () => {
      mockApiClient.get.mockResolvedValue(mockProjectsResponse);

      const sortFields: Array<'name' | 'created_at' | 'updated_at' | 'priority'> = ['name', 'created_at', 'updated_at', 'priority'];
      const sortOrders: Array<'asc' | 'desc'> = ['asc', 'desc'];

      for (const sortBy of sortFields) {
        for (const sortOrder of sortOrders) {
          await projectsService.getProjects({ sortBy, sortOrder });
          expect(mockApiClient.get).toHaveBeenCalledWith(`/projects?sortBy=${sortBy}&sortOrder=${sortOrder}`);
        }
      }
    });
  });

  describe('request debouncing', () => {
    beforeEach(() => {
      jest.useFakeTimers();
    });

    afterEach(() => {
      jest.useRealTimers();
    });

    it('should debounce multiple rapid search requests', async () => {
      mockApiClient.get.mockResolvedValue(mockProjectsResponse);

      // Make multiple rapid requests
      const promise1 = projectsService.getProjectsDebounced({ search: 'test1' });
      const promise2 = projectsService.getProjectsDebounced({ search: 'test2' });
      const promise3 = projectsService.getProjectsDebounced({ search: 'test3' });

      // Fast-forward time to trigger debounced function
      jest.advanceTimersByTime(300);

      // Wait for the last promise to resolve (others will be cancelled)
      try {
        await promise3;
      } catch (error) {
        // Some promises may be cancelled, which is expected
      }

      // Only the last request should have been made
      expect(mockApiClient.get).toHaveBeenCalledTimes(1);
      expect(mockApiClient.get).toHaveBeenCalledWith('/projects?search=test3');
    }, 10000);

    it('should handle debounce cancellation gracefully', async () => {
      mockApiClient.get.mockResolvedValue(mockProjectsResponse);

      const promise = projectsService.getProjectsDebounced({ search: 'test' });
      
      // Cancel before debounce timer fires
      projectsService.cancelPendingSearches();
      
      await expect(promise).rejects.toThrow('Debounced function cancelled');
      expect(mockApiClient.get).not.toHaveBeenCalled();
    });

    it('should not debounce non-search requests', async () => {
      mockApiClient.get.mockResolvedValue(mockProjectsResponse);

      // Make multiple non-search requests
      await projectsService.getProjectsDebounced({ page: 1 });
      await projectsService.getProjectsDebounced({ page: 2 });
      await projectsService.getProjectsDebounced({ status: 'active' });

      expect(mockApiClient.get).toHaveBeenCalledTimes(3);
    });

    it('should handle debounce with different delay times', async () => {
      mockApiClient.get.mockResolvedValue(mockProjectsResponse);

      const promise = projectsService.getProjectsDebounced({ search: 'test' });
      
      // Advance time by less than debounce delay
      jest.advanceTimersByTime(200);
      expect(mockApiClient.get).not.toHaveBeenCalled();
      
      // Advance time to complete debounce delay
      jest.advanceTimersByTime(100);
      
      await promise;
      expect(mockApiClient.get).toHaveBeenCalledTimes(1);
    });
  });

  describe('cache behavior with different scenarios', () => {
    it('should use different cache TTL for search vs non-search requests', async () => {
      jest.useFakeTimers();
      mockApiClient.get.mockResolvedValue(mockProjectsResponse);

      // Make search request (should have shorter TTL)
      await projectsService.getProjects({ search: 'test' });
      expect(mockApiClient.get).toHaveBeenCalledTimes(1);

      // Fast-forward by 1 minute (less than default TTL but more than search TTL)
      jest.advanceTimersByTime(60 * 1000);

      // Same search request should hit API again due to shorter TTL
      await projectsService.getProjects({ search: 'test' });
      expect(mockApiClient.get).toHaveBeenCalledTimes(2);

      jest.clearAllMocks();

      // Make non-search request
      await projectsService.getProjects({ page: 1 });
      expect(mockApiClient.get).toHaveBeenCalledTimes(1);

      // Fast-forward by 1 minute (less than default TTL)
      jest.advanceTimersByTime(60 * 1000);

      // Same non-search request should use cache
      await projectsService.getProjects({ page: 1 });
      expect(mockApiClient.get).toHaveBeenCalledTimes(1);
    });

    it('should handle cache key generation for complex parameters', () => {
      const service = projectsService as any;
      
      const params1: GetProjectsParams = {
        page: 1,
        limit: 10,
        search: 'test',
        status: 'active',
        sortBy: 'name',
        sortOrder: 'desc'
      };
      
      const params2: GetProjectsParams = {
        page: 1,
        limit: 10,
        search: 'test',
        status: 'active',
        sortBy: 'name',
        sortOrder: 'asc' // Different sort order
      };

      const key1 = service.getCacheKey('getProjects', params1);
      const key2 = service.getCacheKey('getProjects', params2);

      expect(key1).not.toEqual(key2);
      expect(key1).toContain('getProjects');
      expect(key2).toContain('getProjects');
    });

    it('should clear cache patterns correctly', async () => {
      mockApiClient.get.mockResolvedValue(mockProjectsResponse);

      // Populate cache with different types of requests
      await projectsService.getProjects({ page: 1 });
      await projectsService.getProjects({ search: 'test' });
      await projectsService.getProject('1');

      const initialStats = projectsService.getCacheStats();
      expect(initialStats.size).toBe(3);

      // Clear projects list cache (should affect getProjects but not getProject)
      const service = projectsService as any;
      service.clearCachePattern('getProjects');

      const afterClearStats = projectsService.getCacheStats();
      expect(afterClearStats.size).toBe(1); // Only getProject should remain
      expect(afterClearStats.keys[0]).toContain('getProject');
    });
  });

  describe('data transformation and validation', () => {
    it('should handle malformed API responses gracefully', async () => {
      const malformedResponse = {
        data: null,
        status: 'success'
      };
      
      mockApiClient.get.mockResolvedValue(malformedResponse);

      const result = await projectsService.getProjects();
      // The service should return the response as-is, error handling is done at the UI level
      expect(result.data).toBeNull();
    });

    it('should handle missing data fields in API response', async () => {
      const incompleteResponse = {
        data: {
          projects: [mockProject],
          // Missing total, page, limit
        },
        status: 'success'
      };
      
      mockApiClient.get.mockResolvedValue(incompleteResponse);

      const result = await projectsService.getProjects();
      expect(result.data.projects).toEqual([mockProject]);
      expect(result.data.total).toBeUndefined();
    });

    it('should handle empty projects array', async () => {
      const emptyResponse = {
        data: {
          projects: [],
          total: 0,
          page: 1,
          limit: 10
        },
        status: 'success'
      };
      
      mockApiClient.get.mockResolvedValue(emptyResponse);

      const result = await projectsService.getProjects();
      expect(result.data.projects).toEqual([]);
      expect(result.data.total).toBe(0);
    });

    it('should handle projects with missing optional fields', async () => {
      const projectsWithMissingFields = [
        {
          id: '1',
          name: 'Minimal Project',
          status: 'active',
          priority: 'medium',
          tenant_id: 'tenant1',
          created_by: 'user1',
          created_at: '2024-01-01T00:00:00Z',
          updated_at: '2024-01-01T00:00:00Z'
          // Missing description, total_stories, total_test_cases, team_size
        }
      ];

      const responseWithMissingFields = {
        data: {
          projects: projectsWithMissingFields,
          total: 1,
          page: 1,
          limit: 10
        },
        status: 'success'
      };
      
      mockApiClient.get.mockResolvedValue(responseWithMissingFields);

      const result = await projectsService.getProjects();
      expect(result.data.projects[0]).toEqual(projectsWithMissingFields[0]);
    });
  });

  describe('concurrent request handling', () => {
    it('should handle multiple concurrent requests correctly', async () => {
      mockApiClient.get.mockResolvedValue(mockProjectsResponse);

      // Make multiple concurrent requests with different parameters
      const promises = [
        projectsService.getProjects({ page: 1 }),
        projectsService.getProjects({ page: 2 }),
        projectsService.getProjects({ status: 'active' }),
        projectsService.getProject('1'),
        projectsService.getProject('2')
      ];

      const results = await Promise.all(promises);

      expect(results).toHaveLength(5);
      expect(mockApiClient.get).toHaveBeenCalledTimes(5);
      
      // Verify each request was made with correct parameters
      expect(mockApiClient.get).toHaveBeenCalledWith('/projects?page=1');
      expect(mockApiClient.get).toHaveBeenCalledWith('/projects?page=2');
      expect(mockApiClient.get).toHaveBeenCalledWith('/projects?status=active');
      expect(mockApiClient.get).toHaveBeenCalledWith('/projects/1');
      expect(mockApiClient.get).toHaveBeenCalledWith('/projects/2');
    });

    it('should handle concurrent requests with cache hits', async () => {
      mockApiClient.get.mockResolvedValue(mockProjectsResponse);

      // First request to populate cache
      await projectsService.getProjects({ page: 1 });
      expect(mockApiClient.get).toHaveBeenCalledTimes(1);

      // Make the same request multiple times concurrently - should use cache
      const promises = [
        projectsService.getProjects({ page: 1 }),
        projectsService.getProjects({ page: 1 }),
        projectsService.getProjects({ page: 1 })
      ];

      const results = await Promise.all(promises);

      expect(results).toHaveLength(3);
      // Should still be only one API call (from the initial request)
      expect(mockApiClient.get).toHaveBeenCalledTimes(1);
      
      // All results should be identical
      expect(results[0]).toEqual(results[1]);
      expect(results[1]).toEqual(results[2]);
    });
  });

  describe('memory management', () => {
    it('should not cause memory leaks with large cache', async () => {
      mockApiClient.get.mockResolvedValue(mockProjectsResponse);

      // Make many different requests to populate cache
      for (let i = 0; i < 100; i++) {
        await projectsService.getProjects({ page: i + 1 });
      }

      const stats = projectsService.getCacheStats();
      expect(stats.size).toBe(100);
      expect(stats.keys).toHaveLength(100);

      // Clear cache should free memory
      projectsService.clearCache();
      
      const clearedStats = projectsService.getCacheStats();
      expect(clearedStats.size).toBe(0);
      expect(clearedStats.keys).toHaveLength(0);
    });

    it('should handle cache cleanup on service destruction', () => {
      // This test ensures cleanup methods exist and can be called
      expect(() => {
        projectsService.clearCache();
        projectsService.cancelPendingSearches();
      }).not.toThrow();
    });
  });
});