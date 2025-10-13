import React, { useState, useEffect, useCallback } from 'react';
import { 
  Card, Table, Tag, Space, Button, message, Typography, Alert, Modal, 
  Row, Col, Switch, Badge, Spin, Collapse 
} from 'antd';
import { 
  UserOutlined, SafetyOutlined, SettingOutlined, ReloadOutlined, 
  CheckCircleOutlined, MinusCircleOutlined 
} from '@ant-design/icons';
import type { ColumnsType } from 'antd/es/table';
import { permissionsApi, PermissionMetadata } from '../../services/permissionsApi';
import { apiClient } from '../../services/api';

const { Title, Text } = Typography;
const { Panel } = Collapse;

interface User {
  uid: string;
  email: string;
  name: string;
  role: string;
  status: string;
  has_permission_overrides?: boolean;
  permission_override_count?: number;
  permissions_updated_at?: string;
  permissions_updated_by?: string;
}

const UserPermissionsPage: React.FC = () => {
  const [users, setUsers] = useState<User[]>([]);
  const [permissionMetadata, setPermissionMetadata] = useState<PermissionMetadata | null>(null);
  const [loading, setLoading] = useState(false);
  
  // Modal state
  const [modalVisible, setModalVisible] = useState(false);
  const [selectedUser, setSelectedUser] = useState<User | null>(null);
  const [modalLoading, setModalLoading] = useState(false);
  const [userPermissions, setUserPermissions] = useState<Record<string, boolean>>({});
  const [userOverrides, setUserOverrides] = useState<Record<string, boolean>>({});
  const [roleDefaults, setRoleDefaults] = useState<Record<string, boolean>>({});

  // Load users from API
  const loadUsers = useCallback(async () => {
    setLoading(true);
    try {
      const response = await apiClient.get('/api/v1/users/');
      const userData = (response.data as any)?.data || [];
      setUsers(userData);
      
      const metadata = await permissionsApi.getPermissionMetadata();
      setPermissionMetadata(metadata);
      
      message.success('Users loaded successfully');
    } catch (error) {
      console.error('Failed to load users:', error);
      message.error('Failed to load users');
    } finally {
      setLoading(false);
    }
  }, []);

  // Open permissions modal for a user
  const openPermissionsModal = async (user: User) => {
    setSelectedUser(user);
    setModalVisible(true);
    setModalLoading(true);
    
    try {
      // Load user's current permissions
      const permData = await permissionsApi.getUserPermissions(user.uid);
      setUserPermissions(permData.permissions);
      setUserOverrides(permData.overrides);
      
      // Get role defaults
      if (permissionMetadata) {
        const defaults = permissionMetadata.roles[user.role] || {};
        setRoleDefaults(defaults);
      }
    } catch (error) {
      console.error('Failed to load user permissions:', error);
      message.error('Failed to load user permissions');
    } finally {
      setModalLoading(false);
    }
  };

  // Handle permission toggle in modal
  const handlePermissionToggle = async (permission: string, value: boolean) => {
    if (!selectedUser) return;
    
    try {
      await permissionsApi.updateUserPermission(selectedUser.uid, permission, value);
      
      // Update local state
      setUserPermissions(prev => ({ ...prev, [permission]: value }));
      
      // Update overrides - if matches role default, remove override, else add it
      const roleDefault = roleDefaults[permission] || false;
      setUserOverrides(prev => {
        const newOverrides = { ...prev };
        if (value === roleDefault) {
          delete newOverrides[permission];
        } else {
          newOverrides[permission] = value;
        }
        return newOverrides;
      });
      
      message.success('Permission updated successfully');
    } catch (error) {
      console.error('Failed to update permission:', error);
      message.error('Failed to update permission');
    }
  };

  // Reset all permissions to role defaults
  const handleResetAllPermissions = async () => {
    if (!selectedUser) return;
    
    Modal.confirm({
      title: 'Reset All Permissions',
      content: `Are you sure you want to reset all permissions for ${selectedUser.name} to their role defaults?`,
      okText: 'Reset',
      okType: 'danger',
      onOk: async () => {
        try {
          await permissionsApi.resetUserPermissions(selectedUser.uid);
          
          // Reload permissions
          setUserPermissions(roleDefaults);
          setUserOverrides({});
          
          message.success('All permissions reset to role defaults');
        } catch (error) {
          console.error('Failed to reset permissions:', error);
          message.error('Failed to reset permissions');
        }
      }
    });
  };

  useEffect(() => {
    loadUsers();
  }, [loadUsers]);

  // Group permissions by category
  const getPermissionsByCategory = () => {
    if (!permissionMetadata) return {};
    
    const grouped: Record<string, string[]> = {};
    
    // Use predefined categories or create default ones
    const categories = permissionMetadata.categories || {
      'Core Features': ['dashboard', 'generate_tests', 'approve_tests'],
      'User Management': ['manage_users', 'edit_users', 'delete_users'],
      'Project Management': ['manage_projects', 'view_projects'],
      'System': ['settings', 'reports', 'audit_logs'],
      'Advanced': ['admin_dashboard', 'manage_tenants']
    };
    
    Object.entries(categories).forEach(([category, permissions]) => {
      grouped[category] = permissions.filter(p => 
        permissionMetadata.permissions.includes(p)
      );
    });
    
    return grouped;
  };

  // Clean table columns with better spacing
  const columns: ColumnsType<User> = [
    {
      title: 'User',
      key: 'user',
      width: '35%',
      render: (_, record) => (
        <Space>
          <UserOutlined />
          <div>
            <div style={{ fontWeight: 500 }}>{record.name}</div>
            <div style={{ color: '#666', fontSize: '12px' }}>{record.email}</div>
          </div>
        </Space>
      ),
    },
    {
      title: 'Role',
      dataIndex: 'role',
      key: 'role',
      width: '20%',
      render: (role: string, record) => (
        <Space direction="vertical" size="small">
          <Tag color="blue">{role.replace('_', ' ').toUpperCase()}</Tag>
          {record.has_permission_overrides && (
            <Badge 
              count={record.permission_override_count} 
              style={{ backgroundColor: '#f50' }}
            >
              <Text style={{ fontSize: '11px', color: '#f50' }}>Custom permissions</Text>
            </Badge>
          )}
        </Space>
      ),
    },
    {
      title: 'Status',
      dataIndex: 'status',
      key: 'status',
      width: '15%',
      render: (status: string) => (
        <Tag color={status === 'active' ? 'green' : 'default'}>
          {status.toUpperCase()}
        </Tag>
      ),
    },
    {
      title: 'Actions',
      key: 'actions',
      width: '30%',
      align: 'center',
      render: (_, record) => (
        <Button
          type="primary"
          icon={<SettingOutlined />}
          onClick={() => openPermissionsModal(record)}
          style={{ width: '180px' }}
        >
          Manage Permissions
        </Button>
      ),
    },
  ];

  return (
    <div style={{ padding: '24px' }}>
      <Card>
        <div style={{ marginBottom: '24px' }}>
          <Title level={2} style={{ margin: 0 }}>
            <SafetyOutlined /> User Permissions
          </Title>
          <p style={{ margin: '8px 0 0 0', color: '#666' }}>
            Manage individual user permissions and roles
          </p>
        </div>

        <Alert
          message="Clean Permission Management"
          description="Click 'Manage Permissions' to open a detailed modal for each user. View and modify permissions with clear visual indicators for custom overrides."
          type="info"
          showIcon
          style={{ marginBottom: '16px' }}
        />
        
        <Table
          columns={columns}
          dataSource={users}
          rowKey="uid"
          loading={loading}
          pagination={{
            pageSize: 10,
            showSizeChanger: true,
            showQuickJumper: true,
            showTotal: (total, range) => `${range[0]}-${range[1]} of ${total} users`,
          }}
          size="middle"
          tableLayout="fixed"
        />
      </Card>

      {/* Permissions Management Modal */}
      <Modal
        title={
          <Space>
            <SettingOutlined />
            <span>Manage Permissions - {selectedUser?.name}</span>
            {selectedUser && (
              <Tag color="blue">{selectedUser.role.replace('_', ' ').toUpperCase()}</Tag>
            )}
          </Space>
        }
        open={modalVisible}
        onCancel={() => setModalVisible(false)}
        width={800}
        footer={[
          <Button key="reset" danger icon={<ReloadOutlined />} onClick={handleResetAllPermissions}>
            Reset All to Role Defaults
          </Button>,
          <Button key="close" onClick={() => setModalVisible(false)}>
            Close
          </Button>
        ]}
      >
        {modalLoading ? (
          <div style={{ textAlign: 'center', padding: '40px' }}>
            <Spin size="large" />
            <p style={{ marginTop: '16px' }}>Loading user permissions...</p>
          </div>
        ) : (
          <div>
            <Alert
              message="Permission Legend"
              description={
                <div>
                  <div><CheckCircleOutlined style={{ color: '#52c41a' }} /> Green = Enabled</div>
                  <div><MinusCircleOutlined style={{ color: '#d9d9d9' }} /> Gray = Disabled</div>
                  <div style={{ marginTop: '8px' }}>
                    <Badge status="processing" text="Blue border = Custom override (different from role default)" />
                  </div>
                </div>
              }
              type="info"
              style={{ marginBottom: '16px' }}
            />

            <Collapse defaultActiveKey={['Core Features']} ghost>
              {Object.entries(getPermissionsByCategory()).map(([category, permissions]) => (
                <Panel 
                  header={<Text strong>{category}</Text>} 
                  key={category}
                  style={{ marginBottom: '8px' }}
                >
                  <Row gutter={[16, 16]}>
                    {permissions.map(permission => {
                      const currentValue = userPermissions[permission] || false;
                      const roleDefault = roleDefaults[permission] || false;
                      const isOverride = userOverrides.hasOwnProperty(permission);
                      const description = permissionMetadata?.descriptions[permission] || permission;
                      
                      return (
                        <Col span={12} key={permission}>
                          <div 
                            style={{ 
                              padding: '12px',
                              border: `2px solid ${isOverride ? '#1890ff' : '#f0f0f0'}`,
                              borderRadius: '6px',
                              backgroundColor: isOverride ? '#f6ffed' : '#fafafa'
                            }}
                          >
                            <Space size="middle" style={{ width: '100%', justifyContent: 'space-between' }}>
                              <div style={{ flex: 1 }}>
                                <div style={{ fontWeight: 500 }}>{description}</div>
                                <div style={{ fontSize: '12px', color: '#666' }}>
                                  Role default: {roleDefault ? 'Enabled' : 'Disabled'}
                                  {isOverride && (
                                    <Badge 
                                      text="Custom" 
                                      style={{ marginLeft: '8px' }}
                                      color="#1890ff"
                                    />
                                  )}
                                </div>
                              </div>
                              <Switch
                                checked={currentValue}
                                onChange={(checked) => handlePermissionToggle(permission, checked)}
                              />
                            </Space>
                          </div>
                        </Col>
                      );
                    })}
                  </Row>
                </Panel>
              ))}
            </Collapse>
          </div>
        )}
      </Modal>
    </div>
  );
};

export default UserPermissionsPage;
