import React from 'react';
import { Switch } from 'antd';
import { BulbOutlined, BulbFilled } from '@ant-design/icons';
import { useTheme } from '../contexts/ThemeContext';

interface ThemeSwitchProps {
  className?: string;
}

const ThemeSwitch: React.FC<ThemeSwitchProps> = ({ className }) => {
  const { isDarkMode, toggleTheme } = useTheme();

  return (
    <div className={className} style={{ display: 'flex', alignItems: 'center' }}>
      <Switch
        checked={isDarkMode}
        onChange={toggleTheme}
        checkedChildren={<BulbOutlined />}
        unCheckedChildren={<BulbFilled />}
      />
    </div>
  );
};

export default ThemeSwitch;
