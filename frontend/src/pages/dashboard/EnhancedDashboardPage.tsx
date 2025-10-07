import React, { useState, useEffect } from 'react';
import { useTranslation } from 'react-i18next';
import { PageContainer } from '@ant-design/pro-components';
import {
  Card,
  Row,
  Col,
  Statistic,
  Select,
  Space,
  Typography,
  Spin,
  theme,
  message,
  Alert,
  Button,
  List,
  Badge,
  Progress
} from 'antd';
import {
  ProjectOutlined,
  FileTextOutlined,
  CheckSquareOutlined,
  PercentageOutlined,
  FireOutlined,
  RobotOutlined,
  FileProtectOutlined,
  ThunderboltOutlined,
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
import {
  dashboardService,
  EnhancedDashboardStats,
  TestCaseTypeData,
  PriorityBreakdownData,
  ValidationStatusData,
  TimelineData,
  ModelPerformanceData,
  HealthScore,
  ActivityItem,
  SmartAlert
} from '../../services/dashboard';

const { Option } = Select;
const { Text } = Typography;

const EnhancedDashboardPage: React.FC = () => {
  const { t } = useTranslation();
  const { token } = theme.useToken();
  
  // State management
  const [selectedProject, setSelectedProject] = useState<string>('all');
  const [selectedRelease, setSelectedRelease] = useState<string>('all');
  const [loading, setLoading] = useState(false);
  
  // Enhanced dashboard state
  const [enhancedStats, setEnhancedStats] = useState<EnhancedDashboardStats | null>(null);
  const [typeDistribution, setTypeDistribution] = useState<TestCaseTypeData[]>([]);
  const [priorityBreakdown, setPriorityBreakdown] = useState<PriorityBreakdownData[]>([]);
  const [validationStatus, setValidationStatus] = useState<ValidationStatusData | null>(null);
  const [timeline, setTimeline] = useState<TimelineData[]>([]);
  const [modelPerformance, setModelPerformance] = useState<ModelPerformanceData[]>([]);
  const [healthScore, setHealthScore] = useState<HealthScore | null>(null);
  const [recentActivity, setRecentActivity] = useState<ActivityItem[]>([]);
  const [smartAlerts, setSmartAlerts] = useState<SmartAlert[]>([]);
  
  const [projects, setProjects] = useState<any[]>([]);
  const [releases, setReleases] = useState<any[]>([]);
  const [loadingOptions, setLoadingOptions] = useState(true);

  // Load projects
  useEffect(() => {
    const loadProjects = async () => {
      try {
        setLoadingOptions(true);
        const allProjects = await dashboardService.getAllProjects();
        setProjects([
          { value: 'all', label: t('dashboard.allProjects') || 'All Projects' },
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
          { value: 'all', label: t('dashboard.allReleases') || 'All Releases' },
          ...availableReleases.map(r => ({ value: r, label: r }))
        ]);
        
        if (selectedRelease !== 'all' && !availableReleases.includes(selectedRelease)) {
          setSelectedRelease('all');
        }
      } catch (error) {
        console.error('Error loading releases:', error);
        setReleases([{ value: 'all', label: t('dashboard.allReleases') || 'All Releases' }]);
      }
    };
    
    loadReleases();
  }, [selectedProject, selectedRelease, t]);

  // Load all dashboard data
  useEffect(() => {
    const fetchAllData = async () => {
      setLoading(true);
      try {
        const projectFilter = selectedProject === 'all' ? undefined : selectedProject;
        const releaseFilter = selectedRelease === 'all' ? undefined : selectedRelease;
        
        const [stats, types, priorities, validation, time, models, health, activity, alerts] = await Promise.all([
          dashboardService.getEnhancedStats(projectFilter, releaseFilter),
          dashboardService.getTypeDistribution(projectFilter),
          dashboardService.getPriorityBreakdown(projectFilter),
          dashboardService.getValidationStatus(projectFilter),
          dashboardService.getGenerationTimeline(30, projectFilter),
          dashboardService.getModelPerformance(projectFilter),
          dashboardService.getHealthScore(projectFilter),
          dashboardService.getRecentActivity(10, projectFilter),
          dashboardService.getSmartAlerts(projectFilter)
        ]);
        
        setEnhancedStats(stats);
        setTypeDistribution(types);
        setPriorityBreakdown(priorities);
        setValidationStatus(validation);
        setTimeline(time);
        setModelPerformance(models);
        setHealthScore(health);
        setRecentActivity(activity);
        setSmartAlerts(alerts);
      } catch (error) {
        console.error('Error fetching dashboard data:', error);
        message.error(t('dashboard.loadError') || 'Failed to load dashboard data');
      } finally {
        setLoading(false);
      }
    };
    
    fetchAllData();
  }, [selectedProject, selectedRelease, t]);

  const handleReset = () => {
    setSelectedProject('all');
    setSelectedRelease('all');
  };

  // Chart colors
  const COLORS = ['#1890ff', '#52c41a', '#faad14', '#ff4d4f', '#722ed1', '#13c2c2'];

  return (
    <PageContainer
      title={t('dashboard.title') || 'Dashboard & Reporting'}
      subTitle={t('dashboard.subtitle') || 'Comprehensive overview of QA metrics and analytics'}
    >
      <Space direction="vertical" size="large" style={{ width: '100%' }}>
        
        {/* Filter Section */}
        <Card>
          <Row gutter={[16, 16]} align="middle">
            <Col xs={24} sm={8} md={6}>
              <Space direction="vertical" size="small" style={{ width: '100%' }}>
                <Text strong>{t('dashboard.project') || 'Project'}</Text>
                <Select
                  value={selectedProject}
                  onChange={setSelectedProject}
                  style={{ width: '100%' }}
                  placeholder={t('dashboard.selectProject') || 'Select Project'}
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
                <Text strong>{t('dashboard.release') || 'Release'}</Text>
                <Select
                  value={selectedRelease}
                  onChange={setSelectedRelease}
                  style={{ width: '100%' }}
                  placeholder={t('dashboard.selectRelease') || 'Select Release'}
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
                  {t('dashboard.resetFilters') || 'Reset Filters'}
                </Button>
              </Space>
            </Col>
          </Row>
        </Card>

        <Spin spinning={loading}>
          
          {/* Smart Alerts */}
          {smartAlerts.length > 0 && (
            <Card title="Smart Alerts">
              <Space direction="vertical" style={{ width: '100%' }}>
                {smartAlerts.map((alert, idx) => (
                  <Alert
                    key={idx}
                    type={alert.type}
                    message={alert.message}
                    action={
                      alert.action ? (
                        <Button size="small" type="link">
                          {alert.action}
                        </Button>
                      ) : null
                    }
                    showIcon
                  />
                ))}
              </Space>
            </Card>
          )}

          {/* 8 KPI Cards */}
          <Row gutter={[16, 16]}>
            <Col xs={12} sm={12} md={6} lg={3}>
              <Card>
                <Statistic
                  title="Total Projects"
                  value={enhancedStats?.totalProjects || 0}
                  prefix={<ProjectOutlined />}
                  valueStyle={{ color: token.colorPrimary }}
                />
              </Card>
            </Col>
            <Col xs={12} sm={12} md={6} lg={3}>
              <Card>
                <Statistic
                  title="Active User Stories"
                  value={enhancedStats?.activeUserStories || 0}
                  prefix={<FileTextOutlined />}
                  valueStyle={{ color: token.colorInfo }}
                />
              </Card>
            </Col>
            <Col xs={12} sm={12} md={6} lg={3}>
              <Card>
                <Statistic
                  title="Generated Test Cases"
                  value={enhancedStats?.generatedTestCases || 0}
                  prefix={<CheckSquareOutlined />}
                  valueStyle={{ color: token.colorWarning }}
                />
              </Card>
            </Col>
            <Col xs={12} sm={12} md={6} lg={3}>
              <Card>
                <Statistic
                  title="Validation Progress"
                  value={enhancedStats?.validationProgress || 0}
                  suffix="%"
                  precision={1}
                  prefix={<PercentageOutlined />}
                  valueStyle={{ 
                    color: (enhancedStats?.validationProgress || 0) > 70 
                      ? token.colorSuccess 
                      : (enhancedStats?.validationProgress || 0) > 40 
                        ? token.colorWarning 
                        : token.colorError 
                  }}
                />
              </Card>
            </Col>
            <Col xs={12} sm={12} md={6} lg={3}>
              <Card>
                <Statistic
                  title="High Priority Tests"
                  value={enhancedStats?.highPriorityTests || 0}
                  prefix={<FireOutlined />}
                  valueStyle={{ color: token.colorError }}
                />
              </Card>
            </Col>
            <Col xs={12} sm={12} md={6} lg={3}>
              <Card>
                <Statistic
                  title="AI Generation Success"
                  value={enhancedStats?.aiGenerationSuccess || 0}
                  suffix="%"
                  precision={1}
                  prefix={<RobotOutlined />}
                  valueStyle={{ color: token.colorSuccess }}
                />
              </Card>
            </Col>
            <Col xs={12} sm={12} md={6} lg={3}>
              <Card>
                <Statistic
                  title="Project Summaries"
                  value={enhancedStats?.projectSummaries || 0}
                  prefix={<FileProtectOutlined />}
                  valueStyle={{ color: '#722ed1' }}
                />
              </Card>
            </Col>
            <Col xs={12} sm={12} md={6} lg={3}>
              <Card>
                <Statistic
                  title="Avg AI Confidence"
                  value={enhancedStats?.avgAIConfidence || 0}
                  suffix="%"
                  precision={1}
                  prefix={<ThunderboltOutlined />}
                  valueStyle={{ color: '#fadb14' }}
                />
              </Card>
            </Col>
          </Row>

          {/* Health Score Card */}
          {healthScore && (
            <Card title="Project Health Score">
              <Row gutter={16} align="middle">
                <Col xs={24} sm={24} md={6} lg={6}>
                  <div style={{ textAlign: 'center' }}>
                    <Progress
                      type="circle"
                      percent={healthScore.overall}
                      strokeColor={
                        healthScore.overall > 70 
                          ? token.colorSuccess 
                          : healthScore.overall > 50 
                            ? token.colorWarning 
                            : token.colorError
                      }
                      format={(percent) => `${percent}/100`}
                      width={120}
                    />
                    <div style={{ marginTop: 8 }}>
                      <Text strong style={{ fontSize: 18 }}>Overall Health</Text>
                    </div>
                  </div>
                </Col>
                <Col xs={24} sm={24} md={18} lg={18}>
                  <Row gutter={16}>
                    <Col xs={12} sm={12} md={6}>
                      <Statistic
                        title="Test Coverage"
                        value={healthScore.breakdown.testCoverage}
                        suffix="%"
                        valueStyle={{ 
                          color: healthScore.breakdown.testCoverage > 70 ? token.colorSuccess : token.colorWarning 
                        }}
                      />
                    </Col>
                    <Col xs={12} sm={12} md={6}>
                      <Statistic
                        title="Validation Rate"
                        value={healthScore.breakdown.validationRate}
                        suffix="%"
                        valueStyle={{ 
                          color: healthScore.breakdown.validationRate > 60 ? token.colorSuccess : token.colorWarning 
                        }}
                      />
                    </Col>
                    <Col xs={12} sm={12} md={6}>
                      <Statistic
                        title="AI Confidence"
                        value={healthScore.breakdown.aiConfidence}
                        suffix="%"
                        valueStyle={{ 
                          color: healthScore.breakdown.aiConfidence > 75 ? token.colorSuccess : token.colorWarning 
                        }}
                      />
                    </Col>
                    <Col xs={12} sm={12} md={6}>
                      <Statistic
                        title="Test Quality"
                        value={healthScore.breakdown.testQuality}
                        suffix="%"
                        valueStyle={{ 
                          color: healthScore.breakdown.testQuality > 90 ? token.colorSuccess : token.colorWarning 
                        }}
                      />
                    </Col>
                  </Row>
                </Col>
              </Row>
            </Card>
          )}

          {/* Charts Row 1: Type Distribution & Priority Breakdown */}
          <Row gutter={[16, 16]}>
            <Col xs={24} lg={12}>
              <Card title="Test Case Type Distribution" size="small">
                <ResponsiveContainer width="100%" height={300}>
                  <PieChart>
                    <Pie
                      data={typeDistribution}
                      cx="50%"
                      cy="50%"
                      labelLine={false}
                      label={({ name, percentage }) => `${name}: ${percentage}%`}
                      outerRadius={100}
                      dataKey="value"
                    >
                      {typeDistribution.map((entry, index) => (
                        <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                      ))}
                    </Pie>
                    <Tooltip />
                    <Legend />
                  </PieChart>
                </ResponsiveContainer>
              </Card>
            </Col>
            <Col xs={24} lg={12}>
              <Card title="Test Case Priority Breakdown" size="small">
                <ResponsiveContainer width="100%" height={300}>
                  <BarChart data={priorityBreakdown} layout="vertical">
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis type="number" />
                    <YAxis dataKey="priority" type="category" />
                    <Tooltip />
                    <Legend />
                    <Bar dataKey="count" name="Count">
                      {priorityBreakdown.map((entry, index) => (
                        <Cell key={`cell-${index}`} fill={entry.color} />
                      ))}
                    </Bar>
                  </BarChart>
                </ResponsiveContainer>
              </Card>
            </Col>
          </Row>

          {/* Charts Row 2: Validation Status & Generation Timeline */}
          <Row gutter={[16, 16]}>
            <Col xs={24} lg={12}>
              <Card title={`Validation Status - ${validationStatus?.centerText || '0 Pending'}`} size="small">
                <ResponsiveContainer width="100%" height={300}>
                  <PieChart>
                    <Pie
                      data={validationStatus?.data || []}
                      cx="50%"
                      cy="50%"
                      innerRadius={60}
                      outerRadius={100}
                      paddingAngle={5}
                      dataKey="value"
                      label={({ name, value }) => `${name}: ${value}%`}
                    >
                      {(validationStatus?.data || []).map((entry, index) => (
                        <Cell key={`cell-${index}`} fill={entry.color} />
                      ))}
                    </Pie>
                    <Tooltip formatter={(value: any) => [`${value}%`, 'Percentage']} />
                    <Legend />
                  </PieChart>
                </ResponsiveContainer>
              </Card>
            </Col>
            <Col xs={24} lg={12}>
              <Card title="Test Generation Timeline (30 Days)" size="small">
                <ResponsiveContainer width="100%" height={300}>
                  <LineChart data={timeline}>
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis 
                      dataKey="date" 
                      tickFormatter={(value) => new Date(value).toLocaleDateString('en-US', { month: 'short', day: 'numeric' })}
                    />
                    <YAxis />
                    <Tooltip 
                      labelFormatter={(value) => new Date(value).toLocaleDateString()}
                      formatter={(value: any) => [value, 'Test Cases']}
                    />
                    <Legend />
                    <Line 
                      type="monotone" 
                      dataKey="count" 
                      stroke={token.colorPrimary} 
                      strokeWidth={2}
                      name="Generated"
                      dot={{ fill: token.colorPrimary, strokeWidth: 2, r: 3 }}
                    />
                  </LineChart>
                </ResponsiveContainer>
              </Card>
            </Col>
          </Row>

          {/* Charts Row 3: AI Model Performance */}
          <Row gutter={[16, 16]}>
            <Col span={24}>
              <Card title="AI Model Performance" size="small">
                <ResponsiveContainer width="100%" height={300}>
                  <BarChart data={modelPerformance}>
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis dataKey="model" />
                    <YAxis />
                    <Tooltip />
                    <Legend />
                    <Bar dataKey="jobs" fill={token.colorPrimary} name="Jobs" />
                    <Bar dataKey="avgTime" fill={token.colorSuccess} name="Avg Time (s)" />
                    <Bar dataKey="successRate" fill={token.colorWarning} name="Success Rate (%)" />
                  </BarChart>
                </ResponsiveContainer>
              </Card>
            </Col>
          </Row>

          {/* Recent Activity Feed */}
          {recentActivity.length > 0 && (
            <Card title="Recent Activity">
              <List
                dataSource={recentActivity}
                renderItem={(item) => (
                  <List.Item>
                    <List.Item.Meta
                      avatar={<Badge status={item.color as any} />}
                      title={item.message}
                      description={new Date(item.timestamp).toLocaleString()}
                    />
                  </List.Item>
                )}
              />
            </Card>
          )}

        </Spin>
      </Space>
    </PageContainer>
  );
};

export default EnhancedDashboardPage;
