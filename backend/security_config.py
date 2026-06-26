import os
import secrets
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
import base64
import hashlib
import hmac

class SecurityConfig:
    def __init__(self):
        self.JWT_SECRET_KEY = os.environ.get('JWT_SECRET_KEY', secrets.token_urlsafe(32))
        self.ENCRYPTION_KEY = os.environ.get('ENCRYPTION_KEY', Fernet.generate_key())
        self.SALT = os.environ.get('SALT', secrets.token_bytes(32))
        self.cipher_suite = Fernet(self.ENCRYPTION_KEY)
    
    def encrypt_data(self, data):
        """Encrypt sensitive data"""
        if isinstance(data, str):
            data = data.encode()
        return self.cipher_suite.encrypt(data).decode()
    
    def decrypt_data(self, encrypted_data):
        """Decrypt sensitive data"""
        if isinstance(encrypted_data, str):
            encrypted_data = encrypted_data.encode()
        return self.cipher_suite.decrypt(encrypted_data).decode()
    
    def hash_password(self, password, salt=None):
        """Enhanced password hashing with PBKDF2"""
        if salt is None:
            salt = secrets.token_bytes(32)
        
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=100000,
        )
        key = base64.urlsafe_b64encode(kdf.derive(password.encode()))
        return base64.urlsafe_b64encode(salt).decode() + ':' + key.decode()
    
    def verify_password(self, password, hashed):
        """Verify password against hash"""
        try:
            salt, key = hashed.split(':')
            salt = base64.urlsafe_b64decode(salt.encode())
            
            kdf = PBKDF2HMAC(
                algorithm=hashes.SHA256(),
                length=32,
                salt=salt,
                iterations=100000,
            )
            return hmac.compare_digest(
                base64.urlsafe_b64encode(kdf.derive(password.encode())).decode(),
                key
            )
        except:
            return False
    
    def generate_secure_token(self):
        """Generate secure random token"""
        return secrets.token_urlsafe(32)
    
    def hash_sensitive_data(self, data):
        """Hash sensitive data for storage"""
        return hashlib.sha256(data.encode()).hexdigest()

security = SecurityConfig()