"""
Integration models for API provider management.

This module provides models for managing API integrations with various providers
including AI services and development tools with secure credential storage.
"""

from datetime import datetime
from enum import Enum
from typing import Optional, Dict, Any, List
from pydantic import BaseModel as PydanticBaseModel, Field, validator

from .common import BaseModel


class IntegrationStatus(str, Enum):
    """Enumeration of integration connection statuses."""
    CONNECTED = "connected"
    TOKEN_EXPIRED = "token_expired"
    NOT_CONFIGURED = "not_configured"
    ERROR = "error"
    TESTING = "testing"


class IntegrationType(str, Enum):
    """Enumeration of integration types."""
    AI_PROVIDER = "ai_provider"
    DEV_TOOL = "dev_tool"


class AIProviderType(str, Enum):
    """Enumeration of supported AI providers."""
    OPENAI = "openai"
    ANTHROPIC = "anthropic"
    AZURE_OPENAI = "azure_openai"
    GOOGLE_AI = "google_ai"
    COHERE = "cohere"
    HUGGING_FACE = "hugging_face"
    OLLAMA = "ollama"
    LOCAL_LLM = "local_llm"


class DevToolType(str, Enum):
    """Enumeration of supported development tools."""
    JIRA = "jira"
    GITHUB = "github"
    GITLAB = "gitlab"
    SLACK = "slack"
    DISCORD = "discord"
    CONFLUENCE = "confluence"
    TRELLO = "trello"
    ASANA = "asana"
    LINEAR = "linear"
    NOTION = "notion"


class Integration(BaseModel):
    """
    Integration model for storing API provider configurations.
    
    This model stores encrypted credentials and configuration for various
    API providers and development tools used by the tenant.
    """
    id: Optional[str] = Field(None, description="Unique identifier for the integration")
    service_name: str = Field(..., description="Name of the service (e.g., 'openai', 'jira')")
    integration_type: IntegrationType = Field(..., description="Type of integration")
    display_name: str = Field(..., description="Human-readable name for the integration")
    description: Optional[str] = Field(None, description="Description of the integration")
    
    # Configuration (encrypted sensitive fields)
    config: Dict[str, Any] = Field(default_factory=dict, description="Integration configuration")
    encrypted_fields: List[str] = Field(default_factory=list, description="List of encrypted field names")
    
    # Status tracking
    status: IntegrationStatus = Field(default=IntegrationStatus.NOT_CONFIGURED, description="Current connection status")
    last_checked_at: Optional[datetime] = Field(None, description="Last time connection was tested")
    last_error: Optional[str] = Field(None, description="Last error message if any")
    
    # Metadata
    enabled: bool = Field(default=True, description="Whether the integration is enabled")
    created_at: Optional[datetime] = Field(None, description="Timestamp when integration was created")
    updated_at: Optional[datetime] = Field(None, description="Timestamp when integration was last updated")
    created_by: Optional[str] = Field(None, description="ID of user who created the integration")
    updated_by: Optional[str] = Field(None, description="ID of user who last updated the integration")

    @validator('service_name')
    def validate_service_name(cls, v):
        """Validate service name format."""
        if not v.islower():
            raise ValueError('Service name must be lowercase')
        if not v.replace('_', '').isalnum():
            raise ValueError('Service name can only contain letters, numbers, and underscores')
        return v

    class Config:
        """Pydantic configuration for the integration model."""
        validate_assignment = True
        use_enum_values = True


# Request/Response models for API endpoints

class CreateIntegrationRequest(PydanticBaseModel):
    """Request model for creating a new integration."""
    service_name: str = Field(..., description="Name of the service")
    integration_type: IntegrationType = Field(..., description="Type of integration")
    display_name: str = Field(..., description="Human-readable name")
    description: Optional[str] = Field(None, description="Description of the integration")
    config: Dict[str, Any] = Field(..., description="Integration configuration")
    enabled: bool = Field(default=True, description="Whether the integration is enabled")


class UpdateIntegrationRequest(PydanticBaseModel):
    """Request model for updating an integration."""
    display_name: Optional[str] = Field(None, description="Human-readable name")
    description: Optional[str] = Field(None, description="Description of the integration")
    config: Optional[Dict[str, Any]] = Field(None, description="Integration configuration")
    enabled: Optional[bool] = Field(None, description="Whether the integration is enabled")


