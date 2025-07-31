import React, { useState, useEffect } from 'react';
import { PageContainer } from '@ant-design/pro-components';
import { Card, Table, Button, Space, Tag, Tabs, Badge, Typography, Row, Col, Statistic, message } from 'antd';
import { EyeOutlined, CheckOutlined, CloseOutlined, ClockCircleOutlined, FileTextOutlined } from '@ant-design/icons';
import { requestsService } from '../../services/requests';

const { TabPane } = Tabs;
const { Title } = Typography;

const RequestsManagementPage: React.FC = () => {
  const [activeTab, setActiveTab] = useState('all');
  const [requests, setRequests] = useState<any[]>([]);
  const [loading, setLoading] = useState(false);
  const [counts, setCounts] = useState({ all: 0, pending: 0, approved: 0, rejected: 0 });

  // Load requests and counts
  useEffect(() => {
    const loadData = async () => {
      try {
        setLoading(true);
        const [requestsData, countsData] = await Promise.all([
          requestsService.getRequests({ limit: 100 }),
          requestsService.getRequestCounts()
        ]);
        
        // Transform requests to match component interface
        const transformedRequests = requestsData.data.map(req => ({
          id: req.id,
          type: 'access_request',
          title: `${req.requested_role} access request`,
          description: req.reason,
          status: req.status,
          priority: 'medium',
          requestedBy: req.email,
          createdAt: req.created_at,
          project: 'System Access'
        }));
        
        setRequests(transformedRequests);
        setCounts(countsData);
      } catch (error) {
        console.error('Error loading requests:', error);
        message.error('Failed to load requests');
      } finally {
        setLoading(false);
      }
    };
    
    loadData();
  }, []);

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
            onClick={() => console.log('View request:', record.id)}
          >
            View
          </Button>
          {record.status === 'pending' && (
            <>
              <Button 
                type="link" 
                icon={<CheckOutlined />}
                onClick={() => console.log('Approve request:', record.id)}
                style={{ color: 'green' }}
              >
                Approve
              </Button>
              <Button 
                type="link" 
                icon={<CloseOutlined />}
                onClick={() => console.log('Reject request:', record.id)}
                danger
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
            tab={<Badge count={counts.all} offset={[10, 0]}>All Requests</Badge>} 
            key="all" 
          />
          <TabPane 
            tab={<Badge count={counts.pending} offset={[10, 0]}>Pending</Badge>} 
            key="pending" 
          />
          <TabPane 
            tab={<Badge count={counts.approved} offset={[10, 0]}>Approved</Badge>} 
            key="approved" 
          />
          <TabPane 
            tab={<Badge count={counts.rejected} offset={[10, 0]}>Rejected</Badge>} 
            key="rejected" 
          />
        </Tabs>

        <Table
          columns={columns}
          dataSource={getFilteredRequests()}
          rowKey="id"
          pagination={{
            total: getFilteredRequests().length,
            pageSize: 10,
            showSizeChanger: true,
            showQuickJumper: true,
            showTotal: (total, range) => 
              `${range[0]}-${range[1]} of ${total} requests`
          }}
        />
      </Card>
    </PageContainer>
  );
};

export default RequestsManagementPage;