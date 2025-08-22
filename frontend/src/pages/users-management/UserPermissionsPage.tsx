import React, { useState, useEffect, useCallback, useMemo } from 'react';
import { Card, Table, Switch, Tag, Space, Button, Modal, Form, Select, message, Typography } from 'antd';
import { EditOutlined, UserOutlined, SafetyOutlined } from '@ant-design/icons';
import type { ColumnsType } from 'antd/es/table';

const { Title } = Typography;

interface UserPermission {
  id: string;
  userName: string;
  email: string;
  role: 'viewer' | 'qa_engineer' | 'project_manager' | 'tenant_admin' | 'super_admin';
  status: 'active' | 'inactive';
  lastLogin?: string;
  permissions: {
    // Core Features
    canViewDashboard: boolean;
    canGenerateTests: boolean;
    canManageUserStories: boolean;
    canApproveTestCases: boolean;
    
    // User Management
    canViewUsers: boolean;
    canCreateUsers: boolean;
    canEditUsers: boolean;
    canDeleteUsers: boolean;
    canManageRoles: boolean;
    
    // System Management
    canManageIntegrations: boolean;
    canViewReports: boolean;
    canExportData: boolean;
    canManageSettings: boolean;
    canViewAuditLogs: boolean;
    
    // Advanced
    canManageTenants: boolean;
    canAccessAdminDashboard: boolean;
  };
}

interface RoleTemplate {
  role: UserPermission['role'];
  label: string;
  color: string;
  description: string;
  defaultPermissions: UserPermission['permissions'];
}


