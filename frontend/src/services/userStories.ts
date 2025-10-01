import { apiClient } from './api';

// User Story interfaces
export interface UserStory {
  id: string;
  project_id: string;
  title: string;
  description: string;
  status: 'done' | 'in_progress' | 'todo';
  priority: 'low' | 'medium' | 'high' | 'critical';
  sprint: string;
  release: string;
  cleaned: boolean;
  tenant_id?: string;
  created_at: string;
}

export interface UserStoriesResponse {
  data: UserStory[];
  total: number;
  limit?: number;
  offset?: number;
}

export interface GenerateTestCasesResponse {
  success: boolean;
  generated_count?: number;
  test_cases?: any[];
  error?: string;
}

export interface UserStoryFilters {
  project_id: string; // Changed to required
  status?: string;
  sprint?: string;
  release?: string;
  search?: string;
  limit?: number;
  offset?: number;
}

// Optional request options to support cross-tenant admin operations
interface RequestOptions {
  tenantSlug?: string;
}

// User Stories service using MongoDB API
export const userStoriesService = {
  // List user stories with filters
  async getUserStories(filters: UserStoryFilters, options?: RequestOptions): Promise<UserStoriesResponse> {
    try {
      // Required project_id check
      if (!filters.project_id) {
        console.warn('Project ID is required to fetch user stories');
        return {
          data: [],
          total: 0,
          limit: filters.limit || 50,
          offset: filters.offset || 0
        };
      }
      
      const params = new URLSearchParams();
      
      // Always add project_id as it's required
      params.append('project_id', filters.project_id);
      
      if (filters.status) {
        params.append('status', filters.status);
      }
      
      if (filters.sprint) {
        params.append('sprint', filters.sprint);
      }
      
      if (filters.release) {
        params.append('release', filters.release);
      }
      
      if (filters.search) {
        params.append('search', filters.search);
      }
      
      if (filters.limit) {
        params.append('limit', filters.limit.toString());
      }
      
      if (filters.offset) {
        params.append('offset', filters.offset.toString());
      }
      
      // Add trailing slash to avoid 307 redirects
      const url = `/api/v1/user-stories/?${params.toString()}`;
      const response = await apiClient.get<UserStoriesResponse>(
        url,
        options?.tenantSlug ? { headers: { 'X-Tenant-Slug': options.tenantSlug } } : undefined
      );
      
      return response.data;
    } catch (error) {
      console.error('Error fetching user stories:', error);
      return {
        data: [],
        total: 0,
        limit: filters.limit || 50,
        offset: filters.offset || 0
      };
    }
  },

  // Get a specific user story
  async getUserStory(storyId: string, options?: RequestOptions): Promise<UserStory> {
    try {
      const response = await apiClient.get<UserStory>(
        `/api/v1/user-stories/${storyId}`,
        options?.tenantSlug ? { headers: { 'X-Tenant-Slug': options.tenantSlug } } : undefined
      );
      return response.data;
    } catch (error) {
      console.error('Error fetching user story:', error);
      throw error;
    }
  },

  // Get user stories by project
  async getUserStoriesByProject(projectId: string, options?: RequestOptions): Promise<UserStoriesResponse> {
    return this.getUserStories(
      { 
        project_id: projectId,
        limit: 100 // Default limit
      },
      options
    );
  },

  // Regenerate test cases using AI
  async regenerateTestCases(storyId: string, options?: RequestOptions): Promise<void> {
    try {
      const response = await apiClient.post<GenerateTestCasesResponse>(
        '/api/v1/ai/generate-testcases',
        {
          user_story_id: storyId,
          project_id: null // Will be determined by the backend
        },
        options?.tenantSlug ? { headers: { 'X-Tenant-Slug': options.tenantSlug } } : undefined
      );
      
      const data = response.data;
      if (data.success) {
        console.log(`Generated ${data.generated_count} test cases for story ${storyId}`);
      } else {
        throw new Error(data.error || 'Failed to generate test cases');
      }
    } catch (error) {
      console.error('Error regenerating test cases:', error);
      throw error;
    }
  },

  // Delete user story
  async deleteUserStory(storyId: string, options?: RequestOptions): Promise<void> {
    try {
      await apiClient.delete(
        `/api/v1/user-stories/${storyId}`,
        options?.tenantSlug ? { headers: { 'X-Tenant-Slug': options.tenantSlug } } : undefined
      );
      console.log(`User story ${storyId} deleted successfully`);
    } catch (error) {
      console.error('Error deleting user story:', error);
      throw error;
    }
  },

  // Get all projects from all dev tool collections
  async getAllProjects(options?: RequestOptions): Promise<any[]> {
    try {
      const response = await apiClient.get<{ data: any[]; total: number }>(
        '/api/v1/user-stories/projects/all',
        options?.tenantSlug ? { headers: { 'X-Tenant-Slug': options.tenantSlug } } : undefined
      );
      return response.data.data || [];
    } catch (error) {
      console.error('Error fetching all projects:', error);
      return [];
    }
  }
};