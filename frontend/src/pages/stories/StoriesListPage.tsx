import React from 'react';
import { PageContainer } from '@ant-design/pro-components';
import { Card, Button, Table, Space, Tag, Select } from 'antd';
import { PlusOutlined, EyeOutlined, EditOutlined, RobotOutlined } from '@ant-design/icons';
import { useAuth } from '../../contexts/AuthContext';

const { Option } = Select;

// Mock data for demonstration
const mockStories = [
  {
    id: '1',
    title: 'User Registration',
    description: 'As a new user, I want to create an account so that I can access the platform',
    projectId: '1',
    projectName: 'E-commerce Platform',
    status: 'ready',
    priority: 'high',
    acceptanceCriteria: ['Email validation', 'Password strength check', 'Account confirmation'],
    testCasesCount: 8,
    createdAt: '2024-01-16'
  },
  {
    id: '2',
    title: 'Product Search',
    description: 'As a customer, I want to search for products so that I can find what I need',
    projectId: '1',
    projectName: 'E-commerce Platform',
    status: 'in-progress',
    priority: 'medium',
    acceptanceCriteria: ['Search by keyword', 'Filter by category', 'Sort results'],
    testCasesCount: 12,
    createdAt: '2024-01-18'
  }
];

const StoriesListPage: React.FC = () => {
  const { hasAnyRole } = useAuth();

  const columns = [
    {
      title: 'Story Title',
      dataIndex: 'title',
      key: 'title',
      render: (text: string) => <strong>{text}</strong>
    },
    {
      title: 'Project',
      dataIndex: 'projectName',
      key: 'projectName'
    },
    {
      title: 'Status',
      dataIndex: 'status',
      key: 'status',
      render: (status: string) => {
        const colors = {
          'ready': 'green',
          'in-progress': 'blue',
          'review': 'orange',
          'done': 'purple'
        };
        return (
          <Tag color={colors[status as keyof typeof colors]}>
            {status.toUpperCase().replace('-', ' ')}
          </Tag>
        );
      }
    },
    {
      title: 'Priority',
      dataIndex: 'priority',
      key: 'priority',
      render: (priority: string) => {
        const colors = {
          'high': 'red',
          'medium': 'orange',
          'low': 'green'
        };
        return (
          <Tag color={colors[priority as keyof typeof colors]}>
            {priority.toUpperCase()}
          </Tag>
        );
      }
    },
    {
      title: 'Test Cases',
      dataIndex: 'testCasesCount',
      key: 'testCasesCount'
    },
    {
      title: 'Created',
      dataIndex: 'createdAt',
      key: 'createdAt'
    },
    {
      title: 'Actions',
      key: 'actions',
      render: (_: any, record: any) => (
        <Space size="middle">
          <Button 
            type="link" 
            icon={<EyeOutlined />}
            onClick={() => console.log('View story:', record.id)}
          >
            View
          </Button>
          {hasAnyRole(['qa_engineer', 'project_manager', 'tenant_admin', 'super_admin']) && (
            <>
              <Button 
                type="link" 
                icon={<EditOutlined />}
                onClick={() => console.log('Edit story:', record.id)}
              >
                Edit
              </Button>
              <Button 
                type="link" 
                icon={<RobotOutlined />}
                onClick={() => console.log('Generate test cases for story:', record.id)}
              >
                Generate Tests
              </Button>
            </>
          )}
        </Space>
      )
    }
  ];

  return (
    <PageContainer
      title="User Stories"
      subTitle="Create and manage user stories for your projects"
      extra={[
        <Select
          key="project-filter"
          placeholder="Filter by project"
          style={{ width: 200, marginRight: 16 }}
          allowClear
        >
          <Option value="1">E-commerce Platform</Option>
          <Option value="2">Mobile App</Option>
        </Select>,
        hasAnyRole(['qa_engineer', 'project_manager', 'tenant_admin', 'super_admin']) && (
          <Button 
            key="create" 
            type="primary" 
            icon={<PlusOutlined />}
            onClick={() => console.log('Create new story')}
          >
            New Story
          </Button>
        )
      ].filter(Boolean)}
    >
      <Card>
        <Table
          columns={columns}
          dataSource={mockStories}
          rowKey="id"
          pagination={{
            pageSize: 10,
            showSizeChanger: true,
            showQuickJumper: true,
            showTotal: (total, range) => 
              `${range[0]}-${range[1]} of ${total} stories`
          }}
        />
      </Card>
    </PageContainer>
  );
};

export default StoriesListPage;