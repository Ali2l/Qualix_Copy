import React, { useState, useEffect } from 'react';
import { PageContainer } from '@ant-design/pro-components';
import { 
  Card, 
  Button, 
  Typography, 
  Space, 
  Row, 
  Col,
  message,
  Spin,
  Badge,
  Divider,
  Empty,
  Modal,
  Input,
  Form,
  Collapse,
  Tag
} from 'antd';
import { 
  CheckOutlined,
  CloseOutlined,
  EditOutlined,
  ExportOutlined,
  CheckCircleOutlined,
  SaveOutlined,
  UndoOutlined,
  FileTextOutlined
} from '@ant-design/icons';
import { useSearchParams, useNavigate, useLocation } from 'react-router-dom';
import { generationJobsService } from '../../services/generationJobs';
import { userStoriesService } from '../../services/userStories';

const { Text, Paragraph, Title } = Typography;
const { TextArea } = Input;
const { Panel } = Collapse;

interface GeneratedTestCase {
  id: string;
  storyId: string;
  title: string;
  steps: string[];
  expected: string;
  approved: boolean;
  jobId: string;
  priority: string;
  type: string;
  createdAt: string;
}

interface UserStory {
  id: string;
  title: string;
  description: string;
  status: string;
  sprint: string;
  release: string;
  priority: string;
}

interface TestCaseWithStory extends GeneratedTestCase {
  userStory?: UserStory;
  isEdited?: boolean;
}

