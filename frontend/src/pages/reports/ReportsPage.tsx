import React, { useState } from 'react';
import { Card, Row, Col, Statistic, Table, Select, Button, Typography, Space } from 'antd';
import { BarChartOutlined, LineChartOutlined, PieChartOutlined, DownloadOutlined, FilterOutlined } from '@ant-design/icons';
import { LineChart, Line, PieChart, Pie, Cell, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';

const { Title } = Typography;

const ReportsPage: React.FC = () => {
  const [timeRange, setTimeRange] = useState('30d');
  const [selectedProject, setSelectedProject] = useState('all');

  // Mock data
  const testGenerationData = [
    { month: 'Jan', generated: 120, approved: 95, rejected: 25 },
    { month: 'Feb', generated: 150, approved: 120, rejected: 30 },
    { month: 'Mar', generated: 180, approved: 155, rejected: 25 },
    { month: 'Apr', generated: 200, approved: 170, rejected: 30 },
    { month: 'May', generated: 160, approved: 140, rejected: 20 },
  ];

  const userActivityData = [
    { name: 'QA Engineers', value: 45, color: '#8884d8' },
    { name: 'Project Managers', value: 30, color: '#82ca9d' },
    { name: 'Viewers', value: 20, color: '#ffc658' },
    { name: 'Admins', value: 5, color: '#ff7300' },
  ];

  const topUsersData = [
    { key: '1', name: 'John Doe', role: 'QA Engineer', testsGenerated: 45, testsApproved: 42 },
    { key: '2', name: 'Jane Smith', role: 'Project Manager', testsGenerated: 38, testsApproved: 35 },
    { key: '3', name: 'Bob Johnson', role: 'QA Engineer', testsGenerated: 32, testsApproved: 28 },
  ];

  const topUsersColumns = [
    { title: 'User', dataIndex: 'name', key: 'name' },
    { title: 'Role', dataIndex: 'role', key: 'role' },
    { title: 'Tests Generated', dataIndex: 'testsGenerated', key: 'testsGenerated' },
    { title: 'Tests Approved', dataIndex: 'testsApproved', key: 'testsApproved' },
  ];

  return (
    <div style={{ padding: '24px' }}>
      <div style={{ marginBottom: '24px', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <div>
          <Title level={2}>
            <BarChartOutlined /> Reports & Analytics
          </Title>
          <p style={{ margin: 0, color: '#666' }}>
            Comprehensive insights into test generation and team performance
          </p>
        </div>
        <Space>
          <Select
            value={selectedProject}
            onChange={setSelectedProject}
            style={{ width: 150 }}
          >
            <Select.Option value="all">All Projects</Select.Option>
            <Select.Option value="project1">Project Alpha</Select.Option>
            <Select.Option value="project2">Project Beta</Select.Option>
          </Select>
          <Select
            value={timeRange}
            onChange={setTimeRange}
            style={{ width: 120 }}
          >
            <Select.Option value="7d">Last 7 days</Select.Option>
            <Select.Option value="30d">Last 30 days</Select.Option>
            <Select.Option value="90d">Last 90 days</Select.Option>
          </Select>
          <Button type="primary" icon={<DownloadOutlined />}>
            Export Report
          </Button>
        </Space>
      </div>

      {/* Key Metrics */}
      <Row gutter={[16, 16]} style={{ marginBottom: '24px' }}>
        <Col xs={24} sm={12} lg={6}>
          <Card>
            <Statistic
              title="Total Tests Generated"
              value={1247}
              valueStyle={{ color: '#3f8600' }}
              prefix={<LineChartOutlined />}
            />
          </Card>
        </Col>
        <Col xs={24} sm={12} lg={6}>
          <Card>
            <Statistic
              title="Tests Approved"
              value={1089}
              valueStyle={{ color: '#cf1322' }}
              prefix={<BarChartOutlined />}
            />
          </Card>
        </Col>
        <Col xs={24} sm={12} lg={6}>
          <Card>
            <Statistic
              title="Approval Rate"
              value={87.3}
              precision={1}
              suffix="%"
              valueStyle={{ color: '#1890ff' }}
            />
          </Card>
        </Col>
        <Col xs={24} sm={12} lg={6}>
          <Card>
            <Statistic
              title="Active Users"
              value={42}
              valueStyle={{ color: '#722ed1' }}
            />
          </Card>
        </Col>
      </Row>

      {/* Charts */}
      <Row gutter={[16, 16]} style={{ marginBottom: '24px' }}>
        <Col xs={24} lg={16}>
          <Card title="Test Generation Trend" extra={<LineChartOutlined />}>
            <ResponsiveContainer width="100%" height={300}>
              <LineChart data={testGenerationData}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="month" />
                <YAxis />
                <Tooltip />
                <Legend />
                <Line type="monotone" dataKey="generated" stroke="#8884d8" strokeWidth={2} />
                <Line type="monotone" dataKey="approved" stroke="#82ca9d" strokeWidth={2} />
                <Line type="monotone" dataKey="rejected" stroke="#ffc658" strokeWidth={2} />
              </LineChart>
            </ResponsiveContainer>
          </Card>
        </Col>
        <Col xs={24} lg={8}>
          <Card title="User Activity Distribution" extra={<PieChartOutlined />}>
            <ResponsiveContainer width="100%" height={300}>
              <PieChart>
                <Pie
                  data={userActivityData}
                  cx="50%"
                  cy="50%"
                  labelLine={false}
                  label={({ name, percent }) => `${name} ${((percent || 0) * 100).toFixed(0)}%`}
                  outerRadius={80}
                  fill="#8884d8"
                  dataKey="value"
                >
                  {userActivityData.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={entry.color} />
                  ))}
                </Pie>
                <Tooltip />
              </PieChart>
            </ResponsiveContainer>
          </Card>
        </Col>
      </Row>

      {/* Top Users Table */}
      <Row gutter={[16, 16]}>
        <Col span={24}>
          <Card title="Top Contributors" extra={<FilterOutlined />}>
            <Table
              columns={topUsersColumns}
              dataSource={topUsersData}
              pagination={false}
              size="middle"
            />
          </Card>
        </Col>
      </Row>
    </div>
  );
};

export default ReportsPage;
