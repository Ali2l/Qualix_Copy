import React, { useEffect, useMemo, useState } from 'react';
import { Button, Card, Form, Input, Modal, Space, Table, Tag, message, Upload, Tooltip } from 'antd';
import type { ColumnsType } from 'antd/es/table';
import { InboxOutlined, PlusOutlined } from '@ant-design/icons';
import { axiosInstance } from '../../services/axiosConfig';

interface TenantItem {
  id: string;
  name: string;
  slug: string;
  db_name: string;
  status: string;
  created_at?: string | null;
  updated_at?: string | null;
  onboarding_url: string;
  onboarding_url_local?: string;
  has_logo?: boolean;
  logo_url?: string | null;
}

interface ListTenantsResponse {
  tenants: TenantItem[];
}

const slugify = (value: string) =>
  (value || '')
    .toLowerCase()
    .trim()
    .replace(/[^a-z0-9-]+/g, '-')
    .replace(/^-+|-+$/g, '');

const dataUrlFromFile = (file: File): Promise<{ base64: string; mime: string }> => {
  return new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.onload = () => {
      const result = reader.result as string;
      const base64 = result.split(',')[1] || '';
      resolve({ base64, mime: file.type || 'image/png' });
    };
    reader.onerror = reject;
    reader.readAsDataURL(file);
  });
};

