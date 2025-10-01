import { apiClient } from './api';

export interface AIModel {
  id: string;
  name: string;
  provider: 'default' | 'openai' | 'anthropic' | 'local';
  description: string;
  enabled: boolean;
}

export interface GenerationJob {
  id: string | null;
  status: 'queued' | 'running' | 'completed' | 'failed' | 'existing_found';
  modelId: string;
  modelName: string;
  storyIds: string[];
  totalStories: number;
  processedStories: number;
  successCount: number;
  errorCount: number;
  createdAt: string;
  completedAt?: string;
  error?: string;
  message?: string;
  existingTestCases?: TestCase[];
  params?: {
    temperature?: number;
    maxTokens?: number;
    systemPrompt?: string;
  };
}

export interface TestCase {
  id: string;
  storyId: string;
  title: string;
  steps: string[];
  expected: string;
  approved: boolean;
  jobId: string;
  priority: 'high' | 'medium' | 'low';
  type: 'functional' | 'integration' | 'unit' | 'performance' | 'security';
  status: 'valid' | 'invalid' | 'not_validated';
  sprint?: string;
  projectId?: string;
  release?: string;
  createdAt: string;
}

export interface CreateJobRequest {
  modelId: string;
  storyIds: string[];
  params?: {
    temperature?: number;
    maxTokens?: number;
    systemPrompt?: string;
  };
}

