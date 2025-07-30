import React from 'react';
import { Spin, Space } from 'antd';

interface LoadingSpinnerProps {
  size?: 'small' | 'default' | 'large';
  tip?: string;
  spinning?: boolean;
  children?: React.ReactNode;
  style?: React.CSSProperties;
}

const LoadingSpinner: React.FC<LoadingSpinnerProps> = ({
  size = 'default',
  tip = 'Loading...',
  spinning = true,
  children,
  style
}) => {
  if (children) {
    return (
      <Spin size={size} tip={tip} spinning={spinning} style={style}>
        {children}
      </Spin>
    );
  }

  return (
    <div style={{ 
      display: 'flex', 
      justifyContent: 'center', 
      alignItems: 'center', 
      padding: '50px',
      ...style 
    }}>
      <Space direction="vertical" align="center">
        <Spin size={size} />
        {tip && <span style={{ marginTop: 8, color: '#666' }}>{tip}</span>}
      </Space>
    </div>
  );
};

export default LoadingSpinner;