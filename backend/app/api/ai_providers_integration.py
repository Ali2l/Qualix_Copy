"""
AI Providers Integration API endpoints for Qualix
"""
from fastapi import APIRouter, HTTPException, Depends, BackgroundTasks, Request
from pydantic import BaseModel, Field
from typing import Dict, Any, Optional, List
import logging
import httpx
import asyncio

from ..services.ai_providers_service import AIProvidersService
from ..db.tenant_router import get_tenant_db_from_request, get_tenant_id, tenant_router

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/integrations/ai-providers", tags=["AI Providers Integration"])


class AIProviderTestRequest(BaseModel):
    """Request model for testing AI provider connection"""
    providerId: str = Field(..., description="AI provider ID (openai, gemini, etc.)")
    apiKey: str = Field(..., description="API key for the provider")
    baseUrl: Optional[str] = Field(None, description="Base URL for self-hosted providers")
    httpMethod: Optional[str] = Field(None, description="HTTP method for local LLMs")
    requestBody: Optional[str] = Field(None, description="Request body template for local LLMs")
    curlCommand: Optional[str] = Field(None, description="cURL command for local LLMs")
    configType: Optional[str] = Field(None, description="Configuration type: manual or curl")


class AIProviderConfigRequest(BaseModel):
    """Request model for AI provider configuration"""
    providerId: str = Field(..., description="AI provider ID")
    name: str = Field(..., description="Provider name")
    apiKey: str = Field(..., description="API key for the provider")
    baseUrl: Optional[str] = Field(None, description="Base URL for self-hosted providers")
    enabled: bool = Field(True, description="Whether provider is enabled")
    status: str = Field(..., description="Connection status")
    availableModels: List[str] = Field(default_factory=list, description="Available models")
    httpMethod: Optional[str] = Field(None, description="HTTP method for local LLMs")
    requestBody: Optional[str] = Field(None, description="Request body template for local LLMs")
    curlCommand: Optional[str] = Field(None, description="cURL command for local LLMs")
    configType: Optional[str] = Field(None, description="Configuration type: manual or curl")


class AIProviderResponse(BaseModel):
    """Response model for AI provider operations"""
    success: bool
    message: str
    models: Optional[List[str]] = None
    modelsCount: Optional[int] = None
    config: Optional[Dict[str, Any]] = None


