import React, { useState } from 'react';
import { PageContainer } from '@ant-design/pro-components';
import { Card, Button, Space, List, Tag, Modal, Form, Input, Rate } from 'antd';
import { CheckOutlined, CloseOutlined, CommentOutlined } from '@ant-design/icons';
import { useAuth } from '../../contexts/AuthContext';

const { TextArea } = Input;

// Mock data for batch review
const mockPendingTestCases = [
  {
    id: '1',
    title: 'Valid user registration with strong password',
    storyTitle: 'User Registration',
    priority: 'high',
    steps: 5,
    estimatedTime: '5 minutes'
  },
  {
    id: '2',
    title: 'Registration with invalid email format',
    storyTitle: 'User Registration',
    priority: 'medium',
    steps: 4,
    estimatedTime: '3 minutes'
  },
  {
    id: '3',
    title: 'Registration with weak password',
    storyTitle: 'User Registration',
    priority: 'high',
    steps: 4,
    estimatedTime: '4 minutes'
  }
];

const TestCaseReviewPage: React.FC = () => {
  const { hasAnyRole } = useAuth();
  const [selectedTestCases, setSelectedTestCases] = useState<string[]>([]);
  const [reviewModalVisible, setReviewModalVisible] = useState(false);
  const [reviewAction, setReviewAction] = useState<'approve' | 'reject'>('approve');
  const [form] = Form.useForm();

  const handleBulkAction = (action: 'approve' | 'reject') => {
    if (selectedTestCases.length === 0) {
      Modal.warning({
        title: 'No Test Cases Selected',
        content: 'Please select at least one test case to perform this action.'
      });
      return;
    }
    
    setReviewAction(action);
    setReviewModalVisible(true);
  };

  const handleReviewSubmit = (values: any) => {
    console.log(`${reviewAction} test cases:`, selectedTestCases, 'with feedback:', values);
    setReviewModalVisible(false);
    setSelectedTestCases([]);
    form.resetFields();
    // TODO: Implement bulk review logic
  };

  const handleSelectTestCase = (testCaseId: string, checked: boolean) => {
    if (checked) {
      setSelectedTestCases([...selectedTestCases, testCaseId]);
    } else {
      setSelectedTestCases(selectedTestCases.filter(id => id !== testCaseId));
    }
  };

  const handleSelectAll = () => {
    if (selectedTestCases.length === mockPendingTestCases.length) {
      setSelectedTestCases([]);
    } else {
      setSelectedTestCases(mockPendingTestCases.map(tc => tc.id));
    }
  };

  if (!hasAnyRole(['project_manager', 'tenant_admin', 'super_admin'])) {
    return (
      <PageContainer title="Access Denied">
        <Card>
          <p>You don't have permission to review test cases.</p>
        </Card>
      </PageContainer>
    );
  }

  return (
    <PageContainer
      title="Test Case Review"
      subTitle="Batch review and approve AI-generated test cases"
      extra={[
        <Button
          key="select-all"
          onClick={handleSelectAll}
        >
          {selectedTestCases.length === mockPendingTestCases.length ? 'Deselect All' : 'Select All'}
        </Button>,
        <Button
          key="bulk-approve"
          type="primary"
          icon={<CheckOutlined />}
          onClick={() => handleBulkAction('approve')}
          disabled={selectedTestCases.length === 0}
        >
          Approve Selected ({selectedTestCases.length})
        </Button>,
        <Button
          key="bulk-reject"
          danger
          icon={<CloseOutlined />}
          onClick={() => handleBulkAction('reject')}
          disabled={selectedTestCases.length === 0}
        >
          Reject Selected ({selectedTestCases.length})
        </Button>
      ]}
    >
      <Card title={`Pending Test Cases (${mockPendingTestCases.length})`}>
        <List
          dataSource={mockPendingTestCases}
          renderItem={(item) => (
            <List.Item
              key={item.id}
              actions={[
                <Button 
                  type="link" 
                  onClick={() => console.log('View details:', item.id)}
                >
                  View Details
                </Button>,
                <Button 
                  type="link" 
                  icon={<CheckOutlined />}
                  onClick={() => console.log('Quick approve:', item.id)}
                  style={{ color: 'green' }}
                >
                  Quick Approve
                </Button>,
                <Button 
                  type="link" 
                  icon={<CloseOutlined />}
                  onClick={() => console.log('Quick reject:', item.id)}
                  danger
                >
                  Quick Reject
                </Button>
              ]}
            >
              <List.Item.Meta
                avatar={
                  <input
                    type="checkbox"
                    checked={selectedTestCases.includes(item.id)}
                    onChange={(e) => handleSelectTestCase(item.id, e.target.checked)}
                    style={{ transform: 'scale(1.2)' }}
                  />
                }
                title={item.title}
                description={
                  <Space>
                    <span>Story: {item.storyTitle}</span>
                    <Tag color={item.priority === 'high' ? 'red' : 'orange'}>
                      {item.priority.toUpperCase()}
                    </Tag>
                    <span>{item.steps} steps</span>
                    <span>~{item.estimatedTime}</span>
                  </Space>
                }
              />
            </List.Item>
          )}
        />
      </Card>

      <Modal
        title={`${reviewAction === 'approve' ? 'Approve' : 'Reject'} Test Cases`}
        open={reviewModalVisible}
        onCancel={() => setReviewModalVisible(false)}
        footer={null}
      >
        <Form
          form={form}
          layout="vertical"
          onFinish={handleReviewSubmit}
        >
          <p>
            You are about to {reviewAction} {selectedTestCases.length} test case(s). 
            Please provide feedback for the review.
          </p>

          {reviewAction === 'approve' && (
            <Form.Item
              label="Quality Rating"
              name="rating"
              rules={[{ required: true, message: 'Please provide a quality rating' }]}
            >
              <Rate allowHalf />
            </Form.Item>
          )}

          <Form.Item
            label={reviewAction === 'approve' ? 'Approval Comments' : 'Rejection Reason'}
            name="comments"
            rules={[
              { required: reviewAction === 'reject', message: 'Please provide a reason for rejection' }
            ]}
          >
            <TextArea
              rows={4}
              placeholder={
                reviewAction === 'approve' 
                  ? 'Optional: Add any comments about the approved test cases'
                  : 'Required: Explain why these test cases are being rejected'
              }
            />
          </Form.Item>

          <Form.Item>
            <Space>
              <Button 
                type="primary" 
                htmlType="submit"
                icon={reviewAction === 'approve' ? <CheckOutlined /> : <CloseOutlined />}
              >
                {reviewAction === 'approve' ? 'Approve' : 'Reject'} Test Cases
              </Button>
              <Button onClick={() => setReviewModalVisible(false)}>
                Cancel
              </Button>
            </Space>
          </Form.Item>
        </Form>
      </Modal>
    </PageContainer>
  );
};

export default TestCaseReviewPage;