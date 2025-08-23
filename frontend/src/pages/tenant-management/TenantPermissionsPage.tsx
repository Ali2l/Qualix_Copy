import React, { useState, useEffect } from 'react';
import { Table, Card, Button, Space, Typography, Modal, Form, Switch, InputNumber, message, Tag } from 'antd';
import { EditOutlined, SecurityScanOutlined } from '@ant-design/icons';
import { apiClient } from '../../services/api';

const { Title } = Typography;

interface Tenant {
  id: string;
  name: string;
  slug: string;
  db_name: string;
  status: 'active' | 'inactive' | 'suspended';
  created_at: string;
  updated_at: string;
  onboarding_url: string;
  onboarding_url_local: string;
  has_logo?: boolean;
  logo_url?: string;
}

interface TenantPermission {
  tenant: Tenant;
  permissions: {
    // User Management
    canCreateUsers: boolean;
    canDeleteUsers: boolean;
    canManageRoles: boolean;
    
    // Data Access
    canAccessAnalytics: boolean;
    canExportData: boolean;
    canViewAuditLogs: boolean;
    
    // System Access
    canManageIntegrations: boolean;
    canManageProjects: boolean;
    canConfigureSettings: boolean;
    
    // Resource Limits
    maxStorageGB: number;
    maxAPICallsPerMonth: number;
    maxConcurrentUsers: number;
  };
}

