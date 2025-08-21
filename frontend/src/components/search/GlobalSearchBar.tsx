import React, { useState, useRef, useCallback } from 'react';
import {
  AutoComplete,
  Input,
  Tag,
  Typography,
  Space,
  Avatar,
  Spin,
  Empty,
  Divider
} from 'antd';
import {
  SearchOutlined,
  FileTextOutlined,
  ExperimentOutlined,
  RobotOutlined,
  ProjectOutlined,
  UserOutlined,
  TeamOutlined,
  LoadingOutlined
} from '@ant-design/icons';
import { useNavigate } from 'react-router-dom';
import { searchService, SearchResult } from '../../services/search';
import './GlobalSearchBar.css';

// Custom debounce function to avoid lodash dependency
const debounce = (func: (...args: any[]) => void, wait: number) => {
  let timeout: NodeJS.Timeout;
  return (...args: any[]) => {
    clearTimeout(timeout);
    timeout = setTimeout(() => func(...args), wait);
  };
};

const { Text } = Typography;

interface GlobalSearchBarProps {
  style?: React.CSSProperties;
  placeholder?: string;
  size?: 'small' | 'middle' | 'large';
  tenantSlug?: string;
}

const GlobalSearchBar: React.FC<GlobalSearchBarProps> = ({
  style,
  placeholder = "Search stories, test cases, projects...",
  size = "middle",
  tenantSlug
}) => {
  const [searchValue, setSearchValue] = useState('');
  const [suggestions, setSuggestions] = useState<SearchResult[]>([]);
  const [loading, setLoading] = useState(false);
  const [open, setOpen] = useState(false);
  const navigate = useNavigate();
  const inputRef = useRef<any>(null);

  // Icon mapping for different result types
  const getTypeIcon = (type: string) => {
    const iconMap = {
      'user_story': <FileTextOutlined style={{ color: '#1890ff' }} />,
      'test_case': <ExperimentOutlined style={{ color: '#52c41a' }} />,
      'generated_test_case': <RobotOutlined style={{ color: '#722ed1' }} />,
      'project': <ProjectOutlined style={{ color: '#fa8c16' }} />,
      'user': <UserOutlined style={{ color: '#eb2f96' }} />,
      'tenant': <TeamOutlined style={{ color: '#13c2c2' }} />
    };
    return iconMap[type as keyof typeof iconMap] || <SearchOutlined />;
  };

  // Get type label for display
  const getTypeLabel = (type: string) => {
    const labelMap = {
      'user_story': 'Story',
      'test_case': 'Test Case',
      'generated_test_case': 'AI Test',
      'project': 'Project',
      'user': 'User',
      'tenant': 'Tenant'
    };
    return labelMap[type as keyof typeof labelMap] || type;
  };

  // Get type color for tags
  const getTypeColor = (type: string) => {
    const colorMap = {
      'user_story': 'blue',
      'test_case': 'green',
      'generated_test_case': 'purple',
      'project': 'orange',
      'user': 'magenta',
      'tenant': 'cyan'
    };
    return colorMap[type as keyof typeof colorMap] || 'default';
  };

  // Debounced search function
  const debouncedSearch = useCallback(async (query: string) => {
    if (!query || query.length < 2) {
      setSuggestions([]);
      setLoading(false);
      return;
    }

    try {
      setLoading(true);
      const results = await searchService.getSearchSuggestions(query, {
        limit: 8,
        tenantSlug
      });
      setSuggestions(results);
    } catch (error) {
      console.error('Search failed:', error);
      setSuggestions([]);
    } finally {
      setLoading(false);
    }
  }, [tenantSlug]);

  // Create debounced version
  const debouncedSearchRef = useRef(debounce(debouncedSearch, 300));

  // Handle search input change
  const handleSearch = (value: string) => {
    setSearchValue(value);
    if (value.trim()) {
      setOpen(true);
      debouncedSearchRef.current(value);
    } else {
      setOpen(false);
      setSuggestions([]);
    }
  };

  // Handle result selection
  const handleSelect = (value: string, option: any) => {
    const result = option.result as SearchResult;
    if (result?.route) {
      navigate(result.route);
      setSearchValue('');
      setOpen(false);
      inputRef.current?.blur();
    }
  };

  // Handle Enter key press for full search
  const handlePressEnter = () => {
    if (searchValue.trim()) {
      navigate(`/search?q=${encodeURIComponent(searchValue.trim())}`);
      setSearchValue('');
      setOpen(false);
    }
  };

  // Clear search when clicking outside
  const handleBlur = () => {
    setTimeout(() => {
      setOpen(false);
    }, 200);
  };

  // Keyboard navigation
  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Escape') {
      setOpen(false);
      inputRef.current?.blur();
    }
  };

  // Render search result option
  const renderOption = (result: SearchResult) => ({
    value: result.id,
    result: result,
    label: (
      <div className="search-result-item">
        <Space align="start" size="small" style={{ width: '100%' }}>
          <Avatar
            size={20}
            icon={getTypeIcon(result.type)}
            style={{ flexShrink: 0, marginTop: 2 }}
          />
          <div style={{ flex: 1, minWidth: 0 }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 2 }}>
              <Text strong style={{ fontSize: 14 }} ellipsis>
                {result.title}
              </Text>
              <Tag 
                color={getTypeColor(result.type)}
                style={{ margin: 0, fontSize: 11 }}
              >
                {getTypeLabel(result.type)}
              </Tag>
            </div>
            {result.description && (
              <Text 
                type="secondary" 
                style={{ fontSize: 12, display: 'block' }} 
                ellipsis
              >
                {result.description}
              </Text>
            )}
            {(result.status || result.priority) && (
              <div style={{ marginTop: 2 }}>
                {result.status && (
                  <Tag style={{ fontSize: 10, margin: '0 4px 0 0' }}>
                    {result.status}
                  </Tag>
                )}
                {result.priority && (
                  <Tag style={{ fontSize: 10, margin: 0 }}>
                    {result.priority}
                  </Tag>
                )}
              </div>
            )}
          </div>
        </Space>
      </div>
    )
  });

  // Prepare options for AutoComplete
  const options = suggestions.length > 0 ? [
    {
      label: (
        <div style={{ padding: '4px 0' }}>
          <Text type="secondary" style={{ fontSize: 12 }}>
            Search Results ({suggestions.length})
          </Text>
        </div>
      ),
      options: suggestions.map(renderOption)
    }
  ] : [];

  // Add "Search all" option if there's a query
  if (searchValue.trim() && searchValue.length >= 2) {
    options.push({
      label: <Divider style={{ margin: '4px 0' }} />,
      options: [{
        value: '__search_all__',
        result: {
          id: '__search_all__',
          title: `Search all for "${searchValue}"`,
          type: 'user_story' as const,
          route: `/search?q=${encodeURIComponent(searchValue)}`,
          score: 0
        },
        label: (
          <div className="search-all-option">
            <Space align="center">
              <SearchOutlined style={{ color: '#1890ff' }} />
              <Text style={{ color: '#1890ff' }}>
                Search all for "{searchValue}"
              </Text>
            </Space>
          </div>
        )
      }]
    });
  }

  return (
    <div className="global-search-bar" style={style}>
      <AutoComplete
        ref={inputRef}
        value={searchValue}
        options={options}
        open={open}
        onSearch={handleSearch}
        onSelect={(value, option) => {
          if (value === '__search_all__') {
            handlePressEnter();
          } else {
            handleSelect(value, option);
          }
        }}
        onBlur={handleBlur}
        onKeyDown={handleKeyDown}
        dropdownClassName="global-search-dropdown"
        dropdownMatchSelectWidth={false}
        style={{ width: '100%' }}
        notFoundContent={
          loading ? (
            <div style={{ textAlign: 'center', padding: '12px' }}>
              <Spin 
                indicator={<LoadingOutlined style={{ fontSize: 16 }} spin />}
                size="small"
              />
              <Text type="secondary" style={{ marginLeft: 8, fontSize: 12 }}>
                Searching...
              </Text>
            </div>
          ) : searchValue.length >= 2 ? (
            <Empty
              image={Empty.PRESENTED_IMAGE_SIMPLE}
              description={
                <Text type="secondary" style={{ fontSize: 12 }}>
                  No results found
                </Text>
              }
              style={{ padding: '12px' }}
            />
          ) : null
        }
      >
        <Input
          size={size}
          placeholder={placeholder}
          prefix={<SearchOutlined style={{ color: '#bfbfbf' }} />}
          onPressEnter={handlePressEnter}
          allowClear
          style={{ borderRadius: '6px' }}
        />
      </AutoComplete>
    </div>
  );
};

export default GlobalSearchBar;
