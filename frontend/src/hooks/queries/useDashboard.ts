import { useQuery } from '@tanstack/react-query';
import { dashboardService, DashboardStats, TestCaseStatusData, ApprovalData, TimeSeriesData } from '../../services/dashboard';

export interface DashboardParams {
  tenantSlug?: string;
  projectId?: string; // 'all' for all
  releaseId?: string; // 'all' for all
}

export interface DashboardResult {
  stats: DashboardStats;
  charts: {
    testCaseStatus: TestCaseStatusData[];
    approvalRate: ApprovalData[];
    timeSeries: TimeSeriesData[];
  };
}

export function useDashboardMetrics(params: DashboardParams) {
  const { tenantSlug, projectId, releaseId } = params || {};
  return useQuery({
    queryKey: ['dashboard-metrics', { tenantSlug, projectId, releaseId }],
    queryFn: async (): Promise<DashboardResult> => {
      const data = await dashboardService.getMetrics(projectId, releaseId, tenantSlug ? { tenantSlug } : undefined);
      return data;
    },
    enabled: !!tenantSlug,
    staleTime: 60 * 1000,
  });
}
