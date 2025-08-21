import { apiClient } from './api';

export interface SearchResult {
  id: string;
  title: string;
  type: 'user_story' | 'test_case' | 'generated_test_case' | 'project' | 'user' | 'tenant';
  route: string;
  score: number;
  highlights?: Record<string, any>;
  // Type-specific fields
  description?: string;
  status?: string;
  priority?: string;
  project_id?: string;
  created_at?: string;
  approval_status?: string;
  role?: string;
  email?: string;
}

export interface SearchResponse {
  results: Record<string, SearchResult[]>;
  total_count: number;
  search_time_ms: number;
  query: string;
}

export interface SearchCollection {
  name: string;
  description: string;
  icon: string;
  enabled: boolean;
}

export interface SearchCollectionsResponse {
  collections: Record<string, SearchCollection>;
  user_role: string;
}

export const searchService = {
  // Global search across collections
  async globalSearch(
    query: string,
    options?: {
      collections?: string[];
      limit?: number;
      tenantSlug?: string;
    }
  ): Promise<SearchResponse> {
    try {
      const params = new URLSearchParams({
        q: query,
        ...(options?.limit && { limit: options.limit.toString() }),
        ...(options?.collections && { collections: options.collections.join(',') })
      });

      const response = await apiClient.get<SearchResponse>(
        `/search?${params.toString()}`,
        options?.tenantSlug ? { headers: { 'X-Tenant-Slug': options.tenantSlug } } : undefined
      );
      return response.data;
    } catch (error) {
      console.error('Error performing global search:', error);
      throw error;
    }
  },

  // Get search suggestions for autocomplete
  async getSearchSuggestions(
    query: string,
    options?: {
      limit?: number;
      tenantSlug?: string;
    }
  ): Promise<SearchResult[]> {
    try {
      const params = new URLSearchParams({
        q: query,
        ...(options?.limit && { limit: options.limit.toString() })
      });

      const response = await apiClient.get<SearchResult[]>(
        `/search/suggestions?${params.toString()}`,
        options?.tenantSlug ? { headers: { 'X-Tenant-Slug': options.tenantSlug } } : undefined
      );
      return response.data;
    } catch (error) {
      console.error('Error getting search suggestions:', error);
      throw error;
    }
  },

  // Get available collections for search
  async getSearchableCollections(options?: { tenantSlug?: string }): Promise<SearchCollectionsResponse> {
    try {
      const response = await apiClient.get<SearchCollectionsResponse>(
        '/search/collections',
        options?.tenantSlug ? { headers: { 'X-Tenant-Slug': options.tenantSlug } } : undefined
      );
      return response.data;
    } catch (error) {
      console.error('Error getting searchable collections:', error);
      throw error;
    }
  },

  // Search tenants (super admin only)
  async searchTenants(
    query: string,
    options?: { limit?: number }
  ): Promise<SearchResult[]> {
    try {
      const params = new URLSearchParams({
        q: query,
        ...(options?.limit && { limit: options.limit.toString() })
      });

      const response = await apiClient.get<SearchResult[]>(
        `/search/tenants?${params.toString()}`
      );
      return response.data;
    } catch (error) {
      console.error('Error searching tenants:', error);
      throw error;
    }
  }
};
