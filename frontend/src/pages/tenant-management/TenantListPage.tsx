import React, { useState, useEffect } from 'react';
import { Table, Card, Input, Select, Button, Space, Tag, Typography, Popconfirm, message } from 'antd';
import { PlusOutlined, SearchOutlined, EditOutlined, DeleteOutlined, EyeOutlined, SettingOutlined } from '@ant-design/icons';
import { useNavigate } from 'react-router-dom';
import { apiClient } from '../../services/api';

const { Title } = Typography;
const { Option } = Select;

interface Tenant {
  id: string;
  name: string;
  slug: string;
  db_name: string;
  status: 'active' | 'inactive' | 'suspended';
  created_at: string;
  updated_at: string;
  onboarding_url: string;
  onboarding_url_local: string;
  has_logo?: boolean;
  logo_url?: string;
}

const TenantListPage: React.FC = () => {
  const [loading, setLoading] = useState(false);
  const [tenants, setTenants] = useState<Tenant[]>([]);
  const [filteredTenants, setFilteredTenants] = useState<Tenant[]>([]);
  const [searchText, setSearchText] = useState('');
  const [statusFilter, setStatusFilter] = useState<string>('all');
  const navigate = useNavigate();

  // Load tenants
  useEffect(() => {
    loadTenants();
  }, []);

  const loadTenants = async () => {
    setLoading(true);
    try {
      const response = await apiClient.get<{tenants: Tenant[]}>('/api/v1/admin/tenants/');
      const tenants = response.data.tenants || [];
      
      setTenants(tenants);
      setFilteredTenants(tenants);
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
        tenant.slug.toLowerCase().includes(searchText.toLowerCase())
      );
    }

    // Apply status filter
    if (statusFilter !== 'all') {
      filtered = filtered.filter(tenant => tenant.status === statusFilter);
    }

    // Apply status filter can be extended later if needed

    setFilteredTenants(filtered);
  }, [tenants, searchText, statusFilter]);

  const handleDeleteTenant = async (tenantId: string) => {
    try {
      await apiClient.delete(`/api/v1/admin/tenants/${tenantId}`);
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

  const formatDate = (dateString: string) => {
    if (!dateString) return '-';
    return new Date(dateString).toLocaleDateString();
  };

  const columns = [
    {
      title: 'Tenant',
      key: 'tenant',
      render: (_: any, record: Tenant) => (
        <div>
          <div style={{ fontWeight: 500 }}>{record.name}</div>
          <div style={{ fontSize: '12px', color: '#666' }}>
            {record.slug}.qualix.com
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
      title: 'Local URL',
      key: 'local_url',
      render: (_: any, record: Tenant) => (
        <a href={record.onboarding_url_local} target="_blank" rel="noopener noreferrer" style={{ fontSize: '12px' }}>
          {record.onboarding_url_local}
        </a>
      )
    },
    {
      title: 'Production URL',
      key: 'prod_url',
      render: (_: any, record: Tenant) => (
        <a href={record.onboarding_url} target="_blank" rel="noopener noreferrer" style={{ fontSize: '12px' }}>
          {record.onboarding_url}
        </a>
      )
    },
    {
      title: 'Created',
      dataIndex: 'created_at',
      key: 'created_at',
      render: (date: string) => formatDate(date),
      sorter: (a: Tenant, b: Tenant) => new Date(a.created_at).getTime() - new Date(b.created_at).getTime()
    },
    {
      title: 'Actions',
      key: 'actions',
      render: (_: any, record: Tenant) => (
        <Space>
          <Button 
            type="link" 
            icon={<EyeOutlined />}
            onClick={() => navigate(`/tenant-management/view/${record.id}`)}
          >
            View
          </Button>
          <Button 
            type="link" 
            icon={<EditOutlined />}
            onClick={() => navigate(`/tenant-management/edit/${record.id}`)}
          >
            Edit
          </Button>
          <Button 
            type="link" 
            icon={<SettingOutlined />}
            onClick={() => navigate(`/tenant-management/permissions`)}
          >
            Permissions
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
          onClick={() => navigate('/tenant-management/create')}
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
