import { apiClient, ApiResponse } from './api';

// Test Case interfaces
export interface TestCase {
  id: string;
  title: string;
  description: string;
  steps: string[];
  expectedResult: string;
  userStoryId: string;
  priority: 'low' | 'medium' | 'high' | 'critical';
  status: 'draft' | 'pending_review' | 'approved' | 'rejected' | 'archived';
  type: 'manual' | 'automated' | 'exploratory';
  tags: string[];
  estimatedDuration?: number; // in minutes
  reviewedBy?: string;
  reviewedAt?: string;
  reviewComments?: string;
  tenantId: string;
  createdAt: string;
  updatedAt: string;
}

export interface CreateTestCaseRequest {
  title: string;
  description: string;
  steps: string[];
  expectedResult: string;
  userStoryId: string;
  priority?: 'low' | 'medium' | 'high' | 'critical';
  type?: 'manual' | 'automated' | 'exploratory';
  tags?: string[];
  estimatedDuration?: number;
}

export interface UpdateTestCaseRequest {
  title?: string;
  description?: string;
  steps?: string[];
  expectedResult?: string;
  priority?: 'low' | 'medium' | 'high' | 'critical';
  status?: 'draft' | 'pending_review' | 'approved' | 'rejected' | 'archived';
  type?: 'manual' | 'automated' | 'exploratory';
  tags?: string[];
  estimatedDuration?: number;
}

export interface ReviewTestCaseRequest {
  status: 'approved' | 'rejected';
  reviewComments?: string;
}

export interface GenerateTestCasesRequest {
  userStoryId: string;
  count?: number;
  type?: 'manual' | 'automated' | 'exploratory';
  priority?: 'low' | 'medium' | 'high' | 'critical';
}

export interface TestCasesListResponse {
  testCases: TestCase[];
  total: number;
  page: number;
  limit: number;
}

// Test Cases API service
class TestCasesService {
  private readonly basePath = '/test-cases';

  // Get all test cases (optionally filtered)
  async getTestCases(params?: {
    userStoryId?: string;
    projectId?: string;
    page?: number;
    limit?: number;
    status?: string;
    priority?: string;
    type?: string;
    search?: string;
  }, options?: { tenantSlug?: string }): Promise<ApiResponse<TestCasesListResponse>> {
    const queryParams = new URLSearchParams();
    
    if (params?.userStoryId) queryParams.append('user_story_id', params.userStoryId);
    if (params?.projectId) queryParams.append('project_id', params.projectId);
    if (params?.page) queryParams.append('page', params.page.toString());
    if (params?.limit) queryParams.append('limit', params.limit.toString());
    if (params?.status) queryParams.append('status', params.status);
    if (params?.priority) queryParams.append('priority', params.priority);
    if (params?.type) queryParams.append('type', params.type);
    if (params?.search) queryParams.append('search', params.search);
    
    const url = `/api/v1/test-cases${queryParams.toString() ? `?${queryParams.toString()}` : ''}`;
    return apiClient.get<TestCasesListResponse>(
      url,
      options?.tenantSlug ? { headers: { 'X-Tenant-Slug': options.tenantSlug } } : undefined
    );
  }

  // Get test case by ID
  async getTestCase(testCaseId: string): Promise<ApiResponse<TestCase>> {
    return apiClient.get<TestCase>(`/api/v1/test-cases/${testCaseId}`);
  }

  // Create new test case
  async createTestCase(testCaseData: CreateTestCaseRequest): Promise<ApiResponse<TestCase>> {
    return apiClient.post<TestCase>('/api/v1/test-cases', testCaseData);
  }

  // Update existing test case
  async updateTestCase(testCaseId: string, testCaseData: UpdateTestCaseRequest): Promise<ApiResponse<TestCase>> {
    return apiClient.put<TestCase>(`/api/v1/test-cases/${testCaseId}`, testCaseData);
  }

  // Delete test case
  async deleteTestCase(testCaseId: string): Promise<ApiResponse<void>> {
    return apiClient.delete<void>(`/api/v1/test-cases/${testCaseId}`);
  }

  // Archive test case (soft delete)
  async archiveTestCase(testCaseId: string): Promise<ApiResponse<TestCase>> {
    return apiClient.patch<TestCase>(`/api/v1/test-cases/${testCaseId}`, { status: 'archived' });
  }

  // Submit test case for review
  async submitForReview(testCaseId: string): Promise<ApiResponse<TestCase>> {
    return apiClient.patch<TestCase>(`/api/v1/test-cases/${testCaseId}`, { status: 'pending_review' });
  }

  // Review test case (approve/reject)
  async reviewTestCase(testCaseId: string, reviewData: ReviewTestCaseRequest): Promise<ApiResponse<TestCase>> {
    return apiClient.patch<TestCase>(`/api/v1/test-cases/${testCaseId}/review`, reviewData);
  }

  // Generate test cases using AI
  async generateTestCases(generateData: GenerateTestCasesRequest): Promise<ApiResponse<TestCase[]>> {
    return apiClient.post<TestCase[]>('/api/v1/ai/generate-testcases', generateData);
  }

  // Get test cases by user story ID
  async getTestCasesByUserStory(userStoryId: string, params?: {
    page?: number;
    limit?: number;
    status?: string;
    priority?: string;
    type?: string;
  }, options?: { tenantSlug?: string }): Promise<ApiResponse<TestCasesListResponse>> {
    try {
      const response = await this.getTestCases({ ...params, userStoryId }, options);
      return response;
    } catch (error) {
      console.error('Error fetching test cases by user story:', error);
      // Return empty response structure on error
      return {
        data: {
          testCases: [],
          total: 0,
          page: 1,
          limit: 10
        },
        status: 'error' as const,
        message: 'Failed to load test cases'
      };
    }
  }

  // Get test cases by project ID
  async getTestCasesByProject(projectId: string, params?: {
    page?: number;
    limit?: number;
    status?: string;
    priority?: string;
    type?: string;
  }): Promise<ApiResponse<TestCasesListResponse>> {
    return this.getTestCases({ ...params, projectId });
  }

  // Get test cases pending review
  async getTestCasesPendingReview(params?: {
    page?: number;
    limit?: number;
    projectId?: string;
  }): Promise<ApiResponse<TestCasesListResponse>> {
    return this.getTestCases({ ...params, status: 'pending_review' });
  }

  // Update test case status
  async updateTestCaseStatus(
    testCaseId: string, 
    status: 'draft' | 'pending_review' | 'approved' | 'rejected' | 'archived'
  ): Promise<ApiResponse<TestCase>> {
    return apiClient.patch<TestCase>(`/api/v1/test-cases/${testCaseId}`, { status });
  }

  // Update test case priority
  async updateTestCasePriority(
    testCaseId: string, 
    priority: 'low' | 'medium' | 'high' | 'critical'
  ): Promise<ApiResponse<TestCase>> {
    return apiClient.patch<TestCase>(`/api/v1/test-cases/${testCaseId}`, { priority });
  }

  // Bulk operations
  async bulkUpdateTestCases(testCaseIds: string[], updates: UpdateTestCaseRequest): Promise<ApiResponse<TestCase[]>> {
    return apiClient.patch<TestCase[]>('/api/v1/test-cases/bulk', {
      testCaseIds,
      updates
    });
  }

  async bulkDeleteTestCases(testCaseIds: string[]): Promise<ApiResponse<void>> {
    return apiClient.delete<void>('/api/v1/test-cases/bulk', {
      data: { testCaseIds }
    });
  }
}

// Export singleton instance
export const testCasesService = new TestCasesService();
export default testCasesService;