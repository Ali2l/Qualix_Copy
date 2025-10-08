import React, { useState, useEffect } from 'react';
import { Table, Card, Input, Select, Button, Tag, Typography, message, Dropdown, Modal, Avatar, Spin } from 'antd';
import type { MenuProps } from 'antd';
import { PlusOutlined, SearchOutlined, EditOutlined, DeleteOutlined, EyeOutlined, MoreOutlined } from '@ant-design/icons';
import { useNavigate } from 'react-router-dom';
import { apiClient } from '../../services/api';

const { Title } = Typography;
const { Option } = Select;

interface Tenant {
  id: string;
  name: string;
  slug: string;
  status: 'active' | 'inactive' | 'suspended';
  db_name: string;
  created_at: string;
  updated_at: string;
  onboarding_url: string;
  onboarding_url_local: string;
  has_logo?: boolean;
  logo_url?: string;
  logo_base64?: string;
  logo_mime_type?: string;
  logo?: {
    mime: string;
    data_base64: string;
  };
}

const TenantListPage: React.FC = () => {
  const [loading, setLoading] = useState(false);
  const [tenants, setTenants] = useState<Tenant[]>([]);
  const [filteredTenants, setFilteredTenants] = useState<Tenant[]>([]);
  const [searchText, setSearchText] = useState('');
  const [statusFilter, setStatusFilter] = useState<string>('all');
  const [deleteModalOpen, setDeleteModalOpen] = useState(false);
  const [deleteTarget, setDeleteTarget] = useState<{ id: string; name: string } | null>(null);
  const [deleteStats, setDeleteStats] = useState<{ projects: number; users: number; user_stories: number; test_cases: number } | null>(null);
  const [deleteStatsLoading, setDeleteStatsLoading] = useState(false);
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

  const handleDeleteTenant = (tenantId: string, tenantName: string) => {
    // Open controlled modal
    setDeleteTarget({ id: tenantId, name: tenantName });
    setDeleteModalOpen(true);
    // Load stats for confirmation details
    setDeleteStats(null);
    setDeleteStatsLoading(true);
    apiClient.get<{ tenant_id: string; tenant_name: string; stats: { projects: number; users: number; user_stories: number; test_cases: number } }>(`/api/v1/admin/tenants/${tenantId}/stats`)
      .then(res => {
        setDeleteStats(res.data.stats);
      })
      .catch(err => {
        console.error('Failed to load tenant stats:', err);
        setDeleteStats(null);
      })
      .finally(() => setDeleteStatsLoading(false));
  };

  const confirmDeleteTenant = async () => {
    if (!deleteTarget) return;
    try {
      await apiClient.delete(`/api/v1/admin/tenants/${deleteTarget.id}`);
      setTenants(prev => prev.filter(tenant => tenant.id !== deleteTarget.id));
      setFilteredTenants(prev => prev.filter(tenant => tenant.id !== deleteTarget.id));
      message.success('Tenant deleted successfully');
    } catch (error) {
      console.error('Error deleting tenant:', error);
      message.error('Failed to delete tenant');
    } finally {
      setDeleteModalOpen(false);
      setDeleteTarget(null);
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
    const d = new Date(dateString);
    const day = String(d.getDate()).padStart(2, '0');
    const month = String(d.getMonth() + 1).padStart(2, '0');
    const year = d.getFullYear();
    return `${day}/${month}/${year}`;
  };

  const columns = [
    {
      title: 'Logo',
      key: 'logo',
      width: 70,
      render: (_: any, record: Tenant) => {
        // Handle logo subdocument from backend
        let logoSrc = record.logo_url;
        
        // Check if logo is stored as subdocument with base64 data
        if (!logoSrc && record.logo && typeof record.logo === 'object') {
          const logoData = record.logo as any;
          if (logoData.data_base64) {
            logoSrc = `data:${logoData.mime || 'image/png'};base64,${logoData.data_base64}`;
          }
        }
        
        // Fallback to logo_base64 if exists at top level
        if (!logoSrc && record.logo_base64) {
          logoSrc = `data:${record.logo_mime_type || 'image/png'};base64,${record.logo_base64}`;
        }
        
        return (
          <Avatar
            size={40}
            src={logoSrc}
            style={{ backgroundColor: '#1890ff', fontSize: '18px' }}
          >
            {!logoSrc && record.name.charAt(0).toUpperCase()}
          </Avatar>
        );
      }
    },
    {
      title: 'Tenant',
      dataIndex: 'name',
      key: 'name',
      render: (text: string, record: Tenant) => (
        <div>
          <div style={{ fontWeight: 500 }}>{text}</div>
          <div style={{ fontSize: '12px', color: '#666' }}>{record.slug}.qualix.com</div>
        </div>
      ),
      sorter: (a: Tenant, b: Tenant) => a.name.localeCompare(b.name)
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
      width: 80,
      fixed: 'right' as const,
      render: (_: any, record: Tenant) => {
        const menuItems: MenuProps['items'] = [
          {
            key: 'view',
            icon: <EyeOutlined />,
            label: 'View',
            onClick: () => navigate(`/tenant-management/view/${record.id}`)
          },
          {
            key: 'edit',
            icon: <EditOutlined />,
            label: 'Edit',
            onClick: () => navigate(`/tenant-management/edit/${record.id}`)
          },
          {
            type: 'divider'
          },
          {
            key: 'delete',
            icon: <DeleteOutlined />,
            label: 'Delete',
            danger: true,
            onClick: () => {
              console.log('Delete clicked for:', record.name);
              handleDeleteTenant(record.id, record.name);
            }
          }
        ];

        return (
          <Dropdown menu={{ items: menuItems }} trigger={['click']} placement="bottomRight">
            <Button
              type="text"
              icon={<MoreOutlined />}
              style={{ fontSize: '20px' }}
            />
          </Dropdown>
        );
      }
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

      {/* Controlled Delete Modal */}
      <Modal
        title={`Delete Tenant: ${deleteTarget?.name ?? ''}?`}
        open={deleteModalOpen}
        onOk={confirmDeleteTenant}
        onCancel={() => { setDeleteModalOpen(false); setDeleteTarget(null); }}
        okText="Delete"
        okButtonProps={{ danger: true }}
        cancelText="Cancel"
        width={520}
      >
        <div>
          {deleteStatsLoading ? (
            <div style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
              <Spin size="small" /> <span>Loading tenant statistics...</span>
            </div>
          ) : (
            <>
              {deleteStats ? (
                <ul style={{ paddingLeft: 18, marginTop: 0 }}>
                  <li><strong>{deleteStats.projects}</strong> Projects</li>
                  <li><strong>{deleteStats.user_stories}</strong> User Stories</li>
                  <li><strong>{deleteStats.test_cases}</strong> Test Cases</li>
                  <li><strong>{deleteStats.users}</strong> Users</li>
                </ul>
              ) : (
                <p style={{ marginTop: 0 }}>Statistics are unavailable. Deletion will still proceed.</p>
              )}
            </>
          )}
          <p style={{ color: '#ff4d4f', marginTop: 12 }}>
            This action cannot be undone. Are you absolutely sure you want to proceed?
          </p>
        </div>
      </Modal>
    </div>
  );
};

export default TenantListPage;
