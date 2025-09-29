import React, { useState, useEffect } from 'react';
import { Card, Form, Input, Button, Switch, Alert, Space, Typography, Tag, message, Modal, Progress, List, Row, Col } from 'antd';
import { GithubOutlined, BugOutlined, BranchesOutlined, CalendarOutlined, BookOutlined, SettingOutlined, SyncOutlined, CheckCircleOutlined, ExclamationCircleOutlined } from '@ant-design/icons';
import { jiraService, JIRAConfigRequest, JIRAComprehensiveSyncResults } from '../../services/jiraService';
import { gitlabService, GitLabConfigRequest, GitLabComprehensiveSyncResults } from '../../services/gitlabService';
import { asanaService, AsanaConfigRequest, AsanaComprehensiveSyncResults } from '../../services/asanaService';
import { notionService, NotionConfigRequest, NotionComprehensiveSyncResults } from '../../services/notionService';
import { azureDevOpsService, AzureDevOpsConfigRequest, AzureDevOpsComprehensiveSyncResults } from '../../services/azureDevOpsService';
import { githubService, GitHubConfigRequest, GitHubComprehensiveSyncResults } from '../../services/githubService';

const { Title, Text } = Typography;

interface DevTool {
  name: string;
  enabled: boolean;
  apiKey?: string;
  email?: string;
  baseUrl?: string;
  organization?: string;
  status: 'connected' | 'disconnected' | 'error';
  description?: string;
  icon?: string;
  color?: string;
  version?: string;
}

