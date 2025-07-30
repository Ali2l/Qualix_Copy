import React from 'react';
import { PageContainer } from '@ant-design/pro-components';
import { Card, Form, Input, Select, Button, Space } from 'antd';
import { SaveOutlined, ArrowLeftOutlined } from '@ant-design/icons';

const { TextArea } = Input;
const { Option } = Select;

const CreateProjectPage: React.FC = () => {
  const [form] = Form.useForm();

  const handleSubmit = (values: any) => {
    console.log('Creating project with values:', values);
    // TODO: Implement project creation logic
  };

  const handleCancel = () => {
    console.log('Cancel project creation');
    // TODO: Navigate back to projects list
  };

  return (
    <PageContainer
      title="Create New Project"
      subTitle="Set up a new QA project for test case management"
      onBack={handleCancel}
    >
      <Card>
        <Form
          form={form}
          layout="vertical"
          onFinish={handleSubmit}
          initialValues={{
            status: 'planning'
          }}
        >
          <Form.Item
            label="Project Name"
            name="name"
            rules={[
              { required: true, message: 'Please enter a project name' },
              { min: 3, message: 'Project name must be at least 3 characters' },
              { max: 100, message: 'Project name cannot exceed 100 characters' }
            ]}
          >
            <Input 
              placeholder="Enter project name"
              size="large"
            />
          </Form.Item>

          <Form.Item
            label="Description"
            name="description"
            rules={[
              { required: true, message: 'Please enter a project description' },
              { min: 10, message: 'Description must be at least 10 characters' },
              { max: 500, message: 'Description cannot exceed 500 characters' }
            ]}
          >
            <TextArea
              rows={4}
              placeholder="Describe the purpose and scope of this project"
            />
          </Form.Item>

          <Form.Item
            label="Initial Status"
            name="status"
            rules={[{ required: true, message: 'Please select a status' }]}
          >
            <Select size="large" placeholder="Select project status">
              <Option value="planning">Planning</Option>
              <Option value="active">Active</Option>
              <Option value="on-hold">On Hold</Option>
            </Select>
          </Form.Item>

          <Form.Item>
            <Space>
              <Button 
                type="primary" 
                htmlType="submit" 
                icon={<SaveOutlined />}
                size="large"
              >
                Create Project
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

export default CreateProjectPage;