import React from 'react';
import { Select } from 'antd';
import { useReleasesQuery } from '../../hooks/queries/useReleases';

export interface ReleaseSelectProps {
  tenantSlug?: string;
  projectId?: string;
  value?: string; // releaseId or 'all'
  onChange?: (value: string) => void;
  allowAll?: boolean;
  style?: React.CSSProperties;
  disabled?: boolean;
}

const ReleaseSelect: React.FC<ReleaseSelectProps> = ({ tenantSlug, projectId, value, onChange, allowAll = true, style, disabled }) => {
  const { data: releases = [], isLoading } = useReleasesQuery({ tenantSlug, projectId });

  const options = [
    ...(allowAll ? [{ label: 'All Releases', value: 'all' }] : []),
    ...releases.map((r) => ({ label: r, value: r })),
  ];

  return (
    <Select
      showSearch
      placeholder="Select release"
      value={value}
      onChange={(v) => onChange?.(v)}
      filterOption={(input, option) => ((option?.label as string) || '').toLowerCase().includes(input.toLowerCase())}
      allowClear={false}
      style={{ minWidth: 200, ...style }}
      loading={isLoading}
      disabled={disabled || !tenantSlug || !projectId || projectId === 'all'}
      options={options}
    />
  );
};

export default ReleaseSelect;
