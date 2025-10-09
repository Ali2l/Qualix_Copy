import React, { useState } from 'react';
import { Form, Input, Button, Card, Space, Typography, Alert, Row, Col, message, Upload } from 'antd';
import type { UploadFile, UploadProps } from 'antd';
import { ArrowLeftOutlined, PlusOutlined, UserOutlined, BuildOutlined, LockOutlined, UploadOutlined } from '@ant-design/icons';
import { useNavigate } from 'react-router-dom';
import { apiClient } from '../../services/api';

const { Title } = Typography;
const { TextArea } = Input;

interface CreateTenantForm {
  // Tenant Information
  name: string;
  slug: string;
  description?: string;
  
  // Admin User Information
  initial_admin_name: string;
  initial_admin_email: string;
  password: string;
}

const CreateTenantPage: React.FC = () => {
  const [form] = Form.useForm();
  const [loading, setLoading] = useState(false);
  const [logoFileList, setLogoFileList] = useState<UploadFile[]>([]);
  const [logoBase64, setLogoBase64] = useState<string>('');
  const [logoError, setLogoError] = useState<string | null>(null);
  const navigate = useNavigate();

  const handleSubmit = async (values: CreateTenantForm) => {
    setLoading(true);
    try {
      // Prepare payload with logo if uploaded
      const payload: any = {
        ...values,
        logo_base64: logoBase64 || undefined,
        logo_mime_type: logoFileList[0]?.type || undefined
      };
      
      const response = await apiClient.post<any>('/api/v1/admin/tenants/', payload);
      
      // Check if there were any Firebase errors
      if (response.data.firebase_error) {
        message.warning(`Tenant created, but Firebase setup failed: ${response.data.firebase_error}. Please check backend logs.`);
        console.error('[FIREBASE ERROR]', response.data.firebase_error);
      } else {
        message.success('Tenant created successfully!');
      }
      
      navigate('/tenant-management/list');
    } catch (error: any) {
      console.error('Error creating tenant:', error);
      const errorMessage = error?.response?.data?.detail || 'Failed to create tenant. Please try again.';
      message.error(errorMessage);
    } finally {
      setLoading(false);
    }
  };

  const handleLogoUpload: UploadProps['onChange'] = ({ fileList: newFileList }) => {
    setLogoFileList(newFileList);
  };

  const beforeLogoUpload = (file: File) => {
    // Allowed types and extensions
    const ALLOWED_MIME = ['image/jpeg', 'image/png', 'image/gif', 'image/svg+xml'];
    const ALLOWED_EXT = ['.jpg', '.jpeg', '.png', '.gif', '.svg'];

    // Validate file type by MIME or extension
    const lowerName = file.name.toLowerCase();
    const typeOk = ALLOWED_MIME.includes(file.type) || ALLOWED_EXT.some(ext => lowerName.endsWith(ext));
    if (!typeOk) {
      const msg = 'Only JPG, PNG, GIF, or SVG files are allowed.';
      setLogoError(msg);
      message.error(msg);
      return Upload.LIST_IGNORE;
    }

    // Validate file size (max 2MB inclusive)
    const MAX_BYTES = 2 * 1024 * 1024; // 2MB
    if (file.size > MAX_BYTES) {
      const msg = 'Image must be 2MB or smaller.';
      setLogoError(msg);
      message.error(msg);
      return Upload.LIST_IGNORE;
    }

    // Convert to base64 for preview and payload
    const reader = new FileReader();
    reader.readAsDataURL(file);
    reader.onload = () => {
      const base64 = reader.result as string;
      // Remove data URL prefix
      const base64Data = base64.split(',')[1];
      setLogoBase64(base64Data);
      setLogoError(null);
    };
    reader.onerror = (error) => {
      console.error('Error reading file:', error);
      message.error('Failed to read image file');
    };

    return false; // Prevent auto upload (but keep file in list)
  };


  return (
    <div style={{ padding: '24px' }}>
      <div style={{ marginBottom: '24px', display: 'flex', alignItems: 'center', gap: '12px' }}>
        <Button 
          icon={<ArrowLeftOutlined />} 
          onClick={() => navigate('/tenant-management/list')}
        >
          Back to Tenants
        </Button>
        <div>
          <Title level={2} style={{ margin: 0 }}>Create New Tenant</Title>
          <p style={{ margin: '4px 0 0 0', color: '#666' }}>
            Set up a new tenant with organization details and admin user
          </p>
        </div>
      </div>

      <Alert
        message="Tenant Creation"
        description="Creating a new tenant will provision a dedicated database, set up the initial admin user in Firebase, and enable tenant access via the generated URLs."
        type="info"
        showIcon
        style={{ marginBottom: '24px' }}
      />

      <Form
        form={form}
        layout="vertical"
        onFinish={handleSubmit}
      >
        <Card 
          title={
            <Space>
              <BuildOutlined />
              <span>Organization Information</span>
            </Space>
          }
          style={{ marginBottom: '24px' }}
          headStyle={{ background: '#f0f9ff', borderBottom: '1px solid #e0f2fe' }}
        >
          <Row gutter={[24, 16]}>
            <Col xs={24} md={12}>
              <Form.Item
                name="name"
                label="Organization Name"
                rules={[{ required: true, message: 'Please enter the organization name' }]}
              >
                <Input 
                  placeholder="e.g. Acme Corporation" 
                  size="large"
                />
              </Form.Item>
            </Col>
            <Col xs={24} md={12}>
              <Form.Item
                name="slug"
                label="Subdomain"
                rules={[
                  { required: true, message: 'Please enter a subdomain' },
                  { pattern: /^[a-zA-Z0-9-]+$/, message: 'Subdomain can only contain letters, numbers, and hyphens' }
                ]}
                normalize={(value) => value?.toLowerCase()}
              >
                <Input 
                  placeholder="acme" 
                  addonAfter=".qualix.com"
                  size="large"
                />
              </Form.Item>
            </Col>
            <Col xs={24}>
              <Form.Item
                name="description"
                label="Description (Optional)"
              >
                <TextArea 
                  placeholder="Brief description of the organization and its purpose"
                  rows={3}
                  showCount
                  maxLength={500}
                />
              </Form.Item>
            </Col>
            <Col xs={24}>
              <Form.Item
                label="Logo (Optional)"
                validateStatus={logoError ? 'error' : ''}
                help={logoError ?? 'Maximum file size: 2MB. Supported formats: JPG, PNG, GIF, SVG'}
              >
                <Upload
                  fileList={logoFileList}
                  onChange={handleLogoUpload}
                  beforeUpload={beforeLogoUpload}
                  maxCount={1}
                  accept=".jpg,.jpeg,.png,.gif,.svg,image/jpeg,image/png,image/gif,image/svg+xml"
                  listType="picture"
                  onRemove={() => { setLogoBase64(''); setLogoError(null); }}
                >
                  <Button icon={<UploadOutlined />}>Upload Logo</Button>
                </Upload>
              </Form.Item>
            </Col>
          </Row>
        </Card>

        <Card 
          title={
            <Space>
              <UserOutlined />
              <span>Admin User Information</span>
            </Space>
          }
          style={{ marginBottom: '24px' }}
          headStyle={{ background: '#f6ffed', borderBottom: '1px solid #d9f7be' }}
        >
          <Row gutter={[24, 16]}>
            <Col xs={24} md={12}>
              <Form.Item
                name="initial_admin_name"
                label="Admin Full Name"
                rules={[{ required: true, message: 'Please enter the admin name' }]}
              >
                <Input 
                  placeholder="John Doe" 
                  size="large"
                  prefix={<UserOutlined />}
                />
              </Form.Item>
            </Col>
            <Col xs={24} md={12}>
              <Form.Item
                name="initial_admin_email"
                label="Admin Email"
                rules={[
                  { required: true, message: 'Please enter the admin email' },
                  { type: 'email', message: 'Please enter a valid email address' }
                ]}
              >
                <Input 
                  placeholder="admin@acme.com" 
                  size="large"
                  prefix={<UserOutlined />}
                />
              </Form.Item>
            </Col>
            <Col xs={24}>
              <Form.Item
                name="password"
                label="Initial Admin Password"
                rules={[
                  { required: true, message: 'Please enter an initial password' },
                  { min: 8, message: 'Password must be at least 8 characters long' }
                ]}
              >
                <Input.Password 
                  placeholder="Enter secure password (min. 8 characters)" 
                  size="large"
                  prefix={<LockOutlined />}
                />
              </Form.Item>
              <div style={{ fontSize: '12px', color: '#666', marginTop: '-16px', marginBottom: '16px' }}>
                💡 The admin will be forced to change this password on first login
              </div>
            </Col>
          </Row>
        </Card>



        <div style={{ textAlign: 'center', paddingTop: '16px', borderTop: '1px solid #f0f0f0' }}>
          <Space size="large">
            <Button 
              size="large"
              onClick={() => navigate('/tenant-management/list')}
            >
              Cancel
            </Button>
            <Button 
              type="primary" 
              size="large"
              htmlType="submit" 
              loading={loading}
              icon={<PlusOutlined />}
              style={{ minWidth: '160px' }}
            >
              {loading ? 'Creating...' : 'Create Tenant'}
            </Button>
          </Space>
        </div>
      </Form>
    </div>
  );
};

export default CreateTenantPage;
