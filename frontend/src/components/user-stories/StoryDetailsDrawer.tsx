import React from 'react';
import { Drawer, Space, Badge, Typography, Row, Col, Divider, Button, Tag } from 'antd';
import { EyeOutlined, ExperimentOutlined } from '@ant-design/icons';

const { Text, Paragraph, Title } = Typography;

export interface StoryDetailsDrawerProps {
  open: boolean;
  story: {
    id: string;
    title: string;
    description: string;
    status: 'todo' | 'in_progress' | 'done';
    priority: 'low' | 'medium' | 'high' | 'critical';
    sprint: string;
    release: string;
    projectId: string;
    testCasesCount?: number;
    createdAt?: string;
    acceptanceCriteria?: string[];
  } | null;
  onClose: () => void;
  onViewTestCases?: (storyId: string) => void;
  onGenerateTestCases?: (storyId: string) => void;
  canGenerate?: boolean;
  generating?: boolean;
}

const getStatusColor = (status: string) => {
  if (!status) return 'default';
  
  const statusLower = status.toLowerCase().trim();
  
  // Map various JIRA status values to colors
  if (statusLower.includes('done') || statusLower.includes('closed') || statusLower.includes('resolved') || statusLower.includes('complete')) {
    return 'green';
  }
  if (statusLower.includes('progress') || statusLower.includes('review') || statusLower.includes('testing') || statusLower.includes('development')) {
    return 'blue';
  }
  if (statusLower.includes('todo') || statusLower.includes('to do') || statusLower.includes('open') || statusLower.includes('new') || statusLower.includes('backlog')) {
    return 'orange';
  }
  if (statusLower.includes('blocked') || statusLower.includes('hold') || statusLower.includes('waiting')) {
    return 'red';
  }
  if (statusLower.includes('cancel') || statusLower.includes('reject') || statusLower.includes('invalid')) {
    return 'volcano';
  }
  
  // Default fallback - use a neutral color
  return 'geekblue';
};

const getPriorityColor = (priority: string) => {
  const colorMap: Record<string, string> = {
    low: 'blue',
    medium: 'orange',
    high: 'red',
    critical: 'purple',
  };
  return colorMap[priority] || 'default';
};

const StoryDetailsDrawer: React.FC<StoryDetailsDrawerProps> = ({
  open,
  story,
  onClose,
  onViewTestCases,
  onGenerateTestCases,
  canGenerate = false,
  generating = false,
}) => {
  return (
    <Drawer
      title={
        <Space>
          <Badge count={story?.id} style={{ backgroundColor: '#1890ff' }} />
          <span>User Story Details</span>
        </Space>
      }
      open={open}
      onClose={onClose}
      width={800}
      extra={
        <Space>
          <Button onClick={onClose}>Close</Button>
          {story && (
            <Button
              icon={<EyeOutlined />}
              onClick={() => story && onViewTestCases?.(story.id)}
            >
              View Test Cases
            </Button>
          )}
          {canGenerate && story && (
            <Button
              type="primary"
              icon={<ExperimentOutlined />}
              loading={generating}
              onClick={() => story && onGenerateTestCases?.(story.id)}
            >
              Generate with AI
            </Button>
          )}
        </Space>
      }
    >
      {story && (
        <Space direction="vertical" size="large" style={{ width: '100%' }}>
          {/* Status and Priority */}
          <div>
            <Space>
              <Tag color={getStatusColor(story.status)}>
                {story.status.toUpperCase()}
              </Tag>
              <Tag color={getPriorityColor(story.priority)}>
                {story.priority.toUpperCase()}
              </Tag>
            </Space>
            <Title level={4} style={{ marginTop: 8, marginBottom: 0 }}>
              {story.title}
            </Title>
          </div>

          {/* Story Metadata */}
          <Row gutter={[16, 8]}>
            <Col span={12}>
              <Text strong>Sprint:</Text> <Text>{story.sprint || 'N/A'}</Text>
            </Col>
            <Col span={12}>
              <Text strong>Release:</Text> <Text>{story.release || 'N/A'}</Text>
            </Col>
            {story.testCasesCount !== undefined && (
              <Col span={12}>
                <Text strong>Test Cases:</Text> <Text>{story.testCasesCount}</Text>
              </Col>
            )}
            {story.createdAt && (
              <Col span={12}>
                <Text strong>Created:</Text> <Text>{new Date(story.createdAt).toLocaleDateString()}</Text>
              </Col>
            )}
          </Row>

          <Divider />

          {/* Description */}
          <div>
            <Title level={5}>Description</Title>
            <Paragraph>{story.description}</Paragraph>
          </div>

          {/* Acceptance Criteria */}
          {story.acceptanceCriteria && story.acceptanceCriteria.length > 0 && (
            <div>
              <Title level={5}>Acceptance Criteria</Title>
              <ul style={{ paddingLeft: 20 }}>
                {story.acceptanceCriteria.map((criteria, index) => (
                  <li key={index} style={{ marginBottom: 8 }}>
                    <Text>{criteria}</Text>
                  </li>
                ))}
              </ul>
            </div>
          )}
        </Space>
      )}
    </Drawer>
  );
};

export default StoryDetailsDrawer;
