import React, { useState, useEffect } from 'react';
import { Card, Descriptions, Tag, Button, Typography, Spin, message } from 'antd';
import { ArrowLeftOutlined, EditOutlined } from '@ant-design/icons';
import { useNavigate, useParams } from 'react-router-dom';
import { apiClient } from '../../services/api';

const { Title } = Typography;

interface TenantDetails {
  id: string;
  name: string;
  slug: string;
  db_name: string;
  status: 'active' | 'inactive' | 'suspended';
  created_at: string;
  updated_at: string;
  onboarding_url: string;
  onboarding_url_local: string;
  logo_url?: string;
  settings?: {
    send_welcome_email?: boolean;
    enable_analytics?: boolean;
  };
}

const TenantViewPage: React.FC = () => {
  const [loading, setLoading] = useState(false);
  const [tenant, setTenant] = useState<TenantDetails | null>(null);
  const navigate = useNavigate();
  const { tenantId } = useParams<{ tenantId: string }>();

  useEffect(() => {
    if (tenantId) {
      loadTenant();
    }
  // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [tenantId]);

  const loadTenant = async () => {
    setLoading(true);
    try {
      const response = await apiClient.get<TenantDetails>(`/api/v1/admin/tenants/${tenantId}`);
      setTenant(response.data);
    } catch (error) {
      console.error('Error loading tenant:', error);
      message.error('Failed to load tenant details');
    } finally {
      setLoading(false);
    }
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'active': return 'green';
      case 'inactive': return 'orange';
      case 'suspended': return 'red';
      default: return 'default';
    }
  };

  const formatDate = (dateString: string) => {
    if (!dateString) return '-';
    return new Date(dateString).toLocaleString();
  };

  if (loading) {
    return (
      <div style={{ padding: '24px', textAlign: 'center' }}>
        <Spin size="large" />
      </div>
    );
  }

  if (!tenant) {
    return (
      <div style={{ padding: '24px' }}>
        <Card>
          <p>Tenant not found</p>
          <Button onClick={() => navigate('/tenant-management/list')}>
            Back to Tenant List
          </Button>
        </Card>
      </div>
    );
  }

  return (
    <div style={{ padding: '24px' }}>
      <div style={{ marginBottom: '24px', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
          <Button 
            icon={<ArrowLeftOutlined />} 
            onClick={() => navigate('/tenant-management/list')}
          >
            Back to Tenants
          </Button>
          <div>
            <Title level={2} style={{ margin: 0 }}>Tenant Details</Title>
            <p style={{ margin: '4px 0 0 0', color: '#666' }}>
              View tenant information and configuration
            </p>
          </div>
        </div>
        <Button 
          type="primary"
          icon={<EditOutlined />}
          onClick={() => navigate(`/tenant-management/edit/${tenant.id}`)}
        >
          Edit Tenant
        </Button>
      </div>

      <Card title="Organization Information" style={{ marginBottom: '24px' }}>
        <Descriptions column={2} bordered>
          <Descriptions.Item label="Organization Name">{tenant.name}</Descriptions.Item>
          <Descriptions.Item label="Status">
            <Tag color={getStatusColor(tenant.status)}>
              {tenant.status.charAt(0).toUpperCase() + tenant.status.slice(1)}
            </Tag>
          </Descriptions.Item>
          <Descriptions.Item label="Subdomain">{tenant.slug}</Descriptions.Item>
          <Descriptions.Item label="Database Name">{tenant.db_name}</Descriptions.Item>
          <Descriptions.Item label="Created At">{formatDate(tenant.created_at)}</Descriptions.Item>
          <Descriptions.Item label="Updated At">{formatDate(tenant.updated_at)}</Descriptions.Item>
          <Descriptions.Item label="Logo URL" span={2}>
            {tenant.logo_url || 'Not set'}
          </Descriptions.Item>
        </Descriptions>
      </Card>

      <Card title="Access URLs" style={{ marginBottom: '24px' }}>
        <Descriptions column={1} bordered>
          <Descriptions.Item label="Local URL">
            <a href={tenant.onboarding_url_local} target="_blank" rel="noopener noreferrer">
              {tenant.onboarding_url_local}
            </a>
          </Descriptions.Item>
          <Descriptions.Item label="Production URL">
            <a href={tenant.onboarding_url} target="_blank" rel="noopener noreferrer">
              {tenant.onboarding_url}
            </a>
          </Descriptions.Item>
        </Descriptions>
      </Card>
    </div>
  );
};

export default TenantViewPage;