const TenantPermissionsPage: React.FC = () => {
  const [loading, setLoading] = useState(false);
  const [permissions, setPermissions] = useState<TenantPermission[]>([]);
  const [editModalVisible, setEditModalVisible] = useState(false);
  const [editingPermission, setEditingPermission] = useState<TenantPermission | null>(null);
  const [form] = Form.useForm();

  useEffect(() => {
    loadPermissions();
  }, []);

  const loadPermissions = async () => {
    setLoading(true);
    try {
      const response = await apiClient.get<{tenants: Tenant[]}>('/api/v1/admin/tenants/');
      const tenants = response.data.tenants || [];
      
      // Create permissions objects for each tenant with default values
      const tenantPermissions: TenantPermission[] = tenants.map(tenant => ({
        tenant,
        permissions: {
          // Default permissions - these would typically come from a separate permissions service
          canCreateUsers: true,
          canDeleteUsers: tenant.status === 'active',
          canManageRoles: true,
          canAccessAnalytics: tenant.status === 'active',
          canExportData: tenant.status === 'active',
          canViewAuditLogs: tenant.status === 'active',
          canManageIntegrations: tenant.status === 'active',
          canManageProjects: true,
          canConfigureSettings: tenant.status === 'active',
          maxStorageGB: 100,
          maxAPICallsPerMonth: 50000,
          maxConcurrentUsers: 100
        }
      }));
      
      setPermissions(tenantPermissions);
    } catch (error) {
      console.error('Error loading permissions:', error);
      message.error('Failed to load tenant permissions');
    } finally {
      setLoading(false);
    }
  };

  const handleEditPermissions = (permission: TenantPermission) => {
    setEditingPermission(permission);
    form.setFieldsValue(permission.permissions);
    setEditModalVisible(true);
  };

  const handleSavePermissions = async (values: any) => {
    try {
      // TODO: Implement actual permissions update API call
      // await apiClient.put(`/api/v1/admin/tenants/${editingPermission?.tenant.id}/permissions/`, values);
      
      setPermissions(prev => prev.map(p => 
        p.tenant.id === editingPermission?.tenant.id 
          ? { ...p, permissions: values }
          : p
      ));
      
      setEditModalVisible(false);
      setEditingPermission(null);
      form.resetFields();
      message.success('Permissions updated successfully');
    } catch (error) {
      console.error('Error updating permissions:', error);
      message.error('Failed to update permissions');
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
          <div style={{ fontWeight: 500 }}>{record.tenant.name}</div>
          <div style={{ fontSize: '12px', color: '#666' }}>{record.tenant.slug}.qualix.com</div>
        </div>
      )
    },
    {
      title: 'Status',
      key: 'status',
      render: (_: any, record: TenantPermission) => (
        <Tag color={getStatusColor(record.tenant.status)}>
          {record.tenant.status.charAt(0).toUpperCase() + record.tenant.status.slice(1)}
        </Tag>
      )
    },
    {
      title: 'Max Users',
      key: 'maxUsers',
      render: (_: any, record: TenantPermission) => (
        <span>{record.permissions.maxConcurrentUsers}</span>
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
        
        return (
          <div>
            <div style={{ fontWeight: 500 }}>{enabledPermissions} enabled</div>
            <div style={{ fontSize: '12px', color: '#666' }}>
              {record.permissions.canCreateUsers && 'User Mgmt, '}
              {record.permissions.canAccessAnalytics && 'Analytics, '}
              {record.permissions.canManageIntegrations && 'Integrations, '}
              {record.permissions.canConfigureSettings && 'Settings'}
            </div>
          </div>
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
      <div style={{ marginBottom: '24px' }}>
        <Title level={2} style={{ margin: 0 }}>Tenant Permissions</Title>
        <p style={{ margin: '4px 0 0 0', color: '#666' }}>
          Manage permissions and resource limits for each tenant
        </p>
      </div>

      <Card>
        <Table
          columns={columns}
          dataSource={permissions}
          rowKey={(record) => record.tenant.id}
          loading={loading}
          pagination={{
            pageSize: 10,
            showSizeChanger: true,
            showTotal: (total, range) => 
              `${range[0]}-${range[1]} of ${total} tenants`
          }}
        />
      </Card>

      <Modal
        title={
          <Space>
            <SecurityScanOutlined />
            Edit Permissions - {editingPermission?.tenant.name}
          </Space>
        }
        open={editModalVisible}
        onCancel={() => {
          setEditModalVisible(false);
          setEditingPermission(null);
          form.resetFields();
        }}
        width={800}
        footer={null}
      >
        <Form
          form={form}
          layout="vertical"
          onFinish={handleSavePermissions}
        >
          <Card title="User Management" size="small" style={{ marginBottom: '16px' }}>
            <Form.Item name="canCreateUsers" valuePropName="checked">
              <Switch /> Can Create Users
            </Form.Item>
            <Form.Item name="canDeleteUsers" valuePropName="checked">
              <Switch /> Can Delete Users
            </Form.Item>
            <Form.Item name="canManageRoles" valuePropName="checked">
              <Switch /> Can Manage Roles
            </Form.Item>
          </Card>

          <Card title="Data Access" size="small" style={{ marginBottom: '16px' }}>
            <Form.Item name="canAccessAnalytics" valuePropName="checked">
              <Switch /> Access Analytics
            </Form.Item>
            <Form.Item name="canExportData" valuePropName="checked">
              <Switch /> Export Data
            </Form.Item>
            <Form.Item name="canViewAuditLogs" valuePropName="checked">
              <Switch /> View Audit Logs
            </Form.Item>
          </Card>

          <Card title="System Access" size="small" style={{ marginBottom: '16px' }}>
            <Form.Item name="canManageIntegrations" valuePropName="checked">
              <Switch /> Manage Integrations
            </Form.Item>
            <Form.Item name="canManageProjects" valuePropName="checked">
              <Switch /> Manage Projects
            </Form.Item>
            <Form.Item name="canConfigureSettings" valuePropName="checked">
              <Switch /> Configure Settings
            </Form.Item>
          </Card>

          <Card title="Resource Limits" size="small" style={{ marginBottom: '16px' }}>
            <Form.Item
              name="maxConcurrentUsers"
              label="Max Concurrent Users"
            >
              <InputNumber min={1} max={10000} style={{ width: '100%' }} />
            </Form.Item>
            <Form.Item
              name="maxStorageGB"
              label="Storage Limit (GB)"
            >
              <InputNumber min={1} max={1000} style={{ width: '100%' }} />
            </Form.Item>
            <Form.Item
              name="maxAPICallsPerMonth"
              label="API Calls per Month"
            >
              <InputNumber min={1000} max={1000000} step={1000} style={{ width: '100%' }} />
            </Form.Item>
          </Card>

          <Space style={{ width: '100%', justifyContent: 'flex-end' }}>
            <Button onClick={() => setEditModalVisible(false)}>
              Cancel
            </Button>
            <Button type="primary" htmlType="submit">
              Save Changes
            </Button>
          </Space>
        </Form>
      </Modal>
    </div>
  );
};

export default TenantPermissionsPage;
