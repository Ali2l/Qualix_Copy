/**
 * Activity Logs Page
 * Displays audit logs with filtering, search, and export functionality
 */

import React, { useState, useEffect, useCallback } from 'react';
import {
  Card,
  Table,
  Button,
  Input,
  Select,
  DatePicker,
  Space,
  Typography,
  Row,
  Col,
  Statistic,
  Tag,
  Tooltip,
  message,
  Dropdown
} from 'antd';
import type { MenuProps } from 'antd';
import type { ColumnsType } from 'antd/es/table';
import { 
  DownloadOutlined, 
  ClearOutlined, 
  EyeOutlined,
  FilterOutlined,
  ReloadOutlined,
  UserOutlined,
  FileTextOutlined,
  SettingOutlined,
  LinkOutlined,
  TeamOutlined,
  SecurityScanOutlined
} from '@ant-design/icons';
import { useTranslation } from 'react-i18next';
import dayjs from 'dayjs';
import { auditService } from '../../services/audit';
import type { AuditLog, AuditStats } from '../../services/audit';

const { RangePicker } = DatePicker;
const { Option } = Select;
const { Search } = Input;
const { Text, Title } = Typography;

interface ActivityLogsPageProps {}

const ActivityLogsPage: React.FC<ActivityLogsPageProps> = () => {
  const { t } = useTranslation();
  
  // State management
  const [logs, setLogs] = useState<AuditLog[]>([]);
  const [loading, setLoading] = useState(false);
  const [exporting, setExporting] = useState(false);
  const [total, setTotal] = useState(0);
  const [currentPage, setCurrent] = useState(1);
  const [pageSize, setPageSize] = useState(50);
  const [stats, setStats] = useState<AuditStats | null>(null);
  const [availableActions, setAvailableActions] = useState<string[]>([]);
  const [availableEntityTypes, setAvailableEntityTypes] = useState<string[]>([]);

  // Filter state
  const [filters, setFilters] = useState({
    actor_id: '',
    action: '',
    entity_type: '',
    start_date: '',
    end_date: '',
    search: ''
  });

  const loadData = useCallback(async () => {
    try {
      setLoading(true);
      const params = {
        limit: pageSize,
        offset: (currentPage - 1) * pageSize,
        ...filters
      };

      // Remove empty filters
      Object.keys(params).forEach(key => {
        const paramKey = key as keyof typeof params;
        if (!params[paramKey]) {
          delete (params as any)[paramKey];
        }
      });

      const response = await auditService.getAuditLogs(params);
      setLogs(response.logs);
      setTotal(response.total);
    } catch (error) {
      message.error('Failed to load activity logs');
      console.error('Error loading activity logs:', error);
    } finally {
      setLoading(false);
    }
  }, [currentPage, pageSize, filters]);

  // Load initial data
  useEffect(() => {
    loadData();
    loadFilterOptions();
    loadStats();
  }, [loadData]);

  // Load data when filters or pagination change
  useEffect(() => {
    loadData();
  }, [currentPage, pageSize, filters, loadData]);

  const loadFilterOptions = async () => {
    try {
      const [actions, entityTypes] = await Promise.all([
        auditService.getAvailableActions(),
        auditService.getAvailableEntityTypes()
      ]);
      setAvailableActions(actions);
      setAvailableEntityTypes(entityTypes);
    } catch (error) {
      console.error('Error loading filter options:', error);
    }
  };

  const loadStats = async () => {
    try {
      const statsData = await auditService.getAuditStats();
      setStats(statsData);
    } catch (error) {
      console.error('Error loading stats:', error);
    }
  };

  const handleFilterChange = (field: string, value: any) => {
    setFilters(prev => ({
      ...prev,
      [field]: value
    }));
    setCurrent(1); // Reset to first page when filters change
  };

  const handleDateRangeChange = (dates: any) => {
    if (dates && dates.length === 2) {
      setFilters(prev => ({
        ...prev,
        start_date: dates[0].toISOString(),
        end_date: dates[1].toISOString()
      }));
    } else {
      setFilters(prev => ({
        ...prev,
        start_date: '',
        end_date: ''
      }));
    }
    setCurrent(1);
  };

  const clearFilters = () => {
    setFilters({
      actor_id: '',
      action: '',
      entity_type: '',
      start_date: '',
      end_date: '',
      search: ''
    });
    setCurrent(1);
  };

  const exportToCsv = async () => {
    try {
      setExporting(true);
      const exportParams = { ...filters };
      delete (exportParams as any).search; // Search is not supported in export
      
      const blob = await auditService.exportAuditLogs(exportParams);
      
      // Create download link
      const url = window.URL.createObjectURL(blob);
      const link = document.createElement('a');
      link.href = url;
      link.download = `activity_logs_${dayjs().format('YYYY-MM-DD_HH-mm-ss')}.csv`;
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
      window.URL.revokeObjectURL(url);
      
      message.success('Activity logs exported successfully');
    } catch (error) {
      message.error('Failed to export activity logs');
      console.error('Export error:', error);
    } finally {
      setExporting(false);
    }
  };

  const getActionIcon = (action: string) => {
    if (action.startsWith('user.')) return <UserOutlined />;
    if (action.startsWith('testcase.')) return <FileTextOutlined />;
    if (action.startsWith('settings.')) return <SettingOutlined />;
    if (action.startsWith('integration.')) return <LinkOutlined />;
    if (action.startsWith('tenant.')) return <TeamOutlined />;
    if (action.startsWith('auth.')) return <SecurityScanOutlined />;
    return <EyeOutlined />;
  };

  const getActionColor = (action: string) => {
    if (action.startsWith('user.')) return 'blue';
    if (action.startsWith('testcase.')) return 'green';
    if (action.startsWith('settings.')) return 'orange';
    if (action.startsWith('integration.')) return 'purple';
    if (action.startsWith('tenant.')) return 'red';
    if (action.startsWith('auth.')) return 'gold';
    return 'default';
  };

  const columns: ColumnsType<any> = [
    {
      title: 'Timestamp',
      dataIndex: 'timestamp',
      key: 'timestamp',
      width: 180,
      sorter: true,
      render: (timestamp: string) => (
        <Text style={{ fontSize: '12px' }}>
          {dayjs(timestamp).format('MMM DD, YYYY HH:mm:ss')}
        </Text>
      )
    },
    {
      title: 'Actor',
      key: 'actor',
      width: 200,
      render: (_: any, record: any) => (
        <div>
          <Text strong>{record.actor.email}</Text>
          <br />
          <Tag color="blue">{record.actor.role}</Tag>
        </div>
      )
    },
    {
      title: 'Action',
      dataIndex: 'action',
      key: 'action',
      width: 150,
      render: (action: string) => (
        <Tag 
          icon={getActionIcon(action)} 
          color={getActionColor(action)}
        >
          {action}
        </Tag>
      )
    },
    {
      title: 'Entity',
      key: 'entity',
      width: 120,
      render: (_: any, record: any) => (
        <div>
          <Text>{record.entity.type}</Text>
          {record.entity.id && (
            <>
              <br />
              <Text type="secondary" style={{ fontSize: '11px' }}>
                {record.entity.id.substring(0, 8)}...
              </Text>
            </>
          )}
        </div>
      )
    },
    {
      title: 'IP Address',
      dataIndex: ['client', 'ip_address'],
      key: 'ip_address',
      width: 120,
      render: (ip: string) => <Text code>{ip || 'N/A'}</Text>
    },
    {
      title: 'Metadata',
      dataIndex: 'metadata',
      key: 'metadata',
      width: 200,
      render: (metadata: Record<string, any>) => {
        if (!metadata || Object.keys(metadata).length === 0) {
          return <Text type="secondary">No metadata</Text>;
        }
        
        const metadataText = JSON.stringify(metadata, null, 2);
        return (
          <Tooltip title={<pre>{metadataText}</pre>} placement="left">
            <Button size="small" icon={<EyeOutlined />}>
              View Details
            </Button>
          </Tooltip>
        );
      }
    }
  ];

  const exportMenuItems: MenuProps['items'] = [
    {
      key: 'csv',
      label: 'Export as CSV',
      icon: <DownloadOutlined />,
      onClick: exportToCsv
    }
  ];

  return (
    <div style={{ padding: '24px' }}>
      <Title level={3}>{t('activityLogs.title')}</Title>
      <Text type="secondary">
        {t('activityLogs.description')}
      </Text>

      {/* Statistics Cards */}
      {stats && (
        <Row gutter={16} style={{ marginTop: '24px', marginBottom: '24px' }}>
          <Col span={6}>
            <Card size="small">
              <Statistic
                title={t('activityLogs.totalActivities')}
                value={stats.total_activities}
                valueStyle={{ color: '#1890ff' }}
              />
            </Card>
          </Col>
          <Col span={6}>
            <Card size="small">
              <Statistic
                title={t('activityLogs.uniqueActions')}
                value={Object.keys(stats.activities_by_action).length}
                valueStyle={{ color: '#52c41a' }}
              />
            </Card>
          </Col>
          <Col span={6}>
            <Card size="small">
              <Statistic
                title={t('activityLogs.activeUsers')}
                value={Object.keys(stats.activities_by_actor).length}
                valueStyle={{ color: '#722ed1' }}
              />
            </Card>
          </Col>
          <Col span={6}>
            <Card size="small">
              <Statistic
                title={t('activityLogs.entityTypes')}
                value={Object.keys(stats.activities_by_entity_type).length}
                valueStyle={{ color: '#fa8c16' }}
              />
            </Card>
          </Col>
        </Row>
      )}

      {/* Filters */}
      <Card style={{ marginBottom: '24px' }}>
        <Space direction="vertical" size="middle" style={{ width: '100%' }}>
          <Row gutter={16}>
            <Col span={8}>
              <Search
                placeholder={t('activityLogs.filterByActor')}
                value={filters.search}
                onChange={(e) => handleFilterChange('search', e.target.value)}
                onSearch={() => loadData()}
                allowClear
              />
            </Col>
            <Col span={4}>
              <Select
                placeholder={t('activityLogs.filterByAction')}
                value={filters.action}
                onChange={(value) => handleFilterChange('action', value)}
                allowClear
                style={{ width: '100%' }}
              >
                <Option value="">{t('activityLogs.filterByAction')}</Option>
                {availableActions.map(action => (
                  <Option key={action} value={action}>{action}</Option>
                ))}
              </Select>
            </Col>
            <Col span={4}>
              <Select
                placeholder={t('activityLogs.filterByEntityType')}
                value={filters.entity_type}
                onChange={(value) => handleFilterChange('entity_type', value)}
                allowClear
                style={{ width: '100%' }}
              >
                {availableEntityTypes.map(type => (
                  <Option key={type} value={type}>{type}</Option>
                ))}
              </Select>
            </Col>
            <Col span={8}>
              <RangePicker
                value={filters.start_date && filters.end_date ? [
                  dayjs(filters.start_date),
                  dayjs(filters.end_date)
                ] : null}
                onChange={handleDateRangeChange}
                format="YYYY-MM-DD"
                style={{ width: '100%' }}
              />
            </Col>
          </Row>
          
          <Row justify="space-between">
            <Col>
              <Space>
                <Button
                  icon={<FilterOutlined />}
                  onClick={loadData}
                  loading={loading}
                >
                  {t('activityLogs.applyFilters')}
                </Button>
                <Button
                  icon={<ClearOutlined />}
                  onClick={clearFilters}
                >
                  {t('activityLogs.clearFilters')}
                </Button>
                <Button
                  icon={<ReloadOutlined />}
                  onClick={loadData}
                  loading={loading}
                >
                  Refresh
                </Button>
              </Space>
            </Col>
            <Col>
              <Dropdown menu={{ items: exportMenuItems }} placement="bottomRight">
                <Button
                  type="primary"
                  icon={<DownloadOutlined />}
                  loading={exporting}
                >
                  Export
                </Button>
              </Dropdown>
            </Col>
          </Row>
        </Space>
      </Card>

      {/* Activity Logs Table */}
      <Card>
        <Table
          columns={columns}
          dataSource={logs}
          loading={loading}
          rowKey="_id"
          pagination={{
            current: currentPage,
            pageSize: pageSize,
            total: total,
            showSizeChanger: true,
            showQuickJumper: true,
            showTotal: (total, range) => `${range[0]}-${range[1]} of ${total} activities`,
            onChange: (page, size) => {
              setCurrent(page);
              setPageSize(size || 50);
            }
          }}
          scroll={{ x: 1200 }}
          size="middle"
        />
      </Card>
    </div>
  );
};

export default ActivityLogsPage;