const DevToolsPage: React.FC = () => {
  const [tools, setTools] = useState<Record<string, DevTool>>({
    github: { 
      name: 'GitHub', 
      enabled: false, 
      apiKey: '', 
      organization: '',
      status: 'disconnected'
    },
    gitlab: { 
      name: 'GitLab', 
      enabled: false, 
      apiKey: '', 
      baseUrl: 'https://gitlab.com',
      status: 'disconnected'
    },
    jira: { 
      name: 'Jira', 
      enabled: false, 
      apiKey: '', 
      email: '',
      baseUrl: 'https://yourcompany.atlassian.net',
      status: 'disconnected'
    },
    azuredevops: { 
      name: 'Azure DevOps', 
      enabled: false, 
      apiKey: '', 
      organization: '',
      status: 'disconnected'
    },
    asana: { 
      name: 'Asana', 
      enabled: false, 
      apiKey: '',
      status: 'disconnected'
    },
    notion: {
      name: 'Notion',
      enabled: false,
      description: 'Sync databases and pages from Notion',
      icon: 'notion',
      color: 'black',
      baseUrl: '',
      version: '2022-06-28',
      status: 'disconnected'
    }
  });

  const [loading, setLoading] = useState<Record<string, boolean>>({});
  const [jiraForm] = Form.useForm();
  const [gitlabForm] = Form.useForm();
  const [asanaForm] = Form.useForm();
  const [notionForm] = Form.useForm();
  const [azureDevOpsForm] = Form.useForm();
  const [githubForm] = Form.useForm();
  const [hasExistingJiraToken, setHasExistingJiraToken] = useState(false);
  const [hasExistingGitLabToken, setHasExistingGitLabToken] = useState(false);
  const [hasExistingAsanaToken, setHasExistingAsanaToken] = useState(false);
  const [hasExistingNotionToken, setHasExistingNotionToken] = useState(false);
  const [hasExistingAzureDevOpsToken, setHasExistingAzureDevOpsToken] = useState(false);
  const [hasExistingGitHubToken, setHasExistingGitHubToken] = useState(false);
  const [currentJiraToken, setCurrentJiraToken] = useState<string>('');
  const [currentGitLabToken, setCurrentGitLabToken] = useState<string>('');
  const [currentAsanaToken, setCurrentAsanaToken] = useState<string>('');
  const [currentNotionToken, setCurrentNotionToken] = useState<string>('');
  const [currentAzureDevOpsToken, setCurrentAzureDevOpsToken] = useState<string>('');
  const [currentGitHubToken, setCurrentGitHubToken] = useState<string>('');
  const [syncModalVisible, setSyncModalVisible] = useState(false);
  const [activeSyncTool, setActiveSyncTool] = useState<string>('');
  const [syncProgress, setSyncProgress] = useState({
    isRunning: false,
    currentPhase: '',
    completedPhases: [] as string[],
    totalPhases: 5,
    progress: 0,
    results: {} as any,
    errors: [] as string[]
  });

  // Type guard to check if results are comprehensive sync results
  const isComprehensiveSyncResults = (results: any): results is JIRAComprehensiveSyncResults | GitLabComprehensiveSyncResults | AsanaComprehensiveSyncResults | NotionComprehensiveSyncResults | AzureDevOpsComprehensiveSyncResults | GitHubComprehensiveSyncResults => {
    return results && typeof results === 'object' && 
           'phases_completed' in results && 
           'overall_status' in results;
  };

  // Load existing configurations on component mount
  useEffect(() => {
    const loadConfigs = async () => {
      // Set loading state to prevent premature rendering with default values
      setLoading({ 
        jira: true, 
        gitlab: true, 
        asana: true, 
        notion: true, 
        azuredevops: true, 
        github: true 
      });
      // Load JIRA config
      try {
        const jiraResult = await jiraService.getConfig();
        if (jiraResult.success && jiraResult.config) {
          const isEnabled = jiraResult.config?.enabled || false;
          const hasToken = jiraResult.config?.has_token || false;
          
          setHasExistingJiraToken(hasToken);
          
          setTools(prev => ({
            ...prev,
            jira: {
              ...prev.jira,
              enabled: isEnabled,
              baseUrl: jiraResult.config?.base_url || prev.jira.baseUrl,
              email: jiraResult.config?.email || prev.jira.email,
              apiKey: hasToken ? '••••••••••••••••' : '',
              status: isEnabled ? 'connected' : 'disconnected'
            }
          }));
          
          // Update form values
          jiraForm.setFieldsValue({
            baseUrl: jiraResult.config?.base_url,
            email: jiraResult.config?.email,
            apiKey: hasToken ? '••••••••••••••••' : ''
          });
        }
      } catch (error) {
        console.error('Error loading JIRA config:', error);
      }

      // Load GitLab config
      try {
        const gitlabResult = await gitlabService.getConfig();
        if (gitlabResult.success && gitlabResult.config) {
          const isEnabled = gitlabResult.config?.enabled || false;
          const hasToken = gitlabResult.config?.has_token || false;
          
          setHasExistingGitLabToken(hasToken);
          
          setTools(prev => ({
            ...prev,
            gitlab: {
              ...prev.gitlab,
              enabled: isEnabled,
              baseUrl: gitlabResult.config?.base_url || prev.gitlab.baseUrl,
              apiKey: hasToken ? '••••••••••••••••' : '',
              status: isEnabled ? 'connected' : 'disconnected'
            }
          }));
          
          // Update form values
          gitlabForm.setFieldsValue({
            baseUrl: gitlabResult.config?.base_url,
            apiKey: hasToken ? '••••••••••••••••' : ''
          });
        }
      } catch (error) {
        console.error('Error loading GitLab config:', error);
      }

      // Load Asana config
      try {
        const asanaResult = await asanaService.getConfig();
        if (asanaResult.success && asanaResult.config) {
          const isEnabled = asanaResult.config?.enabled || false;
          const hasToken = asanaResult.config?.has_token || false;
          
          setHasExistingAsanaToken(hasToken);
          
          setTools(prev => ({
            ...prev,
            asana: {
              ...prev.asana,
              enabled: isEnabled,
              baseUrl: asanaResult.config?.base_url || '',
              apiKey: hasToken ? '••••••••••••••••' : '',
              status: isEnabled ? 'connected' : 'disconnected'
            }
          }));
          
          // Update form values
          asanaForm.setFieldsValue({
            baseUrl: asanaResult.config?.base_url || '',
            apiKey: hasToken ? '••••••••••••••••' : ''
          });
        }
      } catch (error) {
        console.error('Error loading Asana config:', error);
      }

      // Load Notion config
      try {
        const notionResult = await notionService.getConfig();
        if (notionResult.success && notionResult.config) {
          const isEnabled = notionResult.config?.enabled || false;
          const hasToken = notionResult.config?.has_token || false;
          
          setHasExistingNotionToken(hasToken);
          
          setTools(prev => ({
            ...prev,
            notion: {
              ...prev.notion,
              enabled: isEnabled,
              baseUrl: notionResult.config?.base_url || '',
              apiKey: hasToken ? '••••••••••••••••' : '',
              status: isEnabled ? 'connected' : 'disconnected'
            }
          }));
          
          // Update form values
          notionForm.setFieldsValue({
            baseUrl: notionResult.config?.base_url || '',
            apiKey: hasToken ? '••••••••••••••••' : ''
          });
        }
      } catch (error) {
        console.error('Error loading Notion config:', error);
      }

      // Load Azure DevOps config
      try {
        const azureDevOpsResult = await azureDevOpsService.getConfig();
        if (azureDevOpsResult.success && azureDevOpsResult.config) {
          const isEnabled = azureDevOpsResult.config?.enabled || false;
          const hasToken = azureDevOpsResult.config?.has_token || false;
          
          setHasExistingAzureDevOpsToken(hasToken);
          
          setTools(prev => ({
            ...prev,
            azuredevops: {
              ...prev.azuredevops,
              enabled: isEnabled,
              organization: azureDevOpsResult.config?.organization || prev.azuredevops.organization,
              apiKey: hasToken ? '••••••••••••••••' : '',
              status: isEnabled ? 'connected' : 'disconnected'
            }
          }));
          
          // Update form values
          azureDevOpsForm.setFieldsValue({
            organization: azureDevOpsResult.config?.organization,
            apiKey: hasToken ? '••••••••••••••••' : ''
          });
        }
      } catch (error) {
        console.error('Error loading Azure DevOps config:', error);
      }

      // Load GitHub config - Always check database for current state
      try {
        const githubResult = await githubService.getConfig();
        if (githubResult.success && githubResult.config) {
          const isEnabled = githubResult.config?.enabled || false;
          const hasToken = githubResult.config?.has_token || false;
          
          setHasExistingGitHubToken(hasToken);
          
          setTools(prev => ({
            ...prev,
            github: {
              ...prev.github,
              enabled: isEnabled,
              baseUrl: githubResult.config?.base_url || '',
              apiKey: hasToken ? '••••••••••••••••' : '',
              status: isEnabled && hasToken ? 'connected' : 'disconnected'
            }
          }));
          
          // Update form values only if config exists
          githubForm.setFieldsValue({
            baseUrl: githubResult.config?.base_url || '',
            apiKey: hasToken ? '••••••••••••••••' : ''
          });
        } else {
          // No saved config - ensure GitHub is disabled
          setTools(prev => ({
            ...prev,
            github: {
              ...prev.github,
              enabled: false,
              baseUrl: '',
              organization: '',
              apiKey: '',
              status: 'disconnected'
            }
          }));
          
          setHasExistingGitHubToken(false);
          githubForm.resetFields();
        }
      } catch (error) {
        console.error('Error loading GitHub config:', error);
        // On error, ensure GitHub is disabled
        setTools(prev => ({
          ...prev,
          github: {
            ...prev.github,
            enabled: false,
            status: 'disconnected'
          }
        }));
      }

      // Clear loading state after all configs are loaded
      setLoading({});
    };
    
    loadConfigs();
  }, [jiraForm, gitlabForm, asanaForm, notionForm, azureDevOpsForm, githubForm, setHasExistingJiraToken, setHasExistingGitLabToken, setHasExistingAsanaToken, setHasExistingNotionToken, setHasExistingAzureDevOpsToken, setHasExistingGitHubToken]);

  const handleToolUpdate = async (toolId: string, values: Partial<DevTool>) => {
    if (toolId === 'jira') {
      // Handle JIRA toggle
      if (values.enabled === false) {
        // Disable JIRA integration
        setLoading({ ...loading, [toolId]: true });
        try {
          const result = await jiraService.disableIntegration();
          if (result.success) {
            message.success('JIRA integration disabled successfully');
            setTools({
              ...tools,
              [toolId]: { ...tools[toolId], ...values, status: 'disconnected' }
            });
          } else {
            message.error(result.message || 'Failed to disable JIRA integration');
          }
        } catch (error) {
          message.error('Failed to disable JIRA integration');
        } finally {
          setLoading({ ...loading, [toolId]: false });
        }
        return;
      }
    }

    if (toolId === 'gitlab') {
      // Handle GitLab toggle
      if (values.enabled === false) {
        // Disable GitLab integration
        setLoading({ ...loading, [toolId]: true });
        try {
          const result = await gitlabService.disableIntegration();
          if (result.success) {
            message.success('GitLab integration disabled successfully');
            setTools({
              ...tools,
              [toolId]: { ...tools[toolId], ...values, status: 'disconnected' }
            });
          } else {
            message.error(result.message || 'Failed to disable GitLab integration');
          }
        } catch (error) {
          message.error('Failed to disable GitLab integration');
        } finally {
          setLoading({ ...loading, [toolId]: false });
        }
        return;
      }
    }

    if (toolId === 'asana') {
      // Handle Asana toggle
      if (values.enabled === false) {
        // Disable Asana integration
        setLoading({ ...loading, [toolId]: true });
        try {
          const result = await asanaService.disableIntegration();
          if (result.success) {
            message.success('Asana integration disabled successfully');
            setTools({
              ...tools,
              [toolId]: { ...tools[toolId], ...values, status: 'disconnected' }
            });
          } else {
            message.error(result.message || 'Failed to disable Asana integration');
          }
        } catch (error) {
          message.error('Failed to disable Asana integration');
        } finally {
          setLoading({ ...loading, [toolId]: false });
        }
        return;
      }
    }

    if (toolId === 'notion') {
      // Handle Notion toggle
      if (values.enabled === false) {
        // Disable Notion integration
        setLoading({ ...loading, [toolId]: true });
        try {
          const result = await notionService.disableIntegration();
          if (result.success) {
            message.success('Notion integration disabled successfully');
            setTools({
              ...tools,
              [toolId]: { ...tools[toolId], ...values, status: 'disconnected' }
            });
          } else {
            message.error(result.message || 'Failed to disable Notion integration');
          }
        } catch (error) {
          message.error('Failed to disable Notion integration');
        } finally {
          setLoading({ ...loading, [toolId]: false });
        }
        return;
      }
    }

    if (toolId === 'azuredevops') {
      // Handle Azure DevOps toggle
      if (values.enabled === false) {
        // Disable Azure DevOps integration
        setLoading({ ...loading, [toolId]: true });
        try {
          const result = await azureDevOpsService.disableIntegration();
          if (result.success) {
            message.success('Azure DevOps integration disabled successfully');
            setTools({
              ...tools,
              [toolId]: { ...tools[toolId], ...values, status: 'disconnected' }
            });
          } else {
            message.error(result.message || 'Failed to disable Azure DevOps integration');
          }
        } catch (error) {
          message.error('Failed to disable Azure DevOps integration');
        } finally {
          setLoading({ ...loading, [toolId]: false });
        }
        return;
      }
    }

    if (toolId === 'github') {
      // Handle GitHub toggle
      if (values.enabled === false) {
        // Disable GitHub integration
        setLoading({ ...loading, [toolId]: true });
        try {
          const result = await githubService.disableIntegration();
          if (result.success) {
            message.success('GitHub integration disabled successfully');
            setTools({
              ...tools,
              [toolId]: { ...tools[toolId], ...values, status: 'disconnected' }
            });
          } else {
            message.error(result.message || 'Failed to disable GitHub integration');
          }
        } catch (error) {
          message.error('Failed to disable GitHub integration');
        } finally {
          setLoading({ ...loading, [toolId]: false });
        }
        return;
      }
    }
    
    setTools({
      ...tools,
      [toolId]: { ...tools[toolId], ...values }
    });
  };

  const testConnection = async (toolId: string) => {
    if (toolId === 'jira') {
      const values = await jiraForm.validateFields();
      if (!values.baseUrl || !values.email) {
        message.error('Please fill in Base URL and Email');
        return;
      }

      // Check if we need a new API token
      const needsNewToken = !hasExistingJiraToken || (values.apiKey && values.apiKey !== '••••••••••••••••');
      if (!needsNewToken && !hasExistingJiraToken) {
        message.error('Please enter your JIRA API token');
        return;
      }

      setLoading({ ...loading, [toolId]: true });
      
      try {
        const config: JIRAConfigRequest = {
          base_url: values.baseUrl,
          email: values.email,
          api_token: needsNewToken ? values.apiKey : currentJiraToken
        };
        
        // Store the current token for future use
        if (needsNewToken) {
          setCurrentJiraToken(values.apiKey);
        }
        
        const result = await jiraService.testConnection(config);
        
        if (result.success) {
          message.success(`JIRA connection successful! Welcome ${result.config?.user_name || result.config?.user_email}`);
          setTools({
            ...tools,
            [toolId]: { ...tools[toolId], status: 'connected' }
          });
        } else {
          message.error(result.message || 'JIRA connection failed');
          setTools({
            ...tools,
            [toolId]: { ...tools[toolId], status: 'error' }
          });
        }
      } catch (error) {
        message.error('Failed to test JIRA connection');
        setTools({
          ...tools,
          [toolId]: { ...tools[toolId], status: 'error' }
        });
      } finally {
        setLoading({ ...loading, [toolId]: false });
      }
      return;
    }

    if (toolId === 'gitlab') {
      const values = await gitlabForm.validateFields();
      if (!values.baseUrl) {
        message.error('Please fill in Base URL');
        return;
      }

      // Check if we need a new API token
      const needsNewToken = !hasExistingGitLabToken || (values.apiKey && values.apiKey !== '••••••••••••••••');
      if (!needsNewToken && !hasExistingGitLabToken) {
        message.error('Please enter your GitLab API token');
        return;
      }

      setLoading({ ...loading, [toolId]: true });
      
      try {
        const config: GitLabConfigRequest = {
          base_url: values.baseUrl,
          api_token: needsNewToken ? values.apiKey : currentGitLabToken
        };
        
        // Store the current token for future use
        if (needsNewToken) {
          setCurrentGitLabToken(values.apiKey);
        }
        
        const result = await gitlabService.testConnection(config);
        
        if (result.success) {
          message.success(`GitLab connection successful! Welcome ${result.config?.user_name || result.config?.user_email}`);
          setTools({
            ...tools,
            [toolId]: { ...tools[toolId], status: 'connected' }
          });
        } else {
          message.error(result.message || 'GitLab connection failed');
          setTools({
            ...tools,
            [toolId]: { ...tools[toolId], status: 'error' }
          });
        }
      } catch (error) {
        message.error('Failed to test GitLab connection');
        setTools({
          ...tools,
          [toolId]: { ...tools[toolId], status: 'error' }
        });
      } finally {
        setLoading({ ...loading, [toolId]: false });
      }
      return;
    }

    if (toolId === 'asana') {
      const values = await asanaForm.validateFields();
      if (!values.baseUrl) {
        message.error('Please fill in Base URL');
        return;
      }

      // Check if we need a new API token
      const needsNewToken = !hasExistingAsanaToken || (values.apiKey && values.apiKey !== '••••••••••••••••');
      if (!needsNewToken && !hasExistingAsanaToken) {
        message.error('Please enter your Asana API token');
        return;
      }

      setLoading({ ...loading, [toolId]: true });
      
      try {
        const config: AsanaConfigRequest = {
          base_url: values.baseUrl,
          api_token: needsNewToken ? values.apiKey : currentAsanaToken
        };
        
        // Store the current token for future use
        if (needsNewToken) {
          setCurrentAsanaToken(values.apiKey);
        }
        
        const result = await asanaService.testConnection(config);
        
        if (result.success) {
          message.success(`Asana connection successful! Welcome ${result.config?.user_name || result.config?.user_email}`);
          setTools({
            ...tools,
            [toolId]: { ...tools[toolId], status: 'connected' }
          });
        } else {
          message.error(result.message || 'Asana connection failed');
          setTools({
            ...tools,
            [toolId]: { ...tools[toolId], status: 'error' }
          });
        }
      } catch (error) {
        message.error('Failed to test Asana connection');
        setTools({
          ...tools,
          [toolId]: { ...tools[toolId], status: 'error' }
        });
      } finally {
        setLoading({ ...loading, [toolId]: false });
      }
      return;
    }

    if (toolId === 'notion') {
      const values = await notionForm.validateFields();
      if (!values.baseUrl) {
        message.error('Please fill in Base URL');
        return;
      }

      // Check if we need a new API token
      const needsNewToken = !hasExistingNotionToken || (values.apiKey && values.apiKey !== '••••••••••••••••');
      if (!needsNewToken && !hasExistingNotionToken) {
        message.error('Please enter your Notion API token');
        return;
      }

      setLoading({ ...loading, [toolId]: true });
      
      try {
        const config: NotionConfigRequest = {
          api_token: needsNewToken ? values.apiKey : currentNotionToken
        };
        
        // Store the current token for future use
        if (needsNewToken) {
          setCurrentNotionToken(values.apiKey);
        }
        
        const result = await notionService.testConnection(config);
        
        if (result.success) {
          message.success(`Notion connection successful! Welcome ${result.config?.user_name || 'User'}`);
          setTools({
            ...tools,
            [toolId]: { ...tools[toolId], status: 'connected' }
          });
        } else {
          message.error(result.message || 'Notion connection failed');
          setTools({
            ...tools,
            [toolId]: { ...tools[toolId], status: 'error' }
          });
        }
      } catch (error) {
        message.error('Failed to test Notion connection');
        setTools({
          ...tools,
          [toolId]: { ...tools[toolId], status: 'error' }
        });
      } finally {
        setLoading({ ...loading, [toolId]: false });
      }
      return;
    }

    if (toolId === 'azuredevops') {
      const values = await azureDevOpsForm.validateFields();
      if (!values.organization) {
        message.error('Please fill in Organization');
        return;
      }

      // Check if we need a new API token
      const needsNewToken = !hasExistingAzureDevOpsToken || (values.apiKey && values.apiKey !== '••••••••••••••••');
      if (!needsNewToken && !hasExistingAzureDevOpsToken) {
        message.error('Please enter your Azure DevOps API token');
        return;
      }

      setLoading({ ...loading, [toolId]: true });
      
      try {
        const config: AzureDevOpsConfigRequest = {
          organization: values.organization,
          token: needsNewToken ? values.apiKey : currentAzureDevOpsToken
        };
        
        // Store the current token for future use
        if (needsNewToken) {
          setCurrentAzureDevOpsToken(values.apiKey);
        }
        
        const result = await azureDevOpsService.testConnection(config);
        
        if (result.success) {
          message.success(`Azure DevOps connection successful! Welcome ${result.config?.user_name || result.config?.user_email}`);
          setTools({
            ...tools,
            [toolId]: { ...tools[toolId], status: 'connected' }
          });
        } else {
          message.error(result.message || 'Azure DevOps connection failed');
          setTools({
            ...tools,
            [toolId]: { ...tools[toolId], status: 'error' }
          });
        }
      } catch (error) {
        message.error('Failed to test Azure DevOps connection');
        setTools({
          ...tools,
          [toolId]: { ...tools[toolId], status: 'error' }
        });
      } finally {
        setLoading({ ...loading, [toolId]: false });
      }
      return;
    }

    if (toolId === 'github') {
      const values = await githubForm.validateFields();
      if (!values.baseUrl) {
        message.error('Please fill in Base URL');
        return;
      }

      // Check if we need a new API token
      const needsNewToken = !hasExistingGitHubToken || (values.apiKey && values.apiKey !== '••••••••••••••••');
      if (!needsNewToken && !hasExistingGitHubToken) {
        message.error('Please enter your GitHub API token');
        return;
      }

      setLoading({ ...loading, [toolId]: true });
      
      try {
        const config: GitHubConfigRequest = {
          base_url: values.baseUrl,
          token: needsNewToken ? values.apiKey : currentGitHubToken
        };
        
        // Store the current token for future use
        if (needsNewToken) {
          setCurrentGitHubToken(values.apiKey);
        }
        
        const result = await githubService.testConnection(config);
        
        if (result.success) {
          message.success(`GitHub connection successful! Welcome ${result.config?.user_name || result.config?.login}`);
          setTools({
            ...tools,
            [toolId]: { ...tools[toolId], status: 'connected' }
          });
        } else {
          message.error(result.message || 'GitHub connection failed');
          setTools({
            ...tools,
            [toolId]: { ...tools[toolId], status: 'error' }
          });
        }
      } catch (error) {
        message.error('Failed to test GitHub connection');
        setTools({
          ...tools,
          [toolId]: { ...tools[toolId], status: 'error' }
        });
      } finally {
        setLoading({ ...loading, [toolId]: false });
      }
      return;
    }
    
    // Mock for other tools
    setLoading({ ...loading, [toolId]: true });
    await new Promise(resolve => setTimeout(resolve, 2000));
    const success = Math.random() > 0.3;
    const status = success ? 'connected' : 'error';
    setTools({
      ...tools,
      [toolId]: { ...tools[toolId], status }
    });
    setLoading({ ...loading, [toolId]: false });
  };

  const saveConfiguration = async (toolId: string) => {
    if (toolId === 'jira') {
      try {
        const values = await jiraForm.validateFields();
        if (!values.baseUrl || !values.email) {
          message.error('Please fill in Base URL and Email');
          return;
        }
        
        // Check if we need to use a new token or existing one
        const needsNewToken = !hasExistingJiraToken || (values.apiKey && values.apiKey !== '••••••••••••••••');
        if (!needsNewToken && !hasExistingJiraToken) {
          message.error('Please enter your JIRA API token');
          return;
        }
        
        setLoading({ ...loading, [toolId]: true });
        
        const config: JIRAConfigRequest = {
          base_url: values.baseUrl,
          email: values.email,
          api_token: needsNewToken ? values.apiKey : currentJiraToken
        };
        
        const result = await jiraService.saveConfig(config);
        
        if (result.success) {
          message.success('JIRA configuration saved successfully!');
          setHasExistingJiraToken(true);
          setCurrentJiraToken(config.api_token);
          
          setTools({
            ...tools,
            [toolId]: { 
              ...tools[toolId], 
              status: 'connected',
              enabled: true,
              baseUrl: values.baseUrl,
              email: values.email,
              apiKey: '••••••••••••••••'
            }
          });
          
          // Update form to show masked token
          jiraForm.setFieldValue('apiKey', '••••••••••••••••');
        } else {
          message.error(result.message || 'Failed to save JIRA configuration');
        }
      } catch (error) {
        message.error('Error saving JIRA configuration: ' + (error as any)?.message || 'Unknown error');
      } finally {
        setLoading({ ...loading, [toolId]: false });
      }
      return;
    }

    if (toolId === 'gitlab') {
      try {
        const values = await gitlabForm.validateFields();
        if (!values.baseUrl) {
          message.error('Please fill in Base URL');
          return;
        }
        
        // Check if we need to use a new token or existing one
        const needsNewToken = !hasExistingGitLabToken || (values.apiKey && values.apiKey !== '••••••••••••••••');
        if (!needsNewToken && !hasExistingGitLabToken) {
          message.error('Please enter your GitLab API token');
          return;
        }
        
        setLoading({ ...loading, [toolId]: true });
        
        const config: GitLabConfigRequest = {
          base_url: values.baseUrl,
          api_token: needsNewToken ? values.apiKey : currentGitLabToken
        };
        
        const result = await gitlabService.saveConfig(config);
        
        if (result.success) {
          message.success('GitLab configuration saved successfully!');
          setHasExistingGitLabToken(true);
          setCurrentGitLabToken(config.api_token);
          
          setTools({
            ...tools,
            [toolId]: { 
              ...tools[toolId], 
              status: 'connected',
              enabled: true,
              baseUrl: values.baseUrl,
              apiKey: '••••••••••••••••'
            }
          });
          
          // Update form to show masked token
          gitlabForm.setFieldValue('apiKey', '••••••••••••••••');
        } else {
          message.error(result.message || 'Failed to save GitLab configuration');
        }
      } catch (error) {
        message.error('Error saving GitLab configuration: ' + (error as any)?.message || 'Unknown error');
      } finally {
        setLoading({ ...loading, [toolId]: false });
      }
      return;
    }

    if (toolId === 'asana') {
      try {
        const values = await asanaForm.validateFields();
        if (!values.baseUrl) {
          message.error('Please fill in Base URL');
          return;
        }
        
        // Check if we need to use a new token or existing one
        const needsNewToken = !hasExistingAsanaToken || (values.apiKey && values.apiKey !== '••••••••••••••••');
        if (!needsNewToken && !hasExistingAsanaToken) {
          message.error('Please enter your Asana API token');
          return;
        }
        
        setLoading({ ...loading, [toolId]: true });
        
        const config: AsanaConfigRequest = {
          base_url: values.baseUrl,
          api_token: needsNewToken ? values.apiKey : currentAsanaToken
        };
        
        const result = await asanaService.saveConfig(config);
        
        if (result.success) {
          message.success('Asana configuration saved successfully!');
          setHasExistingAsanaToken(true);
          setCurrentAsanaToken(config.api_token);
          
          setTools({
            ...tools,
            [toolId]: { 
              ...tools[toolId], 
              status: 'connected',
              enabled: true,
              baseUrl: values.baseUrl,
              apiKey: '••••••••••••••••'
            }
          });
          
          // Update form to show masked token
          asanaForm.setFieldValue('apiKey', '••••••••••••••••');
        } else {
          message.error(result.message || 'Failed to save Asana configuration');
        }
      } catch (error) {
        message.error('Error saving Asana configuration: ' + (error as any)?.message || 'Unknown error');
      } finally {
        setLoading({ ...loading, [toolId]: false });
      }
      return;
    }

    if (toolId === 'notion') {
      try {
        const values = await notionForm.validateFields();
        if (!values.baseUrl) {
          message.error('Please fill in Base URL');
          return;
        }
        
        // Check if we need to use a new token or existing one
        const needsNewToken = !hasExistingNotionToken || (values.apiKey && values.apiKey !== '••••••••••••••••');
        if (!needsNewToken && !hasExistingNotionToken) {
          message.error('Please enter your Notion API token');
          return;
        }
        
        setLoading({ ...loading, [toolId]: true });
        
        const config: NotionConfigRequest = {
          api_token: needsNewToken ? values.apiKey : currentNotionToken
        };
        
        const result = await notionService.saveConfig(config);
        
        if (result.success) {
          message.success('Notion configuration saved successfully!');
          setHasExistingNotionToken(true);
          setCurrentNotionToken(config.api_token);
          
          setTools({
            ...tools,
            [toolId]: { 
              ...tools[toolId], 
              status: 'connected',
              enabled: true,
              baseUrl: values.baseUrl,
              apiKey: '••••••••••••••••'
            }
          });
          
          // Update form to show masked token
          notionForm.setFieldValue('apiKey', '••••••••••••••••');
        } else {
          message.error(result.message || 'Failed to save Notion configuration');
        }
      } catch (error) {
        message.error('Error saving Notion configuration: ' + (error as any)?.message || 'Unknown error');
      } finally {
        setLoading({ ...loading, [toolId]: false });
      }
      return;
    }

    if (toolId === 'azuredevops') {
      try {
        const values = await azureDevOpsForm.validateFields();
        if (!values.organization) {
          message.error('Please fill in Organization');
          return;
        }
        
        // Check if we need to use a new token or existing one
        const needsNewToken = !hasExistingAzureDevOpsToken || (values.apiKey && values.apiKey !== '••••••••••••••••');
        if (!needsNewToken && !hasExistingAzureDevOpsToken) {
          message.error('Please enter your Azure DevOps API token');
          return;
        }
        
        setLoading({ ...loading, [toolId]: true });
        
        const config: AzureDevOpsConfigRequest = {
          organization: values.organization,
          token: needsNewToken ? values.apiKey : currentAzureDevOpsToken
        };
        
        const result = await azureDevOpsService.saveConfig(config);
        
        if (result.success) {
          message.success('Azure DevOps configuration saved successfully!');
          setHasExistingAzureDevOpsToken(true);
          setCurrentAzureDevOpsToken(config.token);
          
          setTools({
            ...tools,
            [toolId]: { 
              ...tools[toolId], 
              status: 'connected',
              enabled: true,
              baseUrl: values.baseUrl,
              apiKey: '••••••••••••••••'
            }
          });
          
          // Update form to show masked token
          azureDevOpsForm.setFieldValue('apiKey', '••••••••••••••••');
        } else {
          message.error(result.message || 'Failed to save Azure DevOps configuration');
        }
      } catch (error) {
        message.error('Error saving Azure DevOps configuration: ' + (error as any)?.message || 'Unknown error');
      } finally {
        setLoading({ ...loading, [toolId]: false });
      }
      return;
    }

    if (toolId === 'github') {
      try {
        const values = await githubForm.validateFields();
        if (!values.baseUrl) {
          message.error('Please fill in Base URL');
          return;
        }
        
        // Check if we need to use a new token or existing one
        const needsNewToken = !hasExistingGitHubToken || (values.apiKey && values.apiKey !== '••••••••••••••••');
        if (!needsNewToken && !hasExistingGitHubToken) {
          message.error('Please enter your GitHub API token');
          return;
        }
        
        setLoading({ ...loading, [toolId]: true });
        
        const config: GitHubConfigRequest = {
          base_url: values.baseUrl,
          token: needsNewToken ? values.apiKey : currentGitHubToken
        };
        
        const result = await githubService.saveConfig(config);
        
        if (result.success) {
          message.success('GitHub configuration saved successfully!');
          setHasExistingGitHubToken(true);
          setCurrentGitHubToken(config.token);
          
          setTools({
            ...tools,
            [toolId]: { 
              ...tools[toolId], 
              status: 'connected',
              enabled: true,
              baseUrl: values.baseUrl,
              apiKey: '••••••••••••••••'
            }
          });
          
          // Update form to show masked token
          githubForm.setFieldValue('apiKey', '••••••••••••••••');
        } else {
          message.error(result.message || 'Failed to save GitHub configuration');
        }
      } catch (error) {
        message.error('Error saving GitHub configuration: ' + (error as any)?.message || 'Unknown error');
      } finally {
        setLoading({ ...loading, [toolId]: false });
      }
      return;
    }
    
    message.info('Configuration saved for ' + tools[toolId].name);
  };

  const handleSyncStart = async (toolId: string = 'jira') => {
    setSyncModalVisible(true);
    setActiveSyncTool(toolId);
    
    // Initialize progress state with different total phases based on tool
    const totalPhases = toolId === 'jira' ? 5 : toolId === 'asana' ? 4 : toolId === 'notion' ? 2 : toolId === 'azuredevops' ? 4 : toolId === 'github' ? 4 : 3; // JIRA: 5, Asana: 4, Notion: 2, Azure DevOps: 4, GitHub: 4, GitLab: 3
    setSyncProgress({
      isRunning: true,
      currentPhase: 'Starting sync...',
      completedPhases: [],
      totalPhases,
      progress: 0,
      results: {},
      errors: []
    });

    try {
      const result = toolId === 'gitlab' ? await gitlabService.syncAll() : 
                     toolId === 'asana' ? await asanaService.syncAll() : 
                     toolId === 'notion' ? await notionService.syncAll() : 
                     toolId === 'azuredevops' ? await azureDevOpsService.syncAll() : 
                     toolId === 'github' ? await githubService.syncAll() : 
                     await jiraService.syncAll();
      
      if (result.success && result.results) {
        if (isComprehensiveSyncResults(result.results)) {
          const completedPhases = result.results.phases_completed || [];
          const progress = (completedPhases.length / totalPhases) * 100;
          
          setSyncProgress({
            isRunning: false,
            currentPhase: `Sync ${result.results.overall_status || 'completed'}`,
            completedPhases,
            totalPhases,
            progress,
            results: result.results,
            errors: result.results.phases_failed || []
          });
          
          const phases = result.results.phases_completed || [];
          const status = result.results.overall_status;
          const toolName = toolId === 'gitlab' ? 'GitLab' : toolId === 'asana' ? 'Asana' : toolId === 'notion' ? 'Notion' : toolId === 'azuredevops' ? 'Azure DevOps' : toolId === 'github' ? 'GitHub' : 'JIRA';
          
          if (phases.length > 0) {
            const failed = result.results.phases_failed || [];
            if (status === 'completed') {
              message.success(`${toolName} sync completed successfully! Synced: ${phases.join(', ')}`);
            } else if (status === 'partial_success') {
              message.warning(`${toolName} sync partially completed. Success: ${phases.join(', ')}. Failed: ${failed.join(', ')}`);
            } else {
              message.info(`${toolName} sync completed with unknown status: ${status}`);
            }
          }
        } else {
          // Handle legacy sync results format
          setSyncProgress({
            isRunning: false,
            currentPhase: 'Sync completed',
            completedPhases: ['projects', 'issues'],
            totalPhases: 2,
            progress: 100,
            results: result.results || {},
            errors: []
          });
          message.success('JIRA sync completed successfully!');
        }
      } else {
        setSyncProgress(prev => ({
          ...prev,
          isRunning: false,
          currentPhase: 'Sync failed',
          errors: [result.message || 'Unknown error']
        }));
        message.error(`Failed to sync ${toolId === 'gitlab' ? 'GitLab' : toolId === 'asana' ? 'Asana' : toolId === 'notion' ? 'Notion' : toolId === 'azuredevops' ? 'Azure DevOps' : toolId === 'github' ? 'GitHub' : 'JIRA'} information`);
      }
    } catch (error: any) {
      setSyncProgress(prev => ({
        ...prev,
        isRunning: false,
        currentPhase: 'Sync failed',
        errors: [error.message || 'Network error']
      }));
      message.error(`Failed to sync ${toolId === 'gitlab' ? 'GitLab' : toolId === 'asana' ? 'Asana' : toolId === 'notion' ? 'Notion' : toolId === 'azuredevops' ? 'Azure DevOps' : toolId === 'github' ? 'GitHub' : 'JIRA'} information`);
    }
  };

  const closeSyncModal = () => {
    setSyncModalVisible(false);
    setSyncProgress({
      isRunning: false,
      currentPhase: '',
      completedPhases: [],
      totalPhases: 5,
      progress: 0,
      results: {},
      errors: []
    });
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'connected': return 'success';
      case 'error': return 'error';
      default: return 'default';
    }
  };

  const getToolIcon = (toolId: string) => {
    const icons = {
      github: <GithubOutlined />,
      gitlab: <BranchesOutlined />,
      jira: <BugOutlined />,
      azuredevops: <BranchesOutlined />,
      asana: <CalendarOutlined />,
      notion: <BookOutlined />
    };
    return icons[toolId as keyof typeof icons] || <SettingOutlined />;
  };

  return (
    <div style={{ padding: '24px' }}>
      <div style={{ marginBottom: '24px' }}>
        <Title level={2}>
          <BranchesOutlined /> Development Tools Integration
        </Title>
        <Text type="secondary">
          Connect with your development and project management tools to sync test cases and requirements
        </Text>
      </div>

      <Alert
        message="Integration Benefits"
        description="Connect your dev tools to automatically sync user stories, track test coverage, and link test cases to development tickets."
        type="info"
        showIcon
        style={{ marginBottom: '24px' }}
      />

      <Row gutter={[24, 24]} justify="start">
        {Object.entries(tools).map(([toolId, tool]) => (
          <Col xs={24} sm={24} md={12} lg={12} xl={12} key={toolId}>
            <Card 
              style={{
                height: '100%',
                borderRadius: '8px',
                boxShadow: '0 2px 8px rgba(0,0,0,0.06)',
                border: '1px solid #f0f0f0'
              }}
              size="small"
              title={
                <div style={{
                  display: 'flex',
                  justifyContent: 'space-between',
                  alignItems: 'center',
                  padding: '4px 0'
                }}>
                  <Space size={8}>
                    <span style={{ fontSize: '16px' }}>{getToolIcon(toolId)}</span>
                    <span style={{ fontSize: '14px', fontWeight: '600' }}>{tool.name}</span>
                    <Tag 
                      color={getStatusColor(tool.status)}
                      style={{ fontSize: '10px', padding: '0 6px' }}
                    >
                      {tool.status.toUpperCase()}
                    </Tag>
                  </Space>
                  <Switch
                    size="small"
                    checked={tool.enabled}
                    onChange={(enabled) => handleToolUpdate(toolId, { enabled })}
                    loading={loading[toolId]}
                  />
                </div>
              }
              bodyStyle={{ padding: '16px', fontSize: '12px' }}
            >
            {tool.enabled && (
              <>
                {toolId === 'jira' ? (
                  <div style={{ display: 'flex', flexDirection: 'column', height: '100%' }}>
                    {/* Minimal Status Indicator */}
                    {tool.status === 'connected' && (
                      <div style={{ 
                        padding: '4px 8px', 
                        backgroundColor: '#f6ffed', 
                        border: '1px solid #b7eb8f', 
                        borderRadius: '4px', 
                        marginBottom: '8px',
                        fontSize: '12px',
                        color: '#52c41a',
                        display: 'flex',
                        alignItems: 'center',
                        gap: '4px'
                      }}>
                        ✓ Connected
                      </div>
                    )}
                    {tool.status === 'error' && (
                      <div style={{ 
                        padding: '4px 8px', 
                        backgroundColor: '#fff2f0', 
                        border: '1px solid #ffccc7', 
                        borderRadius: '4px', 
                        marginBottom: '8px',
                        fontSize: '12px',
                        color: '#ff4d4f',
                        display: 'flex',
                        alignItems: 'center',
                        gap: '4px'
                      }}>
                        ✗ Error
                      </div>
                    )}
                    
                    <Form form={jiraForm} layout="vertical" style={{ flex: 1 }}>
                      <Form.Item 
                        label={<span style={{fontSize: '14px', fontWeight: '500'}}>Base URL</span>}
                        name="baseUrl"
                        rules={[{ required: true, message: 'Please enter your Jira base URL' }]}
                        style={{ marginBottom: '16px' }}
                      >
                        <Input
                          placeholder="https://yourcompany.atlassian.net"
                        />
                      </Form.Item>
                      
                      <Form.Item 
                        label={<span style={{fontSize: '14px', fontWeight: '500'}}>Email</span>}
                        name="email"
                        rules={[{ required: true, type: 'email', message: 'Please enter a valid email' }]}
                        style={{ marginBottom: '16px' }}
                      >
                        <Input
                          placeholder="your-email@company.com"
                        />
                      </Form.Item>
                      
                      <Form.Item 
                        label={<span style={{fontSize: '14px', fontWeight: '500'}}>API Token</span>}
                        name="apiKey"
                        rules={[{ required: true, message: 'Please enter your Jira API token' }]}
                        help={<span style={{fontSize: '12px'}}>{hasExistingJiraToken ? "Leave unchanged to use existing token, or enter new token to update" : "Enter your Jira API token"}</span>}
                        style={{ marginBottom: '16px' }}
                      >
                        <Input.Password
                          placeholder={hasExistingJiraToken ? "Enter new token to update existing" : "Enter Jira API token"}
                        />
                      </Form.Item>
                    </Form>
                      
                    <div style={{ 
                      marginTop: 'auto', 
                      paddingTop: '16px',
                      borderTop: '1px solid #f0f0f0',
                      display: 'flex', 
                      flexDirection: 'column', 
                      gap: '10px'
                    }}>
                      <div style={{ display: 'flex', gap: '10px' }}>
                        <Button 
                          type="primary" 
                          loading={loading[toolId]}
                          onClick={() => testConnection(toolId)}
                          style={{ flex: 1, fontSize: '13px' }}
                        >
                          Test Connection
                        </Button>
                        <Button
                          loading={loading[toolId]}
                          onClick={() => saveConfiguration(toolId)}
                          disabled={tool.status !== 'connected'}
                          style={{ flex: 1, fontSize: '13px' }}
                        >
                          Save Config
                        </Button>
                      </div>
                      {tool.status === 'connected' && tool.enabled && (
                        <Button
                          icon={<SyncOutlined />}
                          onClick={() => handleSyncStart('jira')}
                          block
                          style={{ 
                            backgroundColor: '#f6ffed', 
                            borderColor: '#b7eb8f',
                            color: '#52c41a',
                            fontSize: '13px'
                          }}
                        >
                          Sync Information
                        </Button>
                      )}
                    </div>
                  </div>
                ) : toolId === 'gitlab' ? (
                  <div style={{ display: 'flex', flexDirection: 'column', height: '100%' }}>
                    {/* Minimal Status Indicator */}
                    {tool.status === 'connected' && (
                      <div style={{ 
                        padding: '4px 8px', 
                        backgroundColor: '#f6ffed', 
                        border: '1px solid #b7eb8f', 
                        borderRadius: '4px', 
                        marginBottom: '8px',
                        fontSize: '12px',
                        color: '#52c41a',
                        display: 'flex',
                        alignItems: 'center',
                        gap: '4px'
                      }}>
                        ✓ Connected
                      </div>
                    )}
                    {tool.status === 'error' && (
                      <div style={{ 
                        padding: '4px 8px', 
                        backgroundColor: '#fff2f0', 
                        border: '1px solid #ffccc7', 
                        borderRadius: '4px', 
                        marginBottom: '8px',
                        fontSize: '12px',
                        color: '#ff4d4f',
                        display: 'flex',
                        alignItems: 'center',
                        gap: '4px'
                      }}>
                        ✗ Error
                      </div>
                    )}
                    
                    <Form form={gitlabForm} layout="vertical" style={{ flex: 1 }}>
                      <Form.Item 
                        label={<span style={{fontSize: '14px', fontWeight: '500'}}>Base URL</span>}
                        name="baseUrl"
                        rules={[{ required: true, message: 'Please enter your GitLab base URL' }]}
                        style={{ marginBottom: '16px' }}
                      >
                        <Input
                          placeholder="https://gitlab.com"
                        />
                      </Form.Item>
                      
                      <Form.Item 
                        label={<span style={{fontSize: '14px', fontWeight: '500'}}>API Token</span>}
                        name="apiKey"
                        rules={[{ required: true, message: 'Please enter your GitLab API token' }]}
                        help={<span style={{fontSize: '12px'}}>{hasExistingGitLabToken ? "Leave unchanged to use existing token, or enter new token to update" : "Enter your GitLab API token"}</span>}
                        style={{ marginBottom: '16px' }}
                      >
                        <Input.Password
                          placeholder={hasExistingGitLabToken ? "Enter new token to update existing" : "Enter GitLab API token"}
                        />
                      </Form.Item>
                    </Form>
                      
                    <div style={{ 
                      marginTop: 'auto', 
                      paddingTop: '16px',
                      borderTop: '1px solid #f0f0f0',
                      display: 'flex', 
                      flexDirection: 'column', 
                      gap: '10px'
                    }}>
                      <div style={{ display: 'flex', gap: '10px' }}>
                        <Button 
                          type="primary" 
                          loading={loading[toolId]}
                          onClick={() => testConnection(toolId)}
                          style={{ flex: 1, fontSize: '13px' }}
                        >
                          Test Connection
                        </Button>
                        <Button
                          loading={loading[toolId]}
                          onClick={() => saveConfiguration(toolId)}
                          disabled={tool.status !== 'connected'}
                          style={{ flex: 1, fontSize: '13px' }}
                        >
                          Save Config
                        </Button>
                      </div>
                      {tool.status === 'connected' && tool.enabled && (
                        <Button
                          icon={<SyncOutlined />}
                          onClick={() => handleSyncStart('gitlab')}
                          block
                          style={{ 
                            backgroundColor: '#f6ffed', 
                            borderColor: '#b7eb8f',
                            color: '#52c41a',
                            fontSize: '13px'
                          }}
                        >
                          Sync Information
                        </Button>
                      )}
                    </div>
                  </div>
                ) : toolId === 'asana' ? (
                  <div style={{ display: 'flex', flexDirection: 'column', height: '100%' }}>
                    {/* Minimal Status Indicator */}
                    {tool.status === 'connected' && (
                      <div style={{ 
                        padding: '4px 8px', 
                        backgroundColor: '#f6ffed', 
                        border: '1px solid #b7eb8f', 
                        borderRadius: '4px', 
                        marginBottom: '8px',
                        fontSize: '12px',
                        color: '#52c41a',
                        display: 'flex',
                        alignItems: 'center',
                        gap: '4px'
                      }}>
                        ✓ Connected
                      </div>
                    )}
                    {tool.status === 'error' && (
                      <div style={{ 
                        padding: '4px 8px', 
                        backgroundColor: '#fff2f0', 
                        border: '1px solid #ffccc7', 
                        borderRadius: '4px', 
                        marginBottom: '8px',
                        fontSize: '12px',
                        color: '#ff4d4f',
                        display: 'flex',
                        alignItems: 'center',
                        gap: '4px'
                      }}>
                        ✗ Error
                      </div>
                    )}
                    
                    <Form form={asanaForm} layout="vertical" style={{ flex: 1 }}>
                      <Form.Item 
                        label={<span style={{fontSize: '14px', fontWeight: '500'}}>Base URL</span>}
                        name="baseUrl"
                        rules={[{ required: true, message: 'Please enter your Asana base URL' }]}
                        style={{ marginBottom: '16px' }}
                      >
                        <Input
                          placeholder="https://app.asana.com"
                        />
                      </Form.Item>
                      
                      <Form.Item 
                        label={<span style={{fontSize: '14px', fontWeight: '500'}}>API Token</span>}
                        name="apiKey"
                        rules={[{ required: true, message: 'Please enter your Asana API token' }]}
                        help={<span style={{fontSize: '12px'}}>{hasExistingAsanaToken ? "Leave unchanged to use existing token, or enter new token to update" : "Enter your Asana API token"}</span>}
                        style={{ marginBottom: '16px' }}
                      >
                        <Input.Password
                          placeholder={hasExistingAsanaToken ? "Enter new token to update existing" : "Enter Asana API token"}
                        />
                      </Form.Item>
                    </Form>
                      
                    <div style={{ 
                      marginTop: 'auto', 
                      paddingTop: '16px',
                      borderTop: '1px solid #f0f0f0',
                      display: 'flex', 
                      flexDirection: 'column', 
                      gap: '10px'
                    }}>
                      <div style={{ display: 'flex', gap: '10px' }}>
                        <Button 
                          type="primary" 
                          loading={loading[toolId]}
                          onClick={() => testConnection(toolId)}
                          style={{ flex: 1, fontSize: '13px' }}
                        >
                          Test Connection
                        </Button>
                        <Button
                          loading={loading[toolId]}
                          onClick={() => saveConfiguration(toolId)}
                          disabled={tool.status !== 'connected'}
                          style={{ flex: 1, fontSize: '13px' }}
                        >
                          Save Config
                        </Button>
                      </div>
                      {tool.status === 'connected' && tool.enabled && (
                        <Button
                          icon={<SyncOutlined />}
                          onClick={() => handleSyncStart('asana')}
                          block
                          style={{ 
                            backgroundColor: '#f6ffed', 
                            borderColor: '#b7eb8f',
                            color: '#52c41a',
                            fontSize: '13px'
                          }}
                        >
                          Sync Information
                        </Button>
                      )}
                    </div>
                  </div>
                ) : toolId === 'notion' ? (
                  <div style={{ display: 'flex', flexDirection: 'column', height: '100%' }}>
                    {/* Minimal Status Indicator */}
                    {tool.status === 'connected' && (
                      <div style={{ 
                        padding: '4px 8px', 
                        backgroundColor: '#f6ffed', 
                        border: '1px solid #b7eb8f', 
                        borderRadius: '4px', 
                        marginBottom: '8px',
                        fontSize: '12px',
                        color: '#52c41a',
                        display: 'flex',
                        alignItems: 'center',
                        gap: '4px'
                      }}>
                        ✓ Connected
                      </div>
                    )}
                    {tool.status === 'error' && (
                      <div style={{ 
                        padding: '4px 8px', 
                        backgroundColor: '#fff2f0', 
                        border: '1px solid #ffccc7', 
                        borderRadius: '4px', 
                        marginBottom: '8px',
                        fontSize: '12px',
                        color: '#ff4d4f',
                        display: 'flex',
                        alignItems: 'center',
                        gap: '4px'
                      }}>
                        ✗ Error
                      </div>
                    )}
                    
                    <Form form={notionForm} layout="vertical" style={{ flex: 1 }}>
                      <Form.Item 
                        label={<span style={{fontSize: '14px', fontWeight: '500'}}>Base URL</span>}
                        name="baseUrl"
                        rules={[{ required: true, message: 'Please enter your Notion base URL' }]}
                        style={{ marginBottom: '16px' }}
                      >
                        <Input
                          placeholder="https://api.notion.com"
                        />
                      </Form.Item>
                      
                      <Form.Item label={<span style={{fontSize: '14px', fontWeight: '500'}}>Notion Version</span>} style={{ marginBottom: '16px' }}>
                        <Input
                          value="2022-06-28"
                          disabled={true}
                          style={{ backgroundColor: '#f5f5f5', fontSize: '13px' }}
                        />
                      </Form.Item>
                      
                      <Form.Item 
                        label={<span style={{fontSize: '14px', fontWeight: '500'}}>API Token</span>}
                        name="apiKey"
                        rules={[{ required: true, message: 'Please enter your Notion API token' }]}
                        help={<span style={{fontSize: '12px'}}>{hasExistingNotionToken ? "Leave unchanged to use existing token, or enter new token to update" : "Enter your Notion API token"}</span>}
                        style={{ marginBottom: '16px' }}
                      >
                        <Input.Password
                          placeholder={hasExistingNotionToken ? "Enter new token to update existing" : "Enter Notion API token"}
                        />
                      </Form.Item>
                    </Form>
                      
                    <div style={{ 
                      marginTop: 'auto', 
                      paddingTop: '16px',
                      borderTop: '1px solid #f0f0f0',
                      display: 'flex', 
                      flexDirection: 'column', 
                      gap: '10px'
                    }}>
                      <div style={{ display: 'flex', gap: '10px' }}>
                        <Button 
                          type="primary" 
                          loading={loading[toolId]}
                          onClick={() => testConnection(toolId)}
                          style={{ flex: 1, fontSize: '13px' }}
                        >
                          Test Connection
                        </Button>
                        <Button
                          loading={loading[toolId]}
                          onClick={() => saveConfiguration(toolId)}
                          disabled={tool.status !== 'connected'}
                          style={{ flex: 1, fontSize: '13px' }}
                        >
                          Save Config
                        </Button>
                      </div>
                      {tool.status === 'connected' && tool.enabled && (
                        <Button
                          icon={<SyncOutlined />}
                          onClick={() => handleSyncStart('notion')}
                          block
                          style={{ 
                            backgroundColor: '#f6ffed', 
                            borderColor: '#b7eb8f',
                            color: '#52c41a',
                            fontSize: '13px'
                          }}
                        >
                          Sync Information
                        </Button>
                      )}
                    </div>
                  </div>
                ) : toolId === 'azuredevops' ? (
                  <div style={{ display: 'flex', flexDirection: 'column', height: '100%' }}>
                    {/* Minimal Status Indicator */}
                    {tool.status === 'connected' && (
                      <div style={{ 
                        padding: '4px 8px', 
                        backgroundColor: '#f6ffed', 
                        border: '1px solid #b7eb8f', 
                        borderRadius: '4px', 
                        marginBottom: '8px',
                        fontSize: '12px',
                        color: '#52c41a',
                        display: 'flex',
                        alignItems: 'center',
                        gap: '4px'
                      }}>
                        ✓ Connected
                      </div>
                    )}
                    {tool.status === 'error' && (
                      <div style={{ 
                        padding: '4px 8px', 
                        backgroundColor: '#fff2f0', 
                        border: '1px solid #ffccc7', 
                        borderRadius: '4px', 
                        marginBottom: '8px',
                        fontSize: '12px',
                        color: '#ff4d4f',
                        display: 'flex',
                        alignItems: 'center',
                        gap: '4px'
                      }}>
                        ✗ Error
                      </div>
                    )}
                    
                    <Form form={azureDevOpsForm} layout="vertical" style={{ flex: 1 }}>
                      <Form.Item 
                        label={<span style={{fontSize: '14px', fontWeight: '500'}}>Organization</span>}
                        name="organization"
                        rules={[{ required: true, message: 'Please enter your Azure DevOps organization' }]}
                        style={{ marginBottom: '16px' }}
                      >
                        <Input
                          placeholder="yourcompany"
                        />
                      </Form.Item>
                      
                      <Form.Item 
                        label={<span style={{fontSize: '14px', fontWeight: '500'}}>API Token</span>}
                        name="apiKey"
                        rules={[{ required: true, message: 'Please enter your Azure DevOps token' }]}
                        help={<span style={{fontSize: '12px'}}>{hasExistingAzureDevOpsToken ? "Leave unchanged to use existing token, or enter new token to update" : "Enter your Azure DevOps Personal Access Token"}</span>}
                        style={{ marginBottom: '16px' }}
                      >
                        <Input.Password
                          placeholder={hasExistingAzureDevOpsToken ? "Enter new token to update existing" : "Enter Azure DevOps PAT"}
                        />
                      </Form.Item>
                    </Form>
                      
                    <div style={{ 
                      marginTop: 'auto', 
                      paddingTop: '16px',
                      borderTop: '1px solid #f0f0f0',
                      display: 'flex', 
                      flexDirection: 'column', 
                      gap: '10px'
                    }}>
                      <div style={{ display: 'flex', gap: '10px' }}>
                        <Button 
                          type="primary" 
                          loading={loading[toolId]}
                          onClick={() => testConnection(toolId)}
                          style={{ flex: 1, fontSize: '13px' }}
                        >
                          Test Connection
                        </Button>
                        <Button
                          loading={loading[toolId]}
                          onClick={() => saveConfiguration(toolId)}
                          disabled={tool.status !== 'connected'}
                          style={{ flex: 1, fontSize: '13px' }}
                        >
                          Save Config
                        </Button>
                      </div>
                      {tool.status === 'connected' && tool.enabled && (
                        <Button
                          icon={<SyncOutlined />}
                          onClick={() => handleSyncStart('azuredevops')}
                          block
                          style={{ 
                            backgroundColor: '#f6ffed', 
                            borderColor: '#b7eb8f',
                            color: '#52c41a',
                            fontSize: '13px'
                          }}
                        >
                          Sync Information
                        </Button>
                      )}
                    </div>
                  </div>
                ) : toolId === 'github' ? (
                  <div style={{ display: 'flex', flexDirection: 'column', height: '100%' }}>
                    {/* Minimal Status Indicator */}
                    {tool.status === 'connected' && (
                      <div style={{ 
                        padding: '4px 8px', 
                        backgroundColor: '#f6ffed', 
                        border: '1px solid #b7eb8f', 
                        borderRadius: '4px', 
                        marginBottom: '8px',
                        fontSize: '12px',
                        color: '#52c41a',
                        display: 'flex',
                        alignItems: 'center',
                        gap: '4px'
                      }}>
                        ✓ Connected
                      </div>
                    )}
                    {tool.status === 'error' && (
                      <div style={{ 
                        padding: '4px 8px', 
                        backgroundColor: '#fff2f0', 
                        border: '1px solid #ffccc7', 
                        borderRadius: '4px', 
                        marginBottom: '8px',
                        fontSize: '12px',
                        color: '#ff4d4f',
                        display: 'flex',
                        alignItems: 'center',
                        gap: '4px'
                      }}>
                        ✗ Error
                      </div>
                    )}
                    
                    <Form form={githubForm} layout="vertical" style={{ flex: 1 }}>
                      <Form.Item 
                        label={<span style={{fontSize: '14px', fontWeight: '500'}}>Base URL</span>}
                        name="baseUrl"
                        rules={[{ required: true, message: 'Please enter your GitHub base URL' }]}
                        style={{ marginBottom: '16px' }}
                      >
                        <Input
                          placeholder="https://api.github.com"
                        />
                      </Form.Item>
                      
                      <Form.Item 
                        label={<span style={{fontSize: '14px', fontWeight: '500'}}>API Token</span>}
                        name="apiKey"
                        rules={[{ required: true, message: 'Please enter your GitHub token' }]}
                        help={<span style={{fontSize: '12px'}}>{hasExistingGitHubToken ? "Leave unchanged to use existing token, or enter new token to update" : "Enter your GitHub Personal Access Token"}</span>}
                        style={{ marginBottom: '16px' }}
                      >
                        <Input.Password
                          placeholder={hasExistingGitHubToken ? "Enter new token to update existing" : "Enter GitHub Token"}
                        />
                      </Form.Item>
                    </Form>
                      
                    <div style={{ 
                      marginTop: 'auto', 
                      paddingTop: '16px',
                      borderTop: '1px solid #f0f0f0',
                      display: 'flex', 
                      flexDirection: 'column', 
                      gap: '10px'
                    }}>
                      <div style={{ display: 'flex', gap: '10px' }}>
                        <Button 
                          type="primary" 
                          loading={loading[toolId]}
                          onClick={() => testConnection(toolId)}
                          style={{ flex: 1, fontSize: '13px' }}
                        >
                          Test Connection
                        </Button>
                        <Button
                          loading={loading[toolId]}
                          onClick={() => saveConfiguration(toolId)}
                          disabled={tool.status !== 'connected'}
                          style={{ flex: 1, fontSize: '13px' }}
                        >
                          Save Config
                        </Button>
                      </div>
                      {tool.status === 'connected' && tool.enabled && (
                        <Button
                          icon={<SyncOutlined />}
                          onClick={() => handleSyncStart('github')}
                          block
                          style={{ 
                            backgroundColor: '#f6ffed', 
                            borderColor: '#b7eb8f',
                            color: '#52c41a',
                            fontSize: '13px'
                          }}
                        >
                          Sync Information
                        </Button>
                      )}
                    </div>
                  </div>
                ) : (
                  <div style={{ display: 'flex', flexDirection: 'column', height: '100%' }}>
                    {/* Minimal Status Indicator */}
                    {tool.status === 'connected' && (
                      <div style={{ 
                        padding: '4px 8px', 
                        backgroundColor: '#f6ffed', 
                        border: '1px solid #b7eb8f', 
                        borderRadius: '4px', 
                        marginBottom: '8px',
                        fontSize: '12px',
                        color: '#52c41a',
                        display: 'flex',
                        alignItems: 'center',
                        gap: '4px'
                      }}>
                        ✓ Connected
                      </div>
                    )}
                    {tool.status === 'error' && (
                      <div style={{ 
                        padding: '4px 8px', 
                        backgroundColor: '#fff2f0', 
                        border: '1px solid #ffccc7', 
                        borderRadius: '4px', 
                        marginBottom: '8px',
                        fontSize: '12px',
                        color: '#ff4d4f',
                        display: 'flex',
                        alignItems: 'center',
                        gap: '4px'
                      }}>
                        ✗ Error
                      </div>
                    )}
                    
                    <Form layout="vertical" style={{ flex: 1 }}>
                      {tool.baseUrl !== undefined && (
                        <Form.Item 
                          label={<span style={{fontSize: '14px', fontWeight: '500'}}>Base URL</span>} 
                          required 
                          style={{ marginBottom: '16px' }}
                        >
                          <Input
                            placeholder="Enter base URL"
                            value={tool.baseUrl}
                            onChange={(e) => handleToolUpdate(toolId, { baseUrl: e.target.value })}
                          />
                        </Form.Item>
                      )}
                      
                      {tool.organization !== undefined && (
                        <Form.Item 
                          label={<span style={{fontSize: '14px', fontWeight: '500'}}>Organization/Workspace</span>} 
                          required 
                          style={{ marginBottom: '16px' }}
                        >
                          <Input
                            placeholder="Enter organization name"
                            value={tool.organization}
                            onChange={(e) => handleToolUpdate(toolId, { organization: e.target.value })}
                          />
                        </Form.Item>
                      )}
                      
                      <Form.Item 
                        label={<span style={{fontSize: '14px', fontWeight: '500'}}>API Token</span>} 
                        required 
                        help={<span style={{fontSize: '12px'}}>Enter your API token for this integration</span>}
                        style={{ marginBottom: '16px' }}
                      >
                        <Input.Password
                          placeholder="Enter API token"
                          value={tool.apiKey}
                          onChange={(e) => handleToolUpdate(toolId, { apiKey: e.target.value })}
                        />
                      </Form.Item>
                    </Form>
                    
                    <div style={{ 
                      marginTop: 'auto', 
                      paddingTop: '16px',
                      borderTop: '1px solid #f0f0f0',
                      display: 'flex', 
                      flexDirection: 'column', 
                      gap: '10px'
                    }}>
                      <div style={{ display: 'flex', gap: '10px' }}>
                        <Button 
                          type="primary" 
                          loading={loading[toolId]}
                          onClick={() => testConnection(toolId)}
                          style={{ flex: 1, fontSize: '13px' }}
                        >
                          Test Connection
                        </Button>
                        <Button
                          style={{ flex: 1, fontSize: '13px' }}
                        >
                          Save Config
                        </Button>
                      </div>
                    </div>
                  </div>
                )}
              </>
            )}
            </Card>
          </Col>
        ))}
      </Row>

      {/* Sync Progress Modal */}
      <Modal
        title={`${activeSyncTool === 'gitlab' ? 'GitLab' : activeSyncTool === 'asana' ? 'Asana' : activeSyncTool === 'notion' ? 'Notion' : activeSyncTool === 'azuredevops' ? 'Azure DevOps' : activeSyncTool === 'github' ? 'GitHub' : 'JIRA'} Information Sync`}
        visible={syncModalVisible}
        onCancel={closeSyncModal}
        footer={[
          <Button key="close" onClick={closeSyncModal} disabled={syncProgress.isRunning}>
            {syncProgress.isRunning ? 'Syncing...' : 'Close'}
          </Button>
        ]}
        width={600}
        closable={!syncProgress.isRunning}
        maskClosable={false}
      >
        <div style={{ marginBottom: '20px' }}>
          <Typography.Title level={4} style={{ marginBottom: '8px' }}>
            {syncProgress.currentPhase}
          </Typography.Title>
          
          <Progress 
            percent={syncProgress.progress} 
            status={syncProgress.isRunning ? 'active' : syncProgress.errors.length > 0 ? 'exception' : 'success'}
            strokeColor={syncProgress.errors.length > 0 ? '#ff4d4f' : '#52c41a'}
          />
          
          <div style={{ marginTop: '12px' }}>
            <Text type="secondary">
              {syncProgress.completedPhases.length} of {syncProgress.totalPhases} phases completed
            </Text>
          </div>
        </div>

        {/* Phase Progress */}
        <div style={{ marginBottom: '20px' }}>
          <Typography.Title level={5}>Sync Phases:</Typography.Title>
          <List
            size="small"
            dataSource={
              activeSyncTool === 'gitlab' 
                ? [
                    { key: 'projects', label: 'Projects' },
                    { key: 'issues', label: 'Issues' },
                    { key: 'merge_requests', label: 'Merge Requests' }
                  ]
                : activeSyncTool === 'asana'
                ? [
                    { key: 'workspaces', label: 'Workspaces' },
                    { key: 'projects', label: 'Projects' },
                    { key: 'tasks', label: 'Tasks' },
                    { key: 'teams', label: 'Teams' }
                  ]
                : activeSyncTool === 'notion'
                ? [
                    { key: 'databases', label: 'Databases' },
                    { key: 'pages', label: 'Pages' }
                  ]
                : activeSyncTool === 'azuredevops'
                ? [
                    { key: 'projects', label: 'Projects' },
                    { key: 'work_items', label: 'Work Items' },
                    { key: 'repositories', label: 'Repositories' },
                    { key: 'builds', label: 'Builds' }
                  ]
                : activeSyncTool === 'github'
                ? [
                    { key: 'repositories', label: 'Repositories' },
                    { key: 'issues', label: 'Issues' },
                    { key: 'pull_requests', label: 'Pull Requests' },
                    { key: 'followers', label: 'Followers' }
                  ]
                : [
                    { key: 'projects', label: 'Projects' },
                    { key: 'boards', label: 'Boards' },
                    { key: 'sprints', label: 'Sprints' },
                    { key: 'versions', label: 'Versions' },
                    { key: 'issues', label: 'Issues/Stories' }
                  ]
            }
            renderItem={(phase) => {
              const isCompleted = syncProgress.completedPhases.includes(phase.key);
              const isFailed = syncProgress.errors.includes(phase.key);
              const isCurrent = syncProgress.currentPhase.toLowerCase().includes(phase.key);
              
              return (
                <List.Item style={{ padding: '4px 0' }}>
                  <Space>
                    {isCompleted ? (
                      <CheckCircleOutlined style={{ color: '#52c41a' }} />
                    ) : isFailed ? (
                      <ExclamationCircleOutlined style={{ color: '#ff4d4f' }} />
                    ) : isCurrent ? (
                      <SyncOutlined spin style={{ color: '#1890ff' }} />
                    ) : (
                      <div style={{ width: '14px', height: '14px', border: '2px solid #d9d9d9', borderRadius: '50%' }} />
                    )}
                    <span style={{ 
                      color: isCompleted ? '#52c41a' : isFailed ? '#ff4d4f' : isCurrent ? '#1890ff' : '#666',
                      fontWeight: isCurrent ? 'bold' : 'normal'
                    }}>
                      {phase.label}
                    </span>
                  </Space>
                </List.Item>
              );
            }}
          />
        </div>

        {/* Results Summary */}
        {syncProgress.results?.results && (
          <div style={{ marginBottom: '20px' }}>
            <Typography.Title level={5}>Sync Results:</Typography.Title>
            <div style={{ backgroundColor: '#f6ffed', padding: '12px', borderRadius: '6px', fontSize: '12px' }}>
              {Object.entries(syncProgress.results.results).map(([phase, result]: [string, any]) => (
                <div key={phase} style={{ marginBottom: '4px' }}>
                  <strong style={{ textTransform: 'capitalize' }}>{phase}:</strong> 
                  {result.new_projects && ` New: ${result.new_projects}, Updated: ${result.updated_projects}`}
                  {result.new_boards && ` New: ${result.new_boards}, Updated: ${result.updated_boards}`}
                  {result.new_sprints && ` New: ${result.new_sprints}, Updated: ${result.updated_sprints}`}
                  {result.new_versions && ` New: ${result.new_versions}, Updated: ${result.updated_versions}`}
                  {result.new_issues && ` New: ${result.new_issues}, Updated: ${result.updated_issues}`}
                  {result.errors && result.errors.length > 0 && (
                    <span style={{ color: '#ff4d4f' }}> (Errors: {result.errors.length})</span>
                  )}
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Errors */}
        {syncProgress.errors.length > 0 && (
          <Alert
            message="Some phases encountered issues"
            description={`Failed phases: ${syncProgress.errors.join(', ')}`}
            type="warning"
            showIcon
          />
        )}
      </Modal>
    </div>
  );
};

export default DevToolsPage;
