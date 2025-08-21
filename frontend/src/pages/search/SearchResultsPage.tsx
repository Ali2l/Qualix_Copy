import React, { useState, useEffect } from 'react';
import {
  Card,
  Typography,
  Space,
  Tag,
  Avatar,
  Empty,
  Spin,
  Input,
  Select,
  Row,
  Col,
  Statistic,
  Alert,
  Button,
  Tooltip,
  Pagination
} from 'antd';
import {
  SearchOutlined,
  FileTextOutlined,
  ExperimentOutlined,
  RobotOutlined,
  ProjectOutlined,
  UserOutlined,
  TeamOutlined,
  ClockCircleOutlined,
  FilterOutlined,
  ClearOutlined
} from '@ant-design/icons';
import { useSearchParams, useNavigate } from 'react-router-dom';
import { searchService, SearchResult, SearchResponse } from '../../services/search';

const { Title, Text, Paragraph } = Typography;
const { Option } = Select;

const SearchResultsPage: React.FC = () => {
  const [searchParams, setSearchParams] = useSearchParams();
  const [searchResults, setSearchResults] = useState<SearchResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [currentQuery, setCurrentQuery] = useState(searchParams.get('q') || '');
  const [selectedCollections, setSelectedCollections] = useState<string[]>([]);
  const [currentPage, setCurrentPage] = useState(1);
  const navigate = useNavigate();

  const pageSize = 20;

  // Icon mapping for different result types
  const getTypeIcon = (type: string, size = 24) => {
    const iconMap = {
      'user_story': <FileTextOutlined style={{ color: '#1890ff', fontSize: size }} />,
      'test_case': <ExperimentOutlined style={{ color: '#52c41a', fontSize: size }} />,
      'generated_test_case': <RobotOutlined style={{ color: '#722ed1', fontSize: size }} />,
      'project': <ProjectOutlined style={{ color: '#fa8c16', fontSize: size }} />,
      'user': <UserOutlined style={{ color: '#eb2f96', fontSize: size }} />,
      'tenant': <TeamOutlined style={{ color: '#13c2c2', fontSize: size }} />
    };
    return iconMap[type as keyof typeof iconMap] || <SearchOutlined style={{ fontSize: size }} />;
  };

  // Get type label and color
  const getTypeInfo = (type: string) => {
    const typeMap = {
      'user_story': { label: 'User Story', color: 'blue' },
      'test_case': { label: 'Test Case', color: 'green' },
      'generated_test_case': { label: 'AI Generated', color: 'purple' },
      'project': { label: 'Project', color: 'orange' },
      'user': { label: 'User', color: 'magenta' },
      'tenant': { label: 'Tenant', color: 'cyan' }
    };
    return typeMap[type as keyof typeof typeMap] || { label: type, color: 'default' };
  };

  // Perform search
  const performSearch = async (query: string, collections?: string[]) => {
    if (!query.trim()) return;

    setLoading(true);
    try {
      const results = await searchService.globalSearch(query, {
        collections,
        limit: 50
      });
      setSearchResults(results);
    } catch (error) {
      console.error('Search failed:', error);
      setSearchResults(null);
    } finally {
      setLoading(false);
    }
  };

  // Handle search submission
  const handleSearch = (value: string) => {
    if (value.trim()) {
      setCurrentQuery(value);
      setSearchParams({ q: value });
      setCurrentPage(1);
      performSearch(value, selectedCollections);
    }
  };

  // Handle collection filter change
  const handleCollectionChange = (collections: string[]) => {
    setSelectedCollections(collections);
    if (currentQuery) {
      performSearch(currentQuery, collections);
    }
  };

  // Clear filters
  const clearFilters = () => {
    setSelectedCollections([]);
    if (currentQuery) {
      performSearch(currentQuery, []);
    }
  };

  // Navigate to result
  const handleResultClick = (result: SearchResult) => {
    if (result.route) {
      navigate(result.route);
    }
  };

  // Get formatted date
  const formatDate = (dateString?: string) => {
    if (!dateString) return null;
    return new Date(dateString).toLocaleDateString();
  };

  // Get all results flattened for pagination
  const getAllResults = (): SearchResult[] => {
    if (!searchResults) return [];
    return Object.values(searchResults.results).flat();
  };

  // Get paginated results
  const getPaginatedResults = (): SearchResult[] => {
    const allResults = getAllResults();
    const startIndex = (currentPage - 1) * pageSize;
    return allResults.slice(startIndex, startIndex + pageSize);
  };

  // Initial search on mount
  useEffect(() => {
    const query = searchParams.get('q');
    if (query) {
      setCurrentQuery(query);
      performSearch(query);
    }
  }, [searchParams]);

  // Render result card
  const renderResultCard = (result: SearchResult) => {
    const typeInfo = getTypeInfo(result.type);
    
    return (
      <Card
        key={result.id}
        hoverable
        onClick={() => handleResultClick(result)}
        style={{ marginBottom: 16, cursor: 'pointer' }}
        bodyStyle={{ padding: '16px 20px' }}
      >
        <Row gutter={16} align="middle">
          <Col flex="none">
            <Avatar
              size={40}
              icon={getTypeIcon(result.type, 20)}
              style={{ backgroundColor: 'transparent' }}
            />
          </Col>
          <Col flex="auto">
            <div style={{ marginBottom: 8 }}>
              <Space size="small" align="center">
                <Title level={5} style={{ margin: 0, color: '#1890ff' }}>
                  {result.title}
                </Title>
                <Tag color={typeInfo.color}>
                  {typeInfo.label}
                </Tag>
                {result.score && (
                  <Tooltip title="Relevance Score">
                    <Tag color="default">
                      {Math.round(result.score * 100)}%
                    </Tag>
                  </Tooltip>
                )}
              </Space>
            </div>
            
            {result.description && (
              <Paragraph
                ellipsis={{ rows: 2, expandable: false }}
                type="secondary"
                style={{ margin: 0, marginBottom: 8 }}
              >
                {result.description}
              </Paragraph>
            )}
            
            <Space size="small">
              {result.status && (
                <Tag>{result.status}</Tag>
              )}
              {result.priority && (
                <Tag color="gold">{result.priority}</Tag>
              )}
              {result.approval_status && (
                <Tag 
                  color={result.approval_status === 'approved' ? 'green' : 'orange'}
                >
                  {result.approval_status}
                </Tag>
              )}
              {result.role && (
                <Tag color="blue">{result.role}</Tag>
              )}
              {result.created_at && (
                <Text type="secondary" style={{ fontSize: 12 }}>
                  <ClockCircleOutlined style={{ marginRight: 4 }} />
                  {formatDate(result.created_at)}
                </Text>
              )}
            </Space>
          </Col>
        </Row>
      </Card>
    );
  };

  return (
    <div style={{ padding: '24px', maxWidth: 1200, margin: '0 auto' }}>
      {/* Search Header */}
      <div style={{ marginBottom: 24 }}>
        <Title level={2} style={{ marginBottom: 16 }}>
          <SearchOutlined style={{ marginRight: 8 }} />
          Search Results
        </Title>
        
        {/* Search Input */}
        <Input.Search
          size="large"
          placeholder="Search stories, test cases, projects..."
          value={currentQuery}
          onChange={(e) => setCurrentQuery(e.target.value)}
          onSearch={handleSearch}
          style={{ marginBottom: 16 }}
          enterButton={
            <Button type="primary" icon={<SearchOutlined />}>
              Search
            </Button>
          }
        />

        {/* Filters */}
        <Row gutter={16} align="middle">
          <Col flex="auto">
            <Space size="middle">
              <Text strong>
                <FilterOutlined style={{ marginRight: 4 }} />
                Filter by:
              </Text>
              <Select
                mode="multiple"
                placeholder="All collections"
                value={selectedCollections}
                onChange={handleCollectionChange}
                style={{ minWidth: 200 }}
                maxTagCount={2}
              >
                <Option value="user_stories">User Stories</Option>
                <Option value="test_cases">Test Cases</Option>
                <Option value="generated_test_cases">AI Test Cases</Option>
                <Option value="projects">Projects</Option>
                <Option value="users">Users</Option>
              </Select>
              {selectedCollections.length > 0 && (
                <Button
                  type="text"
                  size="small"
                  icon={<ClearOutlined />}
                  onClick={clearFilters}
                >
                  Clear
                </Button>
              )}
            </Space>
          </Col>
        </Row>
      </div>

      {/* Search Statistics */}
      {searchResults && (
        <Card style={{ marginBottom: 24 }}>
          <Row gutter={16}>
            <Col span={6}>
              <Statistic 
                title="Total Results" 
                value={searchResults.total_count}
                prefix={<SearchOutlined />}
              />
            </Col>
            <Col span={6}>
              <Statistic 
                title="Search Time" 
                value={searchResults.search_time_ms}
                suffix="ms"
                prefix={<ClockCircleOutlined />}
              />
            </Col>
            <Col span={6}>
              <Statistic 
                title="Collections" 
                value={Object.keys(searchResults.results).length}
                prefix={<ProjectOutlined />}
              />
            </Col>
            <Col span={6}>
              <Statistic 
                title="Query" 
                value={`"${searchResults.query}"`}
                valueStyle={{ fontSize: 16 }}
              />
            </Col>
          </Row>
        </Card>
      )}

      {/* Loading State */}
      {loading && (
        <div style={{ textAlign: 'center', padding: '60px 0' }}>
          <Spin size="large" />
          <div style={{ marginTop: 16 }}>
            <Text type="secondary">Searching across collections...</Text>
          </div>
        </div>
      )}

      {/* Search Results */}
      {!loading && searchResults && (
        <>
          {searchResults.total_count === 0 ? (
            <Empty
              image={Empty.PRESENTED_IMAGE_SIMPLE}
              description={
                <div>
                  <Text type="secondary">No results found for "{searchResults.query}"</Text>
                  <br />
                  <Text type="secondary" style={{ fontSize: 12 }}>
                    Try different keywords or check your spelling
                  </Text>
                </div>
              }
              style={{ padding: '60px 0' }}
            >
              <Button type="primary" onClick={() => setCurrentQuery('')}>
                Clear Search
              </Button>
            </Empty>
          ) : (
            <>
              {/* Results List */}
              <div style={{ marginBottom: 24 }}>
                {getPaginatedResults().map(renderResultCard)}
              </div>

              {/* Pagination */}
              {getAllResults().length > pageSize && (
                <div style={{ textAlign: 'center' }}>
                  <Pagination
                    current={currentPage}
                    total={getAllResults().length}
                    pageSize={pageSize}
                    onChange={setCurrentPage}
                    showSizeChanger={false}
                    showQuickJumper
                    showTotal={(total, range) =>
                      `${range[0]}-${range[1]} of ${total} results`
                    }
                  />
                </div>
              )}
            </>
          )}
        </>
      )}

      {/* Performance Warning */}
      {searchResults && searchResults.search_time_ms > 100 && (
        <Alert
          message="Search Performance Notice"
          description={`Search took ${searchResults.search_time_ms}ms. For better performance, try more specific keywords.`}
          type="warning"
          showIcon
          style={{ marginTop: 24 }}
        />
      )}
    </div>
  );
};

export default SearchResultsPage;