const GeneratedTestCasesPage: React.FC = () => {
  const navigate = useNavigate();
  const location = useLocation();
  const [searchParams] = useSearchParams();
  const [form] = Form.useForm();
  
  const [loading, setLoading] = useState(true);
  const [testCases, setTestCases] = useState<TestCaseWithStory[]>([]);
  const [userStories, setUserStories] = useState<UserStory[]>([]);
  const [editingTestCase, setEditingTestCase] = useState<string | null>(null);
  const [processingActions, setProcessingActions] = useState<Set<string>>(new Set());
  const [jobInfo, setJobInfo] = useState<any>(null);
  
  // Get parameters from URL and navigation state
  const jobId = searchParams.get('job_id');
  const tenantSlug = searchParams.get('tenant');
  const isExisting = searchParams.get('existing') === 'true';
  const navigationState = location.state as any;

  // Load test cases and user stories
  useEffect(() => {
    const loadData = async () => {
      if (!jobId && !isExisting) {
        message.error('No generation job specified');
        navigate('/generate-testcases');
        return;
      }

      setLoading(true);
      try {
        if (isExisting && navigationState?.existingTestCases) {
          // Use test cases passed from generate page navigation state
          setTestCases(navigationState.existingTestCases);
          setJobInfo(navigationState.jobInfo);
          message.info(`Displaying existing test cases for ${navigationState.storyIds?.length || 1} stories`);
        } else if (jobId) {
          // Load job info
          const job = await generationJobsService.getJobStatus(
            jobId,
            tenantSlug ? { tenantSlug } : undefined
          );
          setJobInfo(job);

          // Load generated test cases
          const testCasesResponse = await generationJobsService.getJobTestCases(
            jobId,
            tenantSlug ? { tenantSlug } : undefined
          );
          
          const generatedTestCases = Array.isArray(testCasesResponse) ? testCasesResponse : (testCasesResponse as any)?.testCases || [];

          // Get unique story IDs and load user stories
          const storyIdsFromJob: string[] = Array.from(new Set(generatedTestCases.map((tc: any) => String(tc.storyId))));
          const storiesPromises = storyIdsFromJob.map((id: string) => 
            userStoriesService.getUserStories(
              { project_id: 'temp', search: id, limit: 1 },
              tenantSlug ? { tenantSlug } : undefined
            )
          );
          const storiesResponses = await Promise.all(storiesPromises);
          const stories = storiesResponses.map(response => response.data?.[0]).filter(Boolean);
          setUserStories(stories);

          // Map test cases with user story info
          const allTestCases: TestCaseWithStory[] = generatedTestCases.map((tc: any) => {
            const userStory = stories.find(s => s.id === tc.storyId);
            return {
              ...tc,
              userStory,
              isEdited: false
            };
          });

          setTestCases(allTestCases);
        }
      } catch (error) {
        console.error('Error loading test cases:', error);
        message.error('Failed to load generated test cases');
      } finally {
        setLoading(false);
      }
    };

    loadData();
  }, [navigate, jobId, tenantSlug]);

  // Handle test case approval
  const handleApprove = async (testCaseId: string) => {
    setProcessingActions(prev => new Set(prev).add(testCaseId));
    try {
      await generationJobsService.updateTestCaseApproval(
        testCaseId,
        true,
        tenantSlug ? { tenantSlug } : undefined
      );
      setTestCases(prev => prev.map(tc => 
        tc.id === testCaseId ? { ...tc, approved: true } : tc
      ));
      message.success('Test case approved');
    } catch (error) {
      message.error('Failed to approve test case');
    } finally {
      setProcessingActions(prev => {
        const newSet = new Set(prev);
        newSet.delete(testCaseId);
        return newSet;
      });
    }
  };

  // Handle test case rejection
  const handleReject = async (testCaseId: string) => {
    setProcessingActions(prev => new Set(prev).add(testCaseId));
    try {
      await generationJobsService.updateTestCaseApproval(
        testCaseId,
        false,
        tenantSlug ? { tenantSlug } : undefined
      );
      setTestCases(prev => prev.map(tc => 
        tc.id === testCaseId ? { ...tc, approved: false } : tc
      ));
      message.success('Test case rejected');
    } catch (error) {
      message.error('Failed to reject test case');
    } finally {
      setProcessingActions(prev => {
        const newSet = new Set(prev);
        newSet.delete(testCaseId);
        return newSet;
      });
    }
  };

  // Handle edit mode toggle
  const handleEdit = (testCaseId: string) => {
    const testCase = testCases.find(tc => tc.id === testCaseId);
    if (testCase) {
      form.setFieldsValue({
        title: testCase.title,
        description: testCase.title, // Use title as description for now
        steps: testCase.steps.join('\n'),
        expectedResult: testCase.expected
      });
      setEditingTestCase(testCaseId);
    }
  };

  // Handle save edit
  const handleSaveEdit = async () => {
    if (!editingTestCase) return;

    try {
      const values = await form.validateFields();
      
      // Validate that fields are not empty
      if (!values.title?.trim() || !values.steps?.trim() || !values.expectedResult?.trim()) {
        message.error('All fields must be filled');
        return;
      }
      
      const steps = values.steps.split('\n').filter((step: string) => step.trim());
      
      // Update test case in backend with edited flag
      await generationJobsService.updateTestCase(
        editingTestCase,
        {
          title: values.title,
          steps,
          expected: values.expectedResult,
          edited: true
        },
        tenantSlug ? { tenantSlug } : undefined
      );

      setTestCases(prev => prev.map(tc => 
        tc.id === editingTestCase ? {
          ...tc,
          title: values.title,
          steps,
          expected: values.expectedResult,
          isEdited: true
        } : tc
      ));

      setEditingTestCase(null);
      message.success('Test case updated and marked as edited');
    } catch (error) {
      console.error('Failed to update test case:', error);
      message.error('Failed to update test case');
    }
  };

  // Handle cancel edit
  const handleCancelEdit = () => {
    setEditingTestCase(null);
    form.resetFields();
  };

  // Handle approve all - directly approve without modal
  const handleApproveAll = async () => {
    const unapprovedTestCases = testCases.filter(tc => !tc.approved);
    
    if (unapprovedTestCases.length === 0) {
      message.info('All test cases are already approved');
      return;
    }

    try {
      const testCaseIds = unapprovedTestCases.map(tc => tc.id);
      console.log('Approving test case IDs:', testCaseIds);
      
      // Show loading message
      const hide = message.loading(`Approving ${unapprovedTestCases.length} test cases...`, 0);
      
      const result = await generationJobsService.bulkUpdateTestCaseApproval(
        testCaseIds,
        true,
        tenantSlug ? { tenantSlug } : undefined
      );
      
      hide();
      console.log('Bulk approval result:', result);
      
      // Update UI to show all as approved
      setTestCases(prev => prev.map(tc => ({ ...tc, approved: true })));
      message.success(`Successfully approved ${unapprovedTestCases.length} test cases`);
    } catch (error) {
      console.error('Approve all error:', error);
      message.error('Failed to approve all test cases. Please try again.');
    }
  };

  // Handle push to GitLab
  const handlePushToGitLab = () => {
    const approvedTestCases = testCases.filter(tc => tc.approved);
    if (approvedTestCases.length === 0) {
      message.warning('No approved test cases to push to GitLab');
      return;
    }

    Modal.confirm({
      title: 'Push to GitLab',
      content: `Push ${approvedTestCases.length} approved test cases to GitLab?`,
      onOk: () => {
        // Placeholder for GitLab integration
        message.success(`${approvedTestCases.length} test cases pushed to GitLab`);
      }
    });
  };

  // Get status badge
  const getStatusBadge = (approved: boolean) => {
    if (approved) {
      return <Badge status="success" text="Approved" />;
    } else {
      return <Badge status="warning" text="Not Approved" />;
    }
  };

  // Get edit status badge
  const getEditStatusBadge = (isEdited: boolean) => {
    return isEdited ? 
      <Badge status="processing" text="Edited" /> : 
      <Badge status="default" text="Not Edited" />;
  };

  // Render single test case card
  const renderTestCaseCard = (testCase: TestCaseWithStory) => {
    const isEditing = editingTestCase === testCase.id;
    const isProcessing = processingActions.has(testCase.id);

    return (
      <Card
        key={testCase.id}
        size="small"
        title={
          <Space>
            <Text strong>{isEditing ? 'Editing:' : ''} {testCase.title}</Text>
          </Space>
        }
        extra={
          <Space>
            {getStatusBadge(testCase.approved)}
            <Tag color={testCase.priority === 'high' ? 'red' : testCase.priority === 'medium' ? 'orange' : 'blue'}>
              {testCase.priority}
            </Tag>
            <Tag color="purple">{testCase.type}</Tag>
            {getEditStatusBadge(testCase.isEdited || false)}
          </Space>
        }
        actions={
          isEditing ? [
            <Button
              key="save"
              type="primary"
              size="small"
              icon={<SaveOutlined />}
              onClick={handleSaveEdit}
            >
              Save
            </Button>,
            <Button
              key="cancel"
              size="small"
              icon={<UndoOutlined />}
              onClick={handleCancelEdit}
            >
              Cancel
            </Button>
          ] : [
            <Button
              key="edit"
              size="small"
              icon={<EditOutlined />}
              onClick={() => handleEdit(testCase.id)}
            >
              Edit
            </Button>,
            <Button
              key="approve"
              type="primary"
              size="small"
              icon={<CheckOutlined />}
              loading={isProcessing}
              disabled={testCase.approved}
              onClick={() => handleApprove(testCase.id)}
            >
              Approve
            </Button>,
            <Button
              key="reject"
              danger
              size="small"
              icon={<CloseOutlined />}
              loading={isProcessing}
              disabled={!testCase.approved && testCase.approved !== undefined}
              onClick={() => handleReject(testCase.id)}
            >
              Reject
            </Button>
          ]
        }
        style={{ marginBottom: 16 }}
      >
        {isEditing ? (
          <Form form={form} layout="vertical">
            <Form.Item
              name="title"
              label="Title"
              rules={[{ required: true, message: 'Please enter title' }]}
            >
              <Input />
            </Form.Item>
            <Form.Item
              name="description"
              label="Description"
              rules={[{ required: true, message: 'Please enter description' }]}
            >
              <TextArea rows={3} />
            </Form.Item>
            <Form.Item
              name="steps"
              label="Steps (one per line)"
              rules={[{ required: true, message: 'Please enter steps' }]}
            >
              <TextArea rows={4} />
            </Form.Item>
            <Form.Item
              name="expectedResult"
              label="Expected Result"
              rules={[{ required: true, message: 'Please enter expected result' }]}
            >
              <TextArea rows={2} />
            </Form.Item>
          </Form>
        ) : (
          <Space direction="vertical" size="small" style={{ width: '100%' }}>
            <div>
              <Text strong>Test Case:</Text>
              <Paragraph style={{ marginBottom: 8 }}>{testCase.title}</Paragraph>
            </div>
            
            <div>
              <Text strong>Steps:</Text>
              <ol style={{ marginTop: 4, paddingLeft: 20 }}>
                {testCase.steps.map((step, index) => (
                  <li key={index} style={{ marginBottom: 4 }}>
                    <Text>{step}</Text>
                  </li>
                ))}
              </ol>
            </div>
            
            <div>
              <Text strong>Expected Result:</Text>
              <Paragraph style={{ marginBottom: 0 }}>{testCase.expected}</Paragraph>
            </div>
          </Space>
        )}
      </Card>
    );
  };

  // Group test cases by user story
  const groupedTestCases = userStories.map(story => ({
    story,
    testCases: testCases.filter(tc => tc.storyId === story.id)
  }));

  if (loading) {
    return (
      <PageContainer title="Generated Test Cases">
        <Spin size="large" style={{ display: 'block', textAlign: 'center', marginTop: 100 }} />
      </PageContainer>
    );
  }

  if (testCases.length === 0) {
    return (
      <PageContainer title="Generated Test Cases">
        <Card>
          <Empty
            description="No test cases found"
            image={Empty.PRESENTED_IMAGE_SIMPLE}
          >
            <Button type="primary" onClick={() => navigate('/generate-testcases')}>
              Go Back to Generate
            </Button>
          </Empty>
        </Card>
      </PageContainer>
    );
  }

  return (
    <PageContainer
      title="Generated Test Cases"
      subTitle={
        <Space>
          <span>{`${testCases.length} test cases from ${userStories.length} user ${userStories.length === 1 ? 'story' : 'stories'}`}</span>
          {jobInfo && jobInfo.modelName && (
            <Tag color="green">
              Model: {jobInfo.modelName}
            </Tag>
          )}
        </Space>
      }
      extra={[
        <Button
          key="approve-all"
          type="primary"
          icon={<CheckCircleOutlined />}
          onClick={handleApproveAll}
        >
          Approve All
        </Button>,
        <Button
          key="push-gitlab"
          icon={<ExportOutlined />}
          onClick={handlePushToGitLab}
        >
          Push to GitLab
        </Button>
      ]}
    >
      {userStories.length > 1 ? (
        // Grouped view for multiple stories
        <Collapse defaultActiveKey={userStories.map(s => s.id)}>
          {groupedTestCases.map(({ story, testCases: storyTestCases }) => (
            <Panel
              key={story.id}
              header={
                <Space>
                  <FileTextOutlined />
                  <Text strong>{story.title}</Text>
                  <Tag color="blue">{storyTestCases.length} test cases</Tag>
                  <Tag color={storyTestCases.filter((tc: any) => tc.approved).length === storyTestCases.length ? 'green' : 'orange'}>
                    {storyTestCases.filter((tc: any) => tc.approved).length}/{storyTestCases.length} approved
                  </Tag>
                </Space>
              }
            >
              <Row gutter={[16, 16]}>
                {storyTestCases.map((testCase: any) => (
                  <Col xs={24} lg={12} key={testCase.id}>
                    {renderTestCaseCard(testCase)}
                  </Col>
                ))}
              </Row>
            </Panel>
          ))}
        </Collapse>
      ) : (
        // Single story view
        <div>
          {userStories.length > 0 && (
            <Card style={{ marginBottom: 24 }}>
              <Space direction="vertical" size="small">
                <Title level={4}>{userStories[0].title}</Title>
                <Text type="secondary">{userStories[0].description}</Text>
                <Space>
                  <Text strong>Sprint:</Text> <Text>{userStories[0].sprint || 'N/A'}</Text>
                  <Divider type="vertical" />
                  <Text strong>Release:</Text> <Text>{userStories[0].release || 'N/A'}</Text>
                  <Divider type="vertical" />
                  <Text strong>Priority:</Text> <Text>{userStories[0].priority || 'N/A'}</Text>
                </Space>
              </Space>
            </Card>
          )}
          
          <Row gutter={[16, 16]}>
            {testCases.map((testCase: any) => (
              <Col xs={24} lg={12} key={testCase.id}>
                {renderTestCaseCard(testCase)}
              </Col>
            ))}
          </Row>
        </div>
      )}
    </PageContainer>
  );
};

export default GeneratedTestCasesPage;