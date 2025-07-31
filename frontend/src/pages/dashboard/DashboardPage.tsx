import React, { useState, useEffect } from 'react';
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
import { projectsService } from '../../services/projects';

const { Option } = Select;

const DashboardPage: React.FC = () => {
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

  // Load projects for filter options
  useEffect(() => {
    const loadProjects = async () => {
      try {
        setLoadingOptions(true);
        const projectsResponse = await projectsService.getProjects({ limit: 100 });
        setProjects([
          { value: 'all', label: 'All Projects' },
          ...projectsResponse.data.map(p => ({ value: p.id, label: p.name }))
        ]);
      } catch (error) {
        console.error('Error loading projects:', error);
      } finally {
        setLoadingOptions(false);
      }
    };
    
    loadProjects();
  }, []);

  // Load releases when project changes
  useEffect(() => {
    const loadReleases = async () => {
      try {
        const availableReleases = await dashboardService.getAvailableReleases(
          selectedProject === 'all' ? undefined : selectedProject
        );
        setReleases([
          { value: 'all', label: 'All Releases' },
          ...availableReleases.map(r => ({ value: r, label: r }))
        ]);
        
        // Reset release selection if current selection is not available
        if (selectedRelease !== 'all' && !availableReleases.includes(selectedRelease)) {
          setSelectedRelease('all');
        }
      } catch (error) {
        console.error('Error loading releases:', error);
        setReleases([{ value: 'all', label: 'All Releases' }]);
      }
    };
    
    loadReleases();
  }, [selectedProject]);

  // Load dashboard data when filters change
  useEffect(() => {
    const loadData = async () => {
      setLoading(true);
      try {
        const projectFilter = selectedProject === 'all' ? undefined : selectedProject;
        const releaseFilter = selectedRelease === 'all' ? undefined : selectedRelease;
        
        const metricsData = await dashboardService.getMetrics(projectFilter, releaseFilter);

        setStats(metricsData.stats);
        setTestCaseStatusData(metricsData.charts.testCaseStatus);
        setApprovalData(metricsData.charts.approvalRate);
        setTimeSeriesData(metricsData.charts.timeSeries);
      } catch (error) {
        console.error('Error fetching dashboard data:', error);
        message.error('Failed to load dashboard data');
      } finally {
        setLoading(false);
      }
    };
    
    loadData();
  }, [selectedProject, selectedRelease]);

  const handleFilter = async () => {
    // Data will be automatically loaded by the useEffect when filters change
    message.success('Filters applied - dashboard data updated');
  };

  const handleReset = () => {
    setSelectedProject('all');
    setSelectedRelease('all');
  };

  return (
    <PageContainer
      title="Dashboard & Reporting"
      subTitle={
        selectedProject !== 'all' || selectedRelease !== 'all' 
          ? `Filtered view: ${selectedProject !== 'all' ? projects.find(p => p.value === selectedProject)?.label || 'Selected Project' : 'All Projects'}${selectedRelease !== 'all' ? ` - ${selectedRelease}` : ''}`
          : "Comprehensive overview of QA metrics and analytics"
      }
    >
      {/* Filter Section */}
      <Card style={{ marginBottom: 24 }}>
        <Row gutter={[16, 16]} align="middle">
          <Col xs={24} sm={8} md={6}>
            <Space direction="vertical" size="small" style={{ width: '100%' }}>
              <Typography.Text strong>Project</Typography.Text>
              <Select
                value={selectedProject}
                onChange={setSelectedProject}
                style={{ width: '100%' }}
                placeholder="Select Project"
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
              <Typography.Text strong>Release</Typography.Text>
              <Select
                value={selectedRelease}
                onChange={setSelectedRelease}
                style={{ width: '100%' }}
                placeholder="Select Release"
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
                Reset Filters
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
                title="Cleaned User Stories"
                value={stats?.cleanedUserStories || 0}
                prefix={<FileTextOutlined />}
                valueStyle={{ color: token.colorSuccess }}
              />
            </Card>
          </Col>
          <Col xs={24} sm={12} md={6}>
            <Card>
              <Statistic
                title="Raw User Stories"
                value={stats?.rawUserStories || 0}
                prefix={<FileTextOutlined />}
                valueStyle={{ color: token.colorWarning }}
              />
            </Card>
          </Col>
          <Col xs={24} sm={12} md={6}>
            <Card>
              <Statistic
                title="Generated Test Cases"
                value={stats?.generatedTestCases || 0}
                prefix={<CheckSquareOutlined />}
                valueStyle={{ color: token.colorPrimary }}
              />
            </Card>
          </Col>
          <Col xs={24} sm={12} md={6}>
            <Card>
              <Statistic
                title="Valid Test Cases"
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
                title="Invalid Test Cases"
                value={stats?.invalidTestCases || 0}
                prefix={<CloseSquareOutlined />}
                valueStyle={{ color: token.colorError }}
              />
            </Card>
          </Col>
          <Col xs={24} sm={12} md={6}>
            <Card>
              <Statistic
                title="Sprint Mappings"
                value={stats?.sprintMappings || 0}
                prefix={<BranchesOutlined />}
                valueStyle={{ color: token.colorInfo }}
              />
            </Card>
          </Col>
          <Col xs={24} sm={12} md={6}>
            <Card>
              <Statistic
                title="Total Projects"
                value={stats?.totalProjects || 0}
                prefix={<ProjectOutlined />}
                valueStyle={{ color: token.colorPrimary }}
              />
            </Card>
          </Col>
          <Col xs={24} sm={12} md={6}>
            <Card>
              <Statistic
                title="Approval Rate"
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
            <Card title="Test Case Status by Project" size="small">
              <ResponsiveContainer width="100%" height={300}>
                <BarChart data={testCaseStatusData}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="name" />
                  <YAxis />
                  <Tooltip />
                  <Legend />
                  <Bar dataKey="valid" fill={token.colorSuccess} name="Valid" />
                  <Bar dataKey="invalid" fill={token.colorError} name="Invalid" />
                </BarChart>
              </ResponsiveContainer>
            </Card>
          </Col>

          {/* Donut Chart - Approval Rate */}
          <Col xs={24} lg={12}>
            <Card title="Approval Rate Distribution" size="small">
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
                  <Tooltip formatter={(value: any) => [`${value.toFixed(2)}%`, 'Percentage']} />
                </PieChart>
              </ResponsiveContainer>
            </Card>
          </Col>
        </Row>

        {/* Line Chart - Test Cases Over Time */}
        <Row gutter={[16, 16]} style={{ marginTop: 16 }}>
          <Col xs={24}>
            <Card title="Test Cases Generated Over Time" size="small">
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
                    formatter={(value: any) => [value, 'Test Cases']}
                  />
                  <Legend />
                  <Line 
                    type="monotone" 
                    dataKey="testCases" 
                    stroke={token.colorPrimary} 
                    strokeWidth={3}
                    dot={{ fill: token.colorPrimary, strokeWidth: 2, r: 4 }}
                    name="Test Cases Generated"
                  />
                </LineChart>
              </ResponsiveContainer>
            </Card>
          </Col>
        </Row>
      </Spin>
    </PageContainer>
  );
};

export default DashboardPage;