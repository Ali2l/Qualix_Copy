import React, { useState } from 'react';
import { Card, Form, Input, Select, Switch, Button, Typography, message, Row, Col, Space, Upload } from 'antd';
import { SettingOutlined, SaveOutlined, UploadOutlined, PictureOutlined } from '@ant-design/icons';

const { Title, Text } = Typography;

const GeneralSettingsPage: React.FC = () => {
  const [form] = Form.useForm();
  const [loading, setLoading] = useState(false);

  const handleSave = async (values: any) => {
    setLoading(true);
    try {
      // Mock API call
      await new Promise(resolve => setTimeout(resolve, 1000));
      message.success('Settings saved successfully');
    } catch (error) {
      message.error('Failed to save settings');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={{ padding: '24px', height: '100%' }}>
      <div style={{ marginBottom: '32px', padding: '0 8px' }}>
        <Title level={2} style={{ marginBottom: '8px', color: '#1f1f1f' }}>
          <SettingOutlined style={{ marginRight: '12px', color: '#1890ff' }} /> 
          General Settings
        </Title>
        <Text type="secondary" style={{ fontSize: '16px' }}>
          Configure general application preferences and defaults
        </Text>
      </div>

      <Row gutter={[24, 24]}>
        {/* Branding Settings */}
        <Col xs={24}>
          <Card 
            title={
              <Space>
                <PictureOutlined style={{ color: '#722ed1' }} />
                Branding
              </Space>
            }
            style={{ marginBottom: '24px', borderRadius: '8px', boxShadow: '0 2px 8px rgba(0,0,0,0.1)' }}
          >
            <Row gutter={[24, 20]}>
              <Col xs={24} sm={12} md={6}>
                <div style={{ marginBottom: '12px' }}>
                  <Text strong style={{ fontSize: '13px', color: '#595959' }}>Site Logo</Text>
                  <div style={{ fontSize: '11px', color: '#8c8c8c', marginBottom: '8px' }}>200×60px recommended</div>
                </div>
                <Upload
                  maxCount={1}
                  accept="image/*"
                  beforeUpload={() => false}
                  showUploadList={false}
                >
                  <Button 
                    icon={<UploadOutlined />} 
                    size="small" 
                    style={{ 
                      width: '100%', 
                      height: '32px',
                      borderStyle: 'dashed',
                      borderRadius: '6px'
                    }}
                  >
                    Choose File
                  </Button>
                </Upload>
              </Col>
              
              <Col xs={24} sm={12} md={6}>
                <div style={{ marginBottom: '12px' }}>
                  <Text strong style={{ fontSize: '13px', color: '#595959' }}>Dashboard Logo</Text>
                  <div style={{ fontSize: '11px', color: '#8c8c8c', marginBottom: '8px' }}>150×40px recommended</div>
                </div>
                <Upload
                  maxCount={1}
                  accept="image/*"
                  beforeUpload={() => false}
                  showUploadList={false}
                >
                  <Button 
                    icon={<UploadOutlined />} 
                    size="small" 
                    style={{ 
                      width: '100%', 
                      height: '32px',
                      borderStyle: 'dashed',
                      borderRadius: '6px'
                    }}
                  >
                    Choose File
                  </Button>
                </Upload>
              </Col>
              
              <Col xs={24} sm={12} md={6}>
                <div style={{ marginBottom: '12px' }}>
                  <Text strong style={{ fontSize: '13px', color: '#595959' }}>Favicon</Text>
                  <div style={{ fontSize: '11px', color: '#8c8c8c', marginBottom: '8px' }}>32×32px .ico/.png</div>
                </div>
                <Upload
                  maxCount={1}
                  accept="image/x-icon,image/png"
                  beforeUpload={() => false}
                  showUploadList={false}
                >
                  <Button 
                    icon={<UploadOutlined />} 
                    size="small" 
                    style={{ 
                      width: '100%', 
                      height: '32px',
                      borderStyle: 'dashed',
                      borderRadius: '6px'
                    }}
                  >
                    Choose File
                  </Button>
                </Upload>
              </Col>
              
              <Col xs={24} sm={12} md={6}>
                <div style={{ marginBottom: '12px' }}>
                  <Text strong style={{ fontSize: '13px', color: '#595959' }}>Email Logo</Text>
                  <div style={{ fontSize: '11px', color: '#8c8c8c', marginBottom: '8px' }}>200×60px recommended</div>
                </div>
                <Upload
                  maxCount={1}
                  accept="image/*"
                  beforeUpload={() => false}
                  showUploadList={false}
                >
                  <Button 
                    icon={<UploadOutlined />} 
                    size="small" 
                    style={{ 
                      width: '100%', 
                      height: '32px',
                      borderStyle: 'dashed',
                      borderRadius: '6px'
                    }}
                  >
                    Choose File
                  </Button>
                </Upload>
              </Col>
            </Row>
          </Card>
        </Col>

        {/* Organization Settings */}
        <Col xs={24} lg={12}>
          <Card 
            title={
              <Space>
                <SettingOutlined style={{ color: '#1890ff' }} />
                Organization
              </Space>
            }
            style={{ height: '100%', borderRadius: '8px', boxShadow: '0 2px 8px rgba(0,0,0,0.1)' }}
          >
            <Form
              form={form}
              layout="vertical"
              initialValues={{
                companyName: 'Acme Corporation',
              }}
            >
              <Form.Item
                label="Company Name"
                name="companyName"
                rules={[{ required: true, message: 'Please enter company name' }]}
              >
                <Input placeholder="Enter company name" size="large" />
              </Form.Item>
            </Form>
          </Card>
        </Col>

        {/* Localization Settings */}
        <Col xs={24} lg={12}>
          <Card 
            title={
              <Space>
                <SettingOutlined style={{ color: '#52c41a' }} />
                Localization
              </Space>
            }
            style={{ height: '100%', borderRadius: '8px', boxShadow: '0 2px 8px rgba(0,0,0,0.1)' }}
          >
            <Form
              form={form}
              layout="vertical"
              initialValues={{
                timezone: 'UTC',
                language: 'en',
                dateFormat: 'YYYY-MM-DD',
              }}
            >
              <Form.Item
                label="Timezone"
                name="timezone"
                rules={[{ required: true, message: 'Please select timezone' }]}
              >
                <Select size="large">
                  <Select.Option value="UTC">UTC</Select.Option>
                  <Select.Option value="America/New_York">Eastern Time</Select.Option>
                  <Select.Option value="America/Los_Angeles">Pacific Time</Select.Option>
                  <Select.Option value="Europe/London">London</Select.Option>
                  <Select.Option value="Asia/Tokyo">Tokyo</Select.Option>
                </Select>
              </Form.Item>

              <Form.Item
                label="Language"
                name="language"
              >
                <Select size="large">
                  <Select.Option value="en">English</Select.Option>
                  <Select.Option value="es">Spanish</Select.Option>
                  <Select.Option value="fr">French</Select.Option>
                  <Select.Option value="de">German</Select.Option>
                </Select>
              </Form.Item>

              <Form.Item
                label="Date Format"
                name="dateFormat"
              >
                <Select size="large">
                  <Select.Option value="YYYY-MM-DD">YYYY-MM-DD</Select.Option>
                  <Select.Option value="MM/DD/YYYY">MM/DD/YYYY</Select.Option>
                  <Select.Option value="DD/MM/YYYY">DD/MM/YYYY</Select.Option>
                </Select>
              </Form.Item>
            </Form>
          </Card>
        </Col>

        {/* Notifications Settings */}
        <Col xs={24} lg={12}>
          <Card 
            title={
              <Space>
                <SettingOutlined style={{ color: '#fa8c16' }} />
                Notifications
              </Space>
            }
            style={{ height: '100%', borderRadius: '8px', boxShadow: '0 2px 8px rgba(0,0,0,0.1)' }}
          >
            <Form
              form={form}
              layout="vertical"
              initialValues={{
                emailNotifications: true,
                browserNotifications: false,
              }}
            >
              <Form.Item
                label="Email Notifications"
                name="emailNotifications"
                valuePropName="checked"
              >
                <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                  <Text>Receive email notifications</Text>
                  <Switch />
                </div>
              </Form.Item>

              <Form.Item
                label="Browser Notifications"
                name="browserNotifications"
                valuePropName="checked"
              >
                <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                  <Text>Show browser notifications</Text>
                  <Switch />
                </div>
              </Form.Item>
            </Form>
          </Card>
        </Col>

        {/* Interface Settings */}
        <Col xs={24} lg={12}>
          <Card 
            title={
              <Space>
                <SettingOutlined style={{ color: '#722ed1' }} />
                Interface
              </Space>
            }
            style={{ height: '100%', borderRadius: '8px', boxShadow: '0 2px 8px rgba(0,0,0,0.1)' }}
          >
            <Form
              form={form}
              layout="vertical"
              initialValues={{
                darkMode: false,
                autoSave: true,
              }}
            >
              <Form.Item
                label="Dark Mode"
                name="darkMode"
                valuePropName="checked"
              >
                <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                  <Text>Enable dark theme</Text>
                  <Switch />
                </div>
              </Form.Item>

              <Form.Item
                label="Auto-save Changes"
                name="autoSave"
                valuePropName="checked"
              >
                <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                  <Text>Automatically save changes</Text>
                  <Switch />
                </div>
              </Form.Item>
            </Form>
          </Card>
        </Col>
      </Row>

      {/* Save Button */}
      <div style={{ marginTop: '32px', textAlign: 'center', padding: '0 8px' }}>
        <Button
          type="primary"
          onClick={() => {
            form.validateFields().then(values => {
              handleSave(values);
            });
          }}
          loading={loading}
          icon={<SaveOutlined />}
          size="large"
          style={{ minWidth: '200px', height: '48px', fontSize: '16px', borderRadius: '6px' }}
        >
          Save All Settings
        </Button>
      </div>
    </div>
  );
};

export default GeneralSettingsPage;
