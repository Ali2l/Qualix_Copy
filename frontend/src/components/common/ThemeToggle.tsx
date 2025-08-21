/**
 * Theme Toggle Component
 * Allows users to switch between light and dark modes
 */

import React from 'react';
import { Button, Tooltip } from 'antd';
import { SunOutlined, MoonOutlined } from '@ant-design/icons';
import { useTheme } from '../../contexts/ThemeContext';
import { useTranslation } from 'react-i18next';

interface ThemeToggleProps {
  size?: 'small' | 'middle' | 'large';
  type?: 'default' | 'primary' | 'dashed' | 'link' | 'text';
}

const ThemeToggle: React.FC<ThemeToggleProps> = ({ 
  size = 'middle', 
  type = 'text' 
}) => {
  const { toggleTheme, isDarkMode } = useTheme();
  const { t } = useTranslation();

  return (
    <Tooltip 
      title={isDarkMode ? t('settings.lightMode') : t('settings.darkMode')}
      placement="bottom"
    >
      <Button
        type={type}
        size={size}
        icon={isDarkMode ? <SunOutlined /> : <MoonOutlined />}
        onClick={toggleTheme}
        style={{
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
        }}
        aria-label={isDarkMode ? t('settings.lightMode') : t('settings.darkMode')}
      />
    </Tooltip>
  );
};

export default ThemeToggle;