export const generationJobsService = {
  // Get available AI models
  async getAvailableModels(options?: { tenantSlug?: string }): Promise<AIModel[]> {
    try {
      const response = await apiClient.get<AIModel[]>(
        '/api/v1/generation/models',
        options?.tenantSlug ? { headers: { 'X-Tenant-Slug': options.tenantSlug } } : undefined
      );
      return response.data;
    } catch (error) {
      console.error('Error fetching available models:', error);
      // Return default models if API fails
      return [
        {
          id: 'default',
          name: 'Default Model',
          provider: 'default',
          description: 'Tenant preferred model from settings',
          enabled: true
        },
        {
          id: 'gpt-4',
          name: 'GPT-4',
          provider: 'openai',
          description: 'OpenAI GPT-4 - Most capable model',
          enabled: true
        },
        {
          id: 'claude-3',
          name: 'Claude 3',
          provider: 'anthropic',
          description: 'Anthropic Claude 3 - Excellent reasoning',
          enabled: true
        },
        {
          id: 'local-llama',
          name: 'Local Llama',
          provider: 'local',
          description: 'Self-hosted Llama model',
          enabled: false
        }
      ];
    }
  },

  // Create a new generation job
  async createJob(request: CreateJobRequest, options?: { tenantSlug?: string }): Promise<GenerationJob> {
    try {
      const response = await apiClient.post<GenerationJob>(
        '/api/v1/generation/jobs',
        request,
        options?.tenantSlug ? { headers: { 'X-Tenant-Slug': options.tenantSlug } } : undefined
      );
      return response.data;
    } catch (error) {
      console.error('Error creating generation job:', error);
      throw error;
    }
  },

  // Get job status
  async getJobStatus(jobId: string, options?: { tenantSlug?: string }): Promise<GenerationJob> {
    try {
      const response = await apiClient.get<GenerationJob>(
        `/api/v1/generation/jobs/${jobId}`,
        options?.tenantSlug ? { headers: { 'X-Tenant-Slug': options.tenantSlug } } : undefined
      );
      return response.data;
    } catch (error) {
      console.error('Error fetching job status:', error);
      throw error;
    }
  },

  // Get job history
  async getJobHistory(options?: { tenantSlug?: string; limit?: number }): Promise<GenerationJob[]> {
    try {
      const params = new URLSearchParams();
      if (options?.limit) {
        params.append('limit', options.limit.toString());
      }

      const response = await apiClient.get<{ jobs: GenerationJob[] }>(
        `/api/v1/generation/jobs?${params.toString()}`,
        options?.tenantSlug ? { headers: { 'X-Tenant-Slug': options.tenantSlug } } : undefined
      );
      return response.data.jobs;
    } catch (error) {
      console.error('Error fetching job history:', error);
      return [];
    }
  },

  // Get generated test cases for a job
  async getJobTestCases(jobId: string, options?: { tenantSlug?: string }): Promise<TestCase[]> {
    try {
      const response = await apiClient.get<{ testCases: TestCase[] }>(
        `/api/v1/generation/jobs/${jobId}/test-cases`,
        options?.tenantSlug ? { headers: { 'X-Tenant-Slug': options.tenantSlug } } : undefined
      );
      return response.data.testCases;
    } catch (error) {
      console.error('Error fetching job test cases:', error);
      return [];
    }
  },

  // Approve/reject test cases
  async updateTestCaseApproval(
    testCaseId: string, 
    approved: boolean, 
    options?: { tenantSlug?: string }
  ): Promise<TestCase> {
    try {
      const response = await apiClient.put<TestCase>(
        `/api/v1/generation/test-cases/${testCaseId}/approval`,
        { approved },
        options?.tenantSlug ? { headers: { 'X-Tenant-Slug': options.tenantSlug } } : undefined
      );
      return response.data;
    } catch (error) {
      console.error('Error updating test case approval:', error);
      throw error;
    }
  },

  // Bulk approve/reject test cases
  async bulkUpdateTestCaseApproval(
    testCaseIds: string[], 
    approved: boolean, 
    options?: { tenantSlug?: string }
  ): Promise<{ updated: number }> {
    try {
      const response = await apiClient.put<{ updated: number }>(
        '/api/v1/generation/test-cases/bulk-approval',
        { testCaseIds, approved },
        options?.tenantSlug ? { headers: { 'X-Tenant-Slug': options.tenantSlug } } : undefined
      );
      return response.data;
    } catch (error) {
      console.error('Error bulk updating test case approval:', error);
      throw error;
    }
  },

  // Update test case
  async updateTestCase(
    testCaseId: string,
    updates: {
      title?: string;
      steps?: string[];
      expected?: string;
      edited?: boolean;
    },
    options?: { tenantSlug?: string }
  ): Promise<TestCase> {
    try {
      const response = await apiClient.put<TestCase>(
        `/api/v1/generation/test-cases/${testCaseId}`,
        updates,
        options?.tenantSlug ? { headers: { 'X-Tenant-Slug': options.tenantSlug } } : undefined
      );
      return response.data;
    } catch (error) {
      console.error('Error updating test case:', error);
      throw error;
    }
  },

  // Get test cases by story ID from generated_testcases collection
  async getTestCasesByStoryId(storyId: string, options?: { tenantSlug?: string }): Promise<TestCase[]> {
    try {
      const response = await apiClient.get<{ testCases: TestCase[] }>(
        `/api/v1/generation/test-cases/story/${storyId}`,
        options?.tenantSlug ? { headers: { 'X-Tenant-Slug': options.tenantSlug } } : undefined
      );
      return response.data.testCases || [];
    } catch (error) {
      console.error('Error fetching test cases for story:', error);
      return [];
    }
  },

  // Get test case count for a story
  async getTestCaseCountByStoryId(storyId: string, options?: { tenantSlug?: string }): Promise<number> {
    try {
      const response = await apiClient.get<{ count: number }>(
        `/api/v1/generation/test-cases/story/${storyId}/count`,
        options?.tenantSlug ? { headers: { 'X-Tenant-Slug': options.tenantSlug } } : undefined
      );
      return response.data.count || 0;
    } catch (error) {
      console.error('Error fetching test case count:', error);
      return 0;
    }
  },

  // Delete test cases for a story
  async deleteTestCasesByStoryId(storyId: string, options?: { tenantSlug?: string }): Promise<number> {
    try {
      const response = await apiClient.delete<{ deleted: number }>(
        `/api/v1/generation/test-cases/story/${storyId}`,
        options?.tenantSlug ? { headers: { 'X-Tenant-Slug': options.tenantSlug } } : undefined
      );
      return response.data.deleted || 0;
    } catch (error) {
      console.error('Error deleting test cases for story:', error);
      throw error;
    }
  }
};
