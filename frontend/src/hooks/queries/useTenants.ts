import { useQuery } from '@tanstack/react-query';
import { axiosInstance } from '../../services/axiosConfig';

export interface TenantItem {
  id: string;
  name: string;
  slug: string;
  db_name: string;
  status: string;
  created_at?: string | null;
  updated_at?: string | null;
  onboarding_url: string;
  onboarding_url_local?: string;
  has_logo?: boolean;
  logo_url?: string | null;
}

interface ListTenantsResponse {
  tenants: TenantItem[];
}

export function useTenantsQuery() {
  return useQuery({
    queryKey: ['admin-tenants'],
    queryFn: async (): Promise<TenantItem[]> => {
      const { data } = await axiosInstance.get<ListTenantsResponse>('/api/v1/admin/tenants/');
      return data?.tenants || [];
    },
    staleTime: 5 * 60 * 1000,
  });
}
