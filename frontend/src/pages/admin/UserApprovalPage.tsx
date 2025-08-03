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
  Tabs,
  Badge,
  Tooltip,
  Statistic,
  Row,
  Col
} from 'antd';
import {
  CheckCircleOutlined,
  CloseCircleOutlined,
  UserOutlined,
  FilterOutlined,
  ReloadOutlined,
  ClockCircleOutlined
} from '@ant-design/icons';
import { userService, UserProfile } from '../../services/userService';
import { useAuth } from '../../contexts/AuthContext';

// Interface for the backend response format
interface AccessRequest {
  uid: string;
  name: string;
  email: string;
  requested_role: string;
  created_at: string;
  status?: string;
  role?: string;
  approved_at?: string | null;
  approved_by?: string | null;
  rejected_at?: string | null;
  rejected_by?: string | null;
}

const { Title } = Typography;
const { Option } = Select;
const { TabPane } = Tabs;

type UserStatus = 'pending' | 'approved' | 'rejected' | 'all';

const UserApprovalPage: React.FC = () => {
  const [activeTab, setActiveTab] = useState<string>('all');
  const [users, setUsers] = useState<UserProfile[]>([]); // All users
  const [loading, setLoading] = useState<boolean>(true);
  const [selectedRole, setSelectedRole] = useState<Record<string, string>>({});
  const [counts, setCounts] = useState<Record<string, number>>({
    pending: 0,
    approved: 0,
    rejected: 0,
    all: 0
  });
  
  const { currentUser } = useAuth();

  // Only super_admin can access this page
  const isSuperAdmin = currentUser?.role === 'super_admin';

  // Fetch users on component mount and set up periodic refresh
  useEffect(() => {
    fetchAllAccessRequests();
    
    // Refresh users list every 30 seconds
    const refreshInterval = setInterval(() => {
      fetchAllAccessRequests();
    }, 30000);
    
    return () => clearInterval(refreshInterval);
  }, []);

  // Helper function to transform backend data to UserProfile format
  const transformUserData = (data: any[]): UserProfile[] => {
    return data.map(user => ({
      uid: user.uid,
      email: user.email,
      displayName: user.name || user.displayName || 'Unknown',
      role: user.role || user.requested_role || '',
      // Map 'active' status to 'approved' for UI consistency
      status: user.status === 'active' ? 'approved' : user.status || 'pending',
      createdAt: user.created_at || user.createdAt || new Date().toISOString(),
      approvedAt: user.approved_at || user.approvedAt || null,
      approvedBy: user.approved_by || user.approvedBy || null,
      requestedRole: user.requested_role || user.requestedRole || 'Not specified',
      rejectedAt: user.rejected_at || user.rejectedAt || null,
      rejectedBy: user.rejected_by || user.rejectedBy || null
    }));
  };

  const fetchAllAccessRequests = async () => {
    setLoading(true);
    try {
      // Fetch all types of requests (pending, approved, rejected)
      const response = await userService.getAllAccessRequests();
      console.log('All access requests response:', response);
      
      // Ensure response.data exists and is an array
      if (response && response.data && Array.isArray(response.data)) {
        const transformedUsers = transformUserData(response.data);
        setUsers(transformedUsers);
        
        // Set counts based on the data
        const pendingCount = transformedUsers.filter(u => u.status === 'pending').length;
        const approvedCount = transformedUsers.filter(u => u.status === 'approved').length;
        const rejectedCount = transformedUsers.filter(u => u.status === 'rejected').length;
        
        setCounts({
          pending: pendingCount,
          approved: approvedCount,
          rejected: rejectedCount,
          all: transformedUsers.length
        });
        
        console.log('Users set:', transformedUsers);
      } else {
        console.warn('Invalid or empty users data format:', response);
        setUsers([]);
        setCounts({ pending: 0, approved: 0, rejected: 0, all: 0 });
      }
    } catch (error) {
      console.error('Error fetching access requests:', error);
      message.error('Failed to load user requests');
      setUsers([]);
      setCounts({ pending: 0, approved: 0, rejected: 0, all: 0 });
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
      fetchAllAccessRequests(); // Refresh the list
    } catch (error) {
      console.error('Error approving user:', error);
      message.error('Failed to approve user');
    }
  };

  const handleRejectUser = async (uid: string) => {
    try {
      await userService.rejectUser(uid);
      message.success('User rejected successfully');
      fetchAllAccessRequests(); // Refresh the list
    } catch (error) {
      console.error('Error rejecting user:', error);
      message.error('Failed to reject user');
    }
  };

  const handleRoleChange = (uid: string, value: string) => {
    setSelectedRole({ ...selectedRole, [uid]: value });
  };

  const getFilteredUsers = () => {
    if (activeTab === 'all') {
      return users;
    }
    if (activeTab === 'approved') {
      // Include users with both 'approved' and 'active' statuses for the approved tab
      return users.filter(user => user.status === 'approved' || user.status === 'active');
    }
    return users.filter(user => user.status === activeTab);
  };

  const statusColor = (status: string): string => {
    const colors: Record<string, string> = {
      pending: 'gold',
      approved: 'green',
      rejected: 'red'
    };
    return colors[status] || 'default';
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
      title: 'Requested Role',
      dataIndex: 'requestedRole',
      key: 'requestedRole',
      render: (role: string) => (
        <Tag color="blue">{role.toUpperCase()}</Tag>
      )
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
        <Tag color={statusColor(status)}>
          {status.toUpperCase()}
        </Tag>
      ),
    }
  ];
  
  // Only show Assign Role and Actions columns for pending users
  const pendingColumns = [
    ...columns,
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
    }
  ];
  
  const renderEmptyState = (status: string) => {
    const messages: Record<string, string> = {
      pending: "No pending user requests",
      approved: "No approved user requests",
      rejected: "No rejected user requests",
      all: "No user requests found"
    };
    return <Empty description={messages[status] || "No data"} />;
  };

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
    <Card className="approval-card" style={{ margin: '24px' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '16px' }}>
        <Title level={3}>User Access Requests</Title>
        <Button 
          type="primary" 
          onClick={fetchAllAccessRequests} 
          loading={loading}
          icon={<ReloadOutlined />}
        >
          Refresh
        </Button>
      </div>
      
      <Row gutter={16} style={{ marginBottom: 16 }}>
        <Col span={6}>
          <Card className="stat-card">
            <Statistic 
              title="Total Requests" 
              value={counts.all} 
              prefix={<UserOutlined />} 
            />
          </Card>
        </Col>
        <Col span={6}>
          <Card className="stat-card">
            <Statistic 
              title="Pending" 
              value={counts.pending} 
              prefix={<ClockCircleOutlined />}
              valueStyle={{ color: '#faad14' }} 
            />
          </Card>
        </Col>
        <Col span={6}>
          <Card className="stat-card">
            <Statistic 
              title="Approved" 
              value={counts.approved} 
              prefix={<CheckCircleOutlined />}
              valueStyle={{ color: '#52c41a' }} 
            />
          </Card>
        </Col>
        <Col span={6}>
          <Card className="stat-card">
            <Statistic 
              title="Rejected" 
              value={counts.rejected} 
              prefix={<CloseCircleOutlined />}
              valueStyle={{ color: '#f5222d' }} 
            />
          </Card>
        </Col>
      </Row>
      
      <Tabs 
        activeKey={activeTab} 
        onChange={setActiveTab}
        tabBarExtraContent={
          <Tooltip title="Filter options">
            <Button icon={<FilterOutlined />} disabled>
              Filter
            </Button>
          </Tooltip>
        }
      >
        <TabPane 
          tab={<Badge count={counts.all} offset={[10, 0]}><span>All Requests</span></Badge>} 
          key="all"
        >
          <Spin spinning={loading}>
            {getFilteredUsers().length === 0 ? (
              renderEmptyState('all')
            ) : (
              <Table
                columns={columns} // No action columns for all users view
                dataSource={getFilteredUsers()}
                rowKey="uid"
                pagination={{ pageSize: 10 }}
              />
            )}
          </Spin>
        </TabPane>
        
        <TabPane 
          tab={<Badge count={counts.approved} offset={[10, 0]}><span>Approved</span></Badge>} 
          key="approved"
        >
          <Spin spinning={loading}>
            {getFilteredUsers().length === 0 ? (
              renderEmptyState('approved')
            ) : (
              <Table
                columns={columns} // No action columns for approved users
                dataSource={getFilteredUsers()}
                rowKey="uid"
                pagination={{ pageSize: 10 }}
              />
            )}
          </Spin>
        </TabPane>
        
        <TabPane 
          tab={<Badge count={counts.rejected} offset={[10, 0]}><span>Rejected</span></Badge>} 
          key="rejected"
        >
          <Spin spinning={loading}>
            {getFilteredUsers().length === 0 ? (
              renderEmptyState('rejected')
            ) : (
              <Table
                columns={columns} // No action columns for rejected users
                dataSource={getFilteredUsers()}
                rowKey="uid"
                pagination={{ pageSize: 10 }}
              />
            )}
          </Spin>
        </TabPane>
        
        <TabPane 
          tab={<Badge count={counts.pending} offset={[10, 0]}><span>Pending</span></Badge>} 
          key="pending"
        >
          <Spin spinning={loading}>
            {getFilteredUsers().length === 0 ? (
              renderEmptyState('pending')
            ) : (
              <Table
                columns={pendingColumns} // Columns with approval/reject actions
                dataSource={getFilteredUsers()}
                rowKey="uid"
                pagination={{ pageSize: 10 }}
              />
            )}
          </Spin>
        </TabPane>
      </Tabs>
    </Card>
  );
};

export default UserApprovalPage;
