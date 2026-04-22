import type { ThemeConfig } from 'ant-design-vue'

export const themeConfig: ThemeConfig = {
  token: {
    colorPrimary: '#111827',
    colorPrimaryHover: '#000000',
    colorTextBase: '#1F2937',
    colorTextSecondary: '#6B7280',
    colorBorder: '#E5E7EB',
    borderRadius: 6,
    fontSize: 14,
  },
  components: {
    Button: {
      primaryColor: '#111827',
      primaryShadow: 'none',
    },
    Input: {
      activeBorderColor: '#111827',
      hoverBorderColor: '#000000',
    },
    Table: {
      headerBg: '#f9fafb',
      headerColor: '#1F2937',
      rowHoverBg: '#f3f4f6',
    },
    Menu: {
      itemSelectedBg: '#111827',
      itemSelectedColor: '#ffffff',
      itemActiveBg: '#f3f4f6',
    },
  },
}
