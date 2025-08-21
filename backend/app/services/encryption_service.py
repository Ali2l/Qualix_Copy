"""
Encryption service for secure credential storage.

This service provides AES encryption/decryption for sensitive configuration data
such as API keys, tokens, and other credentials stored in integrations.
"""

import os
import base64
import logging
from typing import Dict, Any, List, Optional
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

logger = logging.getLogger(__name__)


class EncryptionService:
    """Service for encrypting and decrypting sensitive configuration data."""
    
    def __init__(self):
        """Initialize the encryption service with key from environment."""
        self._fernet = None
        self._init_encryption_key()
    
    def _init_encryption_key(self):
        """Initialize the encryption key from environment variable."""
        try:
            # Get the secret key from environment
            secret_key = os.getenv('INTEGRATION_SECRET_KEY')
            
            if not secret_key:
                logger.warning(
                    "INTEGRATION_SECRET_KEY not set. Using default key for development. "
                    "This is NOT secure for production!"
                )
                secret_key = "dev-secret-key-not-for-production-use-only"
            
            # Derive a Fernet-compatible key from the secret
            password = secret_key.encode()
            salt = b'qualix_integrations_salt'  # In production, use a random salt per tenant
            
            kdf = PBKDF2HMAC(
                algorithm=hashes.SHA256(),
                length=32,
                salt=salt,
                iterations=100000,
            )
            
            key = base64.urlsafe_b64encode(kdf.derive(password))
            self._fernet = Fernet(key)
            
            logger.info("Encryption service initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize encryption service: {str(e)}")
            raise Exception("Encryption service initialization failed")
    
    def encrypt_value(self, value: str) -> str:
        """
        Encrypt a single string value.
        
        Args:
            value: String value to encrypt
            
        Returns:
            Base64-encoded encrypted value
        """
        try:
            if not value:
                return value
            
            encrypted_bytes = self._fernet.encrypt(value.encode())
            return base64.b64encode(encrypted_bytes).decode()
            
        except Exception as e:
            logger.error(f"Failed to encrypt value: {str(e)}")
            raise Exception("Encryption failed")
    
    def decrypt_value(self, encrypted_value: str) -> str:
        """
        Decrypt a single string value.
        
        Args:
            encrypted_value: Base64-encoded encrypted value
            
        Returns:
            Decrypted string value
        """
        try:
            if not encrypted_value:
                return encrypted_value
            
            encrypted_bytes = base64.b64decode(encrypted_value.encode())
            decrypted_bytes = self._fernet.decrypt(encrypted_bytes)
            return decrypted_bytes.decode()
            
        except Exception as e:
            logger.error(f"Failed to decrypt value: {str(e)}")
            raise Exception("Decryption failed")
    
    def encrypt_config(self, config: Dict[str, Any], encrypted_fields: List[str]) -> Dict[str, Any]:
        """
        Encrypt specified fields in a configuration dictionary.
        
        Args:
            config: Configuration dictionary
            encrypted_fields: List of field names to encrypt
            
        Returns:
            Configuration with encrypted fields
        """
        try:
            encrypted_config = config.copy()
            
            for field_path in encrypted_fields:
                # Support nested field paths like "auth.api_key"
                keys = field_path.split('.')
                
                # Navigate to the field and encrypt it
                current_dict = encrypted_config
                for key in keys[:-1]:
                    if key in current_dict and isinstance(current_dict[key], dict):
                        current_dict = current_dict[key]
                    else:
                        # Field path doesn't exist, skip
                        break
                else:
                    # We've navigated to the parent dict, now encrypt the final field
                    final_key = keys[-1]
                    if final_key in current_dict and current_dict[final_key]:
                        original_value = str(current_dict[final_key])
                        encrypted_value = self.encrypt_value(original_value)
                        current_dict[final_key] = encrypted_value
                        logger.debug(f"Encrypted field: {field_path}")
            
            return encrypted_config
            
        except Exception as e:
            logger.error(f"Failed to encrypt config: {str(e)}")
            raise Exception("Config encryption failed")
    
    def decrypt_config(self, encrypted_config: Dict[str, Any], encrypted_fields: List[str]) -> Dict[str, Any]:
        """
        Decrypt specified fields in a configuration dictionary.
        
        Args:
            encrypted_config: Configuration dictionary with encrypted fields
            encrypted_fields: List of field names that are encrypted
            
        Returns:
            Configuration with decrypted fields
        """
        try:
            decrypted_config = encrypted_config.copy()
            
            for field_path in encrypted_fields:
                # Support nested field paths like "auth.api_key"
                keys = field_path.split('.')
                
                # Navigate to the field and decrypt it
                current_dict = decrypted_config
                for key in keys[:-1]:
                    if key in current_dict and isinstance(current_dict[key], dict):
                        current_dict = current_dict[key]
                    else:
                        # Field path doesn't exist, skip
                        break
                else:
                    # We've navigated to the parent dict, now decrypt the final field
                    final_key = keys[-1]
                    if final_key in current_dict and current_dict[final_key]:
                        encrypted_value = str(current_dict[final_key])
                        decrypted_value = self.decrypt_value(encrypted_value)
                        current_dict[final_key] = decrypted_value
                        logger.debug(f"Decrypted field: {field_path}")
            
            return decrypted_config
            
        except Exception as e:
            logger.error(f"Failed to decrypt config: {str(e)}")
            raise Exception("Config decryption failed")
    
    def mask_config_for_response(self, config: Dict[str, Any], encrypted_fields: List[str]) -> Dict[str, Any]:
        """
        Mask sensitive fields in configuration for API responses.
        
        Args:
            config: Configuration dictionary
            encrypted_fields: List of field names that are sensitive
            
        Returns:
            Configuration with masked sensitive fields
        """
        try:
            masked_config = config.copy()
            
            for field_path in encrypted_fields:
                # Support nested field paths like "auth.api_key"
                keys = field_path.split('.')
                
                # Navigate to the field and mask it
                current_dict = masked_config
                for key in keys[:-1]:
                    if key in current_dict and isinstance(current_dict[key], dict):
                        current_dict = current_dict[key]
                    else:
                        # Field path doesn't exist, skip
                        break
                else:
                    # We've navigated to the parent dict, now mask the final field
                    final_key = keys[-1]
                    if final_key in current_dict and current_dict[final_key]:
                        original_value = str(current_dict[final_key])
                        if len(original_value) > 8:
                            # Show first 4 and last 4 characters with asterisks in between
                            masked_value = f"{original_value[:4]}{'*' * (len(original_value) - 8)}{original_value[-4:]}"
                        else:
                            # For short values, just show asterisks
                            masked_value = '*' * len(original_value)
                        
                        current_dict[final_key] = masked_value
            
            return masked_config
            
        except Exception as e:
            logger.error(f"Failed to mask config: {str(e)}")
            # Return original config if masking fails
            return config
    
    def validate_encryption_key(self) -> bool:
        """
        Validate that the encryption service is properly initialized.
        
        Returns:
            True if encryption service is working correctly
        """
        try:
            # Test encryption/decryption with a sample value
            test_value = "test_encryption_validation"
            encrypted = self.encrypt_value(test_value)
            decrypted = self.decrypt_value(encrypted)
            
            return decrypted == test_value
            
        except Exception as e:
            logger.error(f"Encryption validation failed: {str(e)}")
            return False
    
    def rotate_encryption_key(self, old_secret_key: str, new_secret_key: str) -> bool:
        """
        Rotate encryption key (for future use with key rotation).
        
        This method would be used to re-encrypt all stored credentials
        with a new encryption key.
        
        Args:
            old_secret_key: Previous secret key
            new_secret_key: New secret key
            
        Returns:
            True if rotation was successful
        """
        # This is a placeholder for future key rotation functionality
        # In a real implementation, this would:
        # 1. Initialize a new Fernet instance with the new key
        # 2. Fetch all encrypted data from the database
        # 3. Decrypt with old key and re-encrypt with new key
        # 4. Update all records in the database
        # 5. Update the environment variable
        
        logger.warning("Key rotation is not yet implemented")
        return False


# Global encryption service instance
_encryption_service: Optional[EncryptionService] = None


def get_encryption_service() -> EncryptionService:
    """
    Get the global encryption service instance.
    
    Returns:
        EncryptionService instance
    """
    global _encryption_service
    
    if _encryption_service is None:
        _encryption_service = EncryptionService()
    
    return _encryption_service
