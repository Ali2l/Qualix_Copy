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
  theme
} from 'antd';
import {
  FileTextOutlined,
  CheckSquareOutlined,
  CloseSquareOutlined,
  ProjectOutlined,
  PercentageOutlined,
  BranchesOutlined,
  FilterOutlined,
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

// const { Title } = Typography;
const { Option } = Select;

// Mock data interfaces
interface DashboardStats {
  cleanedUserStories: number;
  rawUserStories: number;
  generatedTestCases: number;
  validTestCases: number;
  invalidTestCases: number;
  sprintMappings: number;
  totalProjects: number;
  approvalRate: number;
}

interface TestCaseStatusData {
  name: string;
  valid: number;
  invalid: number;
}

interface ApprovalData {
  name: string;
  value: number;
  color: string;
}

interface TimeSeriesData {
  date: string;
  testCases: number;
}

// Mock API functions
const fetchDashboardStats = async (projectId?: string, releaseId?: string): Promise<DashboardStats> => {
  // Simulate API delay
  await new Promise(resolve => setTimeout(resolve, 1000));

  return {
    cleanedUserStories: 156,
    rawUserStories: 203,
    generatedTestCases: 1247,
    validTestCases: 1089,
    invalidTestCases: 158,
    sprintMappings: 23,
    totalProjects: 8,
    approvalRate: 73.02
  };
};

const fetchTestCaseStatusData = async (): Promise<TestCaseStatusData[]> => {
  await new Promise(resolve => setTimeout(resolve, 800));

  return [
    { name: 'Sprint 1', valid: 120, invalid: 15 },
    { name: 'Sprint 2', valid: 98, invalid: 22 },
    { name: 'Sprint 3', valid: 145, invalid: 18 },
    { name: 'Sprint 4', valid: 167, invalid: 12 },
    { name: 'Sprint 5', valid: 134, invalid: 28 },
    { name: 'Sprint 6', valid: 189, invalid: 9 }
  ];
};

const fetchApprovalData = async (): Promise<ApprovalData[]> => {
  await new Promise(resolve => setTimeout(resolve, 600));

  return [
    { name: 'Approved', value: 73.02, color: '#52c41a' },
    { name: 'Unapproved', value: 26.98, color: '#ff4d4f' }
  ];
};

const fetchTimeSeriesData = async (): Promise<TimeSeriesData[]> => {
  await new Promise(resolve => setTimeout(resolve, 900));

  return [
    { date: '2024-01-01', testCases: 45 },
    { date: '2024-01-02', testCases: 52 },
    { date: '2024-01-03', testCases: 48 },
    { date: '2024-01-04', testCases: 61 },
    { date: '2024-01-05', testCases: 55 },
    { date: '2024-01-06', testCases: 67 },
    { date: '2024-01-07', testCases: 73 },
    { date: '2024-01-08', testCases: 69 },
    { date: '2024-01-09', testCases: 78 },
    { date: '2024-01-10', testCases: 82 },
    { date: '2024-01-11', testCases: 89 },
    { date: '2024-01-12', testCases: 95 },
    { date: '2024-01-13', testCases: 91 },
    { date: '2024-01-14', testCases: 103 }
  ];
};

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

  // Mock project and release options
  const projectOptions = [
    { value: 'all', label: 'All Projects' },
    { value: 'proj-1', label: 'E-commerce Platform' },
    { value: 'proj-2', label: 'Mobile Banking App' },
    { value: 'proj-3', label: 'CRM System' },
    { value: 'proj-4', label: 'Analytics Dashboard' }
  ];

  const releaseOptions = [
    { value: 'all', label: 'All Releases' },
    { value: 'rel-1', label: 'Release 1.0' },
    { value: 'rel-2', label: 'Release 1.1' },
    { value: 'rel-3', label: 'Release 2.0' },
    { value: 'rel-4', label: 'Release 2.1' }
  ];

  // Load initial data
  useEffect(() => {
    const loadData = async () => {
      setLoading(true);
      try {
        const [statsData, statusData, approvalChartData, timeData] = await Promise.all([
          fetchDashboardStats(selectedProject, selectedRelease),
          fetchTestCaseStatusData(),
          fetchApprovalData(),
          fetchTimeSeriesData()
        ]);

        setStats(statsData);
        setTestCaseStatusData(statusData);
        setApprovalData(approvalChartData);
        setTimeSeriesData(timeData);
      } catch (error) {
        console.error('Error fetching dashboard data:', error);
      } finally {
        setLoading(false);
      }
    };

    loadData();
  }, []);

  const handleFilter = async () => {
    setLoading(true);
    try {
      const [statsData, statusData, approvalChartData, timeData] = await Promise.all([
        fetchDashboardStats(selectedProject, selectedRelease),
        fetchTestCaseStatusData(),
        fetchApprovalData(),
        fetchTimeSeriesData()
      ]);

      setStats(statsData);
      setTestCaseStatusData(statusData);
      setApprovalData(approvalChartData);
      setTimeSeriesData(timeData);
    } catch (error) {
      console.error('Error fetching dashboard data:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleReset = () => {
    setSelectedProject('all');
    setSelectedRelease('all');
  };

  return (
    <PageContainer
      title="Dashboard & Reporting"
      subTitle="Comprehensive overview of QA metrics and analytics"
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
              >
                {projectOptions.map(option => (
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
              >
                {releaseOptions.map(option => (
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
                type="primary"
                icon={<FilterOutlined />}
                onClick={handleFilter}
                loading={loading}
              >
                Filter
              </Button>
              <Button
                icon={<ReloadOutlined />}
                onClick={handleReset}
              >
                Reset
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
            <Card title="Test Case Status by Sprint" size="small">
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