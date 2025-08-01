import React, { useState, useEffect } from 'react';
import { PageContainer } from '@ant-design/pro-components';
import { Card, Table, Button, Space, Tag, Tabs, Badge, Row, Col, Statistic, message, Modal, Descriptions, Alert, Select } from 'antd';
import { EyeOutlined, CheckOutlined, CloseOutlined, ClockCircleOutlined, FileTextOutlined, UserOutlined, MailOutlined, TeamOutlined } from '@ant-design/icons';
import { requestsService } from '../../services/requests';
import { usersService, UserProfile } from '../../services/users';
import { useRoleAccess } from '../../hooks/useRoleAccess';

const { TabPane } = Tabs;

const RequestsManagementPage: React.FC = () => {
  const { canManageRequests, role } = useRoleAccess();
  const [activeTab, setActiveTab] = useState('user-approvals');
  const [requests, setRequests] = useState<any[]>([]);
  const [pendingUsers, setPendingUsers] = useState<UserProfile[]>([]);
  const [loading, setLoading] = useState(false);
  const [loadingUsers, setLoadingUsers] = useState(false);
  const [counts, setCounts] = useState({ all: 0, pending: 0, approved: 0, rejected: 0 });

  // Modal states
  const [detailsModalVisible, setDetailsModalVisible] = useState(false);
  const [selectedRequest, setSelectedRequest] = useState<any>(null);
  const [processingActions, setProcessingActions] = useState<Set<string>>(new Set());

  // User approval states
  const [approvalModalVisible, setApprovalModalVisible] = useState(false);
  const [selectedUser, setSelectedUser] = useState<UserProfile | null>(null);
  const [selectedRole, setSelectedRole] = useState<string>('qa_engineer');

  // Load requests and counts
  const loadData = async () => {
    try {
      setLoading(true);
      const [requestsData, countsData] = await Promise.all([
        requestsService.getRequests({ limit: 100 }),
        requestsService.getRequestCounts()
      ]);

      // Transform requests to match component interface - handle empty data
      const requestsArray = (requestsData?.data as any)?.data || [];
      const transformedRequests = requestsArray.map((req: any) => ({
        id: req.id,
        type: 'access_request',
        title: `${req.requested_role || 'Unknown'} access request`,
        description: req.reason || 'No reason provided',
        status: req.status || 'pending',
        priority: 'medium',
        requestedBy: req.email || 'Unknown',
        requestedByName: req.name || 'Unknown',
        requestedRole: req.requested_role || 'Unknown',
        reason: req.reason || 'No reason provided',
        createdAt: req.created_at || new Date().toISOString(),
        updatedAt: req.updated_at,
        updatedBy: req.updated_by,
        project: 'System Access'
      }));

      setRequests(transformedRequests);
      setCounts(countsData || { all: 0, pending: 0, approved: 0, rejected: 0 });
    } catch (error) {
      console.error('Error loading requests:', error);
      message.error('Failed to load requests');
      setRequests([]);
      setCounts({ all: 0, pending: 0, approved: 0, rejected: 0 });
    } finally {
      setLoading(false);
    }
  };

  // Load pending users
  const loadPendingUsers = async () => {
    try {
      setLoadingUsers(true);
      const response = await usersService.getPendingUsers();
      setPendingUsers(response?.data || []);
    } catch (error) {
      console.error('Error loading pending users:', error);
      message.error('Failed to load pending users');
      setPendingUsers([]);
    } finally {
      setLoadingUsers(false);
    }
  };

  useEffect(() => {
    loadData();
    loadPendingUsers();
  }, []);

  // Handle view request details
  const handleViewRequest = (request: any) => {
    setSelectedRequest(request);
    setDetailsModalVisible(true);
  };

  // Handle approve request
  const handleApproveRequest = async (requestId: string) => {
    setProcessingActions(prev => new Set(prev).add(requestId));
    try {
      await requestsService.updateRequestStatus(requestId, 'approved');
      message.success('Request approved successfully');
      await loadData(); // Reload data to reflect changes
    } catch (error) {
      console.error('Error approving request:', error);
      message.error('Failed to approve request');
    } finally {
      setProcessingActions(prev => {
        const newSet = new Set(prev);
        newSet.delete(requestId);
        return newSet;
      });
    }
  };

  // Handle reject request
  const handleRejectRequest = async (requestId: string) => {
    setProcessingActions(prev => new Set(prev).add(requestId));
    try {
      await requestsService.updateRequestStatus(requestId, 'rejected');
      message.success('Request rejected successfully');
      await loadData(); // Reload data to reflect changes
    } catch (error) {
      console.error('Error rejecting request:', error);
      message.error('Failed to reject request');
    } finally {
      setProcessingActions(prev => {
        const newSet = new Set(prev);
        newSet.delete(requestId);
        return newSet;
      });
    }
  };

  // Handle approve user
  const handleApproveUser = (user: UserProfile) => {
    setSelectedUser(user);
    setSelectedRole('qa_engineer'); // Default role
    setApprovalModalVisible(true);
  };

  // Handle reject user
  const handleRejectUser = async (user: UserProfile) => {
    Modal.confirm({
      title: 'Reject User',
      content: `Are you sure you want to reject ${user.displayName}?`,
      onOk: async () => {
        setProcessingActions(prev => new Set(prev).add(user.uid));
        try {
          await usersService.rejectUser(user.uid);
          message.success(`User ${user.displayName} rejected successfully`);
          await loadPendingUsers(); // Reload pending users
        } catch (error) {
          console.error('Error rejecting user:', error);
          message.error('Failed to reject user');
        } finally {
          setProcessingActions(prev => {
            const newSet = new Set(prev);
            newSet.delete(user.uid);
            return newSet;
          });
        }
      }
    });
  };

  // Confirm user approval
  const confirmApproval = async () => {
    if (!selectedUser) return;

    setProcessingActions(prev => new Set(prev).add(selectedUser.uid));
    try {
      await usersService.approveUser(selectedUser.uid, selectedRole);
      message.success(`User ${selectedUser.displayName} approved successfully with role ${selectedRole}`);
      setApprovalModalVisible(false);
      await loadPendingUsers(); // Reload pending users
    } catch (error) {
      console.error('Error approving user:', error);
      message.error('Failed to approve user');
    } finally {
      setProcessingActions(prev => {
        const newSet = new Set(prev);
        newSet.delete(selectedUser.uid);
        return newSet;
      });
    }
  };

  const getStatusColor = (status: string) => {
    const colorMap = {
      pending: 'orange',
      approved: 'green',
      rejected: 'red',
      in_progress: 'blue'
    };
    return colorMap[status as keyof typeof colorMap] || 'default';
  };

  const getPriorityColor = (priority: string) => {
    const colorMap = {
      low: 'blue',
      medium: 'orange',
      high: 'red',
      critical: 'purple'
    };
    return colorMap[priority as keyof typeof colorMap] || 'default';
  };

  const getTypeIcon = (type: string) => {
    const iconMap = {
      test_generation: <FileTextOutlined />,
      story_review: <EyeOutlined />,
      approval: <CheckOutlined />
    };
    return iconMap[type as keyof typeof iconMap] || <ClockCircleOutlined />;
  };

  const columns = [
    {
      title: 'Type',
      dataIndex: 'type',
      key: 'type',
      render: (type: string) => (
        <Space>
          {getTypeIcon(type)}
          <span>{type.replace('_', ' ').toUpperCase()}</span>
        </Space>
      )
    },
    {
      title: 'Title',
      dataIndex: 'title',
      key: 'title',
      render: (text: string) => <strong>{text}</strong>
    },
    {
      title: 'Project',
      dataIndex: 'project',
      key: 'project'
    },
    {
      title: 'Requested By',
      dataIndex: 'requestedBy',
      key: 'requestedBy'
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
      title: 'Priority',
      dataIndex: 'priority',
      key: 'priority',
      render: (priority: string) => (
        <Tag color={getPriorityColor(priority)}>
          {priority.toUpperCase()}
        </Tag>
      )
    },
    {
      title: 'Created',
      dataIndex: 'createdAt',
      key: 'createdAt',
      render: (date: string) => new Date(date).toLocaleDateString()
    },
    {
      title: 'Actions',
      key: 'actions',
      render: (_: any, record: any) => (
        <Space size="middle">
          <Button
            type="link"
            icon={<EyeOutlined />}
            onClick={() => handleViewRequest(record)}
          >
            View
          </Button>
          {record.status === 'pending' && (
            <>
              <Button
                type="link"
                icon={<CheckOutlined />}
                onClick={() => handleApproveRequest(record.id)}
                style={{ color: 'green' }}
                loading={processingActions.has(record.id)}
              >
                Approve
              </Button>
              <Button
                type="link"
                icon={<CloseOutlined />}
                onClick={() => handleRejectRequest(record.id)}
                danger
                loading={processingActions.has(record.id)}
              >
                Reject
              </Button>
            </>
          )}
        </Space>
      )
    }
  ];

  const getFilteredRequests = () => {
    if (activeTab === 'all') return requests;
    return requests.filter(request => request.status === activeTab);
  };

  const userApprovalColumns = [
    {
      title: 'Display Name',
      dataIndex: 'displayName',
      key: 'displayName',
      render: (text: string) => (
        <Space>
          <UserOutlined />
          <strong>{text}</strong>
        </Space>
      )
    },
    {
      title: 'Email',
      dataIndex: 'email',
      key: 'email',
      render: (text: string) => (
        <Space>
          <MailOutlined />
          {text}
        </Space>
      )
    },
    {
      title: 'Role',
      dataIndex: 'status',
      key: 'status',
      render: () => (
        <Tag color="orange">PENDING</Tag>
      )
    },
    {
      title: 'Created At',
      dataIndex: 'createdAt',
      key: 'createdAt',
      render: (date: string) => new Date(date).toLocaleDateString()
    },
    {
      title: 'Actions',
      key: 'actions',
      render: (_: any, record: UserProfile) => (
        <Space size="middle">
          <Button
            type="primary"
            icon={<CheckOutlined />}
            onClick={() => handleApproveUser(record)}
            loading={processingActions.has(record.uid)}
            size="small"
          >
            Approve
          </Button>
          <Button
            danger
            icon={<CloseOutlined />}
            onClick={() => handleRejectUser(record)}
            loading={processingActions.has(record.uid)}
            size="small"
          >
            Reject
          </Button>
        </Space>
      )
    }
  ];

  // Show access denied if user doesn't have permission
  if (!canManageRequests()) {
    return (
      <PageContainer title="Access Denied">
        <Alert
          message="Access Denied"
          description={`Your current role (${role}) doesn't have permission to manage requests. Only super administrators can access this page.`}
          type="error"
          showIcon
        />
      </PageContainer>
    );
  }

  return (
    <PageContainer
      title="Requests Management"
      subTitle="Manage and track all test generation and review requests"
    >
      {/* Summary Statistics */}
      <Row gutter={[16, 16]} style={{ marginBottom: 24 }}>
        <Col xs={24} sm={6}>
          <Card>
            <Statistic
              title="Total Requests"
              value={counts.all}
              prefix={<FileTextOutlined />}
              valueStyle={{ color: '#1890ff' }}
            />
          </Card>
        </Col>
        <Col xs={24} sm={6}>
          <Card>
            <Statistic
              title="Pending"
              value={counts.pending}
              prefix={<ClockCircleOutlined />}
              valueStyle={{ color: '#faad14' }}
            />
          </Card>
        </Col>
        <Col xs={24} sm={6}>
          <Card>
            <Statistic
              title="Approved"
              value={counts.approved}
              prefix={<CheckOutlined />}
              valueStyle={{ color: '#52c41a' }}
            />
          </Card>
        </Col>
        <Col xs={24} sm={6}>
          <Card>
            <Statistic
              title="Rejected"
              value={counts.rejected}
              prefix={<CloseOutlined />}
              valueStyle={{ color: '#ff4d4f' }}
            />
          </Card>
        </Col>
      </Row>

      <Card>
        <Tabs activeKey={activeTab} onChange={setActiveTab}>
          <TabPane
            tab={<Badge count={pendingUsers.length} size="small" offset={[10, 0]}><TeamOutlined /> User Approvals</Badge>}
            key="user-approvals"
          />
          <TabPane
            tab={<Badge count={counts.all} size="small" offset={[10, 0]}>All Requests</Badge>}
            key="all"
          />
          <TabPane
            tab={<Badge count={counts.pending} size="small" offset={[10, 0]}>Pending</Badge>}
            key="pending"
          />
          <TabPane
            tab={<Badge count={counts.approved} size="small" offset={[10, 0]}>Approved</Badge>}
            key="approved"
          />
          <TabPane
            tab={<Badge count={counts.rejected} size="small" offset={[10, 0]}>Rejected</Badge>}
            key="rejected"
          />
        </Tabs>

        {activeTab === 'user-approvals' ? (
          <Table
            columns={userApprovalColumns}
            dataSource={pendingUsers}
            rowKey="uid"
            loading={loadingUsers}
            pagination={{
              total: pendingUsers.length,
              pageSize: 10,
              showSizeChanger: true,
              showQuickJumper: true,
              showTotal: (total, range) =>
                `${range[0]}-${range[1]} of ${total} pending users`
            }}
          />
        ) : (
          <Table
            columns={columns}
            dataSource={getFilteredRequests()}
            rowKey="id"
            loading={loading}
            pagination={{
              total: getFilteredRequests().length,
              pageSize: 10,
              showSizeChanger: true,
              showQuickJumper: true,
              showTotal: (total, range) =>
                `${range[0]}-${range[1]} of ${total} requests`
            }}
          />
        )}
      </Card>

      {/* Request Details Modal */}
      <Modal
        title={
          <Space>
            <UserOutlined />
            <span>Request Details</span>
          </Space>
        }
        open={detailsModalVisible}
        onCancel={() => setDetailsModalVisible(false)}
        width={700}
        footer={[
          <Button key="close" onClick={() => setDetailsModalVisible(false)}>
            Close
          </Button>,
          ...(selectedRequest?.status === 'pending' ? [
            <Button
              key="reject"
              danger
              icon={<CloseOutlined />}
              onClick={() => {
                handleRejectRequest(selectedRequest.id);
                setDetailsModalVisible(false);
              }}
              loading={processingActions.has(selectedRequest?.id)}
            >
              Reject
            </Button>,
            <Button
              key="approve"
              type="primary"
              icon={<CheckOutlined />}
              onClick={() => {
                handleApproveRequest(selectedRequest.id);
                setDetailsModalVisible(false);
              }}
              loading={processingActions.has(selectedRequest?.id)}
            >
              Approve
            </Button>
          ] : [])
        ]}
      >
        {selectedRequest && (
          <Descriptions column={1} bordered>
            <Descriptions.Item label="Request ID">
              {selectedRequest.id}
            </Descriptions.Item>
            <Descriptions.Item label="Requester Name">
              <Space>
                <UserOutlined />
                {selectedRequest.requestedByName}
              </Space>
            </Descriptions.Item>
            <Descriptions.Item label="Email">
              <Space>
                <MailOutlined />
                {selectedRequest.requestedBy}
              </Space>
            </Descriptions.Item>
            <Descriptions.Item label="Requested Role">
              <Tag color="blue">{selectedRequest.requestedRole?.toUpperCase()}</Tag>
            </Descriptions.Item>
            <Descriptions.Item label="Status">
              <Tag color={getStatusColor(selectedRequest.status)}>
                {selectedRequest.status?.toUpperCase()}
              </Tag>
            </Descriptions.Item>
            <Descriptions.Item label="Reason">
              {selectedRequest.reason}
            </Descriptions.Item>
            <Descriptions.Item label="Created At">
              {new Date(selectedRequest.createdAt).toLocaleString()}
            </Descriptions.Item>
            {selectedRequest.updatedAt && (
              <Descriptions.Item label="Updated At">
                {new Date(selectedRequest.updatedAt).toLocaleString()}
              </Descriptions.Item>
            )}
            {selectedRequest.updatedBy && (
              <Descriptions.Item label="Updated By">
                {selectedRequest.updatedBy}
              </Descriptions.Item>
            )}
          </Descriptions>
        )}
      </Modal>

      {/* User Approval Modal */}
      <Modal
        title={
          <Space>
            <TeamOutlined />
            <span>Approve User</span>
          </Space>
        }
        open={approvalModalVisible}
        onCancel={() => setApprovalModalVisible(false)}
        onOk={confirmApproval}
        okText="Approve"
        cancelText="Cancel"
        confirmLoading={selectedUser ? processingActions.has(selectedUser.uid) : false}
      >
        {selectedUser && (
          <div>
            <Descriptions column={1} bordered style={{ marginBottom: 16 }}>
              <Descriptions.Item label="Name">
                <Space>
                  <UserOutlined />
                  {selectedUser.displayName}
                </Space>
              </Descriptions.Item>
              <Descriptions.Item label="Email">
                <Space>
                  <MailOutlined />
                  {selectedUser.email}
                </Space>
              </Descriptions.Item>
              <Descriptions.Item label="Created At">
                {new Date(selectedUser.createdAt).toLocaleString()}
              </Descriptions.Item>
            </Descriptions>

            <div style={{ marginTop: 16 }}>
              <label style={{ display: 'block', marginBottom: 8, fontWeight: 'bold' }}>
                Assign Role:
              </label>
              <Select
                value={selectedRole}
                onChange={setSelectedRole}
                style={{ width: '100%' }}
                placeholder="Select a role"
              >
                <Select.Option value="qa_engineer">QA Engineer</Select.Option>
                <Select.Option value="project_manager">Project Manager</Select.Option>
                <Select.Option value="tenant_admin">Tenant Admin</Select.Option>
                <Select.Option value="viewer">Viewer</Select.Option>
              </Select>
            </div>
          </div>
        )}
      </Modal>
    </PageContainer>
  );
};

export default RequestsManagementPage;