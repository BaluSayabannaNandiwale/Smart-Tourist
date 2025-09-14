"""
Blockchain-based Digital ID Manager
Handles tourist identity verification and secure digital credentials
"""

import hashlib
import json
import time
from datetime import datetime
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.backends import default_backend
import qrcode
from PIL import Image
import os

class BlockchainIDManager:
    def __init__(self):
        self.blockchain = []
        self.pending_transactions = []
        self.digital_ids = {}
        self.private_keys = {}
        self.public_keys = {}
        
    def generate_key_pair(self, user_id):
        """Generate RSA key pair for user"""
        private_key = rsa.generate_private_key(
            public_exponent=65537,
            key_size=2048,
            backend=default_backend()
        )
        
        public_key = private_key.public_key()
        
        # Serialize keys
        private_pem = private_key.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.PKCS8,
            encryption_algorithm=serialization.NoEncryption()
        )
        
        public_pem = public_key.public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo
        )
        
        self.private_keys[user_id] = private_pem
        self.public_keys[user_id] = public_pem
        
        return private_pem, public_pem
    
    def create_digital_id(self, user_data):
        """Create a new blockchain-based digital ID"""
        user_id = self.generate_user_id(user_data)
        
        # Generate cryptographic keys
        private_key, public_key = self.generate_key_pair(user_id)
        
        # Create digital ID
        digital_id = {
            'user_id': user_id,
            'name': user_data.get('name', ''),
            'passport_number': user_data.get('passport', ''),
            'nationality': user_data.get('nationality', ''),
            'emergency_contact': user_data.get('emergency_contact', ''),
            'public_key': public_key.decode('utf-8'),
            'created_at': datetime.now().isoformat(),
            'verified': False,
            'reputation_score': 100,
            'visit_history': []
        }
        
        # Create genesis block if this is the first ID
        if not self.blockchain:
            self.create_genesis_block()
        
        # Add ID to blockchain
        transaction = {
            'type': 'ID_CREATION',
            'user_id': user_id,
            'data': digital_id,
            'timestamp': time.time(),
            'signature': self.sign_data(digital_id, user_id)
        }
        
        self.add_transaction(transaction)
        self.mine_block()
        
        # Store in local database
        self.digital_ids[user_id] = digital_id
        
        # Generate QR code for quick access
        self.generate_qr_code(user_id, digital_id)
        
        return user_id, digital_id
    
    def generate_user_id(self, user_data):
        """Generate unique user ID"""
        data_string = f"{user_data.get('name', '')}{user_data.get('passport', '')}{time.time()}"
        return hashlib.sha256(data_string.encode()).hexdigest()[:16]
    
    def create_genesis_block(self):
        """Create the first block in the blockchain"""
        genesis_block = {
            'index': 0,
            'timestamp': time.time(),
            'transactions': [],
            'previous_hash': '0',
            'nonce': 0,
            'hash': ''
        }
        
        genesis_block['hash'] = self.calculate_hash(genesis_block)
        self.blockchain.append(genesis_block)
    
    def add_transaction(self, transaction):
        """Add transaction to pending list"""
        self.pending_transactions.append(transaction)
    
    def mine_block(self):
        """Mine a new block with pending transactions"""
        if not self.pending_transactions:
            return None
        
        previous_block = self.blockchain[-1] if self.blockchain else None
        previous_hash = previous_block['hash'] if previous_block else '0'
        
        new_block = {
            'index': len(self.blockchain),
            'timestamp': time.time(),
            'transactions': self.pending_transactions.copy(),
            'previous_hash': previous_hash,
            'nonce': 0,
            'hash': ''
        }
        
        # Simple proof of work (difficulty = 2)
        while not new_block['hash'].startswith('00'):
            new_block['nonce'] += 1
            new_block['hash'] = self.calculate_hash(new_block)
        
        self.blockchain.append(new_block)
        self.pending_transactions = []
        
        return new_block
    
    def calculate_hash(self, block):
        """Calculate SHA-256 hash of block"""
        block_copy = block.copy()
        block_copy.pop('hash', None)  # Remove hash field for calculation
        block_string = json.dumps(block_copy, sort_keys=True)
        return hashlib.sha256(block_string.encode()).hexdigest()
    
    def sign_data(self, data, user_id):
        """Sign data with user's private key"""
        if user_id not in self.private_keys:
            return None
        
        try:
            private_key = serialization.load_pem_private_key(
                self.private_keys[user_id],
                password=None,
                backend=default_backend()
            )
            
            data_string = json.dumps(data, sort_keys=True)
            signature = private_key.sign(
                data_string.encode(),
                padding.PSS(
                    mgf=padding.MGF1(hashes.SHA256()),
                    salt_length=padding.PSS.MAX_LENGTH
                ),
                hashes.SHA256()
            )
            
            return signature.hex()
            
        except Exception as e:
            print(f"Signing error: {e}")
            return None
    
    def verify_signature(self, data, signature, user_id):
        """Verify data signature"""
        if user_id not in self.public_keys:
            return False
        
        try:
            public_key = serialization.load_pem_public_key(
                self.public_keys[user_id],
                backend=default_backend()
            )
            
            data_string = json.dumps(data, sort_keys=True)
            signature_bytes = bytes.fromhex(signature)
            
            public_key.verify(
                signature_bytes,
                data_string.encode(),
                padding.PSS(
                    mgf=padding.MGF1(hashes.SHA256()),
                    salt_length=padding.PSS.MAX_LENGTH
                ),
                hashes.SHA256()
            )
            
            return True
            
        except Exception as e:
            print(f"Verification error: {e}")
            return False
    
    def generate_qr_code(self, user_id, digital_id):
        """Generate QR code for digital ID"""
        qr_data = {
            'user_id': user_id,
            'name': digital_id['name'],
            'verification_url': f"https://tourist-safety.app/verify/{user_id}"
        }
        
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_L,
            box_size=10,
            border=4,
        )
        
        qr.add_data(json.dumps(qr_data))
        qr.make(fit=True)
        
        img = qr.make_image(fill_color="black", back_color="white")
        
        # Save QR code
        qr_path = f"qr_codes/{user_id}.png"
        os.makedirs("qr_codes", exist_ok=True)
        img.save(qr_path)
        
        return qr_path
    
    def verify_identity(self, user_id):
        """Verify user identity against blockchain"""
        if user_id not in self.digital_ids:
            return False, "Digital ID not found"
        
        # Check blockchain integrity
        if not self.validate_blockchain():
            return False, "Blockchain integrity compromised"
        
        digital_id = self.digital_ids[user_id]
        
        # Find user's transactions in blockchain
        user_transactions = []
        for block in self.blockchain:
            for transaction in block['transactions']:
                if transaction.get('user_id') == user_id:
                    user_transactions.append(transaction)
        
        if not user_transactions:
            return False, "No blockchain record found"
        
        # Verify signatures
        for transaction in user_transactions:
            if not self.verify_signature(
                transaction['data'], 
                transaction['signature'], 
                user_id
            ):
                return False, "Invalid signature detected"
        
        return True, "Identity verified successfully"
    
    def validate_blockchain(self):
        """Validate entire blockchain integrity"""
        for i in range(1, len(self.blockchain)):
            current_block = self.blockchain[i]
            previous_block = self.blockchain[i-1]
            
            # Check if current block's hash is valid
            if current_block['hash'] != self.calculate_hash(current_block):
                return False
            
            # Check if current block points to previous block
            if current_block['previous_hash'] != previous_block['hash']:
                return False
        
        return True
    
    def get_digital_id(self, user_id):
        """Retrieve digital ID"""
        return self.digital_ids.get(user_id)
    
    def update_reputation(self, user_id, score_change):
        """Update user reputation score"""
        if user_id in self.digital_ids:
            current_score = self.digital_ids[user_id]['reputation_score']
            new_score = max(0, min(100, current_score + score_change))
            self.digital_ids[user_id]['reputation_score'] = new_score
            
            # Add reputation update to blockchain
            transaction = {
                'type': 'REPUTATION_UPDATE',
                'user_id': user_id,
                'old_score': current_score,
                'new_score': new_score,
                'timestamp': time.time(),
                'signature': self.sign_data({'score_change': score_change}, user_id)
            }
            
            self.add_transaction(transaction)
            return new_score
        
        return None
    
    def add_visit_record(self, user_id, location, timestamp=None):
        """Add visit record to user's history"""
        if user_id in self.digital_ids:
            if timestamp is None:
                timestamp = datetime.now().isoformat()
            
            visit_record = {
                'location': location,
                'timestamp': timestamp,
                'verified': True
            }
            
            self.digital_ids[user_id]['visit_history'].append(visit_record)
            
            # Add to blockchain
            transaction = {
                'type': 'VISIT_RECORD',
                'user_id': user_id,
                'data': visit_record,
                'timestamp': time.time(),
                'signature': self.sign_data(visit_record, user_id)
            }
            
            self.add_transaction(transaction)
            return True
        
        return False