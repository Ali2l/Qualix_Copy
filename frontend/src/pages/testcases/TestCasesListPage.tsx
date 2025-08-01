import React, { useState, useEffect } from 'react';
import { PageContainer } from '@ant-design/pro-components';
import { Card, Button, Table, Space, Tag, Select, Tooltip, Spin, Empty, message } from 'antd';
import { EyeOutlined, CheckOutlined, CloseOutlined, EditOutlined, SearchOutlined } from '@ant-design/icons';
import { useAuth } from '../../contexts/AuthContext';
import { projectsService } from '../../services/projects';
import { testCasesService } from '../../services/testcases';

const { Option } = Select;

// TypeScript interfaces
interface TestCase {
  id: string;
  title: string;
  description: string;
  storyId: string;
  storyTitle: string;
  projectName: string;
  status: string;
  priority: string;
  steps: string[];
  expectedResult: string;
  createdAt: string;
  generatedBy: string;
}

interface Project {
  id: string;
  name: string;
}

interface TestCasesFilter {
  project_id: string;
  status?: string;
}

const TestCasesListPage: React.FC = () => {
  const { hasAnyRole } = useAuth();
  
  // State management
  const [testCases, setTestCases] = useState<TestCase[]>([]);
  const [projects, setProjects] = useState<Project[]>([]);
  const [selectedProject, setSelectedProject] = useState<string>('');
  const [selectedStatus, setSelectedStatus] = useState<string>('');
  const [loading, setLoading] = useState(false);
  const [loadingProjects, setLoadingProjects] = useState(false);

  // Load projects on component mount
  useEffect(() => {
    const loadProjects = async () => {
      setLoadingProjects(true);
      try {
        const response = await projectsService.getProjects();
        setProjects(response.data || []);
      } catch (error) {
        console.error('Error loading projects:', error);
        message.error('Failed to load projects');
      } finally {
        setLoadingProjects(false);
      }
    };
    
    loadProjects();
  }, []);

  // Handle project selection
  const handleProjectChange = (value: string) => {
    setSelectedProject(value);
    if (value) {
      fetchTestCases(value, selectedStatus);
    } else {
      // Clear test cases if no project selected
      setTestCases([]);
    }
  };

  // Handle status filter
  const handleStatusChange = (value: string) => {
    setSelectedStatus(value);
    if (selectedProject) {
      fetchTestCases(selectedProject, value);
    }
  };

  // Fetch test cases with filters
  const fetchTestCases = async (projectId: string, status?: string) => {
    if (!projectId) return;
    
    setLoading(true);
    try {
      const filters: TestCasesFilter = {
        project_id: projectId
      };
      
      if (status) {
        filters.status = status;
      }
      
      const response = await testCasesService.getTestCases(filters);
      if (response.data && response.data.testCases) {
        // Map the API response to the component's TestCase interface
        const mappedTestCases = response.data.testCases.map((tc: any) => ({
          id: tc.id,
          title: tc.title,
          description: tc.description,
          storyId: tc.story_id || '',
          storyTitle: tc.story_title || '',
          projectName: tc.project_name || '',
          status: tc.status,
          priority: tc.priority,
          steps: tc.steps || [],
          expectedResult: tc.expected_result || '',
          createdAt: tc.created_at,
          generatedBy: tc.generated_by || 'AI'
        }));
        setTestCases(mappedTestCases);
      } else {
        setTestCases([]);
      }
    } catch (error) {
      console.error('Error fetching test cases:', error);
      message.error('Failed to fetch test cases');
      setTestCases([]);
    } finally {
      setLoading(false);
    }
  };

  const handleApprove = (testCaseId: string) => {
    console.log('Approve test case:', testCaseId);
    // TODO: Implement approval logic
  };

  const handleReject = (testCaseId: string) => {
    console.log('Reject test case:', testCaseId);
    // TODO: Implement rejection logic
  };

  const columns = [
    {
      title: 'Test Case Title',
      dataIndex: 'title',
      key: 'title',
      render: (text: string) => <strong>{text}</strong>
    },
    {
      title: 'User Story',
      dataIndex: 'storyTitle',
      key: 'storyTitle'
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
          'pending': 'orange',
          'approved': 'green',
          'rejected': 'red',
          'in-review': 'blue'
        };
        return (
          <Tag color={colors[status as keyof typeof colors]}>
            {status.toUpperCase()}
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
      title: 'Generated By',
      dataIndex: 'generatedBy',
      key: 'generatedBy',
      render: (text: string) => (
        <Tag color="purple">{text}</Tag>
      )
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
            onClick={() => console.log('View test case:', record.id)}
          >
            View
          </Button>
          {hasAnyRole(['project_manager', 'tenant_admin', 'super_admin']) && record.status === 'pending' && (
            <>
              <Tooltip title="Approve test case">
                <Button 
                  type="link" 
                  icon={<CheckOutlined />}
                  onClick={() => handleApprove(record.id)}
                  style={{ color: 'green' }}
                >
                  Approve
                </Button>
              </Tooltip>
              <Tooltip title="Reject test case">
                <Button 
                  type="link" 
                  icon={<CloseOutlined />}
                  onClick={() => handleReject(record.id)}
                  danger
                >
                  Reject
                </Button>
              </Tooltip>
            </>
          )}
          {hasAnyRole(['qa_engineer', 'project_manager', 'tenant_admin', 'super_admin']) && (
            <Button 
              type="link" 
              icon={<EditOutlined />}
              onClick={() => console.log('Edit test case:', record.id)}
            >
              Edit
            </Button>
          )}
        </Space>
      )
    }
  ];

  return (
    <PageContainer
      title="Test Cases"
      subTitle="Review and approve AI-generated test cases"
      extra={[
        <Select
          key="status-filter"
          placeholder="Filter by status"
          style={{ width: 150, marginRight: 16 }}
          allowClear
          onChange={handleStatusChange}
          value={selectedStatus}
          disabled={!selectedProject}
        >
          <Option value="pending">Pending</Option>
          <Option value="approved">Approved</Option>
          <Option value="rejected">Rejected</Option>
          <Option value="in-review">In Review</Option>
        </Select>,
        <Select
          key="project-filter"
          placeholder="Filter by project"
          style={{ width: 200 }}
          loading={loadingProjects}
          allowClear
          onChange={handleProjectChange}
          value={selectedProject}
        >
          {projects.map(project => (
            <Option key={project.id} value={project.id}>{project.name}</Option>
          ))}
        </Select>,
        <Button
          key="search-button"
          type="primary"
          icon={<SearchOutlined />}
          onClick={() => selectedProject && fetchTestCases(selectedProject, selectedStatus)}
          disabled={!selectedProject}
        >
          Search
        </Button>
      ]}
    >
      <Card>
        <Spin spinning={loading}>
          {selectedProject && testCases.length > 0 ? (
            <Table
              columns={columns}
              dataSource={testCases}
              rowKey="id"
              pagination={{
                pageSize: 10,
                showSizeChanger: true,
                showQuickJumper: true,
                showTotal: (total: number, range: number[]) => `${range[0]}-${range[1]} of ${total} test cases`,
              }}
            />
          ) : selectedProject ? (
            <Empty
              description="No test cases found for the selected project. Try changing your filters or selecting a different project."
              image={Empty.PRESENTED_IMAGE_SIMPLE}
            />
          ) : (
            <Empty
              description={
                <div style={{ textAlign: 'center' }}>
                  <div style={{ fontWeight: 'bold', marginBottom: '8px' }}>
                    Please select a project first
                  </div>
                  <div>
                    Test cases will be displayed after you select a project
                  </div>
                </div>
              }
              image={Empty.PRESENTED_IMAGE_SIMPLE}
            />
          )}
        </Spin>
      </Card>
    </PageContainer>
  );
};

export default TestCasesListPage;