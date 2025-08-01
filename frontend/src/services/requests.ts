import { fetchRequests, Request as FirestoreRequest } from './firestoreService';
import { apiClient } from './api';

// Request interfaces
export interface Request {
  id: string;
  name: string;
  email: string;
  requested_role: string;
  reason: string;
  status: 'pending' | 'approved' | 'rejected';
  tenant_id: string;
  created_at: string;
  updated_at?: string;
  updated_by?: string;
}

export interface RequestsResponse {
  data: Request[];
  total: number;
  limit: number;
  offset: number;
}

export interface RequestCounts {
  all: number;
  pending: number;
  approved: number;
  rejected: number;
}

export interface RequestFilters {
  status?: string;
  limit?: number;
  offset?: number;
}

// Requests service using direct Firestore access
export const requestsService = {
  // List requests with filters
  async getRequests(filters: RequestFilters = {}): Promise<RequestsResponse> {
    try {
      const params = new URLSearchParams();
      if (filters.status && filters.status !== 'all') {
        params.append('status', filters.status);
      }
      if (filters.limit) {
        params.append('limit', filters.limit.toString());
      }
      if (filters.offset) {
        params.append('offset', filters.offset.toString());
      }

      const response = await apiClient.get<RequestsResponse>(`/api/v1/requests?${params.toString()}`);
      return response.data;
    } catch (error) {
      console.error('Error fetching requests:', error);
      return {
        data: [],
        total: 0,
        limit: filters.limit || 50,
        offset: filters.offset || 0
      };
    }
  },

  // Get request counts by status
  async getRequestCounts(): Promise<RequestCounts> {
    try {
      const response = await apiClient.get<RequestCounts>('/api/v1/requests/counts');
      return response.data;
    } catch (error) {
      console.error('Error fetching request counts:', error);
      return {
        all: 0,
        pending: 0,
        approved: 0,
        rejected: 0
      };
    }
  },

  // Update request status (approve/reject)
  async updateRequestStatus(requestId: string, newStatus: 'approved' | 'rejected'): Promise<Request> {
    try {
      const response = await apiClient.patch(`/api/v1/requests/${requestId}?status=${newStatus}`);
      return (response.data as any).data;
    } catch (error) {
      console.error('Error updating request status:', error);
      throw error;
    }
  }
};