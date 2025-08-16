import { useQuery } from '@tanstack/react-query';
import { projectsService, Project } from '../../services/projects';

export function useProjectsQuery(params: { tenantSlug?: string; search?: string; status?: string; limit?: number; offset?: number }) {
  const { tenantSlug, search, status = 'active', limit = 100, offset = 0 } = params || {};
  return useQuery({
    queryKey: ['projects', { tenantSlug, search, status, limit, offset }],
    queryFn: async () => {
      const res = await projectsService.getProjects({ search, status, limit, offset }, tenantSlug ? { tenantSlug } : undefined);
      return res.data as Project[];
    },
    enabled: !!tenantSlug || typeof tenantSlug === 'undefined',
    staleTime: 60 * 1000,
  });
}
