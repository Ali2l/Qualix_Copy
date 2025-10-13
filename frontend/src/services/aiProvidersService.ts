/**
 * AI Providers Integration Service for Qualix Frontend
 * Handles AI provider configuration and model management
 */
import { apiClient } from './api';

export interface AIProviderConfig {
  providerId: string;
  name: string;
  apiKey: string;
  baseUrl?: string;
  enabled: boolean;
  status: 'connected' | 'disconnected' | 'error';
  availableModels?: string[];
  // Local LLM specific fields
  httpMethod?: string;
  requestBody?: string;
  curlCommand?: string;
  configType?: 'manual' | 'curl';
}

export interface AIProviderConfigRequest {
  providerId: string;
  name: string;
  apiKey: string;
  baseUrl?: string;
  enabled: boolean;
  status: string;
  availableModels: string[];
  // Local LLM specific fields
  httpMethod?: string;
  requestBody?: string;
  curlCommand?: string;
  configType?: 'manual' | 'curl';
}

export interface AIProviderConfigResponse {
  success: boolean;
  message: string;
  config?: AIProviderConfig;
  modelsSaved?: number;
}

export interface AIProviderTestResponse {
  success: boolean;
  message: string;
  models?: string[];
  modelsCount?: number;
}

class AIProvidersService {
  private baseURL = '/api/v1/integrations/ai-providers';

  /**
   * Test connection to AI provider and fetch available models
   */
  async testConnection(
    providerId: string, 
    apiKey: string, 
    baseUrl?: string,
    httpMethod?: string,
    requestBody?: string,
    curlCommand?: string,
    configType?: 'manual' | 'curl'
  ): Promise<AIProviderTestResponse> {
    try {
      const response = await apiClient.post<AIProviderTestResponse>(
        `${this.baseURL}/test`,
        {
          providerId,
          apiKey,
          baseUrl,
          httpMethod,
          requestBody,
          curlCommand,
          configType
        }
      );
      return response.data;
    } catch (error: any) {
      console.error(`Error testing ${providerId} connection:`, error);
      return {
        success: false,
        message: error.response?.data?.message || `Failed to connect to ${providerId}`
      };
    }
  }

  /**
   * Save AI provider configuration and models after successful test
   */
  async saveConfig(config: AIProviderConfigRequest): Promise<AIProviderConfigResponse> {
    try {
      const response = await apiClient.post<AIProviderConfigResponse>(
        `${this.baseURL}/config/save`,
        config
      );
      return response.data;
    } catch (error: any) {
      console.error('Error saving AI provider config:', error);
      return {
        success: false,
        message: error.response?.data?.message || 'Failed to save AI provider configuration'
      };
    }
  }

  /**
   * Get current AI provider configuration status
   */
  async getConfig(providerId?: string): Promise<AIProviderConfigResponse> {
    try {
      const url = providerId ? `${this.baseURL}/config/${providerId}` : `${this.baseURL}/config`;
      const response = await apiClient.get<AIProviderConfigResponse>(url);
      return response.data;
    } catch (error: any) {
      console.error('Error getting AI provider config:', error);
      return {
        success: false,
        message: error.response?.data?.message || 'Failed to get AI provider configuration'
      };
    }
  }

  /**
   * Get all configured AI providers
   */
  async getAllConfigs(): Promise<{ success: boolean; message: string; providers?: AIProviderConfig[] }> {
    try {
      const response = await apiClient.get<{ success: boolean; message: string; config: { providers: AIProviderConfig[] } }>(
        `${this.baseURL}/config`
      );
      return {
        success: response.data.success,
        message: response.data.message,
        providers: response.data.config?.providers || []
      };
    } catch (error: any) {
      console.error('Error getting all AI provider configs:', error);
      return {
        success: false,
        message: error.response?.data?.message || 'Failed to get AI provider configurations'
      };
    }
  }

  /**
   * Delete AI provider configuration
   */
  async deleteConfig(providerId: string): Promise<AIProviderConfigResponse> {
    try {
      const response = await apiClient.delete<AIProviderConfigResponse>(
        `${this.baseURL}/config/${providerId}`
      );
      return response.data;
    } catch (error: any) {
      console.error('Error deleting AI provider config:', error);
      return {
        success: false,
        message: error.response?.data?.message || 'Failed to delete AI provider configuration'
      };
    }
  }

  // Get available models for AI Test Generation from saved configurations
  async getAvailableModelsForGeneration(): Promise<Array<{
    id: string;
    name: string;
    provider: string;
    description: string;
    enabled: boolean;
  }>> {
    try {
      const result = await this.getAllConfigs();
      const models: Array<{
        id: string;
        name: string;
        provider: string;
        description: string;
        enabled: boolean;
      }> = [];

      if (result.success && result.providers) {
        result.providers.forEach((config: any) => {
          if (config.enabled && config.models && config.models.length > 0) {
            config.models.forEach((modelName: string) => {
              models.push({
                id: `${config.provider_id}:${modelName}`,
                name: modelName,
                provider: config.provider_id,
                description: `${config.provider_id.toUpperCase()} - ${modelName}`,
                enabled: true
              });
            });
          }
        });
      }

      return models;
    } catch (error) {
      console.error('Error fetching models for generation:', error);
      return [];
    }
  }

  /**
   * Get available models for a specific provider
   */
  async getProviderModels(providerId: string): Promise<{ success: boolean; message: string; models?: string[] }> {
    try {
      const response = await apiClient.get<{ success: boolean; message: string; models: string[] }>(
        `${this.baseURL}/models/${providerId}`
      );
      return response.data;
    } catch (error: any) {
      console.error('Error getting provider models:', error);
      return {
        success: false,
        message: error.response?.data?.message || 'Failed to get provider models'
      };
    }
  }

  /**
   * Get all enabled AI providers for test generation dropdown
   */
  async getEnabledProviders(): Promise<Array<{
    id: string;
    name: string;
    models_count: number;
    status: string;
  }>> {
    try {
      const response = await apiClient.get<{
        success: boolean;
        providers: Array<{
          id: string;
          name: string;
          models_count: number;
          status: string;
        }>;
      }>(`${this.baseURL}/enabled-providers`);
      
      if (response.data.success) {
        return response.data.providers;
      }
      return [];
    } catch (error: any) {
      console.error('Error getting enabled providers:', error);
      return [];
    }
  }

  /**
   * Get models for a specific provider for test generation
   */
  async getProviderModelsForGeneration(providerId: string): Promise<Array<{
    id: string;
    name: string;
    provider_id: string;
    provider_name: string;
  }>> {
    try {
      const response = await apiClient.get<{
        success: boolean;
        models: Array<{
          id: string;
          name: string;
          provider_id: string;
          provider_name: string;
        }>;
      }>(`${this.baseURL}/provider-models/${providerId}`);
      
      if (response.data.success) {
        return response.data.models;
      }
      return [];
    } catch (error: any) {
      console.error('Error getting provider models for generation:', error);
      return [];
    }
  }
}

export const aiProvidersService = new AIProvidersService();
