/**
 * Language Switcher Component
 * Allows users to switch between English and Arabic
 */

import React from 'react';
import { Select, Tooltip } from 'antd';
import { GlobalOutlined } from '@ant-design/icons';
import { useTranslation } from 'react-i18next';

const { Option } = Select;

interface LanguageSwitcherProps {
  size?: 'small' | 'middle' | 'large';
  showIcon?: boolean;
  placement?: 'bottom' | 'top' | 'left' | 'right';
}

const LanguageSwitcher: React.FC<LanguageSwitcherProps> = ({ 
  size = 'middle', 
  showIcon = true,
  placement = 'bottom'
}) => {
  const { i18n, t } = useTranslation();

  const handleLanguageChange = (language: string) => {
    i18n.changeLanguage(language);
  };

  const languages = [
    {
      code: 'en',
      name: 'English',
      nativeName: 'English',
      flag: '🇺🇸'
    },
    {
      code: 'ar',
      name: 'Arabic',
      nativeName: 'العربية',
      flag: '🇸🇦'
    }
  ];


  return (
    <Tooltip 
      title={t('settings.language')}
      placement={placement}
    >
      <Select
        value={i18n.language}
        onChange={handleLanguageChange}
        size={size}
        style={{ minWidth: showIcon ? 120 : 100 }}
        suffixIcon={showIcon ? <GlobalOutlined /> : undefined}
        popupMatchSelectWidth={false}
        aria-label={t('settings.language')}
      >
        {languages.map(language => (
          <Option 
            key={language.code} 
            value={language.code}
            style={{
              display: 'flex',
              alignItems: 'center',
              gap: '8px'
            }}
          >
            <span style={{ fontSize: '16px' }}>{language.flag}</span>
            <span style={{ 
              marginLeft: i18n.language === 'ar' ? 0 : '8px',
              marginRight: i18n.language === 'ar' ? '8px' : 0
            }}>
              {language.nativeName}
            </span>
          </Option>
        ))}
      </Select>
    </Tooltip>
  );
};

export default LanguageSwitcher;
