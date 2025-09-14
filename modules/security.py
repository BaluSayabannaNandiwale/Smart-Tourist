"""
Security Manager
Handles encryption, data protection, and security protocols
"""

import hashlib
import hmac
import secrets
import base64
import json
from datetime import datetime, timedelta
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.backends import default_backend
import os

class SecurityManager:
    def __init__(self):
        self.encryption_key = None
        self.session_keys = {}
        self.access_tokens = {}
        self.security_logs = []
        self.failed_attempts = {}
        
        # Initialize encryption
        self.initialize_encryption()
        
        # Security configuration
        self.max_failed_attempts = 5
        self.lockout_duration = timedelta(minutes=30)
        self.session_timeout = timedelta(hours=24)
        self.token_expiry = timedelta(hours=1)
    
    def initialize_encryption(self):
        """Initialize encryption system"""
        try:
            # Check if encryption key exists
            key_file = "security_key.key"
            
            if os.path.exists(key_file):
                with open(key_file, 'rb') as f:
                    self.encryption_key = f.read()
            else:
                # Generate new encryption key
                self.encryption_key = Fernet.generate_key()
                with open(key_file, 'wb') as f:
                    f.write(self.encryption_key)
                
                # Secure the key file (in production, use proper key management)
                os.chmod(key_file, 0o600)
            
            print("Encryption system initialized")
            
        except Exception as e:
            print(f"Encryption initialization error: {e}")
            # Fallback to in-memory key
            self.encryption_key = Fernet.generate_key()
    
    def encrypt_data(self, data):
        """Encrypt sensitive data"""
        try:
            if isinstance(data, str):
                data = data.encode('utf-8')
            elif not isinstance(data, bytes):
                data = json.dumps(data).encode('utf-8')
            
            fernet = Fernet(self.encryption_key)
            encrypted_data = fernet.encrypt(data)
            
            return base64.b64encode(encrypted_data).decode('utf-8')
            
        except Exception as e:
            print(f"Encryption error: {e}")
            return None
    
    def decrypt_data(self, encrypted_data):
        """Decrypt sensitive data"""
        try:
            encrypted_bytes = base64.b64decode(encrypted_data.encode('utf-8'))
            
            fernet = Fernet(self.encryption_key)
            decrypted_data = fernet.decrypt(encrypted_bytes)
            
            # Try to parse as JSON, otherwise return as string
            try:
                return json.loads(decrypted_data.decode('utf-8'))
            except json.JSONDecodeError:
                return decrypted_data.decode('utf-8')
            
        except Exception as e:
            print(f"Decryption error: {e}")
            return None
    
    def hash_password(self, password, salt=None):
        """Hash password with salt"""
        try:
            if salt is None:
                salt = secrets.token_bytes(32)
            
            # Use PBKDF2 for password hashing
            kdf = PBKDF2HMAC(
                algorithm=hashes.SHA256(),
                length=32,
                salt=salt,
                iterations=100000,
                backend=default_backend()
            )
            
            key = kdf.derive(password.encode('utf-8'))
            
            return {
                'hash': base64.b64encode(key).decode('utf-8'),
                'salt': base64.b64encode(salt).decode('utf-8')
            }
            
        except Exception as e:
            print(f"Password hashing error: {e}")
            return None
    
    def verify_password(self, password, stored_hash, stored_salt):
        """Verify password against stored hash"""
        try:
            salt = base64.b64decode(stored_salt.encode('utf-8'))
            hash_result = self.hash_password(password, salt)
            
            if hash_result and hash_result['hash'] == stored_hash:
                return True
            return False
            
        except Exception as e:
            print(f"Password verification error: {e}")
            return False
    
    def generate_secure_token(self, user_id, token_type='access'):
        """Generate secure access token"""
        try:
            # Create token payload
            payload = {
                'user_id': user_id,
                'type': token_type,
                'issued_at': datetime.now().isoformat(),
                'expires_at': (datetime.now() + self.token_expiry).isoformat(),
                'nonce': secrets.token_hex(16)
            }
            
            # Encrypt payload
            encrypted_payload = self.encrypt_data(payload)
            
            # Create token signature
            token_data = f"{encrypted_payload}.{secrets.token_urlsafe(32)}"
            signature = self.create_signature(token_data)
            
            token = f"{token_data}.{signature}"
            
            # Store token
            self.access_tokens[token] = {
                'user_id': user_id,
                'created_at': datetime.now(),
                'expires_at': datetime.now() + self.token_expiry,
                'type': token_type
            }
            
            self.log_security_event('token_generated', user_id, {'token_type': token_type})
            
            return token
            
        except Exception as e:
            print(f"Token generation error: {e}")
            return None
    
    def validate_token(self, token):
        """Validate access token"""
        try:
            if not token or token not in self.access_tokens:
                return {'valid': False, 'error': 'Invalid token'}
            
            token_info = self.access_tokens[token]
            
            # Check expiration
            if datetime.now() > token_info['expires_at']:
                del self.access_tokens[token]
                return {'valid': False, 'error': 'Token expired'}
            
            # Verify token structure and signature
            parts = token.split('.')
            if len(parts) != 3:
                return {'valid': False, 'error': 'Malformed token'}
            
            token_data = f"{parts[0]}.{parts[1]}"
            signature = parts[2]
            
            if not self.verify_signature(token_data, signature):
                return {'valid': False, 'error': 'Invalid signature'}
            
            return {
                'valid': True,
                'user_id': token_info['user_id'],
                'token_type': token_info['type']
            }
            
        except Exception as e:
            print(f"Token validation error: {e}")
            return {'valid': False, 'error': str(e)}
    
    def create_signature(self, data):
        """Create HMAC signature"""
        try:
            key = self.encryption_key[:32]  # Use first 32 bytes as HMAC key
            signature = hmac.new(
                key,
                data.encode('utf-8'),
                hashlib.sha256
            ).hexdigest()
            
            return signature
            
        except Exception as e:
            print(f"Signature creation error: {e}")
            return None
    
    def verify_signature(self, data, signature):
        """Verify HMAC signature"""
        try:
            expected_signature = self.create_signature(data)
            return hmac.compare_digest(signature, expected_signature)
            
        except Exception as e:
            print(f"Signature verification error: {e}")
            return False
    
    def check_rate_limiting(self, user_id, action_type='login'):
        """Check rate limiting for user actions"""
        try:
            current_time = datetime.now()
            key = f"{user_id}:{action_type}"
            
            if key in self.failed_attempts:
                attempts = self.failed_attempts[key]
                
                # Check if still in lockout period
                if 'locked_until' in attempts:
                    if current_time < attempts['locked_until']:
                        remaining = attempts['locked_until'] - current_time
                        return {
                            'allowed': False,
                            'reason': 'rate_limited',
                            'retry_after': remaining.total_seconds()
                        }
                    else:
                        # Lockout period expired, reset attempts
                        del self.failed_attempts[key]
                
                # Check if too many attempts
                if attempts.get('count', 0) >= self.max_failed_attempts:
                    lockout_until = current_time + self.lockout_duration
                    self.failed_attempts[key]['locked_until'] = lockout_until
                    
                    self.log_security_event('rate_limited', user_id, {
                        'action': action_type,
                        'attempts': attempts['count']
                    })
                    
                    return {
                        'allowed': False,
                        'reason': 'too_many_attempts',
                        'retry_after': self.lockout_duration.total_seconds()
                    }
            
            return {'allowed': True}
            
        except Exception as e:
            print(f"Rate limiting check error: {e}")
            return {'allowed': True}  # Fail open for availability
    
    def record_failed_attempt(self, user_id, action_type='login'):
        """Record failed attempt"""
        try:
            key = f"{user_id}:{action_type}"
            current_time = datetime.now()
            
            if key not in self.failed_attempts:
                self.failed_attempts[key] = {'count': 0, 'first_attempt': current_time}
            
            self.failed_attempts[key]['count'] += 1
            self.failed_attempts[key]['last_attempt'] = current_time
            
            self.log_security_event('failed_attempt', user_id, {
                'action': action_type,
                'attempt_count': self.failed_attempts[key]['count']
            })
            
        except Exception as e:
            print(f"Failed attempt recording error: {e}")
    
    def clear_failed_attempts(self, user_id, action_type='login'):
        """Clear failed attempts after successful action"""
        try:
            key = f"{user_id}:{action_type}"
            if key in self.failed_attempts:
                del self.failed_attempts[key]
                
        except Exception as e:
            print(f"Clear failed attempts error: {e}")
    
    def log_security_event(self, event_type, user_id, details=None):
        """Log security events"""
        try:
            event = {
                'timestamp': datetime.now().isoformat(),
                'event_type': event_type,
                'user_id': user_id,
                'details': details or {},
                'source': 'security_manager'
            }
            
            self.security_logs.append(event)
            
            # Keep only last 1000 events
            if len(self.security_logs) > 1000:
                self.security_logs = self.security_logs[-1000:]
            
            # In production, this would be sent to a security monitoring system
            print(f"Security Event: {event_type} for user {user_id}")
            
        except Exception as e:
            print(f"Security logging error: {e}")
    
    def encrypt_location_data(self, location_data):
        """Encrypt sensitive location data"""
        try:
            # Only encrypt precise coordinates, keep general area for functionality
            sensitive_data = {
                'precise_lat': location_data.get('lat'),
                'precise_lon': location_data.get('lon'),
                'accuracy': location_data.get('accuracy')
            }
            
            encrypted_sensitive = self.encrypt_data(sensitive_data)
            
            # Keep general area (rounded) for geo-fencing
            public_data = {
                'general_lat': round(location_data.get('lat', 0), 2),
                'general_lon': round(location_data.get('lon', 0), 2),
                'timestamp': location_data.get('timestamp'),
                'encrypted_details': encrypted_sensitive
            }
            
            return public_data
            
        except Exception as e:
            print(f"Location encryption error: {e}")
            return location_data
    
    def decrypt_location_data(self, encrypted_location):
        """Decrypt location data"""
        try:
            if 'encrypted_details' not in encrypted_location:
                return encrypted_location
            
            decrypted_sensitive = self.decrypt_data(encrypted_location['encrypted_details'])
            
            if decrypted_sensitive:
                # Combine public and decrypted data
                full_location = encrypted_location.copy()
                full_location.update(decrypted_sensitive)
                del full_location['encrypted_details']
                
                return full_location
            
            return encrypted_location
            
        except Exception as e:
            print(f"Location decryption error: {e}")
            return encrypted_location
    
    def sanitize_user_data(self, user_data, include_sensitive=False):
        """Sanitize user data for safe transmission"""
        try:
            # Define sensitive fields
            sensitive_fields = [
                'passport_number', 'phone', 'emergency_contact',
                'blockchain_private_key', 'session_keys'
            ]
            
            sanitized = user_data.copy()
            
            if not include_sensitive:
                for field in sensitive_fields:
                    if field in sanitized:
                        if field == 'phone':
                            # Partially mask phone number
                            phone = sanitized[field]
                            sanitized[field] = f"***-***-{phone[-4:]}" if len(phone) > 4 else "***"
                        elif field == 'passport_number':
                            # Mask passport number
                            passport = sanitized[field]
                            sanitized[field] = f"***{passport[-3:]}" if len(passport) > 3 else "***"
                        else:
                            # Remove completely
                            del sanitized[field]
            
            return sanitized
            
        except Exception as e:
            print(f"Data sanitization error: {e}")
            return user_data
    
    def validate_data_integrity(self, data, expected_hash=None):
        """Validate data integrity"""
        try:
            if isinstance(data, dict):
                data_string = json.dumps(data, sort_keys=True)
            else:
                data_string = str(data)
            
            current_hash = hashlib.sha256(data_string.encode()).hexdigest()
            
            if expected_hash:
                return current_hash == expected_hash
            
            return current_hash
            
        except Exception as e:
            print(f"Data integrity validation error: {e}")
            return False
    
    def get_security_summary(self, user_id=None):
        """Get security summary"""
        try:
            # Get recent security events
            recent_events = []
            cutoff_time = datetime.now() - timedelta(hours=24)
            
            for event in self.security_logs:
                event_time = datetime.fromisoformat(event['timestamp'])
                if event_time >= cutoff_time:
                    if user_id is None or event['user_id'] == user_id:
                        recent_events.append(event)
            
            # Count event types
            event_counts = {}
            for event in recent_events:
                event_type = event['event_type']
                event_counts[event_type] = event_counts.get(event_type, 0) + 1
            
            # Check for suspicious activity
            suspicious_indicators = []
            if event_counts.get('failed_attempt', 0) > 3:
                suspicious_indicators.append('Multiple failed login attempts')
            if event_counts.get('rate_limited', 0) > 0:
                suspicious_indicators.append('Rate limiting triggered')
            
            return {
                'recent_events': len(recent_events),
                'event_breakdown': event_counts,
                'active_tokens': len(self.access_tokens),
                'suspicious_activity': suspicious_indicators,
                'encryption_status': 'active' if self.encryption_key else 'inactive'
            }
            
        except Exception as e:
            print(f"Security summary error: {e}")
            return {}
    
    def secure_delete(self, data):
        """Securely delete sensitive data from memory"""
        try:
            if isinstance(data, str):
                # Overwrite string in memory (Python limitation)
                data = '0' * len(data)
            elif isinstance(data, bytes):
                # Overwrite bytes
                for i in range(len(data)):
                    data[i] = 0
            elif isinstance(data, dict):
                # Clear dictionary
                data.clear()
            elif isinstance(data, list):
                # Clear list
                data.clear()
            
            # Force garbage collection
            import gc
            gc.collect()
            
        except Exception as e:
            print(f"Secure delete error: {e}")
    
    def cleanup_expired_tokens(self):
        """Clean up expired tokens"""
        try:
            current_time = datetime.now()
            expired_tokens = []
            
            for token, info in self.access_tokens.items():
                if current_time > info['expires_at']:
                    expired_tokens.append(token)
            
            for token in expired_tokens:
                del self.access_tokens[token]
            
            return len(expired_tokens)
            
        except Exception as e:
            print(f"Token cleanup error: {e}")
            return 0