import React from 'react';
import { PageContainer } from '@ant-design/pro-components';
import { Card, Form, Input, Select, Button, Space, List, Typography } from 'antd';
import { SaveOutlined, PlusOutlined, DeleteOutlined } from '@ant-design/icons';

const { TextArea } = Input;
const { Option } = Select;
const { Text } = Typography;

const CreateStoryPage: React.FC = () => {
  const [form] = Form.useForm();

  const handleSubmit = (values: any) => {
    console.log('Creating story with values:', values);
    // TODO: Implement story creation logic
  };

  const handleCancel = () => {
    console.log('Cancel story creation');
    // TODO: Navigate back to stories list
  };

  return (
    <PageContainer
      title="Create New User Story"
      subTitle="Define a new user story with acceptance criteria"
      onBack={handleCancel}
    >
      <Card>
        <Form
          form={form}
          layout="vertical"
          onFinish={handleSubmit}
          initialValues={{
            status: 'ready',
            priority: 'medium',
            acceptanceCriteria: ['']
          }}
        >
          <Form.Item
            label="Project"
            name="projectId"
            rules={[{ required: true, message: 'Please select a project' }]}
          >
            <Select size="large" placeholder="Select project">
              <Option value="1">E-commerce Platform</Option>
              <Option value="2">Mobile App</Option>
            </Select>
          </Form.Item>

          <Form.Item
            label="Story Title"
            name="title"
            rules={[
              { required: true, message: 'Please enter a story title' },
              { min: 5, message: 'Title must be at least 5 characters' },
              { max: 200, message: 'Title cannot exceed 200 characters' }
            ]}
          >
            <Input 
              placeholder="Enter a descriptive title for the user story"
              size="large"
            />
          </Form.Item>

          <Form.Item
            label="Story Description"
            name="description"
            rules={[
              { required: true, message: 'Please enter a story description' },
              { min: 20, message: 'Description must be at least 20 characters' }
            ]}
            extra="Use the format: 'As a [user type], I want [functionality], so that [benefit]'"
          >
            <TextArea
              rows={4}
              placeholder="As a [user type], I want [functionality], so that [benefit]"
            />
          </Form.Item>

          <Form.Item
            label="Priority"
            name="priority"
            rules={[{ required: true, message: 'Please select a priority' }]}
          >
            <Select size="large">
              <Option value="high">High</Option>
              <Option value="medium">Medium</Option>
              <Option value="low">Low</Option>
            </Select>
          </Form.Item>

          <Form.Item
            label="Status"
            name="status"
            rules={[{ required: true, message: 'Please select a status' }]}
          >
            <Select size="large">
              <Option value="ready">Ready</Option>
              <Option value="in-progress">In Progress</Option>
              <Option value="review">Review</Option>
            </Select>
          </Form.Item>

          <Form.Item label="Acceptance Criteria">
            <Form.List name="acceptanceCriteria">
              {(fields, { add, remove }) => (
                <>
                  {fields.map(({ key, name, ...restField }) => (
                    <Space key={key} style={{ display: 'flex', marginBottom: 8 }} align="baseline">
                      <Form.Item
                        {...restField}
                        name={[name]}
                        rules={[{ required: true, message: 'Please enter acceptance criteria' }]}
                        style={{ flex: 1 }}
                      >
                        <Input placeholder="Enter acceptance criteria" />
                      </Form.Item>
                      <Button 
                        type="text" 
                        icon={<DeleteOutlined />} 
                        onClick={() => remove(name)}
                        danger
                      />
                    </Space>
                  ))}
                  <Form.Item>
                    <Button 
                      type="dashed" 
                      onClick={() => add()} 
                      block 
                      icon={<PlusOutlined />}
                    >
                      Add Acceptance Criteria
                    </Button>
                  </Form.Item>
                </>
              )}
            </Form.List>
          </Form.Item>

          <Form.Item>
            <Space>
              <Button 
                type="primary" 
                htmlType="submit" 
                icon={<SaveOutlined />}
                size="large"
              >
                Create Story
              </Button>
              <Button 
                onClick={handleCancel}
                size="large"
              >
                Cancel
              </Button>
            </Space>
          </Form.Item>
        </Form>
      </Card>
    </PageContainer>
  );
};

export default CreateStoryPage;