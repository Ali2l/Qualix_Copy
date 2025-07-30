import React from 'react';
import { Breadcrumb, Space } from 'antd';
import { HomeOutlined } from '@ant-design/icons';
import { Link } from 'react-router-dom';

interface BreadcrumbItem {
  title: string;
  path?: string;
}

interface PageHeaderProps {
  title: string;
  subtitle?: string;
  breadcrumbs?: BreadcrumbItem[];
  extra?: React.ReactNode;
  onBack?: () => void;
  children?: React.ReactNode;
}

const PageHeader: React.FC<PageHeaderProps> = ({
  title,
  subtitle,
  breadcrumbs = [],
  extra,
  onBack,
  children
}) => {
  const breadcrumbItems = [
    {
      title: (
        <Link to="/projects">
          <HomeOutlined />
        </Link>
      )
    },
    ...breadcrumbs.map(item => ({
      title: item.path ? (
        <Link to={item.path}>{item.title}</Link>
      ) : (
        item.title
      )
    }))
  ];

  return (
    <div style={{ 
      background: '#fff', 
      padding: '16px 24px',
      borderBottom: '1px solid #f0f0f0',
      marginBottom: 16
    }}>
      {breadcrumbs.length > 0 && (
        <Breadcrumb 
          items={breadcrumbItems}
          style={{ marginBottom: 16 }}
        />
      )}
      
      <div style={{ 
        display: 'flex', 
        justifyContent: 'space-between', 
        alignItems: 'center',
        marginBottom: children ? 16 : 0
      }}>
        <div>
          <h1 style={{ 
            margin: 0, 
            fontSize: '24px', 
            fontWeight: 600,
            color: '#262626'
          }}>
            {title}
          </h1>
          {subtitle && (
            <p style={{ 
              margin: '4px 0 0 0', 
              color: '#8c8c8c',
              fontSize: '14px'
            }}>
              {subtitle}
            </p>
          )}
        </div>
        
        {extra && (
          <Space>
            {extra}
          </Space>
        )}
      </div>
      
      {children && (
        <div>
          {children}
        </div>
      )}
    </div>
  );
};

export default PageHeader;