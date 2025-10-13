import React from 'react';
import { Switch, Tooltip, Button, Space, Typography } from 'antd';
import { ReloadOutlined, InfoCircleOutlined } from '@ant-design/icons';

const { Text } = Typography;

export interface PermissionToggleProps {
  permission: string;
  permissionLabel: string;
  currentValue: boolean;
  roleDefault: boolean;
  isOverride: boolean;
  description?: string;
  loading?: boolean;
  disabled?: boolean;
  onToggle: (permission: string, value: boolean) => void;
  onReset?: (permission: string) => void;
}

const PermissionToggle: React.FC<PermissionToggleProps> = ({
  permission,
  permissionLabel,
  currentValue,
  roleDefault,
  isOverride,
  description,
  loading = false,
  disabled = false,
  onToggle,
  onReset
}) => {
  const handleToggle = (checked: boolean) => {
    onToggle(permission, checked);
  };

  const handleReset = () => {
    if (onReset) {
      onReset(permission);
    }
  };

  // Determine the visual state
  const getToggleStyle = () => {
    if (disabled) {
      return { opacity: 0.6 };
    }
    
    if (isOverride) {
      // Override state - highlighted
      return currentValue 
        ? { backgroundColor: '#1890ff' }  // Blue for enabled override
        : { backgroundColor: '#ff4d4f' }; // Red for disabled override
    }
    
    // Role default state - normal colors
    return {};
  };

  const getTextStyle = () => {
    if (disabled) {
      return { color: '#999' };
    }
    
    if (isOverride) {
      return { 
        fontWeight: 600,
        color: currentValue ? '#1890ff' : '#ff4d4f'
      };
    }
    
    return { color: '#666' };
  };

  const getStatusText = () => {
    if (isOverride) {
      return currentValue 
        ? '(Custom: Enabled)' 
        : '(Custom: Disabled)';
    }
    
    return `(From role: ${roleDefault ? 'Enabled' : 'Disabled'})`;
  };

  return (
    <div style={{ 
      display: 'flex', 
      alignItems: 'center', 
      justifyContent: 'space-between',
      padding: '8px 0',
      borderBottom: '1px solid #f0f0f0'
    }}>
      <Space size="middle" style={{ flex: 1 }}>
        {/* Permission Toggle */}
        <Switch
          checked={currentValue}
          onChange={handleToggle}
          loading={loading}
          disabled={disabled}
          style={getToggleStyle()}
          size="small"
        />
        
        {/* Permission Label and Status */}
        <div style={{ flex: 1 }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
            <Text style={getTextStyle()}>
              {permissionLabel}
            </Text>
            
            {description && (
              <Tooltip title={description}>
                <InfoCircleOutlined style={{ color: '#999', fontSize: '12px' }} />
              </Tooltip>
            )}
          </div>
          
          <Text type="secondary" style={{ fontSize: '12px' }}>
            {getStatusText()}
          </Text>
        </div>
      </Space>

      {/* Reset Button for Overrides */}
      {isOverride && onReset && (
        <Tooltip title="Reset to role default">
          <Button
            type="text"
            size="small"
            icon={<ReloadOutlined />}
            onClick={handleReset}
            disabled={disabled || loading}
            style={{ 
              color: '#999',
              marginLeft: '8px'
            }}
          />
        </Tooltip>
      )}
    </div>
  );
};

export default PermissionToggle;
