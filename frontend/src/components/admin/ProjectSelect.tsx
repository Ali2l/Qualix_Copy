import React from 'react';
import { Select } from 'antd';
import { useAdminDashboardProjects } from '../../hooks/queries/useAdminDashboard';

export interface ProjectSelectProps {
  tenantSlug?: string;
  value?: string; // projectId or 'all'
  onChange?: (value: string) => void;
  allowAll?: boolean;
  style?: React.CSSProperties;
  disabled?: boolean;
}

const ProjectSelect: React.FC<ProjectSelectProps> = ({ tenantSlug, value, onChange, allowAll = true, style, disabled }) => {
  const { data: projects = [], isLoading } = useAdminDashboardProjects(tenantSlug);

  const options = projects.map((p) => ({ label: p.name, value: p.id }));

  return (
    <Select
      placeholder="Select project"
      value={value}
      onChange={(v) => onChange?.(v)}
      allowClear={false}
      style={{ minWidth: 220, ...style }}
      loading={isLoading}
      disabled={disabled}
      options={options}
    />
  );
};

export default ProjectSelect;
