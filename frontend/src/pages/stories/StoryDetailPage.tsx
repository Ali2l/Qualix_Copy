import React from 'react';
import { PageContainer } from '@ant-design/pro-components';
import { Card, Descriptions, Button, Space, Tabs, List, Tag } from 'antd';
import { EditOutlined, RobotOutlined } from '@ant-design/icons';
import { useAuth } from '../../contexts/AuthContext';

const { TabPane } = Tabs;

const StoryDetailPage: React.FC = () => {
  const { hasAnyRole } = useAuth();

  // Mock story data
  const story = {
    id: '1',
    title: 'User Registration',
    description: 'As a new user, I want to create an account so that I can access the platform and start using its features.',
    projectId: '1',
    projectName: 'E-commerce Platform',
    status: 'ready',
    priority: 'high',
    acceptanceCriteria: [
      'User can enter email address and password',
      'System validates email format',
      'System enforces password strength requirements',
      'User receives confirmation email',
      'Account is activated after email confirmation'
    ],
    testCasesCount: 8,
    createdAt: '2024-01-16',
    updatedAt: '2024-01-20'
  };

  const mockTestCases = [
    {
      id: '1',
      title: 'Valid user registration with strong password',
      status: 'approved',
      priority: 'high'
    },
    {
      id: '2',
      title: 'Registration with invalid email format',
      status: 'pending',
      priority: 'medium'
    },
    {
      id: '3',
      title: 'Registration with weak password',
      status: 'approved',
      priority: 'high'
    }
  ];

  return (
    <PageContainer
      title={story.title}
      subTitle={`${story.projectName} • Story #${story.id}`}
      onBack={() => console.log('Navigate back to stories list')}
      extra={
        hasAnyRole(['qa_engineer', 'project_manager', 'tenant_admin', 'super_admin']) ? [
          <Button 
            key="generate" 
            icon={<RobotOutlined />}
            onClick={() => console.log('Generate test cases')}
          >
            Generate Test Cases
          </Button>,
          <Button 
            key="edit" 
            type="primary" 
            icon={<EditOutlined />}
            onClick={() => console.log('Edit story')}
          >
            Edit Story
          </Button>
        ] : []
      }
    >
      <Space direction="vertical" size="large" style={{ width: '100%' }}>
        <Card title="Story Details">
          <Descriptions column={2} bordered>
            <Descriptions.Item label="Story ID">{story.id}</Descriptions.Item>
            <Descriptions.Item label="Project">{story.projectName}</Descriptions.Item>
            <Descriptions.Item label="Status">
              <Tag color="green">{story.status.toUpperCase()}</Tag>
            </Descriptions.Item>
            <Descriptions.Item label="Priority">
              <Tag color="red">{story.priority.toUpperCase()}</Tag>
            </Descriptions.Item>
            <Descriptions.Item label="Created Date">{story.createdAt}</Descriptions.Item>
            <Descriptions.Item label="Last Updated">{story.updatedAt}</Descriptions.Item>
            <Descriptions.Item label="Description" span={2}>
              {story.description}
            </Descriptions.Item>
          </Descriptions>
        </Card>

        <Card>
          <Tabs defaultActiveKey="criteria">
            <TabPane tab="Acceptance Criteria" key="criteria">
              <List
                dataSource={story.acceptanceCriteria}
                renderItem={(item, index) => (
                  <List.Item>
                    <List.Item.Meta
                      title={`Criterion ${index + 1}`}
                      description={item}
                    />
                  </List.Item>
                )}
              />
            </TabPane>
            
            <TabPane tab={`Test Cases (${story.testCasesCount})`} key="testcases">
              <List
                dataSource={mockTestCases}
                renderItem={(item) => (
                  <List.Item
                    actions={[
                      <Button type="link" onClick={() => console.log('View test case:', item.id)}>
                        View
                      </Button>
                    ]}
                  >
                    <List.Item.Meta
                      title={item.title}
                      description={
                        <Space>
                          <Tag color={item.status === 'approved' ? 'green' : 'orange'}>
                            {item.status.toUpperCase()}
                          </Tag>
                          <Tag color={item.priority === 'high' ? 'red' : 'blue'}>
                            {item.priority.toUpperCase()}
                          </Tag>
                        </Space>
                      }
                    />
                  </List.Item>
                )}
              />
            </TabPane>
          </Tabs>
        </Card>
      </Space>
    </PageContainer>
  );
};

export default StoryDetailPage;