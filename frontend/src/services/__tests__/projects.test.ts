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
  });
});