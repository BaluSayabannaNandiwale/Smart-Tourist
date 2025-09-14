"""
User Management System
Handles user registration, profiles, and authentication
"""

import json
import hashlib
import sqlite3
import os
from datetime import datetime, timedelta

class UserManager:
    def __init__(self):
        self.db_path = "tourist_safety.db"
        self.current_user = None
        self.session_timeout = timedelta(hours=24)
        
        # Initialize database
        self.initialize_database()
    
    def initialize_database(self):
        """Initialize SQLite database for user management"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Create users table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS users (
                    user_id TEXT PRIMARY KEY,
                    blockchain_id TEXT UNIQUE,
                    email TEXT UNIQUE,
                    name TEXT NOT NULL,
                    passport_number TEXT,
                    nationality TEXT,
                    phone TEXT,
                    emergency_contact TEXT,
                    created_at TEXT,
                    last_login TEXT,
                    profile_data TEXT,
                    preferences TEXT,
                    verification_status TEXT DEFAULT 'pending'
                )
            ''')
            
            # Create sessions table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS sessions (
                    session_id TEXT PRIMARY KEY,
                    user_id TEXT,
                    created_at TEXT,
                    expires_at TEXT,
                    device_info TEXT,
                    FOREIGN KEY (user_id) REFERENCES users (user_id)
                )
            ''')
            
            # Create user_locations table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS user_locations (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id TEXT,
                    latitude REAL,
                    longitude REAL,
                    accuracy REAL,
                    timestamp TEXT,
                    FOREIGN KEY (user_id) REFERENCES users (user_id)
                )
            ''')
            
            # Create user_incidents table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS user_incidents (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id TEXT,
                    incident_type TEXT,
                    description TEXT,
                    location TEXT,
                    timestamp TEXT,
                    status TEXT,
                    FOREIGN KEY (user_id) REFERENCES users (user_id)
                )
            ''')
            
            conn.commit()
            conn.close()
            
            print("Database initialized successfully")
            
        except Exception as e:
            print(f"Database initialization error: {e}")
    
    def register_user(self, user_data):
        """Register a new user"""
        try:
            # Validate required fields
            required_fields = ['name', 'email', 'passport_number', 'nationality']
            for field in required_fields:
                if not user_data.get(field):
                    return {'success': False, 'error': f'Missing required field: {field}'}
            
            # Generate user ID
            user_id = self.generate_user_id(user_data)
            
            # Check if user already exists
            if self.get_user_by_email(user_data['email']):
                return {'success': False, 'error': 'User with this email already exists'}
            
            # Prepare user data
            user_record = {
                'user_id': user_id,
                'blockchain_id': user_data.get('blockchain_id', ''),
                'email': user_data['email'],
                'name': user_data['name'],
                'passport_number': user_data['passport_number'],
                'nationality': user_data['nationality'],
                'phone': user_data.get('phone', ''),
                'emergency_contact': user_data.get('emergency_contact', ''),
                'created_at': datetime.now().isoformat(),
                'last_login': '',
                'profile_data': json.dumps(user_data.get('profile_data', {})),
                'preferences': json.dumps(user_data.get('preferences', self.get_default_preferences())),
                'verification_status': 'pending'
            }
            
            # Insert into database
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO users (user_id, blockchain_id, email, name, passport_number, 
                                 nationality, phone, emergency_contact, created_at, 
                                 last_login, profile_data, preferences, verification_status)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                user_record['user_id'], user_record['blockchain_id'], user_record['email'],
                user_record['name'], user_record['passport_number'], user_record['nationality'],
                user_record['phone'], user_record['emergency_contact'], user_record['created_at'],
                user_record['last_login'], user_record['profile_data'], 
                user_record['preferences'], user_record['verification_status']
            ))
            
            conn.commit()
            conn.close()
            
            return {
                'success': True, 
                'user_id': user_id,
                'message': 'User registered successfully'
            }
            
        except Exception as e:
            print(f"User registration error: {e}")
            return {'success': False, 'error': str(e)}
    
    def generate_user_id(self, user_data):
        """Generate unique user ID"""
        data_string = f"{user_data['email']}{user_data['passport_number']}{datetime.now().isoformat()}"
        return hashlib.sha256(data_string.encode()).hexdigest()[:16].upper()
    
    def get_default_preferences(self):
        """Get default user preferences"""
        return {
            'notifications': {
                'location_alerts': True,
                'safety_warnings': True,
                'emergency_updates': True,
                'daily_summary': False
            },
            'privacy': {
                'share_location': True,
                'anonymous_mode': False,
                'data_retention_days': 30
            },
            'safety': {
                'auto_check_in_hours': 12,
                'emergency_auto_escalation': True,
                'safe_zone_notifications': True
            },
            'language': 'en',
            'timezone': 'UTC'
        }
    
    def authenticate_user(self, email, verification_method='email'):
        """Authenticate user (simplified for demo)"""
        try:
            user = self.get_user_by_email(email)
            if not user:
                return {'success': False, 'error': 'User not found'}
            
            # In a real app, this would verify password/biometric/blockchain signature
            # For demo, we'll just check if user exists
            
            # Update last login
            self.update_last_login(user['user_id'])
            
            # Create session
            session_id = self.create_session(user['user_id'])
            
            # Set current user
            self.current_user = user
            
            return {
                'success': True,
                'user_id': user['user_id'],
                'session_id': session_id,
                'user_data': user
            }
            
        except Exception as e:
            print(f"Authentication error: {e}")
            return {'success': False, 'error': str(e)}
    
    def get_user_by_email(self, email):
        """Get user by email address"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('SELECT * FROM users WHERE email = ?', (email,))
            row = cursor.fetchone()
            
            conn.close()
            
            if row:
                return self.row_to_user_dict(row)
            return None
            
        except Exception as e:
            print(f"Get user by email error: {e}")
            return None
    
    def get_user_by_id(self, user_id):
        """Get user by user ID"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('SELECT * FROM users WHERE user_id = ?', (user_id,))
            row = cursor.fetchone()
            
            conn.close()
            
            if row:
                return self.row_to_user_dict(row)
            return None
            
        except Exception as e:
            print(f"Get user by ID error: {e}")
            return None
    
    def row_to_user_dict(self, row):
        """Convert database row to user dictionary"""
        return {
            'user_id': row[0],
            'blockchain_id': row[1],
            'email': row[2],
            'name': row[3],
            'passport_number': row[4],
            'nationality': row[5],
            'phone': row[6],
            'emergency_contact': row[7],
            'created_at': row[8],
            'last_login': row[9],
            'profile_data': json.loads(row[10]) if row[10] else {},
            'preferences': json.loads(row[11]) if row[11] else {},
            'verification_status': row[12]
        }
    
    def update_last_login(self, user_id):
        """Update user's last login timestamp"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute(
                'UPDATE users SET last_login = ? WHERE user_id = ?',
                (datetime.now().isoformat(), user_id)
            )
            
            conn.commit()
            conn.close()
            
        except Exception as e:
            print(f"Update last login error: {e}")
    
    def create_session(self, user_id, device_info=None):
        """Create user session"""
        try:
            session_id = hashlib.sha256(f"{user_id}{datetime.now().isoformat()}".encode()).hexdigest()
            expires_at = datetime.now() + self.session_timeout
            
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO sessions (session_id, user_id, created_at, expires_at, device_info)
                VALUES (?, ?, ?, ?, ?)
            ''', (
                session_id, user_id, datetime.now().isoformat(),
                expires_at.isoformat(), json.dumps(device_info or {})
            ))
            
            conn.commit()
            conn.close()
            
            return session_id
            
        except Exception as e:
            print(f"Session creation error: {e}")
            return None
    
    def validate_session(self, session_id):
        """Validate user session"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT user_id, expires_at FROM sessions 
                WHERE session_id = ?
            ''', (session_id,))
            
            row = cursor.fetchone()
            conn.close()
            
            if not row:
                return {'valid': False, 'error': 'Session not found'}
            
            user_id, expires_at = row
            expiry_time = datetime.fromisoformat(expires_at)
            
            if datetime.now() > expiry_time:
                self.invalidate_session(session_id)
                return {'valid': False, 'error': 'Session expired'}
            
            return {'valid': True, 'user_id': user_id}
            
        except Exception as e:
            print(f"Session validation error: {e}")
            return {'valid': False, 'error': str(e)}
    
    def invalidate_session(self, session_id):
        """Invalidate user session"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('DELETE FROM sessions WHERE session_id = ?', (session_id,))
            
            conn.commit()
            conn.close()
            
            return True
            
        except Exception as e:
            print(f"Session invalidation error: {e}")
            return False
    
    def update_user_profile(self, user_id, profile_updates):
        """Update user profile"""
        try:
            user = self.get_user_by_id(user_id)
            if not user:
                return {'success': False, 'error': 'User not found'}
            
            # Prepare update data
            update_fields = []
            update_values = []
            
            allowed_fields = ['name', 'phone', 'emergency_contact', 'profile_data', 'preferences']
            
            for field, value in profile_updates.items():
                if field in allowed_fields:
                    if field in ['profile_data', 'preferences']:
                        value = json.dumps(value)
                    update_fields.append(f"{field} = ?")
                    update_values.append(value)
            
            if not update_fields:
                return {'success': False, 'error': 'No valid fields to update'}
            
            update_values.append(user_id)
            
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            query = f"UPDATE users SET {', '.join(update_fields)} WHERE user_id = ?"
            cursor.execute(query, update_values)
            
            conn.commit()
            conn.close()
            
            return {'success': True, 'message': 'Profile updated successfully'}
            
        except Exception as e:
            print(f"Profile update error: {e}")
            return {'success': False, 'error': str(e)}
    
    def log_user_location(self, user_id, location_data):
        """Log user location"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO user_locations (user_id, latitude, longitude, accuracy, timestamp)
                VALUES (?, ?, ?, ?, ?)
            ''', (
                user_id,
                location_data.get('lat', 0),
                location_data.get('lon', 0),
                location_data.get('accuracy', 0),
                datetime.now().isoformat()
            ))
            
            conn.commit()
            conn.close()
            
            return True
            
        except Exception as e:
            print(f"Location logging error: {e}")
            return False
    
    def log_user_incident(self, user_id, incident_data):
        """Log user incident"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO user_incidents (user_id, incident_type, description, location, timestamp, status)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (
                user_id,
                incident_data.get('type', 'general'),
                incident_data.get('description', ''),
                json.dumps(incident_data.get('location', {})),
                datetime.now().isoformat(),
                incident_data.get('status', 'reported')
            ))
            
            conn.commit()
            conn.close()
            
            return True
            
        except Exception as e:
            print(f"Incident logging error: {e}")
            return False
    
    def get_user_statistics(self, user_id):
        """Get user activity statistics"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Get location count
            cursor.execute(
                'SELECT COUNT(*) FROM user_locations WHERE user_id = ?',
                (user_id,)
            )
            location_count = cursor.fetchone()[0]
            
            # Get incident count
            cursor.execute(
                'SELECT COUNT(*) FROM user_incidents WHERE user_id = ?',
                (user_id,)
            )
            incident_count = cursor.fetchone()[0]
            
            # Get recent locations
            cursor.execute('''
                SELECT latitude, longitude, timestamp FROM user_locations 
                WHERE user_id = ? ORDER BY timestamp DESC LIMIT 10
            ''', (user_id,))
            recent_locations = cursor.fetchall()
            
            conn.close()
            
            return {
                'total_locations': location_count,
                'total_incidents': incident_count,
                'recent_locations': [
                    {'lat': row[0], 'lon': row[1], 'timestamp': row[2]}
                    for row in recent_locations
                ]
            }
            
        except Exception as e:
            print(f"User statistics error: {e}")
            return {}
    
    def get_current_user(self):
        """Get current logged-in user"""
        return self.current_user
    
    def logout_user(self, session_id=None):
        """Logout user"""
        try:
            if session_id:
                self.invalidate_session(session_id)
            
            self.current_user = None
            return True
            
        except Exception as e:
            print(f"Logout error: {e}")
            return False
    
    def delete_user_account(self, user_id, confirmation=False):
        """Delete user account (with confirmation)"""
        if not confirmation:
            return {'success': False, 'error': 'Account deletion requires explicit confirmation'}
        
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Delete user data
            cursor.execute('DELETE FROM user_locations WHERE user_id = ?', (user_id,))
            cursor.execute('DELETE FROM user_incidents WHERE user_id = ?', (user_id,))
            cursor.execute('DELETE FROM sessions WHERE user_id = ?', (user_id,))
            cursor.execute('DELETE FROM users WHERE user_id = ?', (user_id,))
            
            conn.commit()
            conn.close()
            
            # Clear current user if it was deleted
            if self.current_user and self.current_user['user_id'] == user_id:
                self.current_user = None
            
            return {'success': True, 'message': 'Account deleted successfully'}
            
        except Exception as e:
            print(f"Account deletion error: {e}")
            return {'success': False, 'error': str(e)}
    
    def get_all_users(self, admin_only=False):
        """Get all users (admin function)"""
        if not admin_only:
            return {'success': False, 'error': 'Admin access required'}
        
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('SELECT * FROM users')
            rows = cursor.fetchall()
            
            conn.close()
            
            users = [self.row_to_user_dict(row) for row in rows]
            return {'success': True, 'users': users}
            
        except Exception as e:
            print(f"Get all users error: {e}")
            return {'success': False, 'error': str(e)}