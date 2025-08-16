import { apiClient } from './api';

// Project interfaces
export interface Project {
  id: string;
  name: string;
  description: string;
  status: 'active' | 'archived';
  priority: 'high' | 'medium' | 'low';
  tenant_id: string;
  team_size: number;
  created_at: string;
}

export interface ProjectsResponse {
  data: Project[];
  total: number;
  limit?: number;
  offset?: number;
}

export interface ProjectFilters {
  status?: string;
  search?: string;
  limit?: number;
  offset?: number;
}

export interface GetProjectsParams {
  page?: number;
  limit?: number;
  sortBy?: string;
  sortOrder?: string;
  search?: string;
  status?: string;
}

export interface RequestOptions {
  tenantSlug?: string;
}

// Projects service using MongoDB API
export const projectsService = {
  // List projects with filters
  async getProjects(filters: ProjectFilters = {}, options?: RequestOptions): Promise<ProjectsResponse> {
    try {
      const params = new URLSearchParams();
      
      if (filters.status && filters.status !== 'all') {
        params.append('status', filters.status);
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
      
      const url = `/api/v1/projects-simple${params.toString() ? `?${params.toString()}` : ''}`;
      const response = await apiClient.get<ProjectsResponse>(
        url,
        options?.tenantSlug ? { headers: { 'X-Tenant-Slug': options.tenantSlug } } : undefined
      );
      
      return response.data;
    } catch (error) {
      console.error('Error fetching projects:', error);
      return {
        data: [],
        total: 0,
        limit: filters.limit || 50,
        offset: filters.offset || 0
      };
    }
  },

  // Get a specific project
  async getProject(projectId: string, options?: RequestOptions): Promise<Project> {
    try {
      const response = await apiClient.get<Project>(
        `/api/v1/projects-simple/${projectId}`,
        options?.tenantSlug ? { headers: { 'X-Tenant-Slug': options.tenantSlug } } : undefined
      );
      return response.data;
    } catch (error) {
      console.error('Error fetching project:', error);
      throw error;
    }
  },

  // Additional helper methods
  async getProjectsDebounced(params: GetProjectsParams, options?: RequestOptions): Promise<ProjectsResponse> {
    return this.getProjects(params, options);
  },

  async createProject(data: any, options?: RequestOptions): Promise<{ data: Project }> {
    const response = await apiClient.post<Project>(
      '/api/v1/projects-simple',
      data,
      options?.tenantSlug ? { headers: { 'X-Tenant-Slug': options.tenantSlug } } : undefined
    );
    return { data: response.data };
  },

  async updateProject(id: string, data: any, options?: RequestOptions): Promise<{ data: Project }> {
    const response = await apiClient.put<Project>(
      `/api/v1/projects-simple/${id}`,
      data,
      options?.tenantSlug ? { headers: { 'X-Tenant-Slug': options.tenantSlug } } : undefined
    );
    return { data: response.data };
  },

  async deleteProject(id: string, options?: RequestOptions): Promise<{ data: any }> {
    const response = await apiClient.delete(
      `/api/v1/projects-simple/${id}`,
      options?.tenantSlug ? { headers: { 'X-Tenant-Slug': options.tenantSlug } } : undefined
    );
    return { data: response.data };
  },

  cancelPendingSearches(): void {
    // Implementation for cancelling pending searches if needed
    console.log('Cancelling pending searches');
  }
};