const TenantsPage: React.FC = () => {
  const [loading, setLoading] = useState(false);
  const [tenants, setTenants] = useState<TenantItem[]>([]);
  const [openCreate, setOpenCreate] = useState(false);
  const [form] = Form.useForm();
  const [logoPreview, setLogoPreview] = useState<string | null>(null);
  const [logoBase64, setLogoBase64] = useState<string | null>(null);
  const [logoMime, setLogoMime] = useState<string | null>(null);

  const prodDomain = useMemo(() => process.env.REACT_APP_PROD_BASE_DOMAIN || 'qualix.com', []);

  const fetchTenants = async () => {
    setLoading(true);
    try {
      const { data } = await axiosInstance.get<ListTenantsResponse>('/api/v1/admin/tenants/');
      setTenants(data.tenants || []);
    } catch (err: any) {
      console.error(err);
      message.error(err?.response?.data?.detail || 'Failed to load tenants');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchTenants();
  }, []);

  const columns: ColumnsType<TenantItem> = [
    { title: 'Name', dataIndex: 'name', key: 'name' },
    { title: 'Slug', dataIndex: 'slug', key: 'slug', render: (v) => <code>{v}</code> },
    { title: 'Status', dataIndex: 'status', key: 'status', render: (s) => <Tag color={s === 'active' ? 'green' : 'default'}>{s}</Tag> },
    { title: 'DB Name', dataIndex: 'db_name', key: 'db_name' },
    {
      title: 'Production URL', key: 'onboarding_url', dataIndex: 'onboarding_url',
      render: (url: string) => <a href={url} target="_blank" rel="noreferrer">{url}</a>
    },
    {
      title: 'Local URL', key: 'onboarding_url_local', dataIndex: 'onboarding_url_local',
      render: (url?: string) => url ? <a href={url} target="_blank" rel="noreferrer">{url}</a> : '-'
    },
    { title: 'Created', dataIndex: 'created_at', key: 'created_at' },
    { title: 'Updated', dataIndex: 'updated_at', key: 'updated_at' },
  ];

  const onCreateTenant = async () => {
    try {
      const values = await form.validateFields();
      const payload: any = {
        name: values.name,
        slug: slugify(values.slug),
        initial_admin_email: values.initial_admin_email,
        initial_admin_name: values.initial_admin_name || undefined,
        password: values.password,
      };
      if (logoBase64) {
        payload.logo_base64 = logoBase64;
        payload.logo_mime_type = logoMime || 'image/png';
      }
      setLoading(true);
      const { data } = await axiosInstance.post('/api/v1/admin/tenants/', payload);
      message.success('Tenant created');
      setOpenCreate(false);
      form.resetFields();
      setLogoBase64(null);
      setLogoMime(null);
      setLogoPreview(null);
      // Refresh list
      await fetchTenants();
      Modal.success({
        title: 'Tenant Created',
        content: (
          <div>
            <div><strong>Production URL:</strong> <a href={data?.tenant?.onboarding_url} target="_blank" rel="noreferrer">{data?.tenant?.onboarding_url}</a></div>
            {data?.tenant?.onboarding_url_local && (
              <div><strong>Local URL:</strong> <a href={data?.tenant?.onboarding_url_local} target="_blank" rel="noreferrer">{data?.tenant?.onboarding_url_local}</a></div>
            )}
          </div>
        )
      });
    } catch (err: any) {
      if (err?.errorFields) return; // validation error
      console.error(err);
      message.error(err?.response?.data?.detail || 'Failed to create tenant');
    } finally {
      setLoading(false);
    }
  };

  const uploadProps = {
    accept: 'image/*',
    showUploadList: false,
    beforeUpload: async (file: File) => {
      if (file.size > 300 * 1024) {
        message.error('Logo must be smaller than 300KB');
        return Upload.LIST_IGNORE as any;
      }
      const { base64, mime } = await dataUrlFromFile(file);
      setLogoBase64(base64);
      setLogoMime(mime);
      setLogoPreview(URL.createObjectURL(file));
      return false; // prevent upload
    },
  };

  return (
    <div className="page-content">
      <Space style={{ width: '100%', justifyContent: 'space-between', marginBottom: 16 }}>
        <h2 style={{ margin: 0 }}>Tenants</h2>
        <Space>
          <Button onClick={fetchTenants}>Refresh</Button>
          <Button type="primary" icon={<PlusOutlined />} onClick={() => setOpenCreate(true)}>Create Tenant</Button>
        </Space>
      </Space>

      <Card>
        <Table<TenantItem>
          rowKey="id"
          columns={columns}
          dataSource={tenants}
          loading={loading}
        />
      </Card>

      <Modal
        title="Create Tenant"
        open={openCreate}
        onCancel={() => { setOpenCreate(false); }}
        onOk={onCreateTenant}
        okText="Create"
        confirmLoading={loading}
      >
        <Form layout="vertical" form={form}>
          <Form.Item label="Tenant Name" name="name" rules={[{ required: true, message: 'Please enter tenant name' }]}>
            <Input placeholder="Acme Corp" />
          </Form.Item>

          <Form.Item label={
            <Space>
              <span>Tenant Slug</span>
              <Tooltip title="Lowercase letters, numbers and dashes.">ⓘ</Tooltip>
            </Space>
          } name="slug" rules={[
            { required: true, message: 'Please enter slug' },
            { pattern: /^[a-z0-9-]+$/, message: 'Only lowercase letters, numbers and dashes' }
          ]}>
            <Input placeholder="acme" addonAfter={`.${prodDomain}`} onBlur={(e) => form.setFieldsValue({ slug: slugify(e.target.value) })} />
          </Form.Item>

          <Form.Item label="Logo" name="logo">
            <Space align="start">
              <Upload {...uploadProps}>
                <Button icon={<InboxOutlined />}>Upload Logo</Button>
              </Upload>
              {logoPreview && (
                <img src={logoPreview} alt="logo preview" style={{ width: 48, height: 48, objectFit: 'contain', border: '1px solid #f0f0f0', borderRadius: 4 }} />
              )}
            </Space>
          </Form.Item>

          <Form.Item label="Admin Name" name="initial_admin_name">
            <Input placeholder="Jane Doe" />
          </Form.Item>

          <Form.Item label="Admin Email" name="initial_admin_email" rules={[{ required: true, type: 'email' }]}> 
            <Input placeholder="admin@acme.com" />
          </Form.Item>

          <Form.Item label="Initial Password" name="password" rules={[{ required: true, min: 8 }]}> 
            <Input.Password placeholder="At least 8 characters" />
          </Form.Item>
        </Form>
      </Modal>
    </div>
  );
};

export default TenantsPage;
