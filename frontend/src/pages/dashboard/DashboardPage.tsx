import React, { useState, useEffect } from 'react';
import { useTranslation } from 'react-i18next';
import { PageContainer } from '@ant-design/pro-components';
import {
  Card,
  Row,
  Col,
  Statistic,
  Select,
  Button,
  Space,
  Typography,
  Spin,
  theme,
  message
} from 'antd';
import {
  FileTextOutlined,
  CheckSquareOutlined,
  CloseSquareOutlined,
  ProjectOutlined,
  PercentageOutlined,
  BranchesOutlined,
  ReloadOutlined
} from '@ant-design/icons';
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
  PieChart,
  Pie,
  Cell,
  LineChart,
  Line
} from 'recharts';
import { dashboardService, DashboardStats, TestCaseStatusData, ApprovalData, TimeSeriesData } from '../../services/dashboard';

const { Option } = Select;

const DashboardPage: React.FC = () => {
  const { t } = useTranslation();
  const { token } = theme.useToken();
  
  // State management
  const [selectedProject, setSelectedProject] = useState<string>('all');
  const [selectedRelease, setSelectedRelease] = useState<string>('all');
  const [loading, setLoading] = useState(false);
  const [stats, setStats] = useState<DashboardStats | null>(null);
  const [testCaseStatusData, setTestCaseStatusData] = useState<TestCaseStatusData[]>([]);
  const [approvalData, setApprovalData] = useState<ApprovalData[]>([]);
  const [timeSeriesData, setTimeSeriesData] = useState<TimeSeriesData[]>([]);

  const [projects, setProjects] = useState<any[]>([]);
  const [releases, setReleases] = useState<any[]>([]);
  const [loadingOptions, setLoadingOptions] = useState(true);
  const [crossToolAnalytics, setCrossToolAnalytics] = useState<any>(null);

  // Load projects from all dev tools
  useEffect(() => {
    const loadProjects = async () => {
      try {
        setLoadingOptions(true);
        const allProjects = await dashboardService.getAllProjects();
        setProjects([
          { value: 'all', label: t('dashboard.allProjects') },
          ...allProjects.map(p => ({ 
            value: p._id || p.id, 
            label: p.display_name || p.name,
            source: p.source
          }))
        ]);
      } catch (error) {
        console.error('Error loading projects:', error);
      } finally {
        setLoadingOptions(false);
      }
    };
    
    loadProjects();
  }, [t]);

  // Load releases when project changes
  useEffect(() => {
    const loadReleases = async () => {
      try {
        const availableReleases = await dashboardService.getAvailableReleases(
          selectedProject === 'all' ? undefined : selectedProject
        );
        setReleases([
          { value: 'all', label: t('dashboard.allReleases') },
          ...availableReleases.map(r => ({ value: r, label: r }))
        ]);
        
        // Reset release selection if current selection is not available
        if (selectedRelease !== 'all' && !availableReleases.includes(selectedRelease)) {
          setSelectedRelease('all');
        }
      } catch (error) {
        console.error('Error loading releases:', error);
        setReleases([{ value: 'all', label: t('dashboard.allReleases') }]);
      }
    };
    
    loadReleases();
  }, [selectedProject, selectedRelease, t]);

  // Load dashboard data when filters change
  useEffect(() => {
    const loadData = async () => {
      setLoading(true);
      try {
        const projectFilter = selectedProject === 'all' ? undefined : selectedProject;
        const releaseFilter = selectedRelease === 'all' ? undefined : selectedRelease;
        
        // Load standard metrics
        const metricsData = await dashboardService.getMetrics(projectFilter, releaseFilter);

        setStats(metricsData.stats);
        setTestCaseStatusData(metricsData.charts.testCaseStatus);
        setApprovalData(metricsData.charts.approvalRate);
        setTimeSeriesData(metricsData.charts.timeSeries);
        
        // Load cross-tool analytics
        const crossToolData = await dashboardService.getCrossToolAnalytics(projectFilter);
        setCrossToolAnalytics(crossToolData);
      } catch (error) {
        console.error('Error fetching dashboard data:', error);
        message.error(t('dashboard.loadError'));
      } finally {
        setLoading(false);
      }
    };
    
    loadData();
  }, [selectedProject, selectedRelease, t]);

  const handleReset = () => {
    setSelectedProject('all');
    setSelectedRelease('all');
  };

  return (
    <PageContainer
      title={t('dashboard.title')}
      subTitle={
        selectedProject !== 'all' || selectedRelease !== 'all' 
          ? `${t('dashboard.filteredView')}: ${selectedProject !== 'all' ? projects.find(p => p.value === selectedProject)?.label || t('dashboard.selectedProject') : t('dashboard.allProjects')}${selectedRelease !== 'all' ? ` - ${selectedRelease}` : ''}`
          : t('dashboard.subtitle')
      }
    >
      {/* Filter Section */}
      <Card style={{ marginBottom: 24 }}>
        <Row gutter={[16, 16]} align="middle">
          <Col xs={24} sm={8} md={6}>
            <Space direction="vertical" size="small" style={{ width: '100%' }}>
              <Typography.Text strong>{t('dashboard.project')}</Typography.Text>
              <Select
                value={selectedProject}
                onChange={setSelectedProject}
                style={{ width: '100%' }}
                placeholder={t('dashboard.selectProject')}
                loading={loadingOptions}
              >
                {projects.map(option => (
                  <Option key={option.value} value={option.value}>
                    {option.label}
                  </Option>
                ))}
              </Select>
            </Space>
          </Col>
          <Col xs={24} sm={8} md={6}>
            <Space direction="vertical" size="small" style={{ width: '100%' }}>
              <Typography.Text strong>{t('dashboard.release')}</Typography.Text>
              <Select
                value={selectedRelease}
                onChange={setSelectedRelease}
                style={{ width: '100%' }}
                placeholder={t('dashboard.selectRelease')}
                disabled={selectedProject === 'all'}
              >
                {releases.map(option => (
                  <Option key={option.value} value={option.value}>
                    {option.label}
                  </Option>
                ))}
              </Select>
            </Space>
          </Col>
          <Col xs={24} sm={8} md={12}>
            <Space style={{ marginTop: 24 }}>
              <Button 
                icon={<ReloadOutlined />}
                onClick={handleReset}
                loading={loading}
              >
                {t('dashboard.resetFilters')}
              </Button>
            </Space>
          </Col>
        </Row>
      </Card>

      <Spin spinning={loading}>
        {/* Statistics Cards */}
        <Row gutter={[16, 16]} style={{ marginBottom: 24 }}>
          <Col xs={24} sm={12} md={6}>
            <Card>
              <Statistic
                title={t('dashboard.cleanedUserStories')}
                value={stats?.cleanedUserStories || 0}
                prefix={<FileTextOutlined />}
                valueStyle={{ color: token.colorSuccess }}
              />
            </Card>
          </Col>
          <Col xs={24} sm={12} md={6}>
            <Card>
              <Statistic
                title={t('dashboard.rawUserStories')}
                value={stats?.rawUserStories || 0}
                prefix={<FileTextOutlined />}
                valueStyle={{ color: token.colorWarning }}
              />
            </Card>
          </Col>
          <Col xs={24} sm={12} md={6}>
            <Card>
              <Statistic
                title={t('dashboard.generatedTestCases')}
                value={stats?.generatedTestCases || 0}
                prefix={<CheckSquareOutlined />}
                valueStyle={{ color: token.colorPrimary }}
              />
            </Card>
          </Col>
          <Col xs={24} sm={12} md={6}>
            <Card>
              <Statistic
                title={t('dashboard.validTestCases')}
                value={stats?.validTestCases || 0}
                prefix={<CheckSquareOutlined />}
                valueStyle={{ color: token.colorSuccess }}
              />
            </Card>
          </Col>
        </Row>

        <Row gutter={[16, 16]} style={{ marginBottom: 24 }}>
          <Col xs={24} sm={12} md={6}>
            <Card>
              <Statistic
                title={t('dashboard.invalidTestCases')}
                value={stats?.invalidTestCases || 0}
                prefix={<CloseSquareOutlined />}
                valueStyle={{ color: token.colorError }}
              />
            </Card>
          </Col>
          <Col xs={24} sm={12} md={6}>
            <Card>
              <Statistic
                title={t('dashboard.sprintMappings')}
                value={stats?.sprintMappings || 0}
                prefix={<BranchesOutlined />}
                valueStyle={{ color: token.colorInfo }}
              />
            </Card>
          </Col>
          <Col xs={24} sm={12} md={6}>
            <Card>
              <Statistic
                title={t('dashboard.totalProjects')}
                value={stats?.totalProjects || 0}
                prefix={<ProjectOutlined />}
                valueStyle={{ color: token.colorPrimary }}
              />
            </Card>
          </Col>
          <Col xs={24} sm={12} md={6}>
            <Card>
              <Statistic
                title={t('dashboard.approvalRate')}
                value={stats?.approvalRate || 0}
                suffix="%"
                precision={2}
                prefix={<PercentageOutlined />}
                valueStyle={{ color: stats && stats.approvalRate > 70 ? token.colorSuccess : token.colorWarning }}
              />
            </Card>
          </Col>
        </Row>

        {/* Charts Section */}
        <Row gutter={[16, 16]}>
          {/* Bar Chart - Test Case Status */}
          <Col xs={24} lg={12}>
            <Card title={t('dashboard.testCaseStatusChart')} size="small">
              <ResponsiveContainer width="100%" height={300}>
                <BarChart data={testCaseStatusData}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="name" />
                  <YAxis />
                  <Tooltip />
                  <Legend />
                  <Bar dataKey="valid" fill={token.colorSuccess} name={t('dashboard.valid')} />
                  <Bar dataKey="invalid" fill={token.colorError} name={t('dashboard.invalid')} />
                </BarChart>
              </ResponsiveContainer>
            </Card>
          </Col>

          {/* Donut Chart - Approval Rate */}
          <Col xs={24} lg={12}>
            <Card title={t('dashboard.approvalRateChart')} size="small">
              <ResponsiveContainer width="100%" height={300}>
                <PieChart>
                  <Pie
                    data={approvalData}
                    cx="50%"
                    cy="50%"
                    innerRadius={60}
                    outerRadius={100}
                    paddingAngle={5}
                    dataKey="value"
                    label={({ name, value }: any) => `${name}: ${value.toFixed(1)}%`}
                  >
                    {approvalData.map((entry, index) => (
                      <Cell key={`cell-${index}`} fill={entry.color} />
                    ))}
                  </Pie>
                  <Tooltip formatter={(value: any) => [`${value.toFixed(2)}%`, t('dashboard.percentage')]} />
                </PieChart>
              </ResponsiveContainer>
            </Card>
          </Col>
        </Row>

        {/* Line Chart - Test Cases Over Time */}
        <Row gutter={[16, 16]} style={{ marginTop: 16 }}>
          <Col xs={24}>
            <Card title={t('dashboard.timeSeriesChart')} size="small">
              <ResponsiveContainer width="100%" height={400}>
                <LineChart data={timeSeriesData}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis 
                    dataKey="date" 
                    tickFormatter={(value: any) => new Date(value).toLocaleDateString()}
                  />
                  <YAxis />
                  <Tooltip 
                    labelFormatter={(value: any) => new Date(value).toLocaleDateString()}
                    formatter={(value: any) => [value, t('dashboard.testCases')]}
                  />
                  <Legend />
                  <Line 
                    type="monotone" 
                    dataKey="testCases" 
                    stroke={token.colorPrimary} 
                    strokeWidth={3}
                    dot={{ fill: token.colorPrimary, strokeWidth: 2, r: 4 }}
                    name={t('dashboard.testCasesGenerated')}
                  />
                </LineChart>
              </ResponsiveContainer>
            </Card>
          </Col>
        </Row>

        {/* Cross-Tool Analytics Section */}
        {crossToolAnalytics && (
          <>
            {/* Tool Distribution Chart */}
            <Row gutter={[16, 16]} style={{ marginTop: 16 }}>
              <Col xs={24} lg={12}>
                <Card title="Work Items by Tool" size="small">
                  <ResponsiveContainer width="100%" height={300}>
                    <PieChart>
                      <Pie
                        data={crossToolAnalytics.tool_distribution || []}
                        cx="50%"
                        cy="50%"
                        outerRadius={100}
                        paddingAngle={5}
                        dataKey="value"
                        label={({ name, value }: any) => value > 0 ? `${name}: ${value}` : ''}
                      >
                        {(crossToolAnalytics.tool_distribution || []).map((entry: any, index: number) => (
                          <Cell key={`cell-${index}`} fill={[
                            token.colorPrimary,
                            token.colorSuccess,
                            token.colorWarning,
                            token.colorInfo,
                            token.colorError
                          ][index % 5]} />
                        ))}
                      </Pie>
                      <Tooltip />
                    </PieChart>
                  </ResponsiveContainer>
                </Card>
              </Col>

              {/* Quality Metrics */}
              <Col xs={24} lg={12}>
                <Card title="Quality Metrics" size="small">
                  <Row gutter={[16, 16]}>
                    <Col xs={12}>
                      <Statistic
                        title="Test Coverage Ratio"
                        value={crossToolAnalytics.velocity_metrics?.test_coverage_ratio || 0}
                        suffix="%"
                        valueStyle={{ 
                          color: (crossToolAnalytics.velocity_metrics?.test_coverage_ratio || 0) > 70 
                            ? token.colorSuccess 
                            : token.colorWarning 
                        }}
                      />
                    </Col>
                    <Col xs={12}>
                      <Statistic
                        title="Test Quality Score"
                        value={crossToolAnalytics.quality_metrics?.test_quality_score || 0}
                        suffix="%"
                        valueStyle={{ 
                          color: (crossToolAnalytics.quality_metrics?.test_quality_score || 0) > 80 
                            ? token.colorSuccess 
                            : token.colorWarning 
                        }}
                      />
                    </Col>
                    <Col xs={12}>
                      <Statistic
                        title="Total Work Items"
                        value={crossToolAnalytics.velocity_metrics?.total_work_items || 0}
                        valueStyle={{ color: token.colorPrimary }}
                      />
                    </Col>
                    <Col xs={12}>
                      <Statistic
                        title="Approval Score"
                        value={crossToolAnalytics.quality_metrics?.approval_score || 0}
                        suffix="%"
                        valueStyle={{ 
                          color: (crossToolAnalytics.quality_metrics?.approval_score || 0) > 60 
                            ? token.colorSuccess 
                            : token.colorError 
                        }}
                      />
                    </Col>
                  </Row>
                </Card>
              </Col>
            </Row>

            {/* Tool-specific Breakdown */}
            <Row gutter={[16, 16]} style={{ marginTop: 16 }}>
              <Col xs={24}>
                <Card title="Tool-Specific Breakdown" size="small">
                  <Row gutter={[16, 16]}>
                    {Object.entries(crossToolAnalytics.by_tool || {}).map(([tool, metrics]: [string, any]) => (
                      <Col xs={24} sm={12} md={8} lg={4} key={tool}>
                        <Card size="small" style={{ textAlign: 'center' }}>
                          <Typography.Text strong style={{ textTransform: 'uppercase' }}>
                            {tool}
                          </Typography.Text>
                          <div style={{ marginTop: 8 }}>
                            <Statistic
                              value={metrics.total_items || 0}
                              valueStyle={{ fontSize: 24 }}
                            />
                            <Typography.Text type="secondary" style={{ fontSize: 12 }}>
                              Items
                            </Typography.Text>
                          </div>
                          {metrics.projects !== undefined && (
                            <div style={{ marginTop: 4 }}>
                              <Typography.Text type="secondary" style={{ fontSize: 11 }}>
                                {metrics.projects} Projects
                              </Typography.Text>
                            </div>
                          )}
                        </Card>
                      </Col>
                    ))}
                  </Row>
                </Card>
              </Col>
            </Row>
          </>
        )}
      </Spin>
    </PageContainer>
  );
};

export default DashboardPage;