class IntegrationResponse(PydanticBaseModel):
    """Response model for integration information."""
    id: str
    service_name: str
    integration_type: IntegrationType
    display_name: str
    description: Optional[str]
    config: Dict[str, Any]  # Sensitive fields will be masked
    status: IntegrationStatus
    last_checked_at: Optional[datetime]
    last_error: Optional[str]
    enabled: bool
    created_at: Optional[datetime]
    updated_at: Optional[datetime]


class TestConnectionRequest(PydanticBaseModel):
    """Request model for testing integration connection."""
    config: Optional[Dict[str, Any]] = Field(None, description="Configuration to test (if different from stored)")


class TestConnectionResponse(PydanticBaseModel):
    """Response model for connection test results."""
    success: bool = Field(..., description="Whether the connection test succeeded")
    status: IntegrationStatus = Field(..., description="Updated status after test")
    message: str = Field(..., description="Human-readable result message")
    details: Optional[Dict[str, Any]] = Field(None, description="Additional test details")
    tested_at: datetime = Field(..., description="Timestamp when test was performed")


class IntegrationStatsResponse(PydanticBaseModel):
    """Response model for integration statistics."""
    total_integrations: int
    by_type: Dict[str, int]
    by_status: Dict[str, int]
    connected_count: int
    error_count: int


# Provider-specific configuration schemas

class OpenAIConfig(PydanticBaseModel):
    """Configuration schema for OpenAI integration."""
    api_key: str = Field(..., description="OpenAI API key")
    organization_id: Optional[str] = Field(None, description="OpenAI organization ID")
    base_url: Optional[str] = Field("https://api.openai.com/v1", description="API base URL")
    model: Optional[str] = Field("gpt-3.5-turbo", description="Default model to use")
    max_tokens: Optional[int] = Field(4000, description="Maximum tokens per request")


class AnthropicConfig(PydanticBaseModel):
    """Configuration schema for Anthropic integration."""
    api_key: str = Field(..., description="Anthropic API key")
    base_url: Optional[str] = Field("https://api.anthropic.com", description="API base URL")
    model: Optional[str] = Field("claude-3-sonnet-20240229", description="Default model to use")
    max_tokens: Optional[int] = Field(4000, description="Maximum tokens per request")


class AzureOpenAIConfig(PydanticBaseModel):
    """Configuration schema for Azure OpenAI integration."""
    api_key: str = Field(..., description="Azure OpenAI API key")
    endpoint: str = Field(..., description="Azure OpenAI endpoint URL")
    api_version: Optional[str] = Field("2023-12-01-preview", description="API version")
    deployment_name: str = Field(..., description="Deployment/model name")


class HuggingFaceConfig(PydanticBaseModel):
    """Configuration schema for Hugging Face integration."""
    api_token: str = Field(..., description="Hugging Face API token")
    base_url: Optional[str] = Field("https://api-inference.huggingface.co", description="API base URL")
    model: Optional[str] = Field("microsoft/DialoGPT-medium", description="Default model to use")


class OllamaConfig(PydanticBaseModel):
    """Configuration schema for Ollama integration."""
    base_url: str = Field(default="http://localhost:11434", description="Ollama server URL")
    model: str = Field(..., description="Model name to use")
    timeout: Optional[int] = Field(30, description="Request timeout in seconds")


class JiraConfig(PydanticBaseModel):
    """Configuration schema for Jira integration."""
    base_url: str = Field(..., description="Jira instance URL")
    email: str = Field(..., description="Jira user email")
    api_token: str = Field(..., description="Jira API token")
    project_key: Optional[str] = Field(None, description="Default project key")


class GitHubConfig(PydanticBaseModel):
    """Configuration schema for GitHub integration."""
    personal_access_token: str = Field(..., description="GitHub personal access token")
    base_url: Optional[str] = Field("https://api.github.com", description="GitHub API base URL")
    organization: Optional[str] = Field(None, description="GitHub organization")
    repository: Optional[str] = Field(None, description="Default repository")


