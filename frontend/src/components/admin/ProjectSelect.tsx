import React from 'react';
import { Select } from 'antd';
import { useProjectsQuery } from '../../hooks/queries/useProjects';
import { useDebouncedValue } from '../../hooks/useDebouncedValue';

export interface ProjectSelectProps {
  tenantSlug?: string;
  value?: string; // projectId or 'all'
  onChange?: (value: string) => void;
  allowAll?: boolean;
  style?: React.CSSProperties;
  disabled?: boolean;
}

const ProjectSelect: React.FC<ProjectSelectProps> = ({ tenantSlug, value, onChange, allowAll = true, style, disabled }) => {
  const [search, setSearch] = React.useState<string>('');
  const debouncedSearch = useDebouncedValue(search, 400);

  const { data: projects = [], isLoading } = useProjectsQuery({
    tenantSlug,
    search: debouncedSearch || undefined,
    status: 'active',
    limit: 100,
    offset: 0,
  });

  const options = [
    ...(allowAll ? [{ label: 'All Projects', value: 'all' }] : []),
    ...projects.map((p) => ({ label: p.name, value: p.id })),
  ];

  return (
    <Select
      showSearch
      placeholder="Select project"
      value={value}
      onChange={(v) => onChange?.(v)}
      onSearch={(val) => setSearch(val)}
      filterOption={false}
      allowClear={false}
      style={{ minWidth: 220, ...style }}
      loading={isLoading}
      disabled={disabled || !tenantSlug}
      options={options}
    />
  );
};

export default ProjectSelect;
