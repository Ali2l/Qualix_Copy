import React, { useState, useEffect } from 'react';
import { Card, Table, Button, Space, Select, message, Modal, Form, Switch, Typography, Tag } from 'antd';
import { 
  SafetyOutlined, 
  EditOutlined,
  ReloadOutlined,
  TeamOutlined
} from '@ant-design/icons';

const { Title, Text } = Typography;

interface TenantPermission {
  id: string;
  tenantName: string;
  subdomain: string;
  permissions: {
    canCreateUsers: boolean;
    canDeleteUsers: boolean;
    canManageRoles: boolean;
    canAccessAnalytics: boolean;
    canManageIntegrations: boolean;
    canExportData: boolean;
    canManageProjects: boolean;
    canAccessAuditLogs: boolean;
    maxStorageGB: number;
    maxAPICallsPerMonth: number;
  };
  plan: 'basic' | 'pro' | 'enterprise';
  status: 'active' | 'inactive' | 'suspended';
}

const TenantPermissionsPage: React.FC = () => {
  const [tenants, setTenants] = useState<TenantPermission[]>([]);
  const [loading, setLoading] = useState(false);
  const [editModalVisible, setEditModalVisible] = useState(false);
  const [editingTenant, setEditingTenant] = useState<TenantPermission | null>(null);
  const [form] = Form.useForm();

  const loadTenants = async () => {
    setLoading(true);
    try {
      // Mock API call - replace with actual API
      await new Promise(resolve => setTimeout(resolve, 1000));
      
      const mockTenants: TenantPermission[] = [
        {
          id: '1',
          tenantName: 'Acme Corporation',
          subdomain: 'acme',
          plan: 'enterprise',
          status: 'active',
          permissions: {
            canCreateUsers: true,
            canDeleteUsers: true,
            canManageRoles: true,
            canAccessAnalytics: true,
            canManageIntegrations: true,
            canExportData: true,
            canManageProjects: true,
            canAccessAuditLogs: true,
            maxStorageGB: 100,
            maxAPICallsPerMonth: 50000
          }
        },
        {
          id: '2',
          tenantName: 'Beta Industries',
          subdomain: 'beta',
          plan: 'pro',
          status: 'active',
          permissions: {
            canCreateUsers: true,
            canDeleteUsers: false,
            canManageRoles: true,
            canAccessAnalytics: true,
            canManageIntegrations: true,
            canExportData: true,
            canManageProjects: true,
            canAccessAuditLogs: false,
            maxStorageGB: 50,
            maxAPICallsPerMonth: 10000
          }
        },
        {
          id: '3',
          tenantName: 'Gamma LLC',
          subdomain: 'gamma',
          plan: 'basic',
          status: 'active',
          permissions: {
            canCreateUsers: true,
            canDeleteUsers: false,
            canManageRoles: false,
            canAccessAnalytics: false,
            canManageIntegrations: false,
            canExportData: false,
            canManageProjects: true,
            canAccessAuditLogs: false,
            maxStorageGB: 10,
            maxAPICallsPerMonth: 1000
          }
        }
      ];
      
      setTenants(mockTenants);
    } catch (error) {
      message.error('Failed to load tenant permissions');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadTenants();
  }, []);

  const handleEditPermissions = (tenant: TenantPermission) => {
    setEditingTenant(tenant);
    form.setFieldsValue(tenant.permissions);
    setEditModalVisible(true);
  };

  const handleSavePermissions = async () => {
    try {
      const values = await form.validateFields();
      
      // Mock API call
      await new Promise(resolve => setTimeout(resolve, 500));
      
      setTenants(prev => prev.map(tenant => 
        tenant.id === editingTenant?.id 
          ? { ...tenant, permissions: values }
          : tenant
      ));
      
      message.success('Tenant permissions updated successfully');
      setEditModalVisible(false);
      setEditingTenant(null);
    } catch (error) {
      message.error('Failed to update permissions');
    }
  };

  const getPlanColor = (plan: string) => {
    switch (plan) {
      case 'enterprise': return 'purple';
      case 'pro': return 'blue';
      case 'basic': return 'default';
      default: return 'default';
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

  const columns = [
    {
      title: 'Tenant',
      key: 'tenant',
      render: (_: any, record: TenantPermission) => (
        <div>
          <div style={{ fontWeight: 500 }}>{record.tenantName}</div>
          <div style={{ fontSize: '12px', color: '#666' }}>{record.subdomain}.qualix.com</div>
        </div>
      )
    },
    {
      title: 'Plan',
      dataIndex: 'plan',
      key: 'plan',
      render: (plan: string) => (
        <Tag color={getPlanColor(plan)}>
          {plan.toUpperCase()}
        </Tag>
      )
    },
    {
      title: 'Status',
      dataIndex: 'status',
      key: 'status',
      render: (status: string) => (
        <Tag color={getStatusColor(status)}>
          {status.toUpperCase()}
        </Tag>
      )
    },
    {
      title: 'Storage Limit',
      key: 'storage',
      render: (_: any, record: TenantPermission) => (
        <span>{record.permissions.maxStorageGB} GB</span>
      )
    },
    {
      title: 'API Calls/Month',
      key: 'apiCalls',
      render: (_: any, record: TenantPermission) => (
        <span>{record.permissions.maxAPICallsPerMonth.toLocaleString()}</span>
      )
    },
    {
      title: 'Key Permissions',
      key: 'permissions',
      render: (_: any, record: TenantPermission) => {
        const enabledPermissions = Object.entries(record.permissions)
          .filter(([key, value]) => typeof value === 'boolean' && value)
          .length;
        const totalBooleanPermissions = Object.entries(record.permissions)
          .filter(([key, value]) => typeof value === 'boolean').length;
        
        return (
          <span>
            {enabledPermissions}/{totalBooleanPermissions} enabled
          </span>
        );
      }
    },
    {
      title: 'Actions',
      key: 'actions',
      render: (_: any, record: TenantPermission) => (
        <Button 
          type="link" 
          icon={<EditOutlined />} 
          onClick={() => handleEditPermissions(record)}
        >
          Edit Permissions
        </Button>
      )
    }
  ];

  return (
    <div style={{ padding: '24px' }}>
      <Card>
        <div style={{ marginBottom: '24px' }}>
          <Title level={2} style={{ margin: 0 }}>
            <SafetyOutlined style={{ marginRight: '8px', color: '#1890ff' }} />
            Tenant Permissions
          </Title>
          <p style={{ margin: '8px 0 0 0', color: '#666' }}>
            Manage tenant-level permissions, resource limits, and access controls
          </p>
        </div>

        <div style={{ marginBottom: '16px', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          <div>
            <Text type="secondary">
              Configure permissions for each tenant organization • {tenants.length} total tenants
            </Text>
          </div>
          <Button icon={<ReloadOutlined />} onClick={loadTenants} loading={loading}>
            Refresh
          </Button>
        </div>

        <Table
          columns={columns}
          dataSource={tenants}
          rowKey="id"
          loading={loading}
          pagination={{
            pageSize: 10,
            showTotal: (total) => `Total ${total} tenants`
          }}
        />
      </Card>

      {/* Edit Permissions Modal */}
      <Modal
        title={
          <Space>
            <SafetyOutlined />
            Edit Permissions: {editingTenant?.tenantName}
          </Space>
        }
        open={editModalVisible}
        onOk={handleSavePermissions}
        onCancel={() => {
          setEditModalVisible(false);
          setEditingTenant(null);
        }}
        width={600}
        okText="Save Permissions"
      >
        <Form form={form} layout="vertical">
          <Title level={4}>User Management Permissions</Title>
          <Space direction="vertical" style={{ width: '100%' }}>
            <Form.Item name="canCreateUsers" valuePropName="checked">
              <Space>
                <Switch />
                <Text>Can create new users</Text>
              </Space>
            </Form.Item>
            <Form.Item name="canDeleteUsers" valuePropName="checked">
              <Space>
                <Switch />
                <Text>Can delete users</Text>
              </Space>
            </Form.Item>
            <Form.Item name="canManageRoles" valuePropName="checked">
              <Space>
                <Switch />
                <Text>Can manage user roles and permissions</Text>
              </Space>
            </Form.Item>
          </Space>

          <Title level={4} style={{ marginTop: '24px' }}>Data & Analytics</Title>
          <Space direction="vertical" style={{ width: '100%' }}>
            <Form.Item name="canAccessAnalytics" valuePropName="checked">
              <Space>
                <Switch />
                <Text>Can access analytics and reports</Text>
              </Space>
            </Form.Item>
            <Form.Item name="canExportData" valuePropName="checked">
              <Space>
                <Switch />
                <Text>Can export data and reports</Text>
              </Space>
            </Form.Item>
            <Form.Item name="canAccessAuditLogs" valuePropName="checked">
              <Space>
                <Switch />
                <Text>Can access audit logs</Text>
              </Space>
            </Form.Item>
          </Space>

          <Title level={4} style={{ marginTop: '24px' }}>System Access</Title>
          <Space direction="vertical" style={{ width: '100%' }}>
            <Form.Item name="canManageIntegrations" valuePropName="checked">
              <Space>
                <Switch />
                <Text>Can manage API integrations</Text>
              </Space>
            </Form.Item>
            <Form.Item name="canManageProjects" valuePropName="checked">
              <Space>
                <Switch />
                <Text>Can create and manage projects</Text>
              </Space>
            </Form.Item>
          </Space>

          <Title level={4} style={{ marginTop: '24px' }}>Resource Limits</Title>
          <Form.Item 
            name="maxStorageGB" 
            label="Maximum Storage (GB)"
            rules={[{ required: true, type: 'number', min: 1 }]}
          >
            <Select>
              <Select.Option value={10}>10 GB</Select.Option>
              <Select.Option value={25}>25 GB</Select.Option>
              <Select.Option value={50}>50 GB</Select.Option>
              <Select.Option value={100}>100 GB</Select.Option>
              <Select.Option value={500}>500 GB</Select.Option>
              <Select.Option value={1000}>1 TB</Select.Option>
            </Select>
          </Form.Item>
          
          <Form.Item 
            name="maxAPICallsPerMonth" 
            label="API Calls per Month"
            rules={[{ required: true, type: 'number', min: 100 }]}
          >
            <Select>
              <Select.Option value={1000}>1,000</Select.Option>
              <Select.Option value={5000}>5,000</Select.Option>
              <Select.Option value={10000}>10,000</Select.Option>
              <Select.Option value={25000}>25,000</Select.Option>
              <Select.Option value={50000}>50,000</Select.Option>
              <Select.Option value={100000}>100,000</Select.Option>
            </Select>
          </Form.Item>
        </Form>
      </Modal>
    </div>
  );
};

export default TenantPermissionsPage;
