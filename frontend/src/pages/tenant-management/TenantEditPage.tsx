import React, { useState, useEffect } from 'react';
import { Form, Input, Button, Card, Space, Typography, Select, Row, Col, message, Spin, Upload } from 'antd';
import type { UploadFile, UploadProps } from 'antd';
import { ArrowLeftOutlined, SaveOutlined, UploadOutlined } from '@ant-design/icons';
import { useNavigate, useParams } from 'react-router-dom';
import { apiClient } from '../../services/api';

const { Title } = Typography;
const { Option } = Select;

interface TenantEditForm {
  name: string;
  status: 'active' | 'inactive' | 'suspended';
}

const TenantEditPage: React.FC = () => {
  const [form] = Form.useForm();
  const [loading, setLoading] = useState(false);
  const [loadingData, setLoadingData] = useState(true);
  const [logoFileList, setLogoFileList] = useState<UploadFile[]>([]);
  const [logoBase64, setLogoBase64] = useState<string>('');
  const navigate = useNavigate();
  const { tenantId } = useParams<{ tenantId: string }>();

  useEffect(() => {
    if (tenantId) {
      loadTenant();
    }
  // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [tenantId]);

  const loadTenant = async () => {
    setLoadingData(true);
    try {
      const response = await apiClient.get<any>(`/api/v1/admin/tenants/${tenantId}`);
      const tenant = response.data;
      
      form.setFieldsValue({
        name: tenant.name,
        status: tenant.status
      });
    } catch (error) {
      console.error('Error loading tenant:', error);
      message.error('Failed to load tenant details');
      navigate('/tenant-management/list');
    } finally {
      setLoadingData(false);
    }
  };

  const handleSubmit = async (values: TenantEditForm) => {
    setLoading(true);
    try {
      // Prepare payload with logo if uploaded
      const payload: any = {
        ...values,
        logo_base64: logoBase64 || undefined,
        logo_mime_type: logoFileList[0]?.type || undefined
      };
      
      await apiClient.put(`/api/v1/admin/tenants/${tenantId}`, payload);
      message.success('Tenant updated successfully!');
      navigate('/tenant-management/list');
    } catch (error) {
      console.error('Error updating tenant:', error);
      message.error('Failed to update tenant. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  const handleLogoUpload: UploadProps['onChange'] = ({ fileList: newFileList }) => {
    setLogoFileList(newFileList);
  };

  const beforeLogoUpload = (file: File) => {
    const isImage = file.type.startsWith('image/');
    if (!isImage) {
      message.error('You can only upload image files!');
      return false;
    }
    
    const isLt2M = file.size / 1024 / 1024 < 2;
    if (!isLt2M) {
      message.error('Image must be smaller than 2MB!');
      return false;
    }

    const reader = new FileReader();
    reader.readAsDataURL(file);
    reader.onload = () => {
      const base64 = reader.result as string;
      const base64Data = base64.split(',')[1];
      setLogoBase64(base64Data);
    };
    reader.onerror = (error) => {
      console.error('Error reading file:', error);
      message.error('Failed to read image file');
    };

    return false;
  };

  if (loadingData) {
    return (
      <div style={{ padding: '24px', textAlign: 'center' }}>
        <Spin size="large" />
      </div>
    );
  }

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
          <Title level={2} style={{ margin: 0 }}>Edit Tenant</Title>
          <p style={{ margin: '4px 0 0 0', color: '#666' }}>
            Update tenant information and settings
          </p>
        </div>
      </div>

      <Form
        form={form}
        layout="vertical"
        onFinish={handleSubmit}
      >
        <Card style={{ marginBottom: '24px' }}>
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
                name="status"
                label="Status"
                rules={[{ required: true, message: 'Please select a status' }]}
              >
                <Select size="large">
                  <Option value="active">Active</Option>
                  <Option value="inactive">Inactive</Option>
                  <Option value="suspended">Suspended</Option>
                </Select>
              </Form.Item>
            </Col>
            <Col xs={24}>
              <Form.Item
                label="Logo (Optional)"
                extra="Maximum file size: 2MB. Supported formats: JPG, PNG, GIF, SVG"
              >
                <Upload
                  fileList={logoFileList}
                  onChange={handleLogoUpload}
                  beforeUpload={beforeLogoUpload}
                  maxCount={1}
                  accept="image/*"
                  listType="picture"
                >
                  <Button icon={<UploadOutlined />}>Upload Logo</Button>
                </Upload>
              </Form.Item>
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
              icon={<SaveOutlined />}
              style={{ minWidth: '160px' }}
            >
              {loading ? 'Saving...' : 'Save Changes'}
            </Button>
          </Space>
        </div>
      </Form>
    </div>
  );
};

export default TenantEditPage;
