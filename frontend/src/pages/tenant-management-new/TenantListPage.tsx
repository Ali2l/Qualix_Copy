import React, { useState, useEffect } from 'react';
import { Table, Card, Input, Select, Button, Space, Tag, Typography, Popconfirm, message } from 'antd';
import { PlusOutlined, SearchOutlined, EditOutlined, DeleteOutlined, EyeOutlined } from '@ant-design/icons';
import { useNavigate } from 'react-router-dom';

const { Title } = Typography;
const { Option } = Select;

interface Tenant {
  id: string;
  name: string;
  subdomain: string;
  status: 'active' | 'inactive' | 'suspended';
  plan: 'basic' | 'pro' | 'enterprise';
  userCount: number;
  createdAt: string;
  adminEmail: string;
}

const TenantListPage: React.FC = () => {
  const [loading, setLoading] = useState(false);
  const [tenants, setTenants] = useState<Tenant[]>([]);
  const [filteredTenants, setFilteredTenants] = useState<Tenant[]>([]);
  const [searchText, setSearchText] = useState('');
  const [statusFilter, setStatusFilter] = useState<string>('all');
  const [planFilter, setPlanFilter] = useState<string>('all');
  const navigate = useNavigate();

  // Load tenants
  useEffect(() => {
    loadTenants();
  }, []);

  const loadTenants = async () => {
    setLoading(true);
    try {
      // TODO: Replace with actual API call to /api/admin/tenants
      await new Promise(resolve => setTimeout(resolve, 1000));
      
      const mockTenants: Tenant[] = [
        {
          id: '1',
          name: 'Acme Corporation',
          subdomain: 'acme',
          status: 'active',
          plan: 'enterprise',
          userCount: 125,
          createdAt: '2024-01-15',
          adminEmail: 'admin@acme.com'
        },
        {
          id: '2',
          name: 'Beta Industries',
          subdomain: 'beta',
          status: 'active',
          plan: 'pro',
          userCount: 45,
          createdAt: '2024-02-03',
          adminEmail: 'admin@beta.com'
        },
        {
          id: '3',
          name: 'Gamma LLC',
          subdomain: 'gamma',
          status: 'inactive',
          plan: 'basic',
          userCount: 12,
          createdAt: '2024-01-28',
          adminEmail: 'admin@gamma.com'
        },
        {
          id: '4',
          name: 'Delta Systems',
          subdomain: 'delta',
          status: 'suspended',
          plan: 'pro',
          userCount: 78,
          createdAt: '2024-03-10',
          adminEmail: 'admin@delta.com'
        }
      ];
      
      setTenants(mockTenants);
      setFilteredTenants(mockTenants);
    } catch (error) {
      console.error('Error loading tenants:', error);
      message.error('Failed to load tenants');
    } finally {
      setLoading(false);
    }
  };

  // Filter tenants based on search and filters
  useEffect(() => {
    let filtered = tenants;

    // Apply search filter
    if (searchText) {
      filtered = filtered.filter(tenant =>
        tenant.name.toLowerCase().includes(searchText.toLowerCase()) ||
        tenant.subdomain.toLowerCase().includes(searchText.toLowerCase()) ||
        tenant.adminEmail.toLowerCase().includes(searchText.toLowerCase())
      );
    }

    // Apply status filter
    if (statusFilter !== 'all') {
      filtered = filtered.filter(tenant => tenant.status === statusFilter);
    }

    // Apply plan filter
    if (planFilter !== 'all') {
      filtered = filtered.filter(tenant => tenant.plan === planFilter);
    }

    setFilteredTenants(filtered);
  }, [tenants, searchText, statusFilter, planFilter]);

  const handleDeleteTenant = async (tenantId: string) => {
    try {
      // TODO: Replace with actual API call
      await new Promise(resolve => setTimeout(resolve, 500));
      
      setTenants(prev => prev.filter(tenant => tenant.id !== tenantId));
      message.success('Tenant deleted successfully');
    } catch (error) {
      console.error('Error deleting tenant:', error);
      message.error('Failed to delete tenant');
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
      render: (_: any, record: Tenant) => (
        <div>
          <div style={{ fontWeight: 500 }}>{record.name}</div>
          <div style={{ fontSize: '12px', color: '#666' }}>
            {record.subdomain}.qualix.com
          </div>
        </div>
      )
    },
    {
      title: 'Status',
      dataIndex: 'status',
      key: 'status',
      render: (status: string) => (
        <Tag color={getStatusColor(status)}>
          {status.charAt(0).toUpperCase() + status.slice(1)}
        </Tag>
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
      title: 'Users',
      dataIndex: 'userCount',
      key: 'userCount',
      sorter: (a: Tenant, b: Tenant) => a.userCount - b.userCount
    },
    {
      title: 'Admin Email',
      dataIndex: 'adminEmail',
      key: 'adminEmail'
    },
    {
      title: 'Created',
      dataIndex: 'createdAt',
      key: 'createdAt',
      sorter: (a: Tenant, b: Tenant) => new Date(a.createdAt).getTime() - new Date(b.createdAt).getTime()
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
          <Popconfirm
            title="Delete Tenant"
            description="Are you sure you want to delete this tenant? This action cannot be undone."
            onConfirm={() => handleDeleteTenant(record.id)}
            okText="Delete"
            cancelText="Cancel"
            okType="danger"
          >
            <Button 
              type="link" 
              icon={<DeleteOutlined />}
              danger
            >
              Delete
            </Button>
          </Popconfirm>
        </Space>
      )
    }
  ];

  return (
    <div style={{ padding: '24px' }}>
      <div style={{ marginBottom: '24px', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <div>
          <Title level={2} style={{ margin: 0 }}>Tenant Management</Title>
          <p style={{ margin: '4px 0 0 0', color: '#666' }}>
            Manage all tenants and their configurations
          </p>
        </div>
        <Button 
          type="primary" 
          icon={<PlusOutlined />}
          onClick={() => navigate('/tenant-management-new/create')}
        >
          Add New Tenant
        </Button>
      </div>

      <Card>
        <div style={{ marginBottom: '16px', display: 'flex', gap: '16px', alignItems: 'center' }}>
          <Input
            placeholder="Search tenants..."
            prefix={<SearchOutlined />}
            value={searchText}
            onChange={(e) => setSearchText(e.target.value)}
            style={{ width: '300px' }}
          />
          <Select
            value={statusFilter}
            onChange={setStatusFilter}
            style={{ width: '120px' }}
          >
            <Option value="all">All Status</Option>
            <Option value="active">Active</Option>
            <Option value="inactive">Inactive</Option>
            <Option value="suspended">Suspended</Option>
          </Select>
          <Select
            value={planFilter}
            onChange={setPlanFilter}
            style={{ width: '120px' }}
          >
            <Option value="all">All Plans</Option>
            <Option value="basic">Basic</Option>
            <Option value="pro">Pro</Option>
            <Option value="enterprise">Enterprise</Option>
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
            showTotal: (total, range) => 
              `${range[0]}-${range[1]} of ${total} tenants`
          }}
        />
      </Card>
    </div>
  );
};

export default TenantListPage;
