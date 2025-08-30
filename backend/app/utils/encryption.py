"""Encryption utilities for sensitive data."""

import base64
import os
from typing import Optional

from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC


class DataEncryption:
    """Handles encryption and decryption of sensitive data."""

    def __init__(self, secret_key: Optional[str] = None):
        """Initialize encryption with a secret key.
        
        Args:
            secret_key: Optional secret key. If not provided, generates one.
        """
        if secret_key:
            self.secret_key = secret_key.encode()
        else:
            # Generate a new key if none provided
            self.secret_key = Fernet.generate_key()
        
        self.cipher_suite = Fernet(self.secret_key)

    def encrypt(self, data: str) -> str:
        """Encrypt sensitive data.
        
        Args:
            data: String data to encrypt.
            
        Returns:
            Base64 encoded encrypted string.
        """
        if not data:
            return data
        
        encrypted_data = self.cipher_suite.encrypt(data.encode())
        return base64.b64encode(encrypted_data).decode()

    def decrypt(self, encrypted_data: str) -> str:
        """Decrypt sensitive data.
        
        Args:
            encrypted_data: Base64 encoded encrypted string.
            
        Returns:
            Decrypted string data.
        """
        if not encrypted_data:
            return encrypted_data
        
        try:
            decoded_data = base64.b64decode(encrypted_data.encode())
            decrypted_data = self.cipher_suite.decrypt(decoded_data)
            return decrypted_data.decode()
        except Exception as e:
            # If decryption fails, return the original data (might be unencrypted)
            return encrypted_data

    def get_key(self) -> str:
        """Get the current encryption key.
        
        Returns:
            Base64 encoded encryption key.
        """
        return base64.b64encode(self.secret_key).decode()

    @classmethod
    def generate_key_from_password(cls, password: str, salt: Optional[bytes] = None) -> 'DataEncryption':
        """Generate encryption key from a password.
        
        Args:
            password: Password to derive key from.
            salt: Optional salt for key derivation.
            
        Returns:
            DataEncryption instance with derived key.
        """
        if salt is None:
            salt = os.urandom(16)
        
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=100000,
        )
        key = base64.b64encode(kdf.derive(password.encode()))
        return cls(key.decode())


# Global encryption instance
_encryption_instance: Optional[DataEncryption] = None


def get_encryption() -> DataEncryption:
    """Get the global encryption instance.
    
    Returns:
        DataEncryption instance.
    """
    global _encryption_instance
    if _encryption_instance is None:
        # In production, this should come from environment variables
        secret_key = os.getenv('ENCRYPTION_KEY')
        _encryption_instance = DataEncryption(secret_key)
    return _encryption_instance


def encrypt_field(data: str) -> str:
    """Encrypt a field using the global encryption instance.
    
    Args:
        data: Data to encrypt.
        
    Returns:
        Encrypted data.
    """
    return get_encryption().encrypt(data)


def decrypt_field(encrypted_data: str) -> str:
    """Decrypt a field using the global encryption instance.
    
    Args:
        encrypted_data: Encrypted data to decrypt.
        
    Returns:
        Decrypted data.
    """
    return get_encryption().decrypt(encrypted_data)



