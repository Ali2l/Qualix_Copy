import React, { useState, useEffect } from 'react';
import { Button, Card, List, message, Spin, Typography, Space, Input, Form } from 'antd';
import { projectsService, Project } from '../../services/projects';
import { userStoriesService, UserStory as BackendUserStory } from '../../services/userStories';
import { testCasesService, TestCase } from '../../services/testcases';

const { Title, Text } = Typography;

const ApiTestPage: React.FC = () => {
  const [loading, setLoading] = useState(false);
  const [projects, setProjects] = useState<Project[]>([]);
  const [userStories, setUserStories] = useState<BackendUserStory[]>([]);
  const [testCases, setTestCases] = useState<TestCase[]>([]);
  const [form] = Form.useForm();

  // Test fetching projects
  const testGetProjects = async () => {
    setLoading(true);
    try {
      const response = await projectsService.getProjects();
      setProjects(response.data);
      message.success(`Loaded ${response.data.length} projects`);
    } catch (error: any) {
      message.error(`Failed to load projects: ${error.message}`);
      console.error('Projects error:', error);
    } finally {
      setLoading(false);
    }
  };

  // Test fetching user stories (requires a project_id)
  const testGetUserStories = async () => {
    setLoading(true);
    try {
      let projectId: string | undefined = projects[0]?.id;
      if (!projectId) {
        const projRes = await projectsService.getProjects({ limit: 1 });
        projectId = projRes.data[0]?.id;
      }

      if (!projectId) {
        message.info('No projects found. Create a project first to fetch user stories.');
        setUserStories([]);
        return;
      }

      const response = await userStoriesService.getUserStories({ project_id: projectId, limit: 20 });
      setUserStories(response.data);
      message.success(`Loaded ${response.data.length} user stories`);
    } catch (error: any) {
      message.error(`Failed to load user stories: ${error.message}`);
      console.error('User stories error:', error);
    } finally {
      setLoading(false);
    }
  };

  // Test fetching test cases
  const testGetTestCases = async () => {
    setLoading(true);
    try {
      const response = await testCasesService.getTestCases();
      setTestCases(response.data.testCases);
      message.success(`Loaded ${response.data.testCases.length} test cases`);
    } catch (error: any) {
      message.error(`Failed to load test cases: ${error.message}`);
      console.error('Test cases error:', error);
    } finally {
      setLoading(false);
    }
  };

  // Test creating a project
  const testCreateProject = async (values: any) => {
    setLoading(true);
    try {
      const response = await projectsService.createProject({
        name: values.name,
        description: values.description,
        status: 'active',
        priority: 'medium'
      });
      message.success(`Created project: ${response.data.name}`);
      form.resetFields();
      // Refresh projects list
      await testGetProjects();
    } catch (error: any) {
      message.error(`Failed to create project: ${error.message}`);
      console.error('Create project error:', error);
    } finally {
      setLoading(false);
    }
  };

  // Load initial data
  useEffect(() => {
    testGetProjects();
    testGetUserStories();
    testGetTestCases();
  }, []);

  return (
    <div style={{ padding: '24px', maxWidth: '1200px', margin: '0 auto' }}>
      <Title level={2}>API Integration Test Page</Title>
      <Text type="secondary">
        This page tests the integration between frontend services and backend API endpoints.
      </Text>

      <div style={{ marginTop: '24px' }}>
        <Space direction="vertical" size="large" style={{ width: '100%' }}>
          {/* API Test Buttons */}
          <Card title="API Test Actions">
            <Space wrap>
              <Button type="primary" onClick={testGetProjects} loading={loading}>
                Test Get Projects
              </Button>
              <Button type="primary" onClick={testGetUserStories} loading={loading}>
                Test Get User Stories
              </Button>
              <Button type="primary" onClick={testGetTestCases} loading={loading}>
                Test Get Test Cases
              </Button>
            </Space>
          </Card>

          {/* Create Project Form */}
          <Card title="Test Create Project">
            <Form
              form={form}
              layout="inline"
              onFinish={testCreateProject}
              style={{ marginBottom: '16px' }}
            >
              <Form.Item
                name="name"
                rules={[{ required: true, message: 'Please enter project name' }]}
              >
                <Input placeholder="Project Name" />
              </Form.Item>
              <Form.Item name="description">
                <Input placeholder="Project Description" />
              </Form.Item>
              <Form.Item>
                <Button type="primary" htmlType="submit" loading={loading}>
                  Create Project
                </Button>
              </Form.Item>
            </Form>
          </Card>

          {/* Projects List */}
          <Card title={`Projects (${projects.length})`}>
            {loading ? (
              <Spin />
            ) : (
              <List
                dataSource={projects}
                renderItem={(project) => (
                  <List.Item>
                    <List.Item.Meta
                      title={project.name}
                      description={
                        <div>
                          <Text>{project.description}</Text>
                          <br />
                          <Text type="secondary">Status: {project.status} | ID: {project.id}</Text>
                        </div>
                      }
                    />
                  </List.Item>
                )}
              />
            )}
          </Card>

          {/* User Stories List */}
          <Card title={`User Stories (${userStories.length})`}>
            {loading ? (
              <Spin />
            ) : (
              <List
                dataSource={userStories.slice(0, 5)} // Show first 5
                renderItem={(story) => (
                  <List.Item>
                    <List.Item.Meta
                      title={story.title}
                      description={
                        <div>
                          <Text>{story.description}</Text>
                          <br />
                          <Text type="secondary">Project: {story.project_id} | ID: {story.id}</Text>
                        </div>
                      }
                    />
                  </List.Item>
                )}
              />
            )}
          </Card>

          {/* Test Cases List */}
          <Card title={`Test Cases (${testCases.length})`}>
            {loading ? (
              <Spin />
            ) : (
              <List
                dataSource={testCases.slice(0, 5)} // Show first 5
                renderItem={(testCase) => (
                  <List.Item>
                    <List.Item.Meta
                      title={testCase.title}
                      description={
                        <div>
                          <Text>{testCase.description}</Text>
                          <br />
                          <Text type="secondary">Story: {testCase.userStoryId} | ID: {testCase.id}</Text>
                        </div>
                      }
                    />
                  </List.Item>
                )}
              />
            )}
          </Card>
        </Space>
      </div>
    </div>
  );
};

export default ApiTestPage;