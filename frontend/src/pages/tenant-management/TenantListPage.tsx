import React, { useState, useEffect } from 'react';
import { Card, Table, Button, Tag, Space, Input, Select, message, Modal } from 'antd';
import { 
  PlusOutlined, 
  ReloadOutlined, 
  SearchOutlined, 
  EditOutlined, 
  DeleteOutlined,
  EyeOutlined,
  TeamOutlined
} from '@ant-design/icons';
import { useNavigate } from 'react-router-dom';

interface Tenant {
  id: string;
  name: string;
  subdomain: string;
  status: 'active' | 'inactive' | 'suspended';
  userCount: number;
  createdAt: string;
  plan: 'basic' | 'pro' | 'enterprise';
}

const TenantListPage: React.FC = () => {
  const [tenants, setTenants] = useState<Tenant[]>([]);
  const [loading, setLoading] = useState(false);
  const [searchText, setSearchText] = useState('');
  const [statusFilter, setStatusFilter] = useState<string>('all');
  const [planFilter, setPlanFilter] = useState<string>('all');
  const navigate = useNavigate();

  const loadTenants = async () => {
    setLoading(true);
    try {
      // Mock API call - replace with actual API
      await new Promise(resolve => setTimeout(resolve, 1000));
      
      const mockTenants: Tenant[] = [
        {
          id: '1',
          name: 'Acme Corporation',
          subdomain: 'acme',
          status: 'active',
          userCount: 25,
          createdAt: '2024-01-15',
          plan: 'enterprise'
        },
        {
          id: '2',
          name: 'Beta Industries',
          subdomain: 'beta',
          status: 'active',
          userCount: 12,
          createdAt: '2024-02-20',
          plan: 'pro'
        },
        {
          id: '3',
          name: 'Gamma LLC',
          subdomain: 'gamma',
          status: 'inactive',
          userCount: 8,
          createdAt: '2024-01-30',
          plan: 'basic'
        }
      ];
      
      setTenants(mockTenants);
    } catch (error) {
      message.error('Failed to load tenants');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadTenants();
  }, []);

  const handleDelete = (tenantId: string, tenantName: string) => {
    Modal.confirm({
      title: 'Delete Tenant',
      content: `Are you sure you want to delete tenant "${tenantName}"? This action cannot be undone.`,
      onOk: async () => {
        try {
          // Mock API call
          await new Promise(resolve => setTimeout(resolve, 500));
          message.success('Tenant deleted successfully');
          loadTenants();
        } catch (error) {
          message.error('Failed to delete tenant');
        }
      }
    });
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'active': return 'green';
      case 'inactive': return 'orange';
      case 'suspended': return 'red';
      default: return 'default';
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
      title: 'Tenant Name',
      dataIndex: 'name',
      key: 'name',
      render: (name: string, record: Tenant) => (
        <div>
          <div style={{ fontWeight: 500 }}>{name}</div>
          <div style={{ fontSize: '12px', color: '#666' }}>{record.subdomain}.qualix.com</div>
        </div>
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
      title: 'Users',
      dataIndex: 'userCount',
      key: 'userCount',
      render: (count: number) => (
        <span>{count} users</span>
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
      render: (_: any, record: Tenant) => (
        <Space>
          <Button 
            type="link" 
            icon={<EyeOutlined />} 
            onClick={() => navigate(`/tenant-management-new/view/${record.id}`)}
          >
            View
          </Button>
          <Button 
            type="link" 
            icon={<EditOutlined />} 
            onClick={() => navigate(`/tenant-management-new/edit/${record.id}`)}
          >
            Edit
          </Button>
          <Button 
            type="link" 
            danger 
            icon={<DeleteOutlined />}
            onClick={() => handleDelete(record.id, record.name)}
          >
            Delete
          </Button>
        </Space>
      )
    }
  ];

  const filteredTenants = tenants.filter(tenant => {
    const matchesSearch = tenant.name.toLowerCase().includes(searchText.toLowerCase()) ||
                         tenant.subdomain.toLowerCase().includes(searchText.toLowerCase());
    const matchesStatus = statusFilter === 'all' || tenant.status === statusFilter;
    const matchesPlan = planFilter === 'all' || tenant.plan === planFilter;
    return matchesSearch && matchesStatus && matchesPlan;
  });

  return (
    <div style={{ padding: '24px' }}>
      <Card>
        <div style={{ marginBottom: '16px', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          <div>
            <h2 style={{ margin: 0 }}>
              <TeamOutlined style={{ marginRight: '8px', color: '#1890ff' }} />
              Tenant Management
            </h2>
            <p style={{ margin: '4px 0 0 0', color: '#666' }}>
              Manage tenants, their configurations, and access • {tenants.length} total tenants
            </p>
          </div>
          <Space>
            <Button icon={<ReloadOutlined />} onClick={loadTenants} loading={loading}>
              Refresh
            </Button>
            <Button 
              type="primary" 
              icon={<PlusOutlined />}
              onClick={() => navigate('/tenant-management-new/create')}
            >
              Create Tenant
            </Button>
          </Space>
        </div>

        <div style={{ marginBottom: '16px', display: 'flex', gap: '12px', flexWrap: 'wrap' }}>
          <Input
            placeholder="Search by name or subdomain..."
            prefix={<SearchOutlined />}
            value={searchText}
            onChange={(e) => setSearchText(e.target.value)}
            style={{ width: 300 }}
            allowClear
          />
          <Select
            value={statusFilter}
            onChange={setStatusFilter}
            style={{ width: 150 }}
            placeholder="Filter by status"
          >
            <Select.Option value="all">All Status</Select.Option>
            <Select.Option value="active">Active</Select.Option>
            <Select.Option value="inactive">Inactive</Select.Option>
            <Select.Option value="suspended">Suspended</Select.Option>
          </Select>
          <Select
            value={planFilter}
            onChange={setPlanFilter}
            style={{ width: 150 }}
            placeholder="Filter by plan"
          >
            <Select.Option value="all">All Plans</Select.Option>
            <Select.Option value="basic">Basic</Select.Option>
            <Select.Option value="pro">Pro</Select.Option>
            <Select.Option value="enterprise">Enterprise</Select.Option>
          </Select>
        </div>

        <Table
          columns={columns}
          dataSource={filteredTenants}
          rowKey="id"
          loading={loading}
          pagination={{
            pageSize: 10,
            showSizeChanger: true,
            showQuickJumper: true,
            showTotal: (total) => `Total ${total} tenants`
          }}
        />
      </Card>
    </div>
  );
};

export default TenantListPage;
