from cryptography.fernet import Fernet
from app.config import settings
import base64
import hashlib


def get_encryption_key() -> bytes:
    """Generate encryption key from settings"""
    key = settings.ENCRYPTION_KEY.encode()
    # Ensure key is 32 bytes for Fernet
    key_hash = hashlib.sha256(key).digest()
    return base64.urlsafe_b64encode(key_hash)


def encrypt_credentials(credentials: dict) -> str:
    """Encrypt credentials dictionary"""
    f = Fernet(get_encryption_key())
    import json
    credentials_json = json.dumps(credentials)
    encrypted = f.encrypt(credentials_json.encode())
    return encrypted.decode()


def decrypt_credentials(encrypted_credentials: str) -> dict:
    """Decrypt credentials string to dictionary"""
    f = Fernet(get_encryption_key())
    decrypted = f.decrypt(encrypted_credentials.encode())
    import json
    return json.loads(decrypted.decode())