class SlackConfig(PydanticBaseModel):
    """Configuration schema for Slack integration."""
    bot_token: str = Field(..., description="Slack bot token")
    app_token: Optional[str] = Field(None, description="Slack app token")
    workspace_id: Optional[str] = Field(None, description="Slack workspace ID")
    channel: Optional[str] = Field(None, description="Default channel")


class NotionConfig(PydanticBaseModel):
    """Configuration schema for Notion integration."""
    integration_token: str = Field(..., description="Notion integration token")
    database_id: Optional[str] = Field(None, description="Default database ID")


# Integration metadata for UI rendering
INTEGRATION_METADATA = {
    # AI Providers
    "openai": {
        "display_name": "OpenAI",
        "description": "GPT models for text generation and analysis",
        "type": IntegrationType.AI_PROVIDER,
        "icon": "🤖",
        "config_schema": OpenAIConfig,
        "encrypted_fields": ["api_key"],
        "test_endpoint": "/models",
        "documentation_url": "https://platform.openai.com/docs/api-reference"
    },
    "anthropic": {
        "display_name": "Anthropic Claude",
        "description": "Claude AI models for advanced reasoning",
        "type": IntegrationType.AI_PROVIDER,
        "icon": "🧠",
        "config_schema": AnthropicConfig,
        "encrypted_fields": ["api_key"],
        "test_endpoint": "/messages",
        "documentation_url": "https://docs.anthropic.com/claude/reference/"
    },
    "azure_openai": {
        "display_name": "Azure OpenAI",
        "description": "OpenAI models hosted on Azure",
        "type": IntegrationType.AI_PROVIDER,
        "icon": "☁️",
        "config_schema": AzureOpenAIConfig,
        "encrypted_fields": ["api_key"],
        "test_endpoint": "/deployments",
        "documentation_url": "https://learn.microsoft.com/en-us/azure/ai-services/openai/"
    },
    "hugging_face": {
        "display_name": "Hugging Face",
        "description": "Open-source AI models and inference",
        "type": IntegrationType.AI_PROVIDER,
        "icon": "🤗",
        "config_schema": HuggingFaceConfig,
        "encrypted_fields": ["api_token"],
        "test_endpoint": "/models",
        "documentation_url": "https://huggingface.co/docs/api-inference/"
    },
    "ollama": {
        "display_name": "Ollama",
        "description": "Local AI model hosting and inference",
        "type": IntegrationType.AI_PROVIDER,
        "icon": "🦙",
        "config_schema": OllamaConfig,
        "encrypted_fields": [],
        "test_endpoint": "/api/tags",
        "documentation_url": "https://github.com/ollama/ollama/blob/main/docs/api.md"
    },
    
    # Dev Tools
    "jira": {
        "display_name": "Jira",
        "description": "Issue tracking and project management",
        "type": IntegrationType.DEV_TOOL,
        "icon": "🎯",
        "config_schema": JiraConfig,
        "encrypted_fields": ["api_token"],
        "test_endpoint": "/rest/api/3/myself",
        "documentation_url": "https://developer.atlassian.com/cloud/jira/platform/rest/v3/"
    },
    "github": {
        "display_name": "GitHub",
        "description": "Code repository and collaboration platform",
        "type": IntegrationType.DEV_TOOL,
        "icon": "🐙",
        "config_schema": GitHubConfig,
        "encrypted_fields": ["personal_access_token"],
        "test_endpoint": "/user",
        "documentation_url": "https://docs.github.com/en/rest"
    },
    "slack": {
        "display_name": "Slack",
        "description": "Team communication and notifications",
        "type": IntegrationType.DEV_TOOL,
        "icon": "💬",
        "config_schema": SlackConfig,
        "encrypted_fields": ["bot_token", "app_token"],
        "test_endpoint": "/auth.test",
        "documentation_url": "https://api.slack.com/web"
    },
    "notion": {
        "display_name": "Notion",
        "description": "Documentation and knowledge management",
        "type": IntegrationType.DEV_TOOL,
        "icon": "📝",
        "config_schema": NotionConfig,
        "encrypted_fields": ["integration_token"],
        "test_endpoint": "/users",
        "documentation_url": "https://developers.notion.com/reference/intro"
    }
}
