import { fetchRequests, Request as FirestoreRequest } from './firestoreService';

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
      const requests = await fetchRequests();
      
      // Apply client-side filtering
      let filteredRequests = requests;
      
      if (filters.status && filters.status !== 'all') {
        filteredRequests = filteredRequests.filter(r => r.status === filters.status);
      }
      
      // Apply pagination
      const limit = filters.limit || 50;
      const offset = filters.offset || 0;
      const paginatedRequests = filteredRequests.slice(offset, offset + limit);
      
      return {
        data: paginatedRequests,
        total: filteredRequests.length,
        limit,
        offset
      };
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
      const requests = await fetchRequests();
      
      return {
        all: requests.length,
        pending: requests.filter(r => r.status === 'pending').length,
        approved: requests.filter(r => r.status === 'approved').length,
        rejected: requests.filter(r => r.status === 'rejected').length
      };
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
    // Mock implementation - would update Firestore document
    await new Promise(resolve => setTimeout(resolve, 1000));
    console.log(`Updating request ${requestId} status to ${newStatus}`);
    
    // Return mock updated request
    return {
      id: requestId,
      name: 'Mock User',
      email: 'mock@example.com',
      requested_role: 'qa_engineer',
      reason: 'Mock reason',
      status: newStatus,
      tenant_id: 'tenant-001',
      created_at: new Date().toISOString(),
      updated_at: new Date().toISOString(),
      updated_by: 'current-user'
    };
  }
};