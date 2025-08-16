import React, { useState, useEffect, useMemo } from 'react';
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
import { useSearchParams, useNavigate } from 'react-router-dom';
import { testCasesService, TestCase } from '../../services/testcases';
import { userStoriesService, UserStory } from '../../services/userStories';

const { Text, Paragraph, Title } = Typography;
const { TextArea } = Input;
const { Panel } = Collapse;

interface TestCaseWithStory extends TestCase {
  userStory?: UserStory;
  isEdited?: boolean;
}

const GeneratedTestCasesPage: React.FC = () => {
  const navigate = useNavigate();
  const [searchParams] = useSearchParams();
  const [form] = Form.useForm();
  
  const [loading, setLoading] = useState(true);
  const [testCases, setTestCases] = useState<TestCaseWithStory[]>([]);
  const [userStories, setUserStories] = useState<UserStory[]>([]);
  const [editingTestCase, setEditingTestCase] = useState<string | null>(null);
  const [processingActions, setProcessingActions] = useState<Set<string>>(new Set());
  
  // Get parameters from URL
  const storyId = searchParams.get('story_id');
  const storyIdsParam = searchParams.get('story_ids') || '';
  const storyIds = useMemo(() => (
    storyIdsParam ? storyIdsParam.split(',').filter(Boolean) : []
  ), [storyIdsParam]);
  const isMultipleStories = storyIds.length > 0;
  const targetStoryIds = useMemo(
    () => (isMultipleStories ? storyIds : (storyId ? [storyId] : [])),
    [isMultipleStories, storyIds, storyId]
  );

  // Load test cases and user stories
  useEffect(() => {
    const loadData = async () => {
      if (targetStoryIds.length === 0) {
        message.error('No user story specified');
        navigate('/generate-testcases');
        return;
      }

      setLoading(true);
      try {
        // Load user stories
        const storiesPromises = targetStoryIds.map(id => userStoriesService.getUserStory(id));
        const stories = await Promise.all(storiesPromises);
        setUserStories(stories);

        // Load test cases for all stories
        const testCasesPromises = targetStoryIds.map(id => 
          testCasesService.getTestCasesByUserStory(id)
        );
        const testCasesResponses = await Promise.all(testCasesPromises);
        
        // Flatten and combine test cases with user story info
        const allTestCases: TestCaseWithStory[] = [];
        testCasesResponses.forEach((response, index) => {
          const storyTestCases = response.data.testCases.map(tc => ({
            ...tc,
            userStory: stories[index],
            isEdited: false
          }));
          allTestCases.push(...storyTestCases);
        });

        setTestCases(allTestCases);
      } catch (error) {
        console.error('Error loading test cases:', error);
        message.error('Failed to load test cases');
      } finally {
        setLoading(false);
      }
    };

    loadData();
  }, [navigate, targetStoryIds]);

  // Handle test case approval
  const handleApprove = async (testCaseId: string) => {
    setProcessingActions(prev => new Set(prev).add(testCaseId));
    try {
      await testCasesService.updateTestCaseStatus(testCaseId, 'approved');
      setTestCases(prev => prev.map(tc => 
        tc.id === testCaseId ? { ...tc, status: 'approved' } : tc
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
      await testCasesService.updateTestCaseStatus(testCaseId, 'rejected');
      setTestCases(prev => prev.map(tc => 
        tc.id === testCaseId ? { ...tc, status: 'rejected' } : tc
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
        description: testCase.description,
        steps: testCase.steps.join('\n'),
        expectedResult: testCase.expectedResult
      });
      setEditingTestCase(testCaseId);
    }
  };

  // Handle save edit
  const handleSaveEdit = async () => {
    if (!editingTestCase) return;

    try {
      const values = await form.validateFields();
      const steps = values.steps.split('\n').filter((step: string) => step.trim());
      
      await testCasesService.updateTestCase(editingTestCase, {
        title: values.title,
        description: values.description,
        steps,
        expectedResult: values.expectedResult
      });

      setTestCases(prev => prev.map(tc => 
        tc.id === editingTestCase ? {
          ...tc,
          title: values.title,
          description: values.description,
          steps,
          expectedResult: values.expectedResult,
          isEdited: true
        } : tc
      ));

      setEditingTestCase(null);
      message.success('Test case updated');
    } catch (error) {
      message.error('Failed to update test case');
    }
  };

  // Handle cancel edit
  const handleCancelEdit = () => {
    setEditingTestCase(null);
    form.resetFields();
  };

  // Handle approve all
  const handleApproveAll = async () => {
    const unapprovedTestCases = testCases.filter(tc => tc.status !== 'approved');
    if (unapprovedTestCases.length === 0) {
      message.info('All test cases are already approved');
      return;
    }

    Modal.confirm({
      title: 'Approve All Test Cases',
      content: `Are you sure you want to approve all ${unapprovedTestCases.length} test cases?`,
      onOk: async () => {
        try {
          const testCaseIds = unapprovedTestCases.map(tc => tc.id);
          await testCasesService.bulkUpdateTestCases(testCaseIds, { status: 'approved' });
          
          setTestCases(prev => prev.map(tc => ({ ...tc, status: 'approved' })));
          message.success(`Approved ${unapprovedTestCases.length} test cases`);
        } catch (error) {
          message.error('Failed to approve all test cases');
        }
      }
    });
  };

  // Handle push to Zephyr (placeholder)
  const handlePushToZephyr = () => {
    const approvedTestCases = testCases.filter(tc => tc.status === 'approved');
    if (approvedTestCases.length === 0) {
      message.warning('No approved test cases to push to Zephyr');
      return;
    }

    Modal.confirm({
      title: 'Push to Zephyr',
      content: `Push ${approvedTestCases.length} approved test cases to Zephyr?`,
      onOk: () => {
        // Placeholder for Zephyr integration
        message.success(`${approvedTestCases.length} test cases pushed to Zephyr`);
      }
    });
  };

  // Get status badge
  const getStatusBadge = (status: string) => {
    switch (status) {
      case 'approved':
        return <Badge status="success" text="Approved" />;
      case 'rejected':
        return <Badge status="error" text="Rejected" />;
      default:
        return <Badge status="warning" text="Not Validated" />;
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
            {getStatusBadge(testCase.status)}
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
              disabled={testCase.status === 'approved'}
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
              disabled={testCase.status === 'rejected'}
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
              <Text strong>Description:</Text>
              <Paragraph style={{ marginBottom: 8 }}>{testCase.description}</Paragraph>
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
              <Paragraph style={{ marginBottom: 0 }}>{testCase.expectedResult}</Paragraph>
            </div>
          </Space>
        )}
      </Card>
    );
  };

  // Group test cases by user story
  const groupedTestCases = userStories.map(story => ({
    story,
    testCases: testCases.filter(tc => tc.userStoryId === story.id)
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
      subTitle={`${testCases.length} test cases from ${userStories.length} user ${userStories.length === 1 ? 'story' : 'stories'}`}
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
          key="push-zephyr"
          icon={<ExportOutlined />}
          onClick={handlePushToZephyr}
        >
          Push to Zephyr
        </Button>
      ]}
    >
      {isMultipleStories ? (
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
                  <Tag color={storyTestCases.filter(tc => tc.status === 'approved').length === storyTestCases.length ? 'green' : 'orange'}>
                    {storyTestCases.filter(tc => tc.status === 'approved').length}/{storyTestCases.length} approved
                  </Tag>
                </Space>
              }
            >
              <Row gutter={[16, 16]}>
                {storyTestCases.map(testCase => (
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
                  <Text strong>Sprint:</Text> <Text>{userStories[0].sprint}</Text>
                  <Divider type="vertical" />
                  <Text strong>Release:</Text> <Text>{userStories[0].release}</Text>
                </Space>
              </Space>
            </Card>
          )}
          
          <Row gutter={[16, 16]}>
            {testCases.map(testCase => (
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