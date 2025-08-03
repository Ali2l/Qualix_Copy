import React, { useState, useEffect } from 'react';
import {
  Table,
  Card,
  Button,
  Typography,
  Tag,
  Space,
  Popconfirm,
  message,
  Select,
  Empty,
  Spin,
} from 'antd';
import { CheckCircleOutlined, CloseCircleOutlined, UserOutlined } from '@ant-design/icons';
import { userService, UserProfile } from '../../services/userService';
import { useAuth } from '../../contexts/AuthContext';

// Interface for the backend response format from /api/v1/requests/pending
interface PendingAccessRequest {
  uid: string;
  name: string;
  email: string;
  requested_role: string;
  created_at: string;
}

const { Title } = Typography;
const { Option } = Select;

const UserApprovalPage: React.FC = () => {
  const [pendingUsers, setPendingUsers] = useState<UserProfile[]>([]);
  const [loading, setLoading] = useState<boolean>(true);
  const [selectedRole, setSelectedRole] = useState<Record<string, string>>({});
  const { currentUser } = useAuth();

  // Only super_admin can access this page
  const isSuperAdmin = currentUser?.role === 'super_admin';

  // Fetch pending users on component mount and set up periodic refresh
  useEffect(() => {
    fetchPendingUsers();
    
    // Refresh pending users list every 10 seconds
    const refreshInterval = setInterval(() => {
      fetchPendingUsers();
    }, 10000);
    
    return () => clearInterval(refreshInterval);
  }, []);

  const fetchPendingUsers = async () => {
    setLoading(true);
    try {
      const response = await userService.getPendingUsers();
      console.log('Pending users response:', response);
      
      // Ensure response.data exists and is an array
      if (response && response.data && Array.isArray(response.data)) {
        // Transform the data to match the expected format
        // Explicitly type the backend response as PendingAccessRequest[]
        const pendingRequests = response.data as unknown as PendingAccessRequest[];
        
        const transformedUsers: UserProfile[] = pendingRequests.map(request => ({
          uid: request.uid,
          email: request.email,
          displayName: request.name || 'Unknown', // Map name to displayName
          role: request.requested_role || '', // Required by UserProfile
          status: 'pending', // Add status field that component expects
          createdAt: request.created_at || new Date().toISOString(),
          approvedAt: null,
          approvedBy: null,
          // Store requested role in a data attribute for display
          // This is needed for the column to show it properly
          requestedRole: request.requested_role || 'Not specified'
        }));
        
        setPendingUsers(transformedUsers);
        console.log('Pending users set:', transformedUsers);
      } else {
        console.warn('Invalid or empty pending users data format:', response);
        setPendingUsers([]);
      }
    } catch (error) {
      console.error('Error fetching pending users:', error);
      message.error('Failed to load pending users');
      setPendingUsers([]);
    } finally {
      setLoading(false);
    }
  };

  const handleApproveUser = async (uid: string) => {
    try {
      // Get selected role or default to 'qa_engineer'
      const role = selectedRole[uid] || 'qa_engineer';
      
      await userService.approveUser(uid, role);
      message.success('User approved successfully');
      fetchPendingUsers(); // Refresh the list
    } catch (error) {
      console.error('Error approving user:', error);
      message.error('Failed to approve user');
    }
  };

  const handleRejectUser = async (uid: string) => {
    try {
      await userService.rejectUser(uid);
      message.success('User rejected successfully');
      fetchPendingUsers(); // Refresh the list
    } catch (error) {
      console.error('Error rejecting user:', error);
      message.error('Failed to reject user');
    }
  };

  const handleRoleChange = (uid: string, value: string) => {
    setSelectedRole({ ...selectedRole, [uid]: value });
  };

  const columns = [
    {
      title: 'Name',
      dataIndex: 'displayName',
      key: 'displayName',
      render: (text: string, record: UserProfile) => (
        <Space>
          <UserOutlined />
          <span>{text || 'N/A'}</span>
        </Space>
      ),
    },
    {
      title: 'Email',
      dataIndex: 'email',
      key: 'email',
    },
    {
      title: 'Registration Date',
      dataIndex: 'createdAt',
      key: 'createdAt',
      render: (date: string) => new Date(date).toLocaleString(),
    },
    {
      title: 'Status',
      dataIndex: 'status',
      key: 'status',
      render: (status: string) => (
        <Tag color={status === 'pending' ? 'gold' : status === 'approved' ? 'green' : 'red'}>
          {status.toUpperCase()}
        </Tag>
      ),
    },
    {
      title: 'Assign Role',
      key: 'role',
      render: (_: any, record: UserProfile) => (
        <Select
          defaultValue="qa_engineer"
          style={{ width: 150 }}
          onChange={(value) => handleRoleChange(record.uid, value)}
          value={selectedRole[record.uid] || 'qa_engineer'}
        >
          <Option value="viewer">Viewer</Option>
          <Option value="qa_engineer">QA Engineer</Option>
          <Option value="project_manager">Project Manager</Option>
          <Option value="tenant_admin">Tenant Admin</Option>
        </Select>
      ),
    },
    {
      title: 'Actions',
      key: 'actions',
      render: (_: any, record: UserProfile) => (
        <Space size="small">
          <Popconfirm
            title="Are you sure you want to approve this user?"
            onConfirm={() => handleApproveUser(record.uid)}
            okText="Yes"
            cancelText="No"
          >
            <Button type="primary" icon={<CheckCircleOutlined />}>
              Approve
            </Button>
          </Popconfirm>
          <Popconfirm
            title="Are you sure you want to reject this user?"
            onConfirm={() => handleRejectUser(record.uid)}
            okText="Yes"
            cancelText="No"
          >
            <Button danger icon={<CloseCircleOutlined />}>
              Reject
            </Button>
          </Popconfirm>
        </Space>
      ),
    },
  ];

  if (!isSuperAdmin) {
    return (
      <Card className="page-content">
        <Empty 
          description="You don't have permission to view this page" 
          image={Empty.PRESENTED_IMAGE_SIMPLE} 
        />
      </Card>
    );
  }

  return (
    <Card className="page-content">
      <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 16 }}>
        <Title level={3}>User Approval Requests</Title>
        <Button type="primary" onClick={fetchPendingUsers} loading={loading}>
          Refresh
        </Button>
      </div>
      
      <Spin spinning={loading}>
        {pendingUsers.length === 0 ? (
          <Empty description="No pending user approval requests" />
        ) : (
          <Table
            columns={columns}
            dataSource={pendingUsers}
            rowKey="uid"
            pagination={{ pageSize: 10 }}
          />
        )}
      </Spin>
    </Card>
  );
};

export default UserApprovalPage;
