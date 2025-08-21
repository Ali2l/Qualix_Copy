import React, { useState } from 'react';
import { Card, Form, Input, Select, Button, Typography, message, Upload, Collapse } from 'antd';
import { QuestionCircleOutlined, MailOutlined, PhoneOutlined, BookOutlined, FileTextOutlined, UploadOutlined } from '@ant-design/icons';

const { Title, Text, Paragraph } = Typography;
const { TextArea } = Input;
const { Panel } = Collapse;

const SupportPage: React.FC = () => {
  const [form] = Form.useForm();
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (values: any) => {
    setLoading(true);
    try {
      await new Promise(resolve => setTimeout(resolve, 2000));
      message.success('Support ticket submitted successfully! We will get back to you within 24 hours.');
      form.resetFields();
    } catch (error) {
      message.error('Failed to submit support ticket');
    } finally {
      setLoading(false);
    }
  };

  const faqData = [
    {
      question: 'How do I generate test cases using AI?',
      answer: 'Navigate to the AI Test Generation page, enter your user story or requirements, select your preferred AI model, and click Generate. The AI will create comprehensive test cases based on your input.'
    },
    {
      question: 'What tenant roles are available in Qualix?',
      answer: 'Qualix supports 5 user roles: Viewer (read-only), QA Engineer (test management), Project Manager (project oversight), Tenant Admin (user management), and Super Admin (system administration).'
    },
    {
      question: 'How can I integrate with external tools like Jira or GitHub?',
      answer: 'Go to API Integrations > Dev Tools, select your tool, and follow the setup instructions. You\'ll need API credentials from your external tool to establish the connection.'
    },
    {
      question: 'Can I customize AI model settings?',
      answer: 'Yes! Visit Settings > AI Models to configure default providers, temperature settings, token limits, and fallback options to optimize AI generation for your needs.'
    },
    {
      question: 'How do I manage user permissions?',
      answer: 'Tenant admins can go to Users Management > User Permissions to view and modify individual user permissions beyond their default role capabilities.'
    }
  ];

  const contactMethods = [
    {
      icon: <MailOutlined style={{ color: '#1890ff' }} />,
      title: 'Email Support',
      description: 'support@qualix.com',
      subtitle: 'Response within 24 hours'
    },
    {
      icon: <PhoneOutlined style={{ color: '#52c41a' }} />,
      title: 'Phone Support',
      description: '+1 (555) 123-4567',
      subtitle: 'Mon-Fri, 9AM-6PM EST'
    },
    {
      icon: <BookOutlined style={{ color: '#722ed1' }} />,
      title: 'Documentation',
      description: 'docs.qualix.com',
      subtitle: 'Comprehensive guides & tutorials'
    }
  ];

  return (
    <div style={{ padding: '24px', maxWidth: '1200px', margin: '0 auto' }}>
      <div style={{ marginBottom: '32px', textAlign: 'center' }}>
        <Title level={1}>
          <QuestionCircleOutlined /> Support Center
        </Title>
        <Paragraph>
          Get help with Qualix features, report issues, or contact our support team
        </Paragraph>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(300px, 1fr))', gap: '24px', marginBottom: '32px' }}>
        {contactMethods.map((method, index) => (
          <Card key={index} hoverable>
            <div style={{ textAlign: 'center' }}>
              <div style={{ fontSize: '32px', marginBottom: '16px' }}>
                {method.icon}
              </div>
              <Title level={4}>{method.title}</Title>
              <Text strong>{method.description}</Text>
              <br />
              <Text type="secondary">{method.subtitle}</Text>
            </div>
          </Card>
        ))}
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '24px' }}>
        <Card title={<><FileTextOutlined /> Submit Support Ticket</>}>
          <Form
            form={form}
            layout="vertical"
            onFinish={handleSubmit}
            requiredMark={false}
          >
            <Form.Item
              label="Subject"
              name="subject"
              rules={[{ required: true, message: 'Please enter a subject' }]}
            >
              <Input placeholder="Brief description of your issue" />
            </Form.Item>

            <Form.Item
              label="Category"
              name="category"
              rules={[{ required: true, message: 'Please select a category' }]}
            >
              <Select placeholder="Select issue category">
                <Select.Option value="technical">Technical Issue</Select.Option>
                <Select.Option value="feature">Feature Request</Select.Option>
                <Select.Option value="billing">Billing Question</Select.Option>
                <Select.Option value="integration">Integration Help</Select.Option>
                <Select.Option value="training">Training Request</Select.Option>
                <Select.Option value="other">Other</Select.Option>
              </Select>
            </Form.Item>

            <Form.Item
              label="Priority"
              name="priority"
              rules={[{ required: true, message: 'Please select priority' }]}
            >
              <Select placeholder="Select priority level">
                <Select.Option value="low">Low - General question</Select.Option>
                <Select.Option value="medium">Medium - Non-critical issue</Select.Option>
                <Select.Option value="high">High - Business impact</Select.Option>
                <Select.Option value="urgent">Urgent - System down</Select.Option>
              </Select>
            </Form.Item>

            <Form.Item
              label="Description"
              name="description"
              rules={[{ required: true, message: 'Please describe your issue' }]}
            >
              <TextArea
                rows={6}
                placeholder="Please provide detailed information about your issue, including steps to reproduce if applicable..."
              />
            </Form.Item>

            <Form.Item
              label="Attachments"
              name="attachments"
            >
              <Upload
                multiple
                beforeUpload={() => false}
                maxCount={5}
              >
                <Button icon={<UploadOutlined />}>
                  Upload Screenshots or Files
                </Button>
              </Upload>
            </Form.Item>

            <Form.Item>
              <Button
                type="primary"
                htmlType="submit"
                loading={loading}
                size="large"
                block
              >
                Submit Ticket
              </Button>
            </Form.Item>
          </Form>
        </Card>

        <Card title={<><QuestionCircleOutlined /> Frequently Asked Questions</>}>
          <Collapse accordion>
            {faqData.map((faq, index) => (
              <Panel header={faq.question} key={index}>
                <Paragraph>{faq.answer}</Paragraph>
              </Panel>
            ))}
          </Collapse>

          <div style={{ marginTop: '24px', padding: '16px', backgroundColor: '#f6f8fa', borderRadius: '6px' }}>
            <Text strong>Need more help?</Text>
            <br />
            <Text>
              Visit our comprehensive documentation at{' '}
              <a href="https://docs.qualix.com" target="_blank" rel="noopener noreferrer">
                docs.qualix.com
              </a>{' '}
              for detailed guides and tutorials.
            </Text>
          </div>
        </Card>
      </div>
    </div>
  );
};

export default SupportPage;
