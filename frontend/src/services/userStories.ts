import { fetchUserStories, UserStory as FirestoreUserStory } from './firestoreService';

// User Story interfaces
export interface UserStory {
  id: string;
  project_id: string;
  title: string;
  summary: string;
  description: string;
  status: 'done' | 'in_progress' | 'todo';
  priority: 'low' | 'medium' | 'high' | 'critical';
  sprint: string;
  release: string;
  cleaned: boolean;
  tenant_id: string;
  created_at: string;
}

export interface UserStoriesResponse {
  data: UserStory[];
  total: number;
  limit?: number;
  offset?: number;
}

export interface UserStoryFilters {
  project_id?: string;
  status?: string;
  sprint?: string;
  release?: string;
  search?: string;
  limit?: number;
  offset?: number;
}

// User Stories service using direct Firestore access
export const userStoriesService = {
  // List user stories with filters
  async getUserStories(filters: UserStoryFilters = {}): Promise<UserStoriesResponse> {
    try {
      const userStories = await fetchUserStories(filters.project_id);
      
      // Apply client-side filtering
      let filteredStories = userStories;
      
      if (filters.status) {
        filteredStories = filteredStories.filter(s => s.status === filters.status);
      }
      
      if (filters.sprint) {
        filteredStories = filteredStories.filter(s => s.sprint === filters.sprint);
      }
      
      if (filters.release) {
        filteredStories = filteredStories.filter(s => s.release === filters.release);
      }
      
      if (filters.search) {
        const searchLower = filters.search.toLowerCase();
        filteredStories = filteredStories.filter(s => 
          s.title.toLowerCase().includes(searchLower) ||
          s.description.toLowerCase().includes(searchLower) ||
          s.id.toLowerCase().includes(searchLower)
        );
      }
      
      // Apply pagination
      const limit = filters.limit || 100;
      const offset = filters.offset || 0;
      const paginatedStories = filteredStories.slice(offset, offset + limit);
      
      return {
        data: paginatedStories,
        total: filteredStories.length,
        limit,
        offset
      };
    } catch (error) {
      console.error('Error fetching user stories:', error);
      return {
        data: [],
        total: 0,
        limit: filters.limit || 100,
        offset: filters.offset || 0
      };
    }
  },

  // Get a specific user story
  async getUserStory(storyId: string): Promise<UserStory> {
    try {
      const userStories = await fetchUserStories();
      const story = userStories.find(s => s.id === storyId);
      if (!story) {
        throw new Error('User story not found');
      }
      return story;
    } catch (error) {
      console.error('Error fetching user story:', error);
      throw error;
    }
  },

  // Get user stories by project
  async getUserStoriesByProject(projectId: string): Promise<UserStoriesResponse> {
    return this.getUserStories({ project_id: projectId });
  },

  // Mock function for regenerating test cases (to be implemented)
  async regenerateTestCases(storyId: string): Promise<void> {
    // This would call the AI service to regenerate test cases
    // For now, we'll simulate the API call
    await new Promise(resolve => setTimeout(resolve, 2000));
    console.log(`Regenerating test cases for story ${storyId}`);
  },

  // Mock function for deleting user story (to be implemented)
  async deleteUserStory(storyId: string): Promise<void> {
    // This would call the delete API
    await new Promise(resolve => setTimeout(resolve, 1000));
    console.log(`Deleting user story ${storyId}`);
  }
};