import React, { useState } from 'react';
import { Card, Form, Input, Button, Alert, Typography, Space, Divider, message } from 'antd';
import { CopyOutlined } from '@ant-design/icons';
import { axiosInstance } from '../../services/axiosConfig';

const { Title, Text } = Typography;

interface CreateTenantResponse {
  success: boolean;
  tenant: {
    id: string;
    name: string;
    slug: string;
    db_name: string;
    onboarding_url: string;
    onboarding_url_local?: string;
  };
  provisioning: any;
}

const slugify = (value: string) =>
  value
    .toLowerCase()
    .trim()
    .replace(/[^a-z0-9-]+/g, '-')
    .replace(/^-+|-+$/g, '');

const AdminCreateTenantPage: React.FC = () => {
  const [form] = Form.useForm();
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<CreateTenantResponse | null>(null);

  const onFinish = async (values: any) => {
    setLoading(true);
    setResult(null);
    try {
      const payload = {
        name: values.name,
        slug: slugify(values.slug || values.name),
        initial_admin_email: values.initial_admin_email,
        initial_admin_name: values.initial_admin_name,
        password: values.password,
        logo_url: values.logo_url || undefined,
      };
      const { data } = await axiosInstance.post<CreateTenantResponse>(
        '/api/v1/admin/tenants/',
        payload
      );
      setResult(data);
      message.success('Tenant created successfully');
    } catch (err: any) {
      console.error(err);
      message.error(err?.response?.data?.detail || 'Failed to create tenant');
    } finally {
      setLoading(false);
    }
  };

  const copy = async (text?: string) => {
    if (!text) return;
    await navigator.clipboard.writeText(text);
    message.success('Copied to clipboard');
  };

  return (
    <div className="page-content">
      <Title level={3}>Create Tenant</Title>
      <Card>
        <Form
          layout="vertical"
          form={form}
          onFinish={onFinish}
          initialValues={{}}
        >
          <Form.Item label="Tenant Name" name="name" rules={[{ required: true, message: 'Please enter tenant name' }]}> 
            <Input placeholder="Acme Corp" onChange={(e) => {
              const name = e.target.value;
              const s = slugify(name);
              if (!form.getFieldValue('slug')) {
                form.setFieldsValue({ slug: s });
              }
            }} />
          </Form.Item>

          <Form.Item label="Slug" name="slug" rules={[
            { required: true, message: 'Please enter slug' },
            { pattern: /^[a-z0-9-]+$/, message: 'Only lowercase letters, numbers and dashes' }
          ]}>
            <Input placeholder="acme" onBlur={(e) => form.setFieldsValue({ slug: slugify(e.target.value) })} />
          </Form.Item>

          <Form.Item label="Logo URL" name="logo_url">
            <Input placeholder="https://..." />
          </Form.Item>

          <Divider />
          <Title level={4}>Initial Admin</Title>

          <Form.Item label="Admin Name" name="initial_admin_name">
            <Input placeholder="Jane Doe" />
          </Form.Item>

          <Form.Item label="Admin Email" name="initial_admin_email" rules={[{ required: true, type: 'email' }]}> 
            <Input placeholder="admin@acme.com" />
          </Form.Item>

          <Form.Item label="Initial Password" name="password" rules={[{ required: true, min: 8 }]}>
            <Input.Password placeholder="At least 8 characters" />
          </Form.Item>

          <Form.Item>
            <Button type="primary" htmlType="submit" loading={loading}>Create Tenant</Button>
          </Form.Item>
        </Form>
      </Card>

      {result && (
        <>
          <Divider />
          <Alert
            type="success"
            message="Tenant created"
            description={
              <Space direction="vertical">
                <Text strong>Production URL</Text>
                <Space>
                  <a href={result.tenant.onboarding_url} target="_blank" rel="noreferrer">{result.tenant.onboarding_url}</a>
                  <Button size="small" icon={<CopyOutlined />} onClick={() => copy(result.tenant.onboarding_url)}>Copy</Button>
                </Space>
                {result.tenant.onboarding_url_local && (
                  <>
                    <Text strong>Local URL</Text>
                    <Space>
                      <a href={result.tenant.onboarding_url_local} target="_blank" rel="noreferrer">{result.tenant.onboarding_url_local}</a>
                      <Button size="small" icon={<CopyOutlined />} onClick={() => copy(result.tenant.onboarding_url_local)}>Copy</Button>
                    </Space>
                  </>
                )}
              </Space>
            }
            showIcon
          />
        </>
      )}
    </div>
  );
};

export default AdminCreateTenantPage;
