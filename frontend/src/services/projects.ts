import { fetchProjects } from './firestoreService';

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

// Projects service using direct Firestore access
export const projectsService = {
  // List projects with filters
  async getProjects(filters: ProjectFilters = {}): Promise<ProjectsResponse> {
    try {
      const projects = await fetchProjects();
      
      // Apply client-side filtering
      let filteredProjects = projects;
      
      if (filters.status && filters.status !== 'all') {
        filteredProjects = filteredProjects.filter(p => p.status === filters.status);
      }
      
      if (filters.search) {
        const searchLower = filters.search.toLowerCase();
        filteredProjects = filteredProjects.filter(p => 
          p.name.toLowerCase().includes(searchLower) ||
          p.description.toLowerCase().includes(searchLower)
        );
      }
      
      // Apply pagination
      const limit = filters.limit || 50;
      const offset = filters.offset || 0;
      const paginatedProjects = filteredProjects.slice(offset, offset + limit);
      
      return {
        data: paginatedProjects,
        total: filteredProjects.length,
        limit,
        offset
      };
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
  async getProject(projectId: string): Promise<Project> {
    try {
      const projects = await fetchProjects();
      const project = projects.find(p => p.id === projectId);
      if (!project) {
        throw new Error('Project not found');
      }
      return project;
    } catch (error) {
      console.error('Error fetching project:', error);
      throw error;
    }
  },

  // Mock functions for compatibility with existing code
  async getProjectsDebounced(params: GetProjectsParams): Promise<ProjectsResponse> {
    return this.getProjects(params);
  },

  async createProject(data: any): Promise<{ data: Project }> {
    // Mock implementation - would call real API
    throw new Error('Create project not implemented yet');
  },

  async updateProject(id: string, data: any): Promise<{ data: Project }> {
    // Mock implementation - would call real API
    throw new Error('Update project not implemented yet');
  },

  async deleteProject(id: string): Promise<{ data: any }> {
    // Mock implementation - would call real API
    throw new Error('Delete project not implemented yet');
  },

  cancelPendingSearches(): void {
    // Mock implementation
    console.log('Cancelling pending searches');
  }
};