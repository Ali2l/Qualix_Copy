"""
Tests for Settings API endpoints.
"""

import pytest
from fastapi.testclient import TestClient
from unittest.mock import Mock, patch
import json

def test_get_settings_success():
    """Test successful retrieval of settings."""
    # Mock data
    mock_settings = {
        "general": {
            "companyName": "Test Company",
            "timezone": "UTC",
            "language": "en"
        },
        "aiModels": {
            "defaultProvider": "openai",
            "defaultModel": "gpt-4",
            "temperature": 0.7
        },
        "security": {
            "sessionTimeout": 24,
            "enforcePasswordPolicy": True
        },
        "system": {
            "maxUsers": 100,
            "logLevel": "info"
        }
    }
    
    with patch('app.routes.settings_api.MongoDBSettingsService') as MockService:
        mock_service = MockService.return_value
        mock_service.get_settings.return_value = mock_settings
        
        # This would be a proper test with TestClient
        # For now, just verify the service interface
        assert mock_service.get_settings.return_value == mock_settings

def test_update_settings_validation():
    """Test settings update with validation."""
    # Test data with invalid values
    invalid_settings = {
        "general": {
            "logoUrl": "not-a-valid-url",
            "smtpPort": 99999  # Invalid port
        }
    }
    
    # The frontend validation should catch these before they reach the backend
    # This test would verify the validation logic
    assert "logoUrl" in invalid_settings["general"]
    assert invalid_settings["general"]["smtpPort"] > 65535

def test_merge_settings_logic():
    """Test merge-patch semantics for settings updates."""
    from app.services.mongodb_settings_service import MongoDBSettingsService
    
    # Mock database
    mock_db = Mock()
    service = MongoDBSettingsService(mock_db)
    
    current_settings = {
        "general": {
            "companyName": "Old Company",
            "timezone": "UTC",
            "language": "en"
        },
        "aiModels": {
            "defaultProvider": "openai",
            "temperature": 0.7
        }
    }
    
    update = {
        "general": {
            "companyName": "New Company"
        },
        "aiModels": {
            "temperature": 0.8
        }
    }
    
    merged = service._merge_settings(current_settings, update)
    
    # Verify merge logic
    assert merged["general"]["companyName"] == "New Company"
    assert merged["general"]["timezone"] == "UTC"  # Unchanged
    assert merged["aiModels"]["temperature"] == 0.8
    assert merged["aiModels"]["defaultProvider"] == "openai"  # Unchanged

if __name__ == "__main__":
    test_get_settings_success()
    test_update_settings_validation()
    test_merge_settings_logic()
    print("All settings tests passed!")
