/**
 * Audit Service
 * Handles API calls for audit/activity logs functionality
 */

import { apiClient } from './api';

export interface AuditLog {
  _id: string;
  actor: {
    id: string;
    email: string;
    role: string;
  };
  action: string;
  entity: {
    type: string;
    id?: string;
  };
  tenant_id: string;
  metadata: Record<string, any>;
  client: {
    ip_address?: string;
    user_agent?: string;
  };
  timestamp: string;
  created_at: string;
}

export interface AuditLogsResponse {
  logs: AuditLog[];
  total: number;
  limit: number;
  offset: number;
  has_more: boolean;
}

export interface AuditStats {
  total_activities: number;
  activities_by_action: Record<string, number>;
  activities_by_entity_type: Record<string, number>;
  activities_by_actor: Record<string, number>;
  date_range: {
    start: string;
    end: string;
  };
}

export interface GetAuditLogsParams {
  limit?: number;
  offset?: number;
  actor_id?: string;
  action?: string;
  entity_type?: string;
  start_date?: string;
  end_date?: string;
}

export interface GetAuditStatsParams {
  start_date?: string;
  end_date?: string;
}

export interface ExportAuditLogsParams {
  format?: 'csv';
  actor_id?: string;
  action?: string;
  entity_type?: string;
  start_date?: string;
  end_date?: string;
}

class AuditService {
  /**
   * Get activity logs with filtering and pagination
   */
  async getAuditLogs(params: GetAuditLogsParams = {}): Promise<AuditLogsResponse> {
    const searchParams = new URLSearchParams();
    
    if (params.limit) searchParams.append('limit', params.limit.toString());
    if (params.offset) searchParams.append('offset', params.offset.toString());
    if (params.actor_id) searchParams.append('actor_id', params.actor_id);
    if (params.action) searchParams.append('action', params.action);
    if (params.entity_type) searchParams.append('entity_type', params.entity_type);
    if (params.start_date) searchParams.append('start_date', params.start_date);
    if (params.end_date) searchParams.append('end_date', params.end_date);

    const response = await apiClient.get<AuditLogsResponse>(`/api/v1/audit/logs?${searchParams.toString()}`);
    return response.data;
  }

  /**
   * Get activity statistics for dashboard display
   */
  async getAuditStats(params: GetAuditStatsParams = {}): Promise<AuditStats> {
    const searchParams = new URLSearchParams();
    
    if (params.start_date) searchParams.append('start_date', params.start_date);
    if (params.end_date) searchParams.append('end_date', params.end_date);

    const response = await apiClient.get<AuditStats>(`/api/v1/audit/stats?${searchParams.toString()}`);
    return response.data;
  }

  /**
   * Export activity logs to CSV
   */
  async exportAuditLogs(params: ExportAuditLogsParams = {}): Promise<Blob> {
    const searchParams = new URLSearchParams();
    searchParams.append('format', params.format || 'csv');
    
    if (params.actor_id) searchParams.append('actor_id', params.actor_id);
    if (params.action) searchParams.append('action', params.action);
    if (params.entity_type) searchParams.append('entity_type', params.entity_type);
    if (params.start_date) searchParams.append('start_date', params.start_date);
    if (params.end_date) searchParams.append('end_date', params.end_date);

    const response = await fetch(
      `${process.env.REACT_APP_API_URL}/api/v1/audit/export?${searchParams.toString()}`,
      {
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('token')}`,
        },
      }
    );

    if (!response.ok) {
      throw new Error(`Export failed: ${response.statusText}`);
    }

    return response.blob();
  }

  /**
   * Get available action types for filtering
   */
  async getAvailableActions(): Promise<string[]> {
    const response = await apiClient.get<string[]>('/api/v1/audit/actions');
    return response.data;
  }

  /**
   * Get available entity types for filtering
   */
  async getAvailableEntityTypes(): Promise<string[]> {
    const response = await apiClient.get<string[]>('/api/v1/audit/entity-types');
    return response.data;
  }
}

export const auditService = new AuditService();
