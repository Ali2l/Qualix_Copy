import React, { useState, useEffect } from 'react';
import { Table, Button, Space, Tag, Avatar, Card, Input, Select, Modal, message, Form, Drawer, Dropdown } from 'antd';
import { UserOutlined, EditOutlined, DeleteOutlined, SearchOutlined, ReloadOutlined, PlusOutlined, MoreOutlined, KeyOutlined } from '@ant-design/icons';
import type { ColumnsType } from 'antd/es/table';
import type { MenuProps } from 'antd';
import { useNavigate } from 'react-router-dom';

interface TenantUser {
  id: string;
  uid: string;
  name: string;
  email: string;
  role: string;
  status: 'active' | 'inactive' | 'pending' | 'approved';
  createdAt: string;
  updatedAt: string;
  lastLogin?: string;
  avatar?: string;
  notes?: string;
  tenantId: string;
}

interface EditUserForm {
  name: string;
  email: string;
  role: string;
  status: string;
  notes?: string;
}

const UsersListPage: React.FC = () => {
  const [users, setUsers] = useState<TenantUser[]>([]);
  const [loading, setLoading] = useState(false);
  const [searchText, setSearchText] = useState('');
  const [roleFilter, setRoleFilter] = useState<string>('all');
  const [statusFilter, setStatusFilter] = useState<string>('all');
  const [selectedUser, setSelectedUser] = useState<TenantUser | null>(null);
  const [editDrawerVisible, setEditDrawerVisible] = useState(false);
  const [resetPasswordLoading, setResetPasswordLoading] = useState<string | null>(null);
  const [form] = Form.useForm<EditUserForm>();
  const navigate = useNavigate();

  // Load users from API
  const loadUsers = async () => {
    setLoading(true);
    try {
      // TODO: Replace with actual API call to /api/tenant/{tenantId}/users
      await new Promise(resolve => setTimeout(resolve, 1000));
      
      // Mock data with enhanced fields
      const mockUsers: TenantUser[] = [
        {
          id: '1',
          uid: 'firebase-uid-1',
          name: 'John Doe',
          email: 'john@example.com',
          role: 'project_manager',
          status: 'active',
          createdAt: '2024-01-10T08:00:00Z',
          updatedAt: '2024-01-15T10:30:00Z',
          lastLogin: '2024-01-15T10:30:00Z',
          tenantId: 'tenant-1',
          notes: 'Senior project manager'
        },
        {
          id: '2',
          uid: 'firebase-uid-2',
          name: 'Jane Smith',
          email: 'jane@example.com',
          role: 'qa_engineer',
          status: 'active',
          createdAt: '2024-01-12T09:00:00Z',
          updatedAt: '2024-01-15T09:15:00Z',
          lastLogin: '2024-01-15T09:15:00Z',
          tenantId: 'tenant-1'
        },
        {
          id: '3',
          uid: 'firebase-uid-3',
          name: 'Bob Johnson',
          email: 'bob@example.com',
          role: 'viewer',
          status: 'pending',
          createdAt: '2024-01-14T14:00:00Z',
          updatedAt: '2024-01-14T14:00:00Z',
          tenantId: 'tenant-1',
          notes: 'Awaiting approval'
        }
      ];
      
      setUsers(mockUsers);
    } catch (error) {
      message.error('Failed to load users');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadUsers();
  }, []);

  const handleDeleteUser = async (user: TenantUser) => {
    Modal.confirm({
      title: `Delete user ${user.name}?`,
      content: 'This action cannot be undone. The user will be permanently removed from the tenant.',
      okText: 'Delete',
      okType: 'danger',
      onOk: async () => {
        try {
          // TODO: API call to DELETE /api/tenant/{tenantId}/users/{userId}
          await new Promise(resolve => setTimeout(resolve, 1000));
          setUsers(users.filter(u => u.id !== user.id));
          message.success(`User ${user.name} deleted successfully`);
        } catch (error) {
          message.error('Failed to delete user');
        }
      }
    });
  };

  const handleResetPassword = async (user: TenantUser) => {
    setResetPasswordLoading(user.id);
    try {
      // TODO: API call to POST /api/tenant/{tenantId}/users/{userId}/reset-password
      await new Promise(resolve => setTimeout(resolve, 2000));
      message.success(`Password reset email sent to ${user.email}`);
    } catch (error) {
      message.error('Failed to send password reset email');
    } finally {
      setResetPasswordLoading(null);
    }
  };

  const handleEditUser = (user: TenantUser) => {
    setSelectedUser(user);
    form.setFieldsValue({
      name: user.name,
      email: user.email,
      role: user.role,
      status: user.status,
      notes: user.notes || ''
    });
    setEditDrawerVisible(true);
  };

  const handleUpdateUser = async (values: EditUserForm) => {
    if (!selectedUser) return;
    
    try {
      // TODO: API call to PUT /api/tenant/{tenantId}/users/{userId}
      await new Promise(resolve => setTimeout(resolve, 1000));
      
      const updatedUsers = users.map(user => 
        user.id === selectedUser.id 
          ? { 
              ...user, 
              name: values.name,
              role: values.role,
              status: values.status as TenantUser['status'],
              notes: values.notes,
              updatedAt: new Date().toISOString()
            }
          : user
      );
      setUsers(updatedUsers);
      setEditDrawerVisible(false);
      setSelectedUser(null);
      form.resetFields();
      message.success('User updated successfully');
    } catch (error) {
      message.error('Failed to update user');
    }
  };

  const getActionMenu = (record: TenantUser): MenuProps => ({
    items: [
      {
        key: 'edit',
        label: 'Edit User',
        icon: <EditOutlined />,
        onClick: () => handleEditUser(record)
      },
      {
        key: 'reset-password',
        label: 'Reset Password',
        icon: <KeyOutlined />,
        onClick: () => handleResetPassword(record)
      },
      {
        type: 'divider'
      },
      {
        key: 'delete',
        label: 'Delete User',
        icon: <DeleteOutlined />,
        danger: true,
        onClick: () => handleDeleteUser(record)
      }
    ]
  });

  const columns: ColumnsType<TenantUser> = [
    {
      title: 'User',
      dataIndex: 'name',
      key: 'name',
      render: (text, record) => (
        <Space>
          <Avatar src={record.avatar} icon={<UserOutlined />} />
          <div>
            <div style={{ fontWeight: 500 }}>{text}</div>
            <div style={{ color: '#666', fontSize: '12px' }}>{record.email}</div>
          </div>
        </Space>
      ),
      sorter: (a, b) => a.name.localeCompare(b.name),
    },
    {
      title: 'Role',
      dataIndex: 'role',
      key: 'role',
      render: (role: string) => {
        const roleColors = {
          super_admin: 'red',
          tenant_admin: 'orange',
          project_manager: 'blue',
          qa_engineer: 'green',
          viewer: 'default'
        };
        return <Tag color={roleColors[role as keyof typeof roleColors]}>{role.replace('_', ' ').toUpperCase()}</Tag>;
      },
      filters: [
        { text: 'Super Admin', value: 'super_admin' },
        { text: 'Tenant Admin', value: 'tenant_admin' },
        { text: 'Project Manager', value: 'project_manager' },
        { text: 'QA Engineer', value: 'qa_engineer' },
        { text: 'Viewer', value: 'viewer' },
      ],
      onFilter: (value, record) => record.role === value,
    },
    {
      title: 'Status',
      dataIndex: 'status',
      key: 'status',
      render: (status: string) => {
        const statusColors = {
          active: 'success',
          approved: 'success',
          inactive: 'default',
          pending: 'warning'
        };
        return <Tag color={statusColors[status as keyof typeof statusColors]}>{status.toUpperCase()}</Tag>;
      },
      filters: [
        { text: 'Active', value: 'active' },
        { text: 'Approved', value: 'approved' },
        { text: 'Pending', value: 'pending' },
        { text: 'Inactive', value: 'inactive' },
      ],
      onFilter: (value, record) => record.status === value,
    },
    {
      title: 'Created',
      dataIndex: 'createdAt',
      key: 'createdAt',
      render: (date: string) => new Date(date).toLocaleDateString(),
      sorter: (a, b) => new Date(a.createdAt).getTime() - new Date(b.createdAt).getTime(),
    },
    {
      title: 'Last Login',
      dataIndex: 'lastLogin',
      key: 'lastLogin',
      render: (date?: string) => date ? new Date(date).toLocaleString() : 'Never',
    },
    {
      title: 'Actions',
      key: 'actions',
      width: 120,
      render: (_, record) => (
        <Dropdown 
          menu={getActionMenu(record)} 
          trigger={['click']}
          placement="bottomRight"
        >
          <Button 
            type="text" 
            icon={<MoreOutlined />} 
            loading={resetPasswordLoading === record.id}
          />
        </Dropdown>
      ),
    },
  ];

  const filteredUsers = users.filter(user => {
    const matchesSearch = user.name.toLowerCase().includes(searchText.toLowerCase()) ||
                         user.email.toLowerCase().includes(searchText.toLowerCase());
    const matchesRole = roleFilter === 'all' || user.role === roleFilter;
    const matchesStatus = statusFilter === 'all' || user.status === statusFilter;
    return matchesSearch && matchesRole && matchesStatus;
  });

  return (
    <div style={{ padding: '24px' }}>
      <Card>
        <div style={{ marginBottom: '16px', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          <div>
            <h2 style={{ margin: 0 }}>Users Management</h2>
            <p style={{ margin: '4px 0 0 0', color: '#666' }}>
              Manage users, roles, and permissions • {users.length} total users
            </p>
          </div>
          <Space>
            <Button icon={<ReloadOutlined />} onClick={loadUsers} loading={loading}>
              Refresh
            </Button>
            <Button 
              type="primary" 
              icon={<PlusOutlined />}
              onClick={() => navigate('/tenant-management/create-user')}
            >
              Add New User
            </Button>
          </Space>
        </div>

        <div style={{ marginBottom: '16px', display: 'flex', gap: '12px', flexWrap: 'wrap' }}>
          <Input
            placeholder="Search by name or email..."
            prefix={<SearchOutlined />}
            value={searchText}
            onChange={(e) => setSearchText(e.target.value)}
            style={{ width: 300 }}
            allowClear
          />
          <Select
            value={roleFilter}
            onChange={setRoleFilter}
            style={{ width: 150 }}
            placeholder="Filter by role"
          >
            <Select.Option value="all">All Roles</Select.Option>
            <Select.Option value="super_admin">Super Admin</Select.Option>
            <Select.Option value="tenant_admin">Tenant Admin</Select.Option>
            <Select.Option value="project_manager">Project Manager</Select.Option>
            <Select.Option value="qa_engineer">QA Engineer</Select.Option>
            <Select.Option value="viewer">Viewer</Select.Option>
          </Select>
          <Select
            value={statusFilter}
            onChange={setStatusFilter}
            style={{ width: 140 }}
            placeholder="Filter by status"
          >
            <Select.Option value="all">All Status</Select.Option>
            <Select.Option value="active">Active</Select.Option>
            <Select.Option value="approved">Approved</Select.Option>
            <Select.Option value="pending">Pending</Select.Option>
            <Select.Option value="inactive">Inactive</Select.Option>
          </Select>
        </div>

        <Table
          columns={columns}
          dataSource={filteredUsers}
          rowKey="id"
          loading={loading}
          pagination={{
            pageSize: 10,
            showSizeChanger: true,
            showQuickJumper: true,
            showTotal: (total, range) => `${range[0]}-${range[1]} of ${total} users`,
            pageSizeOptions: ['5', '10', '20', '50'],
          }}
          scroll={{ x: 1200 }}
          size="middle"
        />
      </Card>
      
      {/* Edit User Drawer */}
      <Drawer
        title="Edit User"
        open={editDrawerVisible}
        onClose={() => {
          setEditDrawerVisible(false);
          setSelectedUser(null);
          form.resetFields();
        }}
        width={400}
        footer={
          <div style={{ display: 'flex', gap: '8px', justifyContent: 'flex-end' }}>
            <Button onClick={() => setEditDrawerVisible(false)}>
              Cancel
            </Button>
            <Button type="primary" onClick={() => form.submit()}>
              Update User
            </Button>
          </div>
        }
      >
        {selectedUser && (
          <Form
            form={form}
            layout="vertical"
            onFinish={handleUpdateUser}
          >
            <Form.Item
              label="Name"
              name="name"
              rules={[{ required: true, message: 'Please enter name' }]}
            >
              <Input />
            </Form.Item>
            
            <Form.Item
              label="Email"
              name="email"
              rules={[
                { required: true, message: 'Please enter email' },
                { type: 'email', message: 'Invalid email format' }
              ]}
            >
              <Input disabled={true} />
            </Form.Item>
            
            <Form.Item
              label="Role"
              name="role"
              rules={[{ required: true, message: 'Please select role' }]}
            >
              <Select>
                <Select.Option value="viewer">Viewer</Select.Option>
                <Select.Option value="qa_engineer">QA Engineer</Select.Option>
                <Select.Option value="project_manager">Project Manager</Select.Option>
                <Select.Option value="tenant_admin">Tenant Admin</Select.Option>
              </Select>
            </Form.Item>
            
            <Form.Item
              label="Status"
              name="status"
              rules={[{ required: true, message: 'Please select status' }]}
            >
              <Select>
                <Select.Option value="active">Active</Select.Option>
                <Select.Option value="approved">Approved</Select.Option>
                <Select.Option value="pending">Pending</Select.Option>
                <Select.Option value="inactive">Inactive</Select.Option>
              </Select>
            </Form.Item>
            
            <Form.Item
              label="Notes"
              name="notes"
            >
              <Input.TextArea rows={3} placeholder="Optional notes about this user..." />
            </Form.Item>
          </Form>
        )}
      </Drawer>
    </div>
  );
};

export default UsersListPage;
