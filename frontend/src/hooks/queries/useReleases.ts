import { useQuery } from '@tanstack/react-query';
import { dashboardService } from '../../services/dashboard';

export function useReleasesQuery(params: { tenantSlug?: string; projectId?: string }) {
  const { tenantSlug, projectId } = params || {};
  return useQuery({
    queryKey: ['releases', { tenantSlug, projectId }],
    queryFn: async () => {
      const releases = await dashboardService.getAvailableReleases(
        projectId,
        tenantSlug ? { tenantSlug } : undefined
      );
      return releases;
    },
    enabled: !!tenantSlug && !!projectId && projectId !== 'all',
    staleTime: 5 * 60 * 1000,
  });
}
