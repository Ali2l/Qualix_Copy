import React, { useState, useEffect } from 'react';
import { PageContainer } from '@ant-design/pro-components';
import { Card, Row, Col, Statistic, Space, Skeleton, Empty } from 'antd';
import { useAuth } from '../../contexts/AuthContext';
import { useSearchParams } from 'react-router-dom';
import TenantSelect from '../../components/admin/TenantSelect';
import ProjectSelect from '../../components/admin/ProjectSelect';
import ReleaseSelect from '../../components/admin/ReleaseSelect';
import { useAdminDashboardMetrics } from '../../hooks/queries/useAdminDashboard';
import { adminDashboardService } from '../../services/adminDashboard';
import {
  ResponsiveContainer,
  BarChart,
  Bar,
  PieChart,
  Pie,
  Cell,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
} from 'recharts';

const AdminDashboardPage: React.FC = () => {
  const { currentUser } = useAuth();

  const [searchParams, setSearchParams] = useSearchParams();
  const tenant = searchParams.get('tenant') || undefined;
  const project = searchParams.get('project') || 'all';
  const release = searchParams.get('release') || 'all';

  const updateParams = (next: Record<string, string | undefined>) => {
    const newParams = new URLSearchParams(searchParams);
    Object.entries(next).forEach(([k, v]) => {
      if (!v) newParams.delete(k);
      else newParams.set(k, v);
    });
    setSearchParams(newParams);
  };

  const { data, isLoading, refetch } = useAdminDashboardMetrics({ tenantSlug: tenant, projectId: project, releaseId: release });
  
  // State for new charts
  const [aiModelUsage, setAiModelUsage] = useState<Array<{name: string, jobs: number}>>([]);
  const [tenantActivity, setTenantActivity] = useState<Array<{tenant: string, projects: number, stories: number, testCases: number, jobs: number}>>([]);
  const [aiSuccessRate, setAiSuccessRate] = useState<Array<{name: string, value: number, color: string}>>([]);
  const [projectSummariesStatus, setProjectSummariesStatus] = useState<Array<{status: string, count: number, color: string}>>([]);
  const [testCaseValidation, setTestCaseValidation] = useState<Array<{name: string, value: number, color: string}>>([]);
  const [chartsLoading, setChartsLoading] = useState(false);
  
  // Real-time refresh on page mount/access
  useEffect(() => {
    refetch();
  }, [tenant, project, release, refetch]);

  // Fetch new charts data
  useEffect(() => {
    const fetchCharts = async () => {
      setChartsLoading(true);
      try {
        const [modelUsage, activity, successRate, summariesStatus, validation] = await Promise.all([
          adminDashboardService.getAIModelUsage(tenant, project),
          adminDashboardService.getTenantActivity(project),
          adminDashboardService.getAISuccessRate(tenant, project),
          adminDashboardService.getProjectSummariesStatus(tenant, project),
          adminDashboardService.getTestCaseValidation(tenant, project),
        ]);
        
        setAiModelUsage(modelUsage);
        setTenantActivity(activity);
        setAiSuccessRate(successRate);
        setProjectSummariesStatus(summariesStatus);
        setTestCaseValidation(validation);
      } catch (error) {
        console.error('Error fetching charts:', error);
      } finally {
        setChartsLoading(false);
      }
    };

    fetchCharts();
  }, [tenant, project, release]);

  const stats = data?.stats || {
    totalTenants: 0,
    totalProjects: 0,
    totalUserStories: 0,
    generatedTestCases: 0,
    testCaseValidationRate: 0,
    aiGenerationJobs: 0,
    projectSummaries: 0,
    summaryApprovalRate: 0,
  };

  return (
    <PageContainer
      title="Super Admin Dashboard"
      subTitle={`Welcome, ${currentUser?.email}`}
    >
      <Space direction="vertical" size="large" style={{ width: '100%' }}>
        {/* Sticky Filter Bar */}
        <Card
          style={{ position: 'sticky', top: 0, zIndex: 1 }}
          bodyStyle={{ display: 'flex', gap: 12, flexWrap: 'wrap' }}
        >
          <TenantSelect
            value={tenant}
            onChange={(v) => updateParams({ tenant: v || undefined, project: 'all', release: 'all' })}
          />
          <ProjectSelect
            tenantSlug={tenant}
            value={project}
            onChange={(v) => updateParams({ project: v, release: 'all' })}
            disabled={!tenant}
          />
          <ReleaseSelect
            tenantSlug={tenant}
            projectId={project}
            value={release}
            onChange={(v) => updateParams({ release: v })}
            disabled={!tenant || !project}
          />
        </Card>

        {/* Display metrics - shows aggregated data from ALL tenants when no tenant selected */}
        <>
            {/* KPI Cards - New Enhanced Metrics */}
            <Row gutter={[16, 16]}>
              <Col xs={12} sm={12} md={6} lg={6}>
                <Card><Skeleton loading={isLoading} active paragraph={false}>
                  <Statistic title="Total Tenants" value={stats.totalTenants} valueStyle={{ color: '#722ed1' }} />
                </Skeleton></Card>
              </Col>
              <Col xs={12} sm={12} md={6} lg={6}>
                <Card><Skeleton loading={isLoading} active paragraph={false}>
                  <Statistic title="Active Projects" value={stats.totalProjects} valueStyle={{ color: '#1890ff' }} />
                </Skeleton></Card>
              </Col>
              <Col xs={12} sm={12} md={6} lg={6}>
                <Card><Skeleton loading={isLoading} active paragraph={false}>
                  <Statistic title="User Stories" value={stats.totalUserStories} valueStyle={{ color: '#13c2c2' }} />
                </Skeleton></Card>
              </Col>
              <Col xs={12} sm={12} md={6} lg={6}>
                <Card><Skeleton loading={isLoading} active paragraph={false}>
                  <Statistic title="Generated Test Cases" value={stats.generatedTestCases} valueStyle={{ color: '#fa8c16' }} />
                </Skeleton></Card>
              </Col>
              <Col xs={12} sm={12} md={6} lg={6}>
                <Card><Skeleton loading={isLoading} active paragraph={false}>
                  <Statistic title="Test Case Validation Rate" value={stats.testCaseValidationRate} suffix="%" valueStyle={{ color: '#52c41a' }} />
                </Skeleton></Card>
              </Col>
              <Col xs={12} sm={12} md={6} lg={6}>
                <Card><Skeleton loading={isLoading} active paragraph={false}>
                  <Statistic title="AI Generation Jobs" value={stats.aiGenerationJobs} valueStyle={{ color: '#eb2f96' }} />
                </Skeleton></Card>
              </Col>
              <Col xs={12} sm={12} md={6} lg={6}>
                <Card><Skeleton loading={isLoading} active paragraph={false}>
                  <Statistic title="Project Summaries" value={stats.projectSummaries} valueStyle={{ color: '#faad14' }} />
                </Skeleton></Card>
              </Col>
              <Col xs={12} sm={12} md={6} lg={6}>
                <Card><Skeleton loading={isLoading} active paragraph={false}>
                  <Statistic title="Summary Approval Rate" value={stats.summaryApprovalRate} suffix="%" valueStyle={{ color: '#52c41a' }} />
                </Skeleton></Card>
              </Col>
            </Row>

            {/* Enhanced Charts */}
            <Row gutter={[16, 16]}>
              <Col xs={24} lg={12}>
                <Card title="AI Model Usage">
                  <Skeleton loading={chartsLoading} active>
                    {aiModelUsage.length === 0 ? (
                      <Empty description="No AI model usage data" />
                    ) : (
                      <div style={{ width: '100%', height: 280 }}>
                        <ResponsiveContainer>
                          <BarChart data={aiModelUsage}>
                            <CartesianGrid strokeDasharray="3 3" />
                            <XAxis dataKey="name" />
                            <YAxis />
                            <Tooltip />
                            <Legend />
                            <Bar dataKey="jobs" fill="#1890ff" name="Jobs Executed" />
                          </BarChart>
                        </ResponsiveContainer>
                      </div>
                    )}
                  </Skeleton>
                </Card>
              </Col>
              <Col xs={24} lg={12}>
                <Card title="Test Case Validation Status">
                  <Skeleton loading={chartsLoading} active>
                    {testCaseValidation.length === 0 ? (
                      <Empty description="No test case data" />
                    ) : (
                      <div style={{ width: '100%', height: 280 }}>
                        <ResponsiveContainer>
                          <PieChart>
                            <Pie data={testCaseValidation} dataKey="value" nameKey="name" outerRadius={100} label>
                              {testCaseValidation.map((entry, index) => (
                                <Cell key={`cell-${index}`} fill={entry.color} />
                              ))}
                            </Pie>
                            <Tooltip />
                            <Legend />
                          </PieChart>
                        </ResponsiveContainer>
                      </div>
                    )}
                  </Skeleton>
                </Card>
              </Col>
            </Row>

            <Row gutter={[16, 16]}>
              <Col xs={24} lg={12}>
                <Card title="Tenant Activity Comparison">
                  <Skeleton loading={chartsLoading} active>
                    {tenantActivity.length === 0 ? (
                      <Empty description="No tenant activity data" />
                    ) : (
                      <div style={{ width: '100%', height: 300 }}>
                        <ResponsiveContainer>
                          <BarChart data={tenantActivity}>
                            <CartesianGrid strokeDasharray="3 3" />
                            <XAxis dataKey="tenant" />
                            <YAxis />
                            <Tooltip />
                            <Legend />
                            <Bar dataKey="projects" fill="#1890ff" name="Projects" />
                            <Bar dataKey="stories" fill="#13c2c2" name="Stories" />
                            <Bar dataKey="testCases" fill="#fa8c16" name="Test Cases" />
                            <Bar dataKey="jobs" fill="#eb2f96" name="AI Jobs" />
                          </BarChart>
                        </ResponsiveContainer>
                      </div>
                    )}
                  </Skeleton>
                </Card>
              </Col>
              <Col xs={24} lg={12}>
                <Card title="AI Generation Success Rate">
                  <Skeleton loading={chartsLoading} active>
                    {aiSuccessRate.length === 0 ? (
                      <Empty description="No AI generation data" />
                    ) : (
                      <div style={{ width: '100%', height: 300 }}>
                        <ResponsiveContainer>
                          <PieChart>
                            <Pie 
                              data={aiSuccessRate} 
                              dataKey="value" 
                              nameKey="name" 
                              cx="50%" 
                              cy="50%" 
                              outerRadius={100}
                              innerRadius={60}
                              label
                            >
                              {aiSuccessRate.map((entry, index) => (
                                <Cell key={`cell-${index}`} fill={entry.color} />
                              ))}
                            </Pie>
                            <Tooltip />
                            <Legend />
                          </PieChart>
                        </ResponsiveContainer>
                      </div>
                    )}
                  </Skeleton>
                </Card>
              </Col>
            </Row>

            <Row gutter={[16, 16]}>
              <Col span={24}>
                <Card title="Project Summaries Status">
                  <Skeleton loading={chartsLoading} active>
                    {projectSummariesStatus.length === 0 ? (
                      <Empty description="No project summaries data" />
                    ) : (
                      <div style={{ width: '100%', height: 280 }}>
                        <ResponsiveContainer>
                          <BarChart data={projectSummariesStatus} layout="vertical">
                            <CartesianGrid strokeDasharray="3 3" />
                            <XAxis type="number" />
                            <YAxis dataKey="status" type="category" width={120} />
                            <Tooltip />
                            <Legend />
                            <Bar dataKey="count" fill="#1890ff" name="Count" />
                          </BarChart>
                        </ResponsiveContainer>
                      </div>
                    )}
                  </Skeleton>
                </Card>
              </Col>
            </Row>
        </>
      </Space>
    </PageContainer>
  );
};

export default AdminDashboardPage;