/**
 * Theme Configuration for Ant Design
 * Defines light and dark theme tokens
 */

import { theme } from 'antd';

const { defaultAlgorithm, darkAlgorithm } = theme;

// Common design tokens
const commonTokens = {
  colorPrimary: '#1890ff',
  colorSuccess: '#52c41a',
  colorWarning: '#faad14',
  colorError: '#ff4d4f',
  colorInfo: '#1890ff',
  borderRadius: 6,
  wireframe: false,
  fontSize: 14,
  fontFamily: '-apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, "Noto Sans", sans-serif, "Apple Color Emoji", "Segoe UI Emoji", "Segoe UI Symbol", "Noto Color Emoji"',
};

// Light theme configuration
export const lightTheme = {
  algorithm: defaultAlgorithm,
  token: {
    ...commonTokens,
    colorBgContainer: '#ffffff',
    colorBgElevated: '#ffffff',
    colorBgLayout: '#f5f5f5',
    colorBgMask: 'rgba(0, 0, 0, 0.45)',
    colorBgSpotlight: 'rgba(0, 0, 0, 0.85)',
    colorBorder: '#d9d9d9',
    colorBorderSecondary: '#f0f0f0',
    colorFill: 'rgba(0, 0, 0, 0.15)',
    colorFillQuaternary: 'rgba(0, 0, 0, 0.02)',
    colorFillSecondary: 'rgba(0, 0, 0, 0.06)',
    colorFillTertiary: 'rgba(0, 0, 0, 0.04)',
    colorText: 'rgba(0, 0, 0, 0.88)',
    colorTextDescription: 'rgba(0, 0, 0, 0.45)',
    colorTextDisabled: 'rgba(0, 0, 0, 0.25)',
    colorTextHeading: 'rgba(0, 0, 0, 0.88)',
    colorTextLabel: 'rgba(0, 0, 0, 0.65)',
    colorTextPlaceholder: 'rgba(0, 0, 0, 0.25)',
    colorTextQuaternary: 'rgba(0, 0, 0, 0.25)',
    colorTextSecondary: 'rgba(0, 0, 0, 0.65)',
    colorTextTertiary: 'rgba(0, 0, 0, 0.45)',
  },
  components: {
    Layout: {
      siderBg: '#001529',
      triggerBg: '#002140',
      triggerColor: '#ffffff',
    },
    Menu: {
      darkItemBg: '#001529',
      darkSubMenuItemBg: '#000c17',
      darkItemSelectedBg: '#1890ff',
      darkItemHoverBg: 'rgba(255, 255, 255, 0.06)',
    },
    Card: {
      boxShadowTertiary: '0 1px 2px 0 rgba(0, 0, 0, 0.03), 0 1px 6px -1px rgba(0, 0, 0, 0.02), 0 2px 4px 0 rgba(0, 0, 0, 0.02)',
    },
    Table: {
      headerBg: '#fafafa',
      headerSortActiveBg: '#f0f0f0',
      headerSortHoverBg: '#f5f5f5',
    },
    Button: {
      primaryShadow: '0 2px 0 rgba(5, 145, 255, 0.1)',
    },
  },
};

// Dark theme configuration
export const darkTheme = {
  algorithm: darkAlgorithm,
  token: {
    ...commonTokens,
    colorBgContainer: '#1a1a1a',
    colorBgElevated: '#262626',
    colorBgLayout: '#1a1a1a',
    colorBgMask: 'rgba(0, 0, 0, 0.45)',
    colorBgSpotlight: 'rgba(255, 255, 255, 0.85)',
    colorBorder: '#4a4a4a',
    colorBorderSecondary: '#3a3a3a',
    colorFill: 'rgba(255, 255, 255, 0.18)',
    colorFillQuaternary: 'rgba(255, 255, 255, 0.02)',
    colorFillSecondary: 'rgba(255, 255, 255, 0.12)',
    colorFillTertiary: 'rgba(255, 255, 255, 0.08)',
    colorText: 'rgba(255, 255, 255, 0.87)',
    colorTextDescription: 'rgba(255, 255, 255, 0.45)',
    colorTextDisabled: 'rgba(255, 255, 255, 0.25)',
    colorTextHeading: 'rgba(255, 255, 255, 0.85)',
    colorTextLabel: 'rgba(255, 255, 255, 0.65)',
    colorTextPlaceholder: 'rgba(255, 255, 255, 0.25)',
    colorTextQuaternary: 'rgba(255, 255, 255, 0.25)',
    colorTextSecondary: 'rgba(255, 255, 255, 0.65)',
    colorTextTertiary: 'rgba(255, 255, 255, 0.45)',
  },
  components: {
    Layout: {
      siderBg: '#001529',
      triggerBg: '#002140',
      triggerColor: '#ffffff',
    },
    Menu: {
      darkItemBg: '#001529',
      darkSubMenuItemBg: '#000c17',
      darkItemSelectedBg: '#1890ff',
      darkItemHoverBg: 'rgba(255, 255, 255, 0.06)',
    },
    Card: {
      boxShadowTertiary: '0 6px 16px 0 rgba(0, 0, 0, 0.08), 0 3px 6px -4px rgba(0, 0, 0, 0.12), 0 9px 28px 8px rgba(0, 0, 0, 0.05)',
    },
    Table: {
      headerBg: '#262626',
      headerSortActiveBg: '#2c2c2c',
      headerSortHoverBg: '#343434',
    },
    Button: {
      primaryShadow: '0 2px 0 rgba(5, 145, 255, 0.1)',
    },
  },
};

// Export theme configurations
export const getThemeConfig = (isDarkMode: boolean) => {
  return isDarkMode ? darkTheme : lightTheme;
};
