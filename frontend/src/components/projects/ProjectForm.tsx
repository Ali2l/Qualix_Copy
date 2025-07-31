import React, { useEffect } from 'react';
import { Form, Input, Select, Button, Space, message } from 'antd';
import { Project } from '../../services/projects';

const { TextArea } = Input;
const { Option } = Select;

// Form data interfaces based on design document
export interface CreateProjectFormData {
  name: string;
  description?: string;
  status: 'active' | 'draft';
  priority: 'low' | 'medium' | 'high' | 'critical';
}

export interface EditProjectFormData {
  name?: string;
  description?: string;
  status?: 'active' | 'draft' | 'archived';
  priority?: 'low' | 'medium' | 'high' | 'critical';
}

// Props interface for the ProjectForm component
interface ProjectFormProps {
  mode: 'create' | 'edit';
  initialValues?: Project;
  onSubmit: (values: CreateProjectFormData | EditProjectFormData) => Promise<void>;
  onCancel: () => void;
  loading?: boolean;
}

// Form validation rules based on design document
const formRules = {
  name: [
    { required: true, message: 'Project name is required' },
    { max: 255, message: 'Name cannot exceed 255 characters' },
    { whitespace: true, message: 'Name cannot be empty' }
  ],
  description: [
    { max: 2000, message: 'Description cannot exceed 2000 characters' }
  ],
  status: [
    { required: true, message: 'Status is required' }
  ],
  priority: [
    { required: true, message: 'Priority is required' }
  ]
};

const ProjectForm: React.FC<ProjectFormProps> = ({
  mode,
  initialValues,
  onSubmit,
  onCancel,
  loading = false
}) => {
  const [form] = Form.useForm();

  // Set initial form values when in edit mode
  useEffect(() => {
    if (mode === 'edit' && initialValues) {
      form.setFieldsValue({
        name: initialValues.name,
        description: initialValues.description || '',
        status: initialValues.status,
        priority: (initialValues as any).priority || 'medium' // Default to medium if not set
      });
    } else if (mode === 'create') {
      // Set default values for create mode
      form.setFieldsValue({
        status: 'active',
        priority: 'medium'
      });
    }
  }, [form, mode, initialValues]);

  // Handle form submission
  const handleSubmit = async (values: any) => {
    try {
      // Clean up the values - remove empty strings and undefined values
      const cleanedValues = Object.entries(values).reduce((acc, [key, value]) => {
        if (value !== '' && value !== undefined) {
          acc[key] = value;
        }
        return acc;
      }, {} as any);

      await onSubmit(cleanedValues);
      form.resetFields();
    } catch (error: any) {
      console.error('Form submission error:', error);
      
      // Handle validation errors by setting field errors
      if (error?.response?.status === 422 && error?.response?.data?.details) {
        const fieldErrors = error.response.data.details;
        const formErrors: any = {};
        
        Object.keys(fieldErrors).forEach(field => {
          formErrors[field] = {
            errors: Array.isArray(fieldErrors[field]) 
              ? fieldErrors[field] 
              : [fieldErrors[field]]
          };
        });
        
        form.setFields(Object.keys(formErrors).map(field => ({
          name: field,
          errors: formErrors[field].errors
        })));
      }
      
      // Don't show generic message here - let parent handle it
      // The error will be re-thrown and handled by the parent component
    }
  };

  // Handle form reset/cancel
  const handleCancel = () => {
    form.resetFields();
    onCancel();
  };

  // Status options based on mode
  const getStatusOptions = () => {
    if (mode === 'create') {
      return [
        { value: 'active', label: 'Active' },
        { value: 'draft', label: 'Draft' }
      ];
    } else {
      return [
        { value: 'active', label: 'Active' },
        { value: 'draft', label: 'Draft' },
        { value: 'archived', label: 'Archived' }
      ];
    }
  };

  // Priority options
  const priorityOptions = [
    { value: 'low', label: 'Low' },
    { value: 'medium', label: 'Medium' },
    { value: 'high', label: 'High' },
    { value: 'critical', label: 'Critical' }
  ];

  return (
    <Form
      form={form}
      layout="vertical"
      onFinish={handleSubmit}
      autoComplete="off"
      preserve={false}
    >
      <Form.Item
        label="Project Name"
        name="name"
        rules={formRules.name}
      >
        <Input
          placeholder="Enter project name"
          maxLength={255}
          showCount
        />
      </Form.Item>

      <Form.Item
        label="Description"
        name="description"
        rules={formRules.description}
      >
        <TextArea
          placeholder="Enter project description (optional)"
          rows={4}
          maxLength={2000}
          showCount
        />
      </Form.Item>

      <Space size="large" style={{ width: '100%' }}>
        <Form.Item
          label="Status"
          name="status"
          rules={formRules.status}
          style={{ flex: 1 }}
        >
          <Select placeholder="Select status">
            {getStatusOptions().map(option => (
              <Option key={option.value} value={option.value}>
                {option.label}
              </Option>
            ))}
          </Select>
        </Form.Item>

        <Form.Item
          label="Priority"
          name="priority"
          rules={formRules.priority}
          style={{ flex: 1 }}
        >
          <Select placeholder="Select priority">
            {priorityOptions.map(option => (
              <Option key={option.value} value={option.value}>
                {option.label}
              </Option>
            ))}
          </Select>
        </Form.Item>
      </Space>

      <Form.Item style={{ marginBottom: 0, marginTop: 24 }}>
        <Space style={{ float: 'right' }}>
          <Button onClick={handleCancel}>
            Cancel
          </Button>
          <Button 
            type="primary" 
            htmlType="submit" 
            loading={loading}
          >
            {mode === 'create' ? 'Create Project' : 'Save Changes'}
          </Button>
        </Space>
      </Form.Item>
    </Form>
  );
};

export default ProjectForm;