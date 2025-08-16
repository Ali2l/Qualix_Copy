import React from 'react';
import { PageContainer } from '@ant-design/pro-components';
import { Card, Row, Col, Statistic, Space, Skeleton, Empty } from 'antd';
import { useAuth } from '../../contexts/AuthContext';
import { useSearchParams } from 'react-router-dom';
import TenantSelect from '../../components/admin/TenantSelect';
import ProjectSelect from '../../components/admin/ProjectSelect';
import ReleaseSelect from '../../components/admin/ReleaseSelect';
import { useDashboardMetrics } from '../../hooks/queries/useDashboard';
import {
  ResponsiveContainer,
  BarChart,
  Bar,
  LineChart,
  Line,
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

  const { data, isLoading } = useDashboardMetrics({ tenantSlug: tenant, projectId: project, releaseId: release });
  const stats = data?.stats || {
    totalProjects: 0,
    rawUserStories: 0,
    cleanedUserStories: 0,
    generatedTestCases: 0,
    validTestCases: 0,
    invalidTestCases: 0,
    sprintMappings: 0,
    approvalRate: 0,
  };
  const charts = data?.charts || {
    testCaseStatus: [],
    approvalRate: [
      { name: 'Approved', value: 0, color: '#52c41a' },
      { name: 'Unapproved', value: 100, color: '#ff4d4f' },
    ],
    timeSeries: [],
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

        {/* Empty state if no tenant selected */}
        {!tenant ? (
          <Card>
            <Empty description="Select a tenant to view metrics" />
          </Card>
        ) : (
          <>
            {/* KPI Cards */}
            <Row gutter={[16, 16]}>
              <Col xs={12} sm={8} md={6} lg={6}>
                <Card><Skeleton loading={isLoading} active paragraph={false}>
                  <Statistic title="Projects" value={stats.totalProjects} valueStyle={{ color: '#1890ff' }} />
                </Skeleton></Card>
              </Col>
              <Col xs={12} sm={8} md={6} lg={6}>
                <Card><Skeleton loading={isLoading} active paragraph={false}>
                  <Statistic title="Raw User Stories" value={stats.rawUserStories} valueStyle={{ color: '#722ed1' }} />
                </Skeleton></Card>
              </Col>
              <Col xs={12} sm={8} md={6} lg={6}>
                <Card><Skeleton loading={isLoading} active paragraph={false}>
                  <Statistic title="Cleaned Stories" value={stats.cleanedUserStories} />
                </Skeleton></Card>
              </Col>
              <Col xs={12} sm={8} md={6} lg={6}>
                <Card><Skeleton loading={isLoading} active paragraph={false}>
                  <Statistic title="Generated Test Cases" value={stats.generatedTestCases} valueStyle={{ color: '#fa8c16' }} />
                </Skeleton></Card>
              </Col>
              <Col xs={12} sm={8} md={6} lg={6}>
                <Card><Skeleton loading={isLoading} active paragraph={false}>
                  <Statistic title="Valid Test Cases" value={stats.validTestCases} valueStyle={{ color: '#52c41a' }} />
                </Skeleton></Card>
              </Col>
              <Col xs={12} sm={8} md={6} lg={6}>
                <Card><Skeleton loading={isLoading} active paragraph={false}>
                  <Statistic title="Invalid Test Cases" value={stats.invalidTestCases} valueStyle={{ color: '#ff4d4f' }} />
                </Skeleton></Card>
              </Col>
              <Col xs={12} sm={8} md={6} lg={6}>
                <Card><Skeleton loading={isLoading} active paragraph={false}>
                  <Statistic title="Sprint Mappings" value={stats.sprintMappings} />
                </Skeleton></Card>
              </Col>
              <Col xs={12} sm={8} md={6} lg={6}>
                <Card><Skeleton loading={isLoading} active paragraph={false}>
                  <Statistic title="Approval Rate" value={stats.approvalRate} suffix="%" />
                </Skeleton></Card>
              </Col>
            </Row>

            {/* Charts */}
            <Row gutter={[16, 16]}>
              <Col xs={24} lg={12}>
                <Card title="Test Case Status">
                  <Skeleton loading={isLoading} active>
                    {charts.testCaseStatus.length === 0 ? (
                      <Empty />
                    ) : (
                      <div style={{ width: '100%', height: 260 }}>
                        <ResponsiveContainer>
                          <BarChart data={charts.testCaseStatus}>
                            <CartesianGrid strokeDasharray="3 3" />
                            <XAxis dataKey="name" />
                            <YAxis />
                            <Tooltip />
                            <Legend />
                            <Bar dataKey="valid" stackId="a" fill="#52c41a" name="Valid" />
                            <Bar dataKey="invalid" stackId="a" fill="#ff4d4f" name="Invalid" />
                          </BarChart>
                        </ResponsiveContainer>
                      </div>
                    )}
                  </Skeleton>
                </Card>
              </Col>
              <Col xs={24} lg={12}>
                <Card title="Approval Rate">
                  <Skeleton loading={isLoading} active>
                    {charts.approvalRate.length === 0 ? (
                      <Empty />
                    ) : (
                      <div style={{ width: '100%', height: 260 }}>
                        <ResponsiveContainer>
                          <PieChart>
                            <Pie data={charts.approvalRate} dataKey="value" nameKey="name" outerRadius={100} label>
                              {charts.approvalRate.map((entry, index) => (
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
                <Card title="Generated Test Cases Over Time">
                  <Skeleton loading={isLoading} active>
                    {charts.timeSeries.length === 0 ? (
                      <Empty />
                    ) : (
                      <div style={{ width: '100%', height: 280 }}>
                        <ResponsiveContainer>
                          <LineChart data={charts.timeSeries}>
                            <CartesianGrid strokeDasharray="3 3" />
                            <XAxis dataKey="date" />
                            <YAxis />
                            <Tooltip />
                            <Legend />
                            <Line type="monotone" dataKey="testCases" stroke="#1890ff" name="Test Cases" />
                          </LineChart>
                        </ResponsiveContainer>
                      </div>
                    )}
                  </Skeleton>
                </Card>
              </Col>
            </Row>
          </>
        )}
      </Space>
    </PageContainer>
  );
};

export default AdminDashboardPage;