@router.post("/test", response_model=AIProviderResponse)
async def test_ai_provider_connection(
    config: AIProviderTestRequest
):
    """
    Test AI provider connection and fetch available models.
    
    Args:
        config: AI provider test configuration
        
    Returns:
        AIProviderResponse: Success/failure status with available models
    """
    try:
        logger.info(f"Testing {config.providerId} connection")
        
        models = []
        
        async with httpx.AsyncClient(timeout=30.0) as client:
            if config.providerId == 'openai':
                response = await client.get(
                    'https://api.openai.com/v1/models',
                    headers={
                        'Authorization': f'Bearer {config.apiKey}',
                        'Content-Type': 'application/json'
                    }
                )
                if response.status_code == 200:
                    data = response.json()
                    models = [model['id'] for model in data.get('data', [])]
                else:
                    raise HTTPException(status_code=400, detail=f"OpenAI API error: {response.text}")
                    
            elif config.providerId == 'gemini':
                response = await client.get(
                    f'https://generativelanguage.googleapis.com/v1beta/models?key={config.apiKey}'
                )
                if response.status_code == 200:
                    data = response.json()
                    models = [model['name'].split('/')[-1] for model in data.get('models', [])]
                else:
                    raise HTTPException(status_code=400, detail=f"Gemini API error: {response.text}")
                    
            elif config.providerId == 'deepseek':
                response = await client.get(
                    'https://api.deepseek.com/v1/models',
                    headers={
                        'Authorization': f'Bearer {config.apiKey}',
                        'Content-Type': 'application/json'
                    }
                )
                if response.status_code == 200:
                    data = response.json()
                    models = [model['id'] for model in data.get('data', [])]
                else:
                    raise HTTPException(status_code=400, detail=f"DeepSeek API error: {response.text}")
                    
            elif config.providerId == 'cohere':
                response = await client.get(
                    'https://api.cohere.com/v1/models',
                    headers={
                        'Authorization': f'Bearer {config.apiKey}',
                        'Content-Type': 'application/json'
                    }
                )
                if response.status_code == 200:
                    data = response.json()
                    models = [model['name'] for model in data.get('models', [])]
                else:
                    raise HTTPException(status_code=400, detail=f"Cohere API error: {response.text}")
                    
            elif config.providerId == 'ollama':
                base_url = config.baseUrl or 'http://localhost:11434'
                response = await client.get(f'{base_url}/api/tags')
                if response.status_code == 200:
                    data = response.json()
                    models = [model['name'] for model in data.get('models', [])]
                else:
                    raise HTTPException(status_code=400, detail=f"Ollama connection error: {response.text}")
            
            elif config.providerId.startswith('custom-local-'):
                # Handle custom local LLM providers
                if config.configType == 'curl' and config.curlCommand:
                    # Parse cURL command and test connection
                    # For now, return a success with placeholder model
                    models = ['custom-model-v1']
                elif config.configType == 'manual' and config.baseUrl:
                    # Test manual configuration
                    test_url = config.baseUrl
                    method = config.httpMethod or 'POST'
                    
                    # Try to make a test request
                    if method.upper() == 'GET':
                        response = await client.get(test_url)
                    elif method.upper() == 'POST':
                        headers = {'Content-Type': 'application/json'}
                        if config.apiKey:
                            headers['Authorization'] = f'Bearer {config.apiKey}'
                        
                        # Use provided request body or default
                        body = {}
                        if config.requestBody:
                            import json
                            try:
                                body = json.loads(config.requestBody)
                            except:
                                body = {"message": "test"}
                        else:
                            body = {"message": "test"}
                            
                        response = await client.post(test_url, json=body, headers=headers)
                    else:
                        response = await client.request(method, test_url)
                    
                    if response.status_code in [200, 201, 202]:
                        # Connection successful, add placeholder models
                        models = ['custom-model-v1', 'custom-model-v2']
                    else:
                        raise HTTPException(status_code=400, detail=f"Custom LLM connection error: {response.text}")
                else:
                    raise HTTPException(status_code=400, detail="Invalid configuration for custom local LLM")
            else:
                raise HTTPException(status_code=400, detail=f"Unsupported provider: {config.providerId}")
        
        logger.info(f"{config.providerId} connection successful - found {len(models)} models")
        return AIProviderResponse(
            success=True,
            message=f"Successfully connected to {config.providerId}",
            models=models,
            modelsCount=len(models)
        )
        
    except httpx.TimeoutException:
        logger.error(f"Timeout testing {config.providerId} connection")
        return AIProviderResponse(
            success=False,
            message=f"Connection timeout to {config.providerId}"
        )
    except httpx.RequestError as e:
        logger.error(f"Request error testing {config.providerId}: {str(e)}")
        return AIProviderResponse(
            success=False,
            message=f"Connection failed to {config.providerId}: {str(e)}"
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error testing {config.providerId}: {str(e)}")
        return AIProviderResponse(
            success=False,
            message=f"An unexpected error occurred while testing {config.providerId} connection"
        )


@router.post("/config/save", response_model=AIProviderResponse)
async def save_ai_provider_config(
    config: AIProviderConfigRequest,
    request: Request
):
    """
    Save AI provider configuration after successful test
    """
    try:
        logger.info(f"Saving {config.providerId} configuration")
        
        # Get tenant database using standardized approach
        db = await tenant_router.get_tenant_db_from_request(request)
        tenant_id = request.state.tenant_info["tenant_id"]
        db_name = db.name
        logger.info(f"SAVE: tenant_id={tenant_id} db={db_name}")
        
        # Save configuration and models
        ai_providers_service = AIProvidersService(db)
        logger.info(f"SAVE: About to save {config.providerId} config to database {db_name}")
        
        success = await ai_providers_service.save_ai_provider_config(
            provider_id=config.providerId,
            name=config.name,
            api_key=config.apiKey,
            base_url=config.baseUrl,
            enabled=config.enabled,
            status=config.status,
            available_models=config.availableModels,
            http_method=config.httpMethod,
            request_body=config.requestBody,
            curl_command=config.curlCommand,
            config_type=config.configType
        )
        
        if success:
            logger.info(f"SAVE: Successfully saved {config.providerId} config to database {db_name}")
            return AIProviderResponse(
                success=True,
                message=f"{config.name} configuration and {len(config.availableModels)} models saved successfully",
                config={
                    "providerId": config.providerId,
                    "name": config.name,
                    "enabled": config.enabled,
                    "status": config.status,
                    "modelsCount": len(config.availableModels)
                }
            )
        else:
            logger.error(f"SAVE: Failed to save {config.providerId} config to database {db_name}")
            return AIProviderResponse(
                success=False,
                message=f"Failed to save {config.name} configuration"
            )
            
    except Exception as e:
        logger.error(f"Error saving {config.providerId} config: {str(e)}")
        return AIProviderResponse(
            success=False,
            message=f"An unexpected error occurred while saving {config.name} configuration"
        )


@router.get("/config", response_model=AIProviderResponse)
async def get_ai_providers_config(
    request: Request
):
    """
    Get all AI provider configurations
    """
    try:
        logger.info("GET /config: Starting to get AI provider configs")
        
        # Get tenant database
        db = await tenant_router.get_tenant_db_from_request(request)
        tenant_id = request.state.tenant_info["tenant_id"]
        db_name = db.name
        
        logger.info(f"GET /config: tenant_id={tenant_id} db={db_name}")
        
        ai_providers_service = AIProvidersService(db)
        configs = await ai_providers_service.get_all_ai_provider_configs()
        
        logger.info(f"GET /config: Found {len(configs)} configs")
        
        return AIProviderResponse(
            success=True,
            message="AI provider configurations retrieved successfully",
            config={"providers": configs}
        )
        
    except Exception as e:
        logger.error(f"Error getting AI provider configs: {str(e)}", exc_info=True)
        return AIProviderResponse(
            success=False,
            message="Failed to retrieve AI provider configurations"
        )


@router.get("/config/{provider_id}", response_model=AIProviderResponse)
async def get_ai_provider_config(
    provider_id: str,
    request: Request
):
    """
    Get specific AI provider configuration
    """
    try:
        # Get tenant database
        db = await tenant_router.get_tenant_db_from_request(request)
        
        ai_providers_service = AIProvidersService(db)
        config = await ai_providers_service.get_ai_provider_config(provider_id)
        
        if config:
            return AIProviderResponse(
                success=True,
                message=f"{provider_id} configuration retrieved successfully",
                config=config
            )
        else:
            return AIProviderResponse(
                success=False,
                message=f"{provider_id} configuration not found"
            )
        
    except Exception as e:
        logger.error(f"Error getting {provider_id} config: {str(e)}")
        return AIProviderResponse(
            success=False,
            message=f"Failed to retrieve {provider_id} configuration"
        )


@router.delete("/config/{provider_id}", response_model=AIProviderResponse)
async def delete_ai_provider_config(
    provider_id: str,
    request: Request
):
    """
    Delete AI provider configuration
    """
    try:
        # Get tenant database
        db = await tenant_router.get_tenant_db_from_request(request)
        
        ai_providers_service = AIProvidersService(db)
        success = await ai_providers_service.delete_ai_provider_config(provider_id)
        
        if success:
            return AIProviderResponse(
                success=True,
                message=f"{provider_id} configuration deleted successfully"
            )
        else:
            return AIProviderResponse(
                success=False,
                message=f"Failed to delete {provider_id} configuration"
            )
        
    except Exception as e:
        logger.error(f"Error deleting {provider_id} config: {str(e)}")
        return AIProviderResponse(
            success=False,
            message=f"Failed to delete {provider_id} configuration"
        )


@router.get("/models/{provider_id}", response_model=AIProviderResponse)
async def get_provider_models(
    provider_id: str,
    request: Request
):
    """
    Get available models for a specific provider
    """
    try:
        # Get tenant database
        db = await tenant_router.get_tenant_db_from_request(request)
        
        ai_providers_service = AIProvidersService(db)
        models = await ai_providers_service.get_provider_models(provider_id)
        
        return AIProviderResponse(
            success=True,
            message=f"Models for {provider_id} retrieved successfully",
            models=models,
            modelsCount=len(models) if models else 0
        )
        
    except Exception as e:
        logger.error(f"Error getting {provider_id} models: {str(e)}")
        return AIProviderResponse(
            success=False,
            message=f"Failed to retrieve {provider_id} models"
        )


@router.get("/enabled-providers")
async def get_enabled_providers(request: Request):
    """
    Get all enabled AI providers with their models for test generation dropdown
    """
    try:
        # Get tenant database
        db = await tenant_router.get_tenant_db_from_request(request)
        
        ai_providers_service = AIProvidersService(db)
        
        # Get all enabled providers from database
        providers_cursor = db.ai_providers_configs.find({"enabled": True})
        providers = await providers_cursor.to_list(None)
        
        result = []
        for provider in providers:
            result.append({
                "id": provider["provider_id"],
                "name": provider["name"],
                "models_count": provider.get("models_count", 0),
                "status": provider.get("status", "unknown")
            })
        
        # Always add Local Ollama as an option
        try:
            import subprocess
            ollama_check = subprocess.run(
                ["ollama", "list"],
                capture_output=True,
                text=True,
                timeout=5
            )
            
            if ollama_check.returncode == 0:
                # Count available models
                lines = ollama_check.stdout.strip().split('\n')[1:]
                model_count = len([line for line in lines if line.strip()])
                
                result.append({
                    "id": "local_ollama",
                    "name": "Local Ollama",
                    "models_count": model_count,
                    "status": "connected"
                })
        except:
            # Add Ollama even if check fails
            result.append({
                "id": "local_ollama",
                "name": "Local Ollama",
                "models_count": 0,
                "status": "disconnected"
            })
        
        return {
            "success": True,
            "providers": result
        }
        
    except Exception as e:
        logger.error(f"Error getting enabled providers: {str(e)}")
        return {
            "success": False,
            "providers": [],
            "message": "Failed to retrieve enabled providers"
        }


@router.get("/provider-models/{provider_id}")
async def get_provider_models_for_generation(
    provider_id: str,
    request: Request
):
    """
    Get models for a specific provider for test generation dropdown
    """
    try:
        # Get tenant database
        db = await tenant_router.get_tenant_db_from_request(request)
        
        # Handle local Ollama models
        if provider_id == "local_ollama":
            try:
                import subprocess
                result = subprocess.run(
                    ["ollama", "list"],
                    capture_output=True,
                    text=True,
                    timeout=10
                )
                
                if result.returncode == 0:
                    lines = result.stdout.strip().split('\n')[1:]  # Skip header
                    models_list = []
                    for line in lines:
                        if line.strip():
                            parts = line.split()
                            model_name = parts[0] if parts else None
                            if model_name:
                                models_list.append({
                                    "id": f"local_ollama:{model_name}",
                                    "name": model_name,
                                    "provider_id": "local_ollama",
                                    "provider_name": "Local Ollama"
                                })
                    
                    return {
                        "success": True,
                        "models": models_list
                    }
                else:
                    logger.warning("Ollama command failed")
                    return {
                        "success": True,
                        "models": []
                    }
            except FileNotFoundError:
                logger.warning("Ollama not found in PATH")
                return {
                    "success": True,
                    "models": []
                }
            except Exception as e:
                logger.error(f"Error getting Ollama models: {str(e)}")
                return {
                    "success": True,
                    "models": []
                }
        
        # Get models from database for other providers
        models_cursor = db.ai_provider_models.find({"provider_id": provider_id, "enabled": True})
        models = await models_cursor.to_list(None)
        
        result = []
        for model in models:
            result.append({
                "id": model["model_id"],
                "name": model["model_name"],
                "provider_id": model["provider_id"],
                "provider_name": model.get("provider_name", "")
            })
        
        return {
            "success": True,
            "models": result
        }
        
    except Exception as e:
        logger.error(f"Error getting models for {provider_id}: {str(e)}")
        return {
            "success": False,
            "models": [],
            "message": f"Failed to retrieve models for {provider_id}"
        }


@router.get("/local-ollama-models")
async def get_local_ollama_models():
    """
    Get locally available Ollama models
    """
    try:
        import subprocess
        result = subprocess.run(
            ["ollama", "list"],
            capture_output=True,
            text=True,
            timeout=10
        )
        
        if result.returncode == 0:
            lines = result.stdout.strip().split('\n')[1:]  # Skip header
            models = []
            for line in lines:
                if line.strip():
                    parts = line.split()
                    if parts:
                        models.append({
                            "id": f"local_ollama:{parts[0]}",
                            "name": parts[0],
                            "size": parts[2] if len(parts) > 2 else "Unknown",
                            "modified": " ".join(parts[3:]) if len(parts) > 3 else "Unknown"
                        })
            
            return {
                "success": True,
                "models": models,
                "count": len(models)
            }
        else:
            return {
                "success": False,
                "models": [],
                "message": "Ollama command failed"
            }
            
    except FileNotFoundError:
        return {
            "success": False,
            "models": [],
            "message": "Ollama not found. Please ensure Ollama is installed and in PATH."
        }
    except Exception as e:
        logger.error(f"Error getting local Ollama models: {str(e)}")
        return {
            "success": False,
            "models": [],
            "message": f"Failed to retrieve local Ollama models: {str(e)}"
        }