const UserPermissionsPage: React.FC = () => {
  const [users, setUsers] = useState<UserPermission[]>([]);
  const [loading, setLoading] = useState(false);
  const [editModalVisible, setEditModalVisible] = useState(false);
  const [editingUser, setEditingUser] = useState<UserPermission | null>(null);
  const [form] = Form.useForm();
  
  // Role templates with default permissions
  const roleTemplates: RoleTemplate[] = useMemo(() => [
    {
      role: 'viewer',
      label: 'Viewer',
      color: 'default',
      description: 'Can only view content, no editing capabilities',
      defaultPermissions: {
        canViewDashboard: true,
        canGenerateTests: false,
        canManageUserStories: false,
        canApproveTestCases: false,
        canViewUsers: false,
        canCreateUsers: false,
        canEditUsers: false,
        canDeleteUsers: false,
        canManageRoles: false,
        canManageIntegrations: false,
        canViewReports: false,
        canExportData: false,
        canManageSettings: false,
        canViewAuditLogs: false,
        canManageTenants: false,
        canAccessAdminDashboard: false,
      }
    },
    {
      role: 'qa_engineer',
      label: 'QA Engineer',
      color: 'green',
      description: 'Can generate and manage test cases, work with user stories',
      defaultPermissions: {
        canViewDashboard: true,
        canGenerateTests: true,
        canManageUserStories: true,
        canApproveTestCases: false,
        canViewUsers: false,
        canCreateUsers: false,
        canEditUsers: false,
        canDeleteUsers: false,
        canManageRoles: false,
        canManageIntegrations: false,
        canViewReports: false,
        canExportData: false,
        canManageSettings: false,
        canViewAuditLogs: false,
        canManageTenants: false,
        canAccessAdminDashboard: false,
      }
    },
    {
      role: 'project_manager',
      label: 'Project Manager',
      color: 'blue',
      description: 'Can manage projects, approve test cases, view reports',
      defaultPermissions: {
        canViewDashboard: true,
        canGenerateTests: true,
        canManageUserStories: true,
        canApproveTestCases: true,
        canViewUsers: true,
        canCreateUsers: false,
        canEditUsers: false,
        canDeleteUsers: false,
        canManageRoles: false,
        canManageIntegrations: true,
        canViewReports: true,
        canExportData: true,
        canManageSettings: false,
        canViewAuditLogs: false,
        canManageTenants: false,
        canAccessAdminDashboard: false,
      }
    },
    {
      role: 'tenant_admin',
      label: 'Tenant Admin',
      color: 'orange',
      description: 'Full access to tenant resources and user management',
      defaultPermissions: {
        canViewDashboard: true,
        canGenerateTests: true,
        canManageUserStories: true,
        canApproveTestCases: true,
        canViewUsers: true,
        canCreateUsers: true,
        canEditUsers: true,
        canDeleteUsers: true,
        canManageRoles: true,
        canManageIntegrations: true,
        canViewReports: true,
        canExportData: true,
        canManageSettings: true,
        canViewAuditLogs: true,
        canManageTenants: false,
        canAccessAdminDashboard: false,
      }
    },
    {
      role: 'super_admin',
      label: 'Super Admin',
      color: 'red',
      description: 'System administrator with full access to all features',
      defaultPermissions: {
        canViewDashboard: true,
        canGenerateTests: true,
        canManageUserStories: true,
        canApproveTestCases: true,
        canViewUsers: true,
        canCreateUsers: true,
        canEditUsers: true,
        canDeleteUsers: true,
        canManageRoles: true,
        canManageIntegrations: true,
        canViewReports: true,
        canExportData: true,
        canManageSettings: true,
        canViewAuditLogs: true,
        canManageTenants: true,
        canAccessAdminDashboard: true,
      }
    },
  ], []);
  

  const loadUsers = useCallback(async () => {
    setLoading(true);
    try {
      // TODO: Replace with actual API call to /api/tenant/{tenantId}/users/permissions
      await new Promise(resolve => setTimeout(resolve, 1000));
      
      const mockUsers: UserPermission[] = [
        {
          id: '1',
          userName: 'John Doe',
          email: 'john@example.com',
          role: 'project_manager',
          status: 'active',
          lastLogin: '2024-01-15T10:30:00Z',
          permissions: roleTemplates.find(t => t.role === 'project_manager')?.defaultPermissions || {} as UserPermission['permissions']
        },
        {
          id: '2',
          userName: 'Jane Smith',
          email: 'jane@example.com',
          role: 'qa_engineer',
          status: 'active',
          lastLogin: '2024-01-14T16:45:00Z',
          permissions: roleTemplates.find(t => t.role === 'qa_engineer')?.defaultPermissions || {} as UserPermission['permissions']
        },
        {
          id: '3',
          userName: 'Alice Johnson',
          email: 'alice@example.com',
          role: 'tenant_admin',
          status: 'active',
          lastLogin: '2024-01-15T09:15:00Z',
          permissions: roleTemplates.find(t => t.role === 'tenant_admin')?.defaultPermissions || {} as UserPermission['permissions']
        },
        {
          id: '4',
          userName: 'Bob Wilson',
          email: 'bob@example.com',
          role: 'viewer',
          status: 'inactive',
          lastLogin: '2024-01-10T14:20:00Z',
          permissions: roleTemplates.find(t => t.role === 'viewer')?.defaultPermissions || {} as UserPermission['permissions']
        }
      ];
      
      setUsers(mockUsers);
    } catch (error) {
      message.error('Failed to load users');
    } finally {
      setLoading(false);
    }
  }, [roleTemplates]);

  useEffect(() => {
    loadUsers();
  }, [loadUsers]);

  const handlePermissionChange = (userId: string, permission: keyof UserPermission['permissions'], value: boolean) => {
    setUsers(users.map(user => 
      user.id === userId 
        ? { ...user, permissions: { ...user.permissions, [permission]: value } }
        : user
    ));
    message.success('Permission updated successfully');
  };

  const handleEditRole = (user: UserPermission) => {
    setEditingUser(user);
    form.setFieldsValue({ role: user.role });
    setEditModalVisible(true);
  };

  const handleRoleUpdate = async (values: { role: UserPermission['role']; applyTemplate: boolean }) => {
    if (!editingUser) return;
    
    try {
      const roleTemplate = roleTemplates.find(t => t.role === values.role);
      const updatedPermissions = values.applyTemplate && roleTemplate 
        ? roleTemplate.defaultPermissions 
        : editingUser.permissions;
      
      setUsers(users.map(user => 
        user.id === editingUser.id 
          ? { 
              ...user, 
              role: values.role,
              permissions: updatedPermissions
            }
          : user
      ));
      message.success(`Role updated successfully${values.applyTemplate ? ' with default permissions' : ''}`);
      setEditModalVisible(false);
      setEditingUser(null);
      form.resetFields();
    } catch (error) {
      message.error('Failed to update role');
    }
  };
  

  const columns: ColumnsType<UserPermission> = [
    {
      title: 'User',
      key: 'user',
      render: (_, record) => (
        <Space>
          <UserOutlined />
          <div>
            <div style={{ fontWeight: 500 }}>{record.userName}</div>
            <div style={{ color: '#666', fontSize: '12px' }}>{record.email}</div>
          </div>
        </Space>
      ),
    },
    {
      title: 'Role',
      dataIndex: 'role',
      key: 'role',
      render: (role: string, record) => (
        <Space>
          <Tag color="blue">{role.replace('_', ' ').toUpperCase()}</Tag>
          <Button 
            type="link" 
            size="small" 
            icon={<EditOutlined />}
            onClick={() => handleEditRole(record)}
          >
            Edit
          </Button>
        </Space>
      ),
    },
    {
      title: 'Dashboard',
      key: 'canViewDashboard',
      render: (_, record) => (
        <Switch
          checked={record.permissions.canViewDashboard}
          onChange={(checked) => handlePermissionChange(record.id, 'canViewDashboard', checked)}
        />
      ),
    },
    {
      title: 'Generate Tests',
      key: 'canGenerateTests',
      render: (_, record) => (
        <Switch
          checked={record.permissions.canGenerateTests}
          onChange={(checked) => handlePermissionChange(record.id, 'canGenerateTests', checked)}
        />
      ),
    },
    {
      title: 'Manage Users',
      key: 'canManageUsers',
      render: (_, record) => (
        <Switch
          checked={record.permissions.canCreateUsers}
          onChange={(checked) => handlePermissionChange(record.id, 'canCreateUsers', checked)}
        />
      ),
    },
    {
      title: 'Edit Users',
      key: 'canEditUsers',
      render: (_, record) => (
        <Switch
          checked={record.permissions.canEditUsers}
          onChange={(checked) => handlePermissionChange(record.id, 'canEditUsers', checked)}
        />
      ),
    },
    {
      title: 'Reports',
      key: 'canViewReports',
      render: (_, record) => (
        <Switch
          checked={record.permissions.canViewReports}
          onChange={(checked) => handlePermissionChange(record.id, 'canViewReports', checked)}
        />
      ),
    },
    {
      title: 'Settings',
      key: 'canManageSettings',
      render: (_, record) => (
        <Switch
          checked={record.permissions.canManageSettings}
          onChange={(checked) => handlePermissionChange(record.id, 'canManageSettings', checked)}
        />
      ),
    },
  ];

  return (
    <div style={{ padding: '24px' }}>
      <Card>
        <div style={{ marginBottom: '24px' }}>
          <Title level={2} style={{ margin: 0 }}>
            <SafetyOutlined /> Users Permissions
          </Title>
          <p style={{ margin: '8px 0 0 0', color: '#666' }}>
            Manage individual users permissions and roles
          </p>
        </div>

        <Table
          columns={columns}
          dataSource={users}
          rowKey="id"
          loading={loading}
          pagination={{
            pageSize: 10,
            showSizeChanger: true,
            showQuickJumper: true,
          }}
          scroll={{ x: 1000 }}
        />
      </Card>

      <Modal
        title="Edit User Role"
        open={editModalVisible}
        onCancel={() => {
          setEditModalVisible(false);
          setEditingUser(null);
          form.resetFields();
        }}
        footer={null}
      >
        <Form
          form={form}
          layout="vertical"
          onFinish={handleRoleUpdate}
        >
          <Form.Item
            label="Role"
            name="role"
            rules={[{ required: true, message: 'Please select a role' }]}
          >
            <Select>
              {roleTemplates.map(template => (
                <Select.Option key={template.role} value={template.role}>
                  <Tag color={template.color}>{template.label}</Tag>
                  <span style={{ marginLeft: 8 }}>{template.description}</span>
                </Select.Option>
              ))}
            </Select>
          </Form.Item>
          
          <Form.Item
            name="applyTemplate"
            valuePropName="checked"
            help="Apply the default permissions template for the selected role"
          >
            <input type="checkbox" style={{ marginRight: '8px' }} />
            Apply role permissions template
          </Form.Item>
          
          <Form.Item>
            <Space>
              <Button type="primary" htmlType="submit">
                Update Role
              </Button>
              <Button onClick={() => setEditModalVisible(false)}>
                Cancel
              </Button>
            </Space>
          </Form.Item>
        </Form>
      </Modal>
    </div>
  );
};

export default UserPermissionsPage;
