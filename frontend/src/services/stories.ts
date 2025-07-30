import { apiClient, ApiResponse } from './api';

// User Story interfaces
export interface UserStory {
  id: string;
  title: string;
  description: string;
  projectId: string;
  acceptanceCriteria: string[];
  priority: 'low' | 'medium' | 'high' | 'critical';
  status: 'draft' | 'ready' | 'in_progress' | 'completed' | 'archived';
  assignedTo?: string;
  estimatedHours?: number;
  tenantId: string;
  createdAt: string;
  updatedAt: string;
}

export interface CreateUserStoryRequest {
  title: string;
  description: string;
  projectId: string;
  acceptanceCriteria: string[];
  priority?: 'low' | 'medium' | 'high' | 'critical';
  status?: 'draft' | 'ready';
  assignedTo?: string;
  estimatedHours?: number;
}

export interface UpdateUserStoryRequest {
  title?: string;
  description?: string;
  acceptanceCriteria?: string[];
  priority?: 'low' | 'medium' | 'high' | 'critical';
  status?: 'draft' | 'ready' | 'in_progress' | 'completed' | 'archived';
  assignedTo?: string;
  estimatedHours?: number;
}

export interface UserStoriesListResponse {
  userStories: UserStory[];
  total: number;
  page: number;
  limit: number;
}

// User Stories API service
class StoriesService {
  private readonly basePath = '/user-stories';

  // Get all user stories (optionally filtered by project)
  async getUserStories(params?: {
    projectId?: string;
    page?: number;
    limit?: number;
    status?: string;
    priority?: string;
    search?: string;
  }): Promise<ApiResponse<UserStoriesListResponse>> {
    const queryParams = new URLSearchParams();
    
    if (params?.projectId) queryParams.append('project_id', params.projectId);
    if (params?.page) queryParams.append('page', params.page.toString());
    if (params?.limit) queryParams.append('limit', params.limit.toString());
    if (params?.status) queryParams.append('status', params.status);
    if (params?.priority) queryParams.append('priority', params.priority);
    if (params?.search) queryParams.append('search', params.search);
    
    const url = `${this.basePath}${queryParams.toString() ? `?${queryParams.toString()}` : ''}`;
    return apiClient.get<UserStoriesListResponse>(url);
  }

  // Get user story by ID
  async getUserStory(storyId: string): Promise<ApiResponse<UserStory>> {
    return apiClient.get<UserStory>(`${this.basePath}/${storyId}`);
  }

  // Create new user story
  async createUserStory(storyData: CreateUserStoryRequest): Promise<ApiResponse<UserStory>> {
    return apiClient.post<UserStory>(this.basePath, storyData);
  }

  // Update existing user story
  async updateUserStory(storyId: string, storyData: UpdateUserStoryRequest): Promise<ApiResponse<UserStory>> {
    return apiClient.put<UserStory>(`${this.basePath}/${storyId}`, storyData);
  }

  // Delete user story
  async deleteUserStory(storyId: string): Promise<ApiResponse<void>> {
    return apiClient.delete<void>(`${this.basePath}/${storyId}`);
  }

  // Archive user story (soft delete)
  async archiveUserStory(storyId: string): Promise<ApiResponse<UserStory>> {
    return apiClient.patch<UserStory>(`${this.basePath}/${storyId}`, { status: 'archived' });
  }

  // Update user story status
  async updateUserStoryStatus(
    storyId: string, 
    status: 'draft' | 'ready' | 'in_progress' | 'completed' | 'archived'
  ): Promise<ApiResponse<UserStory>> {
    return apiClient.patch<UserStory>(`${this.basePath}/${storyId}`, { status });
  }

  // Assign user story to team member
  async assignUserStory(storyId: string, assignedTo: string): Promise<ApiResponse<UserStory>> {
    return apiClient.patch<UserStory>(`${this.basePath}/${storyId}`, { assignedTo });
  }

  // Update user story priority
  async updateUserStoryPriority(
    storyId: string, 
    priority: 'low' | 'medium' | 'high' | 'critical'
  ): Promise<ApiResponse<UserStory>> {
    return apiClient.patch<UserStory>(`${this.basePath}/${storyId}`, { priority });
  }

  // Get user stories by project ID
  async getUserStoriesByProject(projectId: string, params?: {
    page?: number;
    limit?: number;
    status?: string;
    priority?: string;
  }): Promise<ApiResponse<UserStoriesListResponse>> {
    return this.getUserStories({ ...params, projectId });
  }
}

// Export singleton instance
export const storiesService = new StoriesService();
export default storiesService;