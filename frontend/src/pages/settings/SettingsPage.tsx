import React, { useState, useEffect, useCallback } from 'react';
import { 
  Tabs, 
  Card, 
  Form, 
  Input, 
  Select, 
  Switch, 
  Button, 
  Typography, 
  message, 
  Divider, 
  Slider, 
  InputNumber, 
  Alert, 
  Space, 
  Upload
} from 'antd';
import {
  SettingOutlined,
  RobotOutlined,
  SecurityScanOutlined,
  DesktopOutlined,
  SaveOutlined,
  UploadOutlined,
  LinkOutlined,
  KeyOutlined,
  ReloadOutlined,
  DatabaseOutlined
} from '@ant-design/icons';

const { Title, Text } = Typography;
const { TextArea } = Input;

interface SettingsData {
  general: {
    companyName: string;
    logoUrl: string;
    faviconUrl: string;
    timezone: string;
    language: string;
    dateFormat: string;
    emailNotifications: boolean;
    smtpHost: string;
    smtpPort: number;
    smtpUser: string;
    smtpPassword: string;
    enableSMTP: boolean;
    storageProvider: string;
    maxFileSize: number;
  };
  aiModels: {
    defaultProvider: string;
    defaultModel: string;
    temperature: number;
    topP: number;
    maxTokens: number;
    enableCloudModels: boolean;
    enableLocalModels: boolean;
    enableFallback: boolean;
    fallbackProvider: string;
    enableCaching: boolean;
    batchSize: number;
  };
  security: {
    enforcePasswordPolicy: boolean;
    passwordMinLength: number;
    passwordComplexity: boolean;
    sessionTimeout: number;
    cookieLifetime: number;
    twoFactorAuth: boolean;
    auditLogging: boolean;
    dataRetention: number;
    allowApiAccess: boolean;
    ipWhitelist: string;
    allowDownloads: boolean;
    privacyPolicyUrl: string;
    termsOfServiceUrl: string;
  };
  system: {
    licenseKey: string;
    updateChannel: string;
    enablePremiumFeatures: boolean;
    enableAdvancedAnalytics: boolean;
    enableCustomBranding: boolean;
    maxUsers: number;
    requestTimeout: number;
    enableCaching: boolean;
    logLevel: string;
    enableMetrics: boolean;
    allowRegistration: boolean;
    maintenanceMode: boolean;
  };
}

const SettingsPage: React.FC = () => {
  const [activeTab, setActiveTab] = useState('general');
  const [loading, setLoading] = useState(false);
  const [initialLoading, setInitialLoading] = useState(true);
  const [settingsData, setSettingsData] = useState<SettingsData>({
    general: {
      companyName: '',
      logoUrl: '',
      faviconUrl: '',
      timezone: 'UTC',
      language: 'en',
      dateFormat: 'YYYY-MM-DD',
      emailNotifications: true,
      smtpHost: '',
      smtpPort: 587,
      smtpUser: '',
      smtpPassword: '',
      enableSMTP: false,
      storageProvider: 'local',
      maxFileSize: 10
    },
    aiModels: {
      defaultProvider: 'openai',
      defaultModel: 'gpt-4',
      temperature: 0.7,
      topP: 1.0,
      maxTokens: 2048,
      enableCloudModels: true,
      enableLocalModels: false,
      enableFallback: true,
      fallbackProvider: 'anthropic',
      enableCaching: true,
      batchSize: 10
    },
    security: {
      enforcePasswordPolicy: true,
      passwordMinLength: 8,
      passwordComplexity: true,
      sessionTimeout: 24,
      cookieLifetime: 30,
      twoFactorAuth: false,
      auditLogging: true,
      dataRetention: 365,
      allowApiAccess: true,
      ipWhitelist: '',
      allowDownloads: true,
      privacyPolicyUrl: '',
      termsOfServiceUrl: ''
    },
    system: {
      licenseKey: '',
      updateChannel: 'stable',
      enablePremiumFeatures: false,
      enableAdvancedAnalytics: false,
      enableCustomBranding: false,
      maxUsers: 100,
      requestTimeout: 30,
      enableCaching: true,
      logLevel: 'info',
      enableMetrics: true,
      allowRegistration: true,
      maintenanceMode: false
    }
  });

  const [generalForm] = Form.useForm();
  const [aiModelsForm] = Form.useForm();
  const [securityForm] = Form.useForm();
  const [systemForm] = Form.useForm();

  const loadSettings = useCallback(async () => {
    try {
      setInitialLoading(true);
      const response = await fetch('/api/settings');
      if (response.ok) {
        const data = await response.json();
        setSettingsData(data);
        
        // Update form values
        generalForm.setFieldsValue(data.general);
        aiModelsForm.setFieldsValue(data.aiModels);
        securityForm.setFieldsValue(data.security);
        systemForm.setFieldsValue(data.system);
      }
    } catch (error) {
      console.error('Failed to load settings:', error);
      message.error('Failed to load settings');
    } finally {
      setInitialLoading(false);
    }
  }, [generalForm, aiModelsForm, securityForm, systemForm]);

  useEffect(() => {
    loadSettings();
  }, [loadSettings]);

  const saveSettings = async (section: keyof SettingsData, values: any) => {
    setLoading(true);
    try {
      const response = await fetch('/api/settings', {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ [section]: values })
      });

      if (!response.ok) {
        throw new Error('Failed to save settings');
      }

      setSettingsData(prev => ({ ...prev, [section]: values }));
      message.success(`${section} settings saved successfully`);
    } catch (error) {
      console.error('Failed to save settings:', error);
      message.error('Failed to save settings');
    } finally {
      setLoading(false);
    }
  };

  const handleGeneralSave = (values: any) => saveSettings('general', values);
  const handleAIModelsSave = (values: any) => saveSettings('aiModels', values);
  const handleSecuritySave = (values: any) => saveSettings('security', values);
  const handleSystemSave = (values: any) => saveSettings('system', values);

  const renderGeneralTab = () => (
    <Card>
      <Form
        form={generalForm}
        layout="vertical"
        onFinish={handleGeneralSave}
        initialValues={settingsData.general}
      >
        <Title level={4}>Branding</Title>
        <Form.Item
          label="Company Name"
          name="companyName"
          rules={[{ required: true, message: 'Please enter company name' }]}
        >
          <Input placeholder="Enter company name" />
        </Form.Item>

        <Form.Item
          label="Logo URL"
          name="logoUrl"
          help="URL to your company logo (recommended: 200x50px)"
          rules={[
            { type: 'url', message: 'Please enter a valid URL' }
          ]}
        >
          <Input 
            placeholder="https://example.com/logo.png" 
            addonAfter={
              <Upload showUploadList={false}>
                <Button size="small" icon={<UploadOutlined />}>Upload</Button>
              </Upload>
            }
          />
        </Form.Item>

        <Form.Item
          label="Favicon URL"
          name="faviconUrl"
          help="URL to your favicon (recommended: 32x32px)"
          rules={[
            { type: 'url', message: 'Please enter a valid URL' }
          ]}
        >
          <Input placeholder="https://example.com/favicon.ico" />
        </Form.Item>

        <Divider />

        <Title level={4}>Email & SMTP</Title>
        <Form.Item
          label="Enable SMTP"
          name="enableSMTP"
          valuePropName="checked"
        >
          <Switch />
        </Form.Item>

        <Form.Item
          label="SMTP Host"
          name="smtpHost"
          dependencies={['enableSMTP']}
          rules={[
            ({ getFieldValue }) => ({
              validator(_, value) {
                if (getFieldValue('enableSMTP') && !value) {
                  return Promise.reject(new Error('SMTP host is required when SMTP is enabled'));
                }
                return Promise.resolve();
              },
            }),
          ]}
        >
          <Input 
            placeholder="smtp.gmail.com" 
            disabled={!generalForm.getFieldValue('enableSMTP')}
          />
        </Form.Item>

        <Form.Item
          label="SMTP Port"
          name="smtpPort"
          dependencies={['enableSMTP']}
          rules={[
            ({ getFieldValue }) => ({
              validator(_, value) {
                if (getFieldValue('enableSMTP') && !value) {
                  return Promise.reject(new Error('SMTP port is required when SMTP is enabled'));
                }
                return Promise.resolve();
              },
            }),
          ]}
        >
          <InputNumber 
            min={1} 
            max={65535} 
            style={{ width: '100%' }}
            disabled={!generalForm.getFieldValue('enableSMTP')}
          />
        </Form.Item>

        <Form.Item
          label="SMTP Username"
          name="smtpUser"
          dependencies={['enableSMTP']}
          rules={[
            ({ getFieldValue }) => ({
              validator(_, value) {
                if (getFieldValue('enableSMTP') && !value) {
                  return Promise.reject(new Error('SMTP username is required when SMTP is enabled'));
                }
                if (value && !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(value)) {
                  return Promise.reject(new Error('Please enter a valid email address'));
                }
                return Promise.resolve();
              },
            }),
          ]}
        >
          <Input 
            placeholder="your-email@gmail.com"
            disabled={!generalForm.getFieldValue('enableSMTP')}
          />
        </Form.Item>

        <Form.Item
          label="SMTP Password"
          name="smtpPassword"
          dependencies={['enableSMTP']}
        >
          <Input.Password 
            placeholder="Your SMTP password"
            disabled={!generalForm.getFieldValue('enableSMTP')}
          />
        </Form.Item>

        <Divider />

        <Title level={4}>Localization</Title>
        <Form.Item
          label="Timezone"
          name="timezone"
          rules={[{ required: true, message: 'Please select timezone' }]}
        >
          <Select>
            <Select.Option value="UTC">UTC</Select.Option>
            <Select.Option value="America/New_York">Eastern Time</Select.Option>
            <Select.Option value="America/Los_Angeles">Pacific Time</Select.Option>
            <Select.Option value="Europe/London">London</Select.Option>
            <Select.Option value="Asia/Tokyo">Tokyo</Select.Option>
          </Select>
        </Form.Item>

        <Form.Item label="Language" name="language">
          <Select>
            <Select.Option value="en">English</Select.Option>
            <Select.Option value="es">Spanish</Select.Option>
            <Select.Option value="fr">French</Select.Option>
            <Select.Option value="de">German</Select.Option>
          </Select>
        </Form.Item>

        <Form.Item label="Date Format" name="dateFormat">
          <Select>
            <Select.Option value="YYYY-MM-DD">YYYY-MM-DD</Select.Option>
            <Select.Option value="MM/DD/YYYY">MM/DD/YYYY</Select.Option>
            <Select.Option value="DD/MM/YYYY">DD/MM/YYYY</Select.Option>
          </Select>
        </Form.Item>

        <Divider />

        <Title level={4}>Storage</Title>
        <Form.Item label="Storage Provider" name="storageProvider">
          <Select>
            <Select.Option value="local">Local Storage</Select.Option>
            <Select.Option value="aws">AWS S3</Select.Option>
            <Select.Option value="gcp">Google Cloud Storage</Select.Option>
            <Select.Option value="azure">Azure Blob Storage</Select.Option>
          </Select>
        </Form.Item>

        <Form.Item
          label="Max File Size (MB)"
          name="maxFileSize"
          help="Maximum file size for uploads"
        >
          <InputNumber min={1} max={100} style={{ width: '100%' }} />
        </Form.Item>

        <Form.Item>
          <Button
            type="primary"
            htmlType="submit"
            loading={loading}
            icon={<SaveOutlined />}
            size="large"
          >
            Save General Settings
          </Button>
        </Form.Item>
      </Form>
    </Card>
  );

  const renderAIModelsTab = () => (
    <Card>
      <Form
        form={aiModelsForm}
        layout="vertical"
        onFinish={handleAIModelsSave}
        initialValues={settingsData.aiModels}
      >
        <Alert
          message="AI Model Configuration"
          description="These settings affect how AI generates test cases and other content per tenant. Adjust carefully as changes may impact quality."
          type="info"
          showIcon
          style={{ marginBottom: '24px' }}
        />

        <Title level={4}>Default Model Configuration</Title>
        <Form.Item
          label="Primary AI Provider"
          name="defaultProvider"
          rules={[{ required: true, message: 'Please select a provider' }]}
        >
          <Select>
            <Select.Option value="openai">OpenAI</Select.Option>
            <Select.Option value="anthropic">Anthropic</Select.Option>
            <Select.Option value="gemini">Google Gemini</Select.Option>
            <Select.Option value="deepseek">DeepSeek</Select.Option>
            <Select.Option value="local">Local LLMs</Select.Option>
          </Select>
        </Form.Item>

        <Form.Item
          label="Default Model"
          name="defaultModel"
          rules={[{ required: true, message: 'Please select a model' }]}
        >
          <Select>
            <Select.Option value="gpt-4">GPT-4</Select.Option>
            <Select.Option value="gpt-3.5-turbo">GPT-3.5 Turbo</Select.Option>
            <Select.Option value="claude-3-sonnet">Claude 3 Sonnet</Select.Option>
            <Select.Option value="claude-3-haiku">Claude 3 Haiku</Select.Option>
            <Select.Option value="gemini-pro">Gemini Pro</Select.Option>
          </Select>
        </Form.Item>

        <Divider />

        <Title level={4}>Cloud vs Local Models</Title>
        <Form.Item
          label="Enable Cloud Models"
          name="enableCloudModels"
          valuePropName="checked"
          help="Allow using cloud-based AI models (OpenAI, Anthropic, etc.)"
        >
          <Switch />
        </Form.Item>

        <Form.Item
          label="Enable Local Models"
          name="enableLocalModels"
          valuePropName="checked"
          help="Allow using locally hosted AI models"
        >
          <Switch />
        </Form.Item>

        <Divider />

        <Title level={4}>Generation Parameters</Title>
        <Form.Item
          label={`Temperature: ${aiModelsForm.getFieldValue('temperature') || 0.7}`}
          name="temperature"
          help="Controls randomness. Lower values = more focused, higher values = more creative"
        >
          <Slider
            min={0}
            max={2}
            step={0.1}
            marks={{
              0: 'Focused',
              1: 'Balanced',
              2: 'Creative'
            }}
          />
        </Form.Item>

        <Form.Item
          label={`Top P: ${aiModelsForm.getFieldValue('topP') || 1.0}`}
          name="topP"
          help="Controls diversity of token selection. Lower values = more focused vocabulary"
        >
          <Slider
            min={0.1}
            max={1.0}
            step={0.05}
            marks={{
              0.1: 'Focused',
              0.5: 'Balanced',
              1.0: 'Diverse'
            }}
          />
        </Form.Item>

        <Form.Item
          label="Max Tokens"
          name="maxTokens"
          help="Maximum tokens per generation request"
        >
          <InputNumber min={100} max={8192} style={{ width: '100%' }} />
        </Form.Item>

        <Divider />

        <Title level={4}>Reliability & Performance</Title>
        <Form.Item
          label="Enable Fallback Provider"
          name="enableFallback"
          valuePropName="checked"
          help="Automatically switch to backup provider if primary fails"
        >
          <Switch />
        </Form.Item>

        <Form.Item
          label="Fallback Provider"
          name="fallbackProvider"
          dependencies={['enableFallback']}
        >
          <Select disabled={!aiModelsForm.getFieldValue('enableFallback')}>
            <Select.Option value="openai">OpenAI</Select.Option>
            <Select.Option value="anthropic">Anthropic</Select.Option>
            <Select.Option value="gemini">Google Gemini</Select.Option>
            <Select.Option value="local">Local LLMs</Select.Option>
          </Select>
        </Form.Item>

        <Form.Item
          label="Enable Response Caching"
          name="enableCaching"
          valuePropName="checked"
          help="Cache similar requests to improve performance and reduce costs"
        >
          <Switch />
        </Form.Item>

        <Form.Item
          label="Batch Size"
          name="batchSize"
          help="Number of test cases to generate in a single batch"
        >
          <InputNumber min={1} max={50} style={{ width: '100%' }} />
        </Form.Item>

        <Form.Item>
          <Space>
            <Button
              type="primary"
              htmlType="submit"
              loading={loading}
              icon={<SaveOutlined />}
              size="large"
            >
              Save AI Settings
            </Button>
            <Button size="large">
              Test Configuration
            </Button>
          </Space>
        </Form.Item>
      </Form>
    </Card>
  );

  const renderSecurityTab = () => (
    <Card>
      <Form
        form={securityForm}
        layout="vertical"
        onFinish={handleSecuritySave}
        initialValues={settingsData.security}
      >
        <Alert
          message="Security Configuration"
          description="These settings affect security across your entire organization. Changes may require users to re-authenticate."
          type="warning"
          showIcon
          style={{ marginBottom: '24px' }}
        />

        <Title level={4}>Session Management</Title>
        <Form.Item
          label="Session Timeout (hours)"
          name="sessionTimeout"
          help="Automatically log out users after this period of inactivity"
        >
          <InputNumber min={1} max={168} style={{ width: '100%' }} />
        </Form.Item>

        <Form.Item
          label="Cookie Lifetime (days)"
          name="cookieLifetime"
          help="How long authentication cookies remain valid"
        >
          <InputNumber min={1} max={365} style={{ width: '100%' }} />
        </Form.Item>

        <Divider />

        <Title level={4}>Password Policy</Title>
        <Form.Item
          label="Enforce Password Policy"
          name="enforcePasswordPolicy"
          valuePropName="checked"
        >
          <Switch />
        </Form.Item>

        <Form.Item
          label="Minimum Password Length"
          name="passwordMinLength"
          dependencies={['enforcePasswordPolicy']}
        >
          <InputNumber 
            min={6} 
            max={32} 
            style={{ width: '100%' }}
            disabled={!securityForm.getFieldValue('enforcePasswordPolicy')}
          />
        </Form.Item>

        <Form.Item
          label="Require Password Complexity"
          name="passwordComplexity"
          valuePropName="checked"
          help="Require uppercase, lowercase, numbers, and special characters"
          dependencies={['enforcePasswordPolicy']}
        >
          <Switch disabled={!securityForm.getFieldValue('enforcePasswordPolicy')} />
        </Form.Item>

        <Divider />

        <Title level={4}>Privacy Policies</Title>
        <Form.Item
          label="Privacy Policy URL"
          name="privacyPolicyUrl"
          help="Link to your privacy policy document"
          rules={[
            { type: 'url', message: 'Please enter a valid URL' }
          ]}
        >
          <Input 
            placeholder="https://example.com/privacy"
            addonAfter={<LinkOutlined />}
          />
        </Form.Item>

        <Form.Item
          label="Terms of Service URL"
          name="termsOfServiceUrl"
          help="Link to your terms of service document"
          rules={[
            { type: 'url', message: 'Please enter a valid URL' }
          ]}
        >
          <Input 
            placeholder="https://example.com/terms"
            addonAfter={<LinkOutlined />}
          />
        </Form.Item>

        <Divider />

        <Title level={4}>Audit & Compliance</Title>
        <Form.Item
          label="Enable Audit Logging"
          name="auditLogging"
          valuePropName="checked"
          help="Log all user actions for security auditing"
        >
          <Switch />
        </Form.Item>

        <Form.Item
          label="Data Retention Period (days)"
          name="dataRetention"
          help="How long to keep deleted data before permanent removal"
        >
          <InputNumber min={30} max={2555} style={{ width: '100%' }} />
        </Form.Item>

        <Form.Item
          label="Allow API Access"
          name="allowApiAccess"
          valuePropName="checked"
          help="Enable API access for integrations and automation"
        >
          <Switch />
        </Form.Item>

        <Form.Item
          label="IP Whitelist"
          name="ipWhitelist"
          help="Restrict access to specific IP addresses (comma-separated)"
          rules={[
            {
              validator(_, value) {
                if (!value) return Promise.resolve();
                const ips = value.split(',').map((ip: string) => ip.trim());
                const ipPattern = /^(\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}(\/\d{1,2})?|\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})$/;
                const invalidIps = ips.filter((ip: string) => ip && !ipPattern.test(ip));
                if (invalidIps.length > 0) {
                  return Promise.reject(new Error(`Invalid IP addresses: ${invalidIps.join(', ')}`));
                }
                return Promise.resolve();
              },
            },
          ]}
        >
          <TextArea
            placeholder="192.168.1.0/24, 10.0.0.1"
            rows={3}
          />
        </Form.Item>

        <Form.Item>
          <Space>
            <Button
              type="primary"
              htmlType="submit"
              loading={loading}
              icon={<SaveOutlined />}
              size="large"
            >
              Save Security Settings
            </Button>
            <Button size="large" icon={<KeyOutlined />}>
              Generate API Key
            </Button>
          </Space>
        </Form.Item>
      </Form>
    </Card>
  );

  const renderSystemTab = () => (
    <Card>
      <Form
        form={systemForm}
        layout="vertical"
        onFinish={handleSystemSave}
        initialValues={settingsData.system}
      >
        <Alert
          message="System Administration"
          description="These settings affect the entire system. Use with caution and ensure you have proper backups."
          type="error"
          showIcon
          style={{ marginBottom: '24px' }}
        />

        <Title level={4}>License & Premium Features</Title>
        <Form.Item
          label="License Key"
          name="licenseKey"
          help="Enter your Qualix Pro license key to unlock premium features"
        >
          <Input.Password placeholder="Enter license key" />
        </Form.Item>

        <Form.Item
          label="Update Channel"
          name="updateChannel"
          help="Choose how you receive software updates"
        >
          <Select>
            <Select.Option value="stable">Stable (Recommended)</Select.Option>
            <Select.Option value="beta">Beta</Select.Option>
            <Select.Option value="alpha">Alpha (Development)</Select.Option>
          </Select>
        </Form.Item>

        <Form.Item
          label="Enable Premium Features"
          name="enablePremiumFeatures"
          valuePropName="checked"
          help="Unlock advanced analytics, custom branding, and enterprise features"
        >
          <Switch />
        </Form.Item>

        <Form.Item
          label="Enable Advanced Analytics"
          name="enableAdvancedAnalytics"
          valuePropName="checked"
          dependencies={['enablePremiumFeatures']}
        >
          <Switch disabled={!systemForm.getFieldValue('enablePremiumFeatures')} />
        </Form.Item>

        <Form.Item
          label="Enable Custom Branding"
          name="enableCustomBranding"
          valuePropName="checked"
          dependencies={['enablePremiumFeatures']}
        >
          <Switch disabled={!systemForm.getFieldValue('enablePremiumFeatures')} />
        </Form.Item>

        <Divider />

        <Title level={4}>System Limits</Title>
        <Form.Item
          label="Max Concurrent Users"
          name="maxUsers"
        >
          <InputNumber min={10} max={1000} style={{ width: '100%' }} />
        </Form.Item>

        <Form.Item
          label="Request Timeout (seconds)"
          name="requestTimeout"
        >
          <InputNumber min={10} max={300} style={{ width: '100%' }} />
        </Form.Item>

        <Form.Item
          label="Enable System Caching"
          name="enableCaching"
          valuePropName="checked"
        >
          <Switch />
        </Form.Item>

        <Divider />

        <Title level={4}>Monitoring & Logs</Title>
        <Form.Item
          label="Log Level"
          name="logLevel"
        >
          <Select>
            <Select.Option value="error">Error Only</Select.Option>
            <Select.Option value="warn">Warning & Error</Select.Option>
            <Select.Option value="info">Info, Warning & Error</Select.Option>
            <Select.Option value="debug">Debug (Verbose)</Select.Option>
          </Select>
        </Form.Item>

        <Form.Item
          label="Enable Metrics Collection"
          name="enableMetrics"
          valuePropName="checked"
        >
          <Switch />
        </Form.Item>

        <Divider />

        <Title level={4}>Access Control</Title>
        <Form.Item
          label="Allow User Registration"
          name="allowRegistration"
          valuePropName="checked"
        >
          <Switch />
        </Form.Item>

        <Form.Item
          label="Maintenance Mode"
          name="maintenanceMode"
          valuePropName="checked"
          help="Temporarily disable access for maintenance"
        >
          <Switch />
        </Form.Item>

        <Form.Item>
          <Space>
            <Button
              type="primary"
              htmlType="submit"
              loading={loading}
              icon={<SaveOutlined />}
              size="large"
            >
              Save System Settings
            </Button>
            <Button
              icon={<ReloadOutlined />}
              size="large"
            >
              Schedule Restart
            </Button>
            <Button 
              icon={<DatabaseOutlined />}
              size="large"
            >
              Database Health Check
            </Button>
          </Space>
        </Form.Item>
      </Form>
    </Card>
  );

  const tabItems = [
    {
      key: 'general',
      label: (
        <span>
          <SettingOutlined />
          General
        </span>
      ),
      children: renderGeneralTab(),
    },
    {
      key: 'aiModels',
      label: (
        <span>
          <RobotOutlined />
          AI Models
        </span>
      ),
      children: renderAIModelsTab(),
    },
    {
      key: 'security',
      label: (
        <span>
          <SecurityScanOutlined />
          Security & Privacy
        </span>
      ),
      children: renderSecurityTab(),
    },
    {
      key: 'system',
      label: (
        <span>
          <DesktopOutlined />
          System
        </span>
      ),
      children: renderSystemTab(),
    },
  ];

  if (initialLoading) {
    return (
      <div style={{ padding: 24, textAlign: 'center' }}>
        <Title level={3}>Loading Settings...</Title>
      </div>
    );
  }

  return (
    <div style={{ padding: 24 }}>
      <div style={{ marginBottom: 24 }}>
        <Title level={2}>Settings</Title>
        <Text type="secondary">
          Configure system preferences, AI models, security policies, and administrative settings
        </Text>
      </div>

      <Tabs
        activeKey={activeTab}
        onChange={setActiveTab}
        items={tabItems}
        size="large"
      />
    </div>
  );
};

export default SettingsPage;
