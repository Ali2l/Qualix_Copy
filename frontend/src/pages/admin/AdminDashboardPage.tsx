import React from 'react';
import { PageContainer } from '@ant-design/pro-components';
import { Card, Row, Col, Statistic, Table, Tag, Space } from 'antd';
import { UserOutlined, ProjectOutlined, FileTextOutlined, CheckSquareOutlined } from '@ant-design/icons';
import { useAuth } from '../../contexts/AuthContext';

// Mock data for admin dashboard
const mockStats = {
  totalUsers: 45,
  totalProjects: 12,
  totalStories: 89,
  totalTestCases: 234,
  pendingTestCases: 23,
  approvedTestCases: 189
};

const mockRecentActivity = [
  {
    id: '1',
    action: 'User Created',
    user: 'john.doe@company.com',
    details: 'New QA Engineer added to E-commerce team',
    timestamp: '2024-01-25 14:30',
    type: 'user'
  },
  {
    id: '2',
    action: 'Project Created',
    user: 'jane.smith@company.com',
    details: 'Mobile App Testing project initialized',
    timestamp: '2024-01-25 13:15',
    type: 'project'
  },
  {
    id: '3',
    action: 'Test Cases Approved',
    user: 'mike.wilson@company.com',
    details: '15 test cases approved for User Registration story',
    timestamp: '2024-01-25 11:45',
    type: 'testcase'
  }
];

const AdminDashboardPage: React.FC = () => {
  const { currentUser, hasRole } = useAuth();

  const activityColumns = [
    {
      title: 'Action',
      dataIndex: 'action',
      key: 'action',
      render: (text: string, record: any) => (
        <Space>
          <Tag color={
            record.type === 'user' ? 'blue' : 
            record.type === 'project' ? 'green' : 
            'orange'
          }>
            {text}
          </Tag>
        </Space>
      )
    },
    {
      title: 'User',
      dataIndex: 'user',
      key: 'user'
    },
    {
      title: 'Details',
      dataIndex: 'details',
      key: 'details'
    },
    {
      title: 'Timestamp',
      dataIndex: 'timestamp',
      key: 'timestamp'
    }
  ];

  return (
    <PageContainer
      title="Administration Dashboard"
      subTitle={`Welcome, ${currentUser?.email} (${currentUser?.role})`}
    >
      <Space direction="vertical" size="large" style={{ width: '100%' }}>
        {/* Statistics Overview */}
        <Row gutter={[16, 16]}>
          <Col span={6}>
            <Card>
              <Statistic
                title="Total Users"
                value={mockStats.totalUsers}
                prefix={<UserOutlined />}
                valueStyle={{ color: '#1890ff' }}
              />
            </Card>
          </Col>
          <Col span={6}>
            <Card>
              <Statistic
                title="Active Projects"
                value={mockStats.totalProjects}
                prefix={<ProjectOutlined />}
                valueStyle={{ color: '#52c41a' }}
              />
            </Card>
          </Col>
          <Col span={6}>
            <Card>
              <Statistic
                title="User Stories"
                value={mockStats.totalStories}
                prefix={<FileTextOutlined />}
                valueStyle={{ color: '#722ed1' }}
              />
            </Card>
          </Col>
          <Col span={6}>
            <Card>
              <Statistic
                title="Test Cases"
                value={mockStats.totalTestCases}
                prefix={<CheckSquareOutlined />}
                valueStyle={{ color: '#fa8c16' }}
              />
            </Card>
          </Col>
        </Row>

        {/* Test Case Status Overview */}
        <Row gutter={[16, 16]}>
          <Col span={12}>
            <Card title="Test Case Status">
              <Row gutter={16}>
                <Col span={12}>
                  <Statistic
                    title="Pending Review"
                    value={mockStats.pendingTestCases}
                    valueStyle={{ color: '#fa8c16' }}
                  />
                </Col>
                <Col span={12}>
                  <Statistic
                    title="Approved"
                    value={mockStats.approvedTestCases}
                    valueStyle={{ color: '#52c41a' }}
                  />
                </Col>
              </Row>
            </Card>
          </Col>
          <Col span={12}>
            <Card title="System Health">
              <Row gutter={16}>
                <Col span={12}>
                  <Statistic
                    title="AI Service"
                    value="Online"
                    valueStyle={{ color: '#52c41a' }}
                  />
                </Col>
                <Col span={12}>
                  <Statistic
                    title="Database"
                    value="Healthy"
                    valueStyle={{ color: '#52c41a' }}
                  />
                </Col>
              </Row>
            </Card>
          </Col>
        </Row>

        {/* Recent Activity */}
        <Card title="Recent Activity">
          <Table
            columns={activityColumns}
            dataSource={mockRecentActivity}
            rowKey="id"
            pagination={false}
            size="small"
          />
        </Card>

        {/* Quick Actions */}
        {hasRole('super_admin') && (
          <Card title="Quick Actions">
            <Space wrap>
              <a onClick={() => console.log('Navigate to user management')}>
                Manage Users
              </a>
              <a onClick={() => console.log('Navigate to tenant management')}>
                Manage Tenants
              </a>
              <a onClick={() => console.log('View system logs')}>
                View System Logs
              </a>
              <a onClick={() => console.log('Configure AI settings')}>
                AI Configuration
              </a>
            </Space>
          </Card>
        )}
      </Space>
    </PageContainer>
  );
};

export default AdminDashboardPage;