import React, { useState, useEffect } from 'react';
import { Table, Card, Button, Space, Typography, Modal, Form, Switch, InputNumber, message, Tag } from 'antd';
import { EditOutlined, SecurityScanOutlined } from '@ant-design/icons';

const { Title } = Typography;

interface TenantPermission {
  id: string;
  tenantName: string;
  subdomain: string;
  plan: 'basic' | 'pro' | 'enterprise';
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
      // TODO: Replace with actual API call to /api/admin/tenant-permissions
      await new Promise(resolve => setTimeout(resolve, 1000));
      
      const mockPermissions: TenantPermission[] = [
        {
          id: '1',
          tenantName: 'Acme Corporation',
          subdomain: 'acme',
          plan: 'enterprise',
          permissions: {
            canCreateUsers: true,
            canDeleteUsers: true,
            canManageRoles: true,
            canAccessAnalytics: true,
            canExportData: true,
            canViewAuditLogs: true,
            canManageIntegrations: true,
            canManageProjects: true,
            canConfigureSettings: true,
            maxStorageGB: 500,
            maxAPICallsPerMonth: 200000,
            maxConcurrentUsers: 1000
          }
        },
        {
          id: '2',
          tenantName: 'Beta Industries',
          subdomain: 'beta',
          plan: 'pro',
          permissions: {
            canCreateUsers: true,
            canDeleteUsers: false,
            canManageRoles: true,
            canAccessAnalytics: true,
            canExportData: true,
            canViewAuditLogs: false,
            canManageIntegrations: true,
            canManageProjects: true,
            canConfigureSettings: false,
            maxStorageGB: 50,
            maxAPICallsPerMonth: 50000,
            maxConcurrentUsers: 100
          }
        },
        {
          id: '3',
          tenantName: 'Gamma LLC',
          subdomain: 'gamma',
          plan: 'basic',
          permissions: {
            canCreateUsers: true,
            canDeleteUsers: false,
            canManageRoles: false,
            canAccessAnalytics: false,
            canExportData: false,
            canViewAuditLogs: false,
            canManageIntegrations: false,
            canManageProjects: true,
            canConfigureSettings: false,
            maxStorageGB: 10,
            maxAPICallsPerMonth: 10000,
            maxConcurrentUsers: 25
          }
        }
      ];
      
      setPermissions(mockPermissions);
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
      // TODO: Replace with actual API call
      await new Promise(resolve => setTimeout(resolve, 500));
      
      setPermissions(prev => prev.map(p => 
        p.id === editingPermission?.id 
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

  const getPlanColor = (plan: string) => {
    switch (plan) {
      case 'enterprise': return 'purple';
      case 'pro': return 'blue';
      case 'basic': return 'default';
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
          {plan.charAt(0).toUpperCase() + plan.slice(1)}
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
          rowKey="id"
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
            Edit Permissions - {editingPermission?.tenantName}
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
