import React from 'react';
import { Select } from 'antd';
import { useAdminTenants } from '../../hooks/queries/useAdminDashboard';

export interface TenantSelectProps {
  value?: string;
  onChange?: (value?: string) => void;
  allowClear?: boolean;
  style?: React.CSSProperties;
}

const TenantSelect: React.FC<TenantSelectProps> = ({ value, onChange, allowClear = true, style }) => {
  const { data: tenants = [], isLoading } = useAdminTenants();

  return (
    <Select
      showSearch
      placeholder="Select tenant"
      value={value}
      onChange={(v) => onChange?.(v)}
      allowClear={allowClear}
      style={{ minWidth: 220, ...style }}
      loading={isLoading}
      optionFilterProp="label"
      filterOption={(input, option) => {
        const label = (option?.label as string) || '';
        return label.toLowerCase().includes(input.toLowerCase());
      }}
      options={tenants.map((t: any) => ({
        label: `${t.name} (${t.slug})`,
        value: t.slug,
      }))}
    />
  );
};

export default TenantSelect;
