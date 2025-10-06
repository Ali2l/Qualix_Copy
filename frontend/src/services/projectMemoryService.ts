/**
 * API service for AI memory and project context features
 */

import apiService from './api';

export interface ProjectMemory {
  _id: string;
  project_id: string;
  tenant_id: string;
  domain_context: {
    business_rules: string[];
    glossary: Record<string, string>;
    technical_stack: string[];
    stakeholders: string[];
    compliance_requirements: string[];
  };
  test_case_patterns: TestCasePattern[];
  feedback_history: {
    approved_patterns: string[];
    rejected_patterns: string[];
    user_preferences: Record<string, any>;
    feedback_scores: Record<string, number>;
  };
  version: number;
  confidence_level: number;
  last_updated: string;
  created_at: string;
  updated_by: string;
  total_stories_processed: number;
  total_test_cases_generated: number;
  average_approval_rate: number;
}

export interface TestCasePattern {
  pattern_type: string;
  pattern_name: string;
  description: string;
  template: string;
  confidence_score: number;
  usage_count: number;
  success_rate: number;
}

export interface ProjectSummary {
  _id: string;
  project_id: string;
  tenant_id: string;
  title: string;
  overview: string;
  key_features: string[];
  technical_details: Record<string, string>;
  business_context: string;
  open_questions: OpenQuestion[];
  status: 'draft' | 'pending_review' | 'approved' | 'rejected';
  approved_by?: string;
  approval_date?: string;
  pm_notes?: string;
  generated_from_stories: string[];
  confidence_score: number;
  version: number;
  created_at: string;
  last_updated: string;
  generated_by_ai: boolean;
}

export interface OpenQuestion {
  category: 'requirements' | 'technical' | 'edge_cases';
  question: string;
  priority: 'high' | 'medium' | 'low';
}

export interface GenerationContext {
  story_context: any;
  project_memory: ProjectMemory;
  related_stories: any[];
  global_patterns: any[];
  confidence_score: number;
}

export interface FeedbackData {
  story_id: string;
  project_id: string;
  test_case_id: string;
  feedback: 'approved' | 'rejected';
  feedback_score: number;
}

class ProjectMemoryService {
  /**
   * Get project memory for a specific project
   */
  async getProjectMemory(projectId: string): Promise<ProjectMemory> {
    const response = await apiService.get<ProjectMemory>(`/api/v1/memory/project/${projectId}`);
    return response.data as ProjectMemory;
  }

  async updateProjectMemory(projectId: string, updates: Partial<ProjectMemory>): Promise<ProjectMemory> {
    const response = await apiService.put<ProjectMemory>(`/api/v1/memory/project/${projectId}`, updates);
    return response.data as ProjectMemory;
  }

  async getGenerationContext(storyId: string, projectId: string): Promise<GenerationContext> {
    const response = await apiService.get<GenerationContext>(`/api/v1/memory/generation-context`, {
      params: { story_id: storyId, project_id: projectId }
    });
    return response.data as GenerationContext;
  }

  async getProjectSummary(projectId: string): Promise<ProjectSummary> {
    const response = await apiService.get<{status: string, data: ProjectSummary}>(`/api/v1/memory/projects/${projectId}/summary`);
    return response.data.data;
  }

  async generateProjectSummary(projectId: string, model?: string): Promise<{ job_id: string }> {
    const payload = model ? { model } : {};
    const response = await apiService.post(`/api/v1/memory/projects/${projectId}/summary/generate`, payload);
    return { job_id: (response.data as any).job_id };
  }

  /**
   * Update project summary status (approve/reject)
   */
  async updateSummaryStatus(
    projectId: string,
    status: 'approved' | 'rejected' | 'pending_review',
    pmNotes?: string
  ): Promise<void> {
    await apiService.put(`/api/v1/memory/projects/${projectId}/summary/status`, {
      status,
      pm_notes: pmNotes
    });
  }

  /**
   * Get global patterns (super_admin only)
   */
  async getGlobalPatterns(
    domain?: string,
    patternType?: string,
    limit: number = 50
  ): Promise<any[]> {
    const params: any = {};
    if (domain) params.domain = domain;
    if (patternType) params.pattern_type = patternType;
    if (limit) params.limit = limit;
    
    const response = await apiService.get('/api/v1/memory/global-patterns', { params });
    return response.data as any[];
  }

  /**
   * Create new global pattern (super_admin only)
   */
  async createGlobalPattern(patternData: any): Promise<any> {
    const response = await apiService.post('/api/v1/memory/global-patterns', patternData);
    return response.data as any;
  }

  /**
   * Process feedback for test case (approve/reject)
   */
  async processFeedback(feedbackData: FeedbackData): Promise<void> {
    await apiService.post('/api/v1/memory/feedback', feedbackData);
  }

  /**
   * Get all project summaries for tenant
   */
  async getAllProjectSummaries(): Promise<ProjectSummary[]> {
    try {
      const response = await apiService.get('/api/v1/memory/project-summaries');
      return response.data as ProjectSummary[];
    } catch (error) {
      console.error('Error fetching project summaries:', error);
      return [];
    }
  }
}

export const projectMemoryService = new ProjectMemoryService();
