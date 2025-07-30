import React from 'react';
import { PageContainer } from '@ant-design/pro-components';
import { Card, Descriptions, Button, Space, Tabs, Statistic, Row, Col } from 'antd';
import { ArrowLeftOutlined, EditOutlined } from '@ant-design/icons';
import { useAuth } from '../../contexts/AuthContext';

const { TabPane } = Tabs;

const ProjectDetailPage: React.FC = () => {
  const { hasAnyRole } = useAuth();

  // Mock project data
  const project = {
    id: '1',
    name: 'E-commerce Platform',
    description: 'Comprehensive testing suite for the main e-commerce application including user authentication, product catalog, shopping cart, and payment processing.',
    status: 'active',
    createdAt: '2024-01-15',
    updatedAt: '2024-01-25',
    storiesCount: 12,
    testCasesCount: 45,
    completedTestCases: 32
  };

  return (
    <PageContainer
      title={project.name}
      subTitle={project.description}
      onBack={() => console.log('Navigate back to projects list')}
      extra={
        hasAnyRole(['project_manager', 'tenant_admin', 'super_admin']) ? [
          <Button 
            key="edit" 
            type="primary" 
            icon={<EditOutlined />}
            onClick={() => console.log('Edit project')}
          >
            Edit Project
          </Button>
        ] : []
      }
    >
      <Row gutter={[16, 16]}>
        <Col span={24}>
          <Card title="Project Overview">
            <Row gutter={16}>
              <Col span={6}>
                <Statistic 
                  title="User Stories" 
                  value={project.storiesCount} 
                  valueStyle={{ color: '#1890ff' }}
                />
              </Col>
              <Col span={6}>
                <Statistic 
                  title="Total Test Cases" 
                  value={project.testCasesCount} 
                  valueStyle={{ color: '#52c41a' }}
                />
              </Col>
              <Col span={6}>
                <Statistic 
                  title="Completed" 
                  value={project.completedTestCases} 
                  valueStyle={{ color: '#722ed1' }}
                />
              </Col>
              <Col span={6}>
                <Statistic 
                  title="Progress" 
                  value={Math.round((project.completedTestCases / project.testCasesCount) * 100)} 
                  suffix="%" 
                  valueStyle={{ color: '#fa8c16' }}
                />
              </Col>
            </Row>
          </Card>
        </Col>
        
        <Col span={24}>
          <Card>
            <Tabs defaultActiveKey="details">
              <TabPane tab="Project Details" key="details">
                <Descriptions column={2} bordered>
                  <Descriptions.Item label="Project ID">{project.id}</Descriptions.Item>
                  <Descriptions.Item label="Status">{project.status}</Descriptions.Item>
                  <Descriptions.Item label="Created Date">{project.createdAt}</Descriptions.Item>
                  <Descriptions.Item label="Last Updated">{project.updatedAt}</Descriptions.Item>
                  <Descriptions.Item label="Description" span={2}>
                    {project.description}
                  </Descriptions.Item>
                </Descriptions>
              </TabPane>
              
              <TabPane tab="User Stories" key="stories">
                <div style={{ padding: '20px 0' }}>
                  <p>User stories for this project will be displayed here.</p>
                  <p><em>This section will be implemented when the user stories feature is developed.</em></p>
                </div>
              </TabPane>
              
              <TabPane tab="Test Cases" key="testcases">
                <div style={{ padding: '20px 0' }}>
                  <p>Test cases for this project will be displayed here.</p>
                  <p><em>This section will be implemented when the test cases feature is developed.</em></p>
                </div>
              </TabPane>
            </Tabs>
          </Card>
        </Col>
      </Row>
    </PageContainer>
  );
};

export default ProjectDetailPage;