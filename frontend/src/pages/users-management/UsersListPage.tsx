import React, { useState, useEffect } from 'react';
import { Table, Button, Space, Tag, Avatar, Card, Input, Select, Modal, message, Dropdown } from 'antd';
import { UserOutlined, EditOutlined, DeleteOutlined, SearchOutlined, ReloadOutlined, PlusOutlined, MoreOutlined, CheckCircleOutlined, CloseCircleOutlined, StopOutlined } from '@ant-design/icons';
import type { ColumnsType } from 'antd/es/table';
import type { MenuProps } from 'antd';
import { useNavigate } from 'react-router-dom';
import { apiClient } from '../../services/api';

interface TenantUser {
  uid: string;
  email: string;
  name?: string;
  displayName?: string;
  role: string;
  requested_role?: string;
  status: 'pending' | 'active' | 'suspended' | 'rejected';
  createdAt?: string;
  updatedAt?: string;
  approvedAt?: string;
  approvedBy?: string;
}


const UsersListPage: React.FC = () => {
  const [users, setUsers] = useState<TenantUser[]>([]);
  const [loading, setLoading] = useState(false);
  const [searchText, setSearchText] = useState('');
  const [roleFilter, setRoleFilter] = useState<string>('all');
  const [statusFilter, setStatusFilter] = useState<string>('all');
  const [selectedUser, setSelectedUser] = useState<TenantUser | null>(null);
  
  // Modals
  const [approveModalVisible, setApproveModalVisible] = useState(false);
  const [changeRoleModalVisible, setChangeRoleModalVisible] = useState(false);
  const [rejectModalVisible, setRejectModalVisible] = useState(false);
  const [selectedRole, setSelectedRole] = useState<string>('');
  
  const navigate = useNavigate();

  // Load users from API
  const loadUsers = async () => {
    setLoading(true);
    try {
      const response = await apiClient.get<{ data: TenantUser[]; total: number }>('/api/v1/users/');
      const raw = response.data.data || [];
      console.log('Raw users data from API:', raw);
      
      // Safety: filter out tenant_admin and normalize statuses
      const cleaned = raw
        .filter(u => u.role !== 'tenant_admin')
        .map(u => ({
          ...u,
          status: (u.status || 'pending') as TenantUser['status']
        }));
      
      console.log('Cleaned users data:', cleaned);
      setUsers(cleaned);
    } catch (error) {
      console.error('Failed to load users:', error);
      message.error('Failed to load users');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadUsers();
  }, []);

  // Approve user handler
  const handleApproveUser = (user: TenantUser) => {
    setSelectedUser(user);
    setSelectedRole(user.requested_role || 'viewer');
    setApproveModalVisible(true);
  };

  const confirmApprove = async () => {
    if (!selectedUser) return;
    try {
      await apiClient.post('/api/v1/users/approve', {
        uid: selectedUser.uid,
        role: selectedRole
      });
      message.success({
        content: `User approved as ${selectedRole}. A password reset link has been sent to ${selectedUser.email}`,
        duration: 5
      });
      setApproveModalVisible(false);
      loadUsers();
    } catch (error) {
      console.error('Failed to approve user:', error);
      message.error('Failed to approve user');
    }
  };

  // Reject/Delete user handler
  const handleRejectUser = (user: TenantUser) => {
    console.log('handleRejectUser called with user:', user);
    setSelectedUser(user);
    setRejectModalVisible(true);
  };

  const confirmReject = async () => {
    if (!selectedUser) return;
    try {
      console.log('Rejecting user with UID:', selectedUser.uid);
      await apiClient.delete(`/api/v1/users/${selectedUser.uid}`);
      message.success('User rejected and deleted');
      setRejectModalVisible(false);
      setSelectedUser(null);
      loadUsers();
    } catch (error) {
      console.error('Failed to reject user:', error);
      message.error('Failed to reject user');
    }
  };

  // Delete user handler
  const handleDeleteUser = (user: TenantUser) => {
    Modal.confirm({
      title: `Delete ${user.email}?`,
      content: 'This action cannot be undone. The user will be permanently removed.',
      okText: 'Delete',
      okType: 'danger',
      onOk: async () => {
        try {
          await apiClient.delete(`/api/v1/users/${user.uid}`);
          message.success('User deleted successfully');
          loadUsers();
        } catch (error) {
          console.error('Failed to delete user:', error);
          message.error('Failed to delete user');
        }
      }
    });
  };

  // Change role handler
  const handleChangeRole = (user: TenantUser) => {
    setSelectedUser(user);
    setSelectedRole(user.role);
    setChangeRoleModalVisible(true);
  };

  const confirmChangeRole = async () => {
    if (!selectedUser) return;
    try {
      await apiClient.put(`/api/v1/users/${selectedUser.uid}/role`, {
        role: selectedRole
      });
      message.success(`Role updated to ${selectedRole}`);
      setChangeRoleModalVisible(false);
      loadUsers();
    } catch (error) {
      console.error('Failed to change role:', error);
      message.error('Failed to change role');
    }
  };

  // Suspend user handler
  const handleSuspendUser = (user: TenantUser) => {
    Modal.confirm({
      title: `Suspend ${user.email}?`,
      content: 'This user will no longer be able to access the system.',
      okText: 'Suspend',
      okType: 'danger',
      onOk: async () => {
        try {
          await apiClient.put(`/api/v1/users/${user.uid}/status`, {
            status: 'suspended'
          });
          message.success('User suspended');
          loadUsers();
        } catch (error) {
          console.error('Failed to suspend user:', error);
          message.error('Failed to suspend user');
        }
      }
    });
  };

  // Activate user handler
  const handleActivateUser = (user: TenantUser) => {
    Modal.confirm({
      title: `Activate ${user.email}?`,
      content: 'This user will be able to access the system again.',
      okText: 'Activate',
      onOk: async () => {
        try {
          await apiClient.put(`/api/v1/users/${user.uid}/status`, {
            status: 'active'
          });
          message.success('User activated');
          loadUsers();
        } catch (error) {
          console.error('Failed to activate user:', error);
          message.error('Failed to activate user');
        }
      }
    });
  };

  const getActionMenu = (record: TenantUser): MenuProps => {
    console.log('getActionMenu called for user:', record.email, 'status:', record.status);
    const items: MenuProps['items'] = [];

    // Pending users: Approve or Reject
    if (record.status === 'pending') {
      items.push(
        {
          key: 'approve',
          label: 'Approve',
          icon: <CheckCircleOutlined />,
          onClick: () => handleApproveUser(record)
        },
        {
          key: 'reject',
          label: 'Reject',
          icon: <CloseCircleOutlined />,
          danger: true,
          onClick: () => handleRejectUser(record)
        }
      );
    }

    // Active users: Change role, Suspend, Delete
    if (record.status === 'active') {
      items.push(
        {
          key: 'change-role',
          label: 'Change Role',
          icon: <EditOutlined />,
          onClick: () => handleChangeRole(record)
        },
        {
          key: 'suspend',
          label: 'Suspend',
          icon: <StopOutlined />,
          onClick: () => handleSuspendUser(record)
        },
        {
          type: 'divider'
        },
        {
          key: 'delete',
          label: 'Delete',
          icon: <DeleteOutlined />,
          danger: true,
          onClick: () => handleDeleteUser(record)
        }
      );
    }

    // Suspended users: Activate or Delete
    if (record.status === 'suspended') {
      items.push(
        {
          key: 'activate',
          label: 'Activate',
          icon: <CheckCircleOutlined />,
          onClick: () => handleActivateUser(record)
        },
        {
          type: 'divider'
        },
        {
          key: 'delete',
          label: 'Delete',
          icon: <DeleteOutlined />,
          danger: true,
          onClick: () => handleDeleteUser(record)
        }
      );
    }

    return { items };
  };

  const columns: ColumnsType<TenantUser> = [
    {
      title: 'User',
      dataIndex: 'email',
      key: 'email',
      render: (text, record) => (
        <Space>
          <Avatar icon={<UserOutlined />} />
          <div>
            <div style={{ fontWeight: 500 }}>{record.name || record.displayName || text.split('@')[0]}</div>
            <div style={{ color: '#666', fontSize: '12px' }}>{text}</div>
          </div>
        </Space>
      ),
      sorter: (a, b) => a.email.localeCompare(b.email),
    },
    {
      title: 'Role',
      dataIndex: 'role',
      key: 'role',
      render: (role?: string) => {
        const roleColors: Record<string, string> = {
          super_admin: 'red',
          tenant_admin: 'orange',
          project_manager: 'blue',
          qa_engineer: 'green',
          viewer: 'default'
        };
        const label = role ? role.replace('_', ' ').toUpperCase() : '-';
        const color = role ? (roleColors[role] || 'default') : 'default';
        return <Tag color={color}>{label}</Tag>;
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
      render: (status?: string) => {
        const normalized = status || 'pending';
        const statusColors: Record<string, any> = {
          active: 'success',
          pending: 'warning',
          suspended: 'error',
          rejected: 'default'
        };
        const color = statusColors[normalized] || 'default';
        return <Tag color={color}>{normalized.toUpperCase()}</Tag>;
      },
      filters: [
        { text: 'Active', value: 'active' },
        { text: 'Pending', value: 'pending' },
        { text: 'Suspended', value: 'suspended' },
      ],
      onFilter: (value, record) => record.status === value,
    },
    {
      title: 'Requested Role',
      dataIndex: 'requested_role',
      key: 'requested_role',
      render: (requestedRole?: string) => {
        if (!requestedRole) return <span style={{ color: '#999' }}>-</span>;
        const roleColors: Record<string, string> = {
          project_manager: 'blue',
          qa_engineer: 'green',
          viewer: 'default'
        };
        const label = requestedRole.replace('_', ' ').toUpperCase();
        const color = roleColors[requestedRole] || 'default';
        return <Tag color={color}>{label}</Tag>;
      },
    },
    {
      title: 'Created',
      dataIndex: 'createdAt',
      key: 'createdAt',
      render: (date?: string) => date ? new Date(date).toLocaleDateString() : '-',
      sorter: (a, b) => {
        const dateA = a.createdAt ? new Date(a.createdAt).getTime() : 0;
        const dateB = b.createdAt ? new Date(b.createdAt).getTime() : 0;
        return dateA - dateB;
      },
    },
    {
      title: 'Actions',
      key: 'actions',
      width: 80,
      render: (_, record) => (
        <Dropdown 
          menu={{ items: getActionMenu(record).items }}
          trigger={['click']}
          placement="bottomRight"
        >
          <Button type="text" icon={<MoreOutlined />} />
        </Dropdown>
      ),
    },
  ];

  const filteredUsers = users.filter(user => {
    const matchesSearch = (user.displayName?.toLowerCase() || '').includes(searchText.toLowerCase()) ||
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
              onClick={() => navigate('/users-management/create-user')}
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
            <Select.Option value="pending">Pending</Select.Option>
            <Select.Option value="suspended">Suspended</Select.Option>
          </Select>
        </div>

        <Table
          columns={columns}
          dataSource={filteredUsers}
          rowKey="uid"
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
      
      {/* Approve User Modal */}
      <Modal
        title="Approve User"
        open={approveModalVisible}
        onOk={confirmApprove}
        onCancel={() => { setApproveModalVisible(false); setSelectedUser(null); }}
        okText="Approve"
        cancelText="Cancel"
      >
        <p>Approve <strong>{selectedUser?.email}</strong> with role:</p>
        <Select
          value={selectedRole}
          onChange={setSelectedRole}
          style={{ width: '100%', marginTop: 12 }}
        >
          <Select.Option value="viewer">Viewer</Select.Option>
          <Select.Option value="qa_engineer">QA Engineer</Select.Option>
          <Select.Option value="project_manager">Project Manager</Select.Option>
          <Select.Option value="tenant_admin">Tenant Admin</Select.Option>
        </Select>
      </Modal>

      {/* Change Role Modal */}
      <Modal
        title="Change User Role"
        open={changeRoleModalVisible}
        onOk={confirmChangeRole}
        onCancel={() => { setChangeRoleModalVisible(false); setSelectedUser(null); }}
        okText="Change Role"
        cancelText="Cancel"
      >
        <p>Change role for <strong>{selectedUser?.email}</strong>:</p>
        <Select
          value={selectedRole}
          onChange={setSelectedRole}
          style={{ width: '100%', marginTop: 12 }}
        >
          <Select.Option value="viewer">Viewer</Select.Option>
          <Select.Option value="qa_engineer">QA Engineer</Select.Option>
          <Select.Option value="project_manager">Project Manager</Select.Option>
          <Select.Option value="tenant_admin">Tenant Admin</Select.Option>
        </Select>
      </Modal>

      {/* Reject User Modal */}
      <Modal
        title="Reject User"
        open={rejectModalVisible}
        onOk={confirmReject}
        onCancel={() => { setRejectModalVisible(false); setSelectedUser(null); }}
        okText="Reject & Delete"
        okType="danger"
        cancelText="Cancel"
      >
        <p>Are you sure you want to reject and permanently delete <strong>{selectedUser?.email}</strong>?</p>
        <p style={{ color: '#ff4d4f', marginTop: 12 }}>
          ⚠️ This action cannot be undone. The user will be permanently removed from the system.
        </p>
      </Modal>
    </div>
  );
};

export default UsersListPage;
