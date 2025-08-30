"""Tests for encryption utilities."""

import pytest
from unittest.mock import patch, MagicMock

from app.utils.encryption import (
    DataEncryption,
    get_encryption,
    encrypt_field,
    decrypt_field
)


class TestDataEncryption:
    """Test the DataEncryption class."""

    def test_init_with_secret_key(self):
        """Test initialization with a provided secret key."""
        key = "test_secret_key_32_bytes_long_string"
        encryption = DataEncryption(key)
        assert encryption.secret_key == key.encode()

    def test_init_without_secret_key(self):
        """Test initialization without a secret key generates one."""
        encryption = DataEncryption()
        assert encryption.secret_key is not None
        assert len(encryption.secret_key) == 44  # Base64 encoded Fernet key

    def test_encrypt_decrypt_roundtrip(self):
        """Test that encrypting and decrypting returns the original data."""
        encryption = DataEncryption()
        test_data = "sensitive information"
        
        encrypted = encryption.encrypt(test_data)
        decrypted = encryption.decrypt(encrypted)
        
        assert decrypted == test_data
        assert encrypted != test_data  # Ensure it's actually encrypted

    def test_encrypt_empty_string(self):
        """Test that encrypting an empty string returns the same."""
        encryption = DataEncryption()
        result = encryption.encrypt("")
        assert result == ""

    def test_decrypt_empty_string(self):
        """Test that decrypting an empty string returns the same."""
        encryption = DataEncryption()
        result = encryption.decrypt("")
        assert result == ""

    def test_encrypt_none(self):
        """Test that encrypting None returns None."""
        encryption = DataEncryption()
        result = encryption.encrypt(None)
        assert result is None

    def test_decrypt_none(self):
        """Test that decrypting None returns None."""
        encryption = DataEncryption()
        result = encryption.decrypt(None)
        assert result is None

    def test_encrypt_special_characters(self):
        """Test encryption with special characters."""
        encryption = DataEncryption()
        test_data = "!@#$%^&*()_+-=[]{}|;':\",./<>?"
        
        encrypted = encryption.encrypt(test_data)
        decrypted = encryption.decrypt(encrypted)
        
        assert decrypted == test_data

    def test_encrypt_unicode(self):
        """Test encryption with unicode characters."""
        encryption = DataEncryption()
        test_data = "Hello 世界 🌍"
        
        encrypted = encryption.encrypt(test_data)
        decrypted = encryption.decrypt(encrypted)
        
        assert decrypted == test_data

    def test_get_key(self):
        """Test getting the encryption key."""
        encryption = DataEncryption()
        key = encryption.get_key()
        
        assert isinstance(key, str)
        assert len(key) > 0

    def test_generate_key_from_password(self):
        """Test generating key from password."""
        password = "my_secure_password"
        encryption = DataEncryption.generate_key_from_password(password)
        
        assert isinstance(encryption, DataEncryption)
        assert encryption.secret_key is not None

    def test_generate_key_from_password_with_salt(self):
        """Test generating key from password with custom salt."""
        password = "my_secure_password"
        salt = b"custom_salt_16b"
        encryption = DataEncryption.generate_key_from_password(password, salt)
        
        assert isinstance(encryption, DataEncryption)
        assert encryption.secret_key is not None

    def test_decrypt_invalid_data(self):
        """Test that decrypting invalid data returns the original."""
        encryption = DataEncryption()
        invalid_data = "not_encrypted_data"
        
        result = encryption.decrypt(invalid_data)
        assert result == invalid_data

    def test_different_instances_different_keys(self):
        """Test that different instances have different keys."""
        encryption1 = DataEncryption()
        encryption2 = DataEncryption()
        
        assert encryption1.secret_key != encryption2.secret_key

    def test_same_instance_same_key(self):
        """Test that the same instance always returns the same key."""
        encryption = DataEncryption()
        key1 = encryption.get_key()
        key2 = encryption.get_key()
        
        assert key1 == key2


class TestGlobalEncryption:
    """Test the global encryption functions."""

    @patch('app.utils.encryption._encryption_instance')
    def test_get_encryption_returns_instance(self, mock_instance):
        """Test that get_encryption returns the global instance."""
        mock_instance.return_value = MagicMock()
        result = get_encryption()
        assert result == mock_instance.return_value

    @patch('app.utils.encryption._encryption_instance')
    def test_get_encryption_creates_instance_if_none(self, mock_instance):
        """Test that get_encryption creates instance if none exists."""
        mock_instance.return_value = None
        
        with patch('app.utils.encryption.DataEncryption') as mock_class:
            mock_class.return_value = MagicMock()
            result = get_encryption()
            assert result == mock_class.return_value

    def test_encrypt_field(self):
        """Test encrypt_field function."""
        test_data = "sensitive_data"
        
        with patch('app.utils.encryption.get_encryption') as mock_get:
            mock_encryption = MagicMock()
            mock_encryption.encrypt.return_value = "encrypted_data"
            mock_get.return_value = mock_encryption
            
            result = encrypt_field(test_data)
            
            mock_encryption.encrypt.assert_called_once_with(test_data)
            assert result == "encrypted_data"

    def test_decrypt_field(self):
        """Test decrypt_field function."""
        test_data = "encrypted_data"
        
        with patch('app.utils.encryption.get_encryption') as mock_get:
            mock_encryption = MagicMock()
            mock_encryption.decrypt.return_value = "decrypted_data"
            mock_get.return_value = mock_encryption
            
            result = decrypt_field(test_data)
            
            mock_encryption.decrypt.assert_called_once_with(test_data)
            assert result == "decrypted_data"


class TestEncryptionIntegration:
    """Integration tests for encryption."""

    def test_encryption_workflow(self):
        """Test complete encryption workflow."""
        # Create encryption instance
        encryption = DataEncryption()
        
        # Test data
        sensitive_fields = [
            "phone_number",
            "home_address",
            "emergency_contact",
            "social_security_number"
        ]
        
        # Encrypt all fields
        encrypted_fields = []
        for field in sensitive_fields:
            encrypted = encryption.encrypt(field)
            encrypted_fields.append(encrypted)
            assert encrypted != field
        
        # Decrypt all fields
        for i, field in enumerate(sensitive_fields):
            decrypted = encryption.decrypt(encrypted_fields[i])
            assert decrypted == field

    def test_encryption_performance(self):
        """Test encryption performance with multiple operations."""
        encryption = DataEncryption()
        test_data = "test_data" * 100  # 900 characters
        
        # Perform multiple encrypt/decrypt operations
        for i in range(100):
            encrypted = encryption.encrypt(f"{test_data}_{i}")
            decrypted = encryption.decrypt(encrypted)
            assert decrypted == f"{test_data}_{i}"

    def test_encryption_key_persistence(self):
        """Test that encryption key persists across operations."""
        encryption = DataEncryption()
        original_key = encryption.get_key()
        
        # Perform multiple operations
        for i in range(10):
            test_data = f"test_data_{i}"
            encrypted = encryption.encrypt(test_data)
            decrypted = encryption.decrypt(encrypted)
            assert decrypted == test_data
        
        # Key should remain the same
        assert encryption.get_key() == original_key



