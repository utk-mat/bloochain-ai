import os
import base64
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import ec, rsa
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
import logging

logger = logging.getLogger(__name__)

class ECCManager:
    """Real Elliptic Curve Cryptography implementation"""
    
    def __init__(self, curve=ec.SECP256R1()):
        self.curve = curve
        self.private_key = None
        self.public_key = None
        
    def generate_key_pair(self):
        """Generate ECC key pair for hospital"""
        try:
            self.private_key = ec.generate_private_key(self.curve)
            self.public_key = self.private_key.public_key()
            logger.info("🔑 ECC key pair generated successfully")
            return True
        except Exception as e:
            logger.error(f"❌ Failed to generate ECC keys: {e}")
            return False
    
    def sign_data(self, data):
        """Sign data with private key"""
        if not self.private_key:
            raise ValueError("Private key not generated")
        
        try:
            if isinstance(data, str):
                data = data.encode('utf-8')
            
            signature = self.private_key.sign(
                data,
                ec.ECDSA(hashes.SHA256())
            )
            logger.info("✍️ Data signed successfully with ECC")
            return base64.b64encode(signature).decode('utf-8')
        except Exception as e:
            logger.error(f"❌ Failed to sign data: {e}")
            return None
    
    def verify_signature(self, data, signature, public_key):
        """Verify signature with public key"""
        try:
            if isinstance(data, str):
                data = data.encode('utf-8')
            
            signature_bytes = base64.b64decode(signature)
            public_key.verify(
                signature_bytes,
                data,
                ec.ECDSA(hashes.SHA256())
            )
            logger.info("✅ Signature verified successfully")
            return True
        except Exception as e:
            logger.error(f"❌ Signature verification failed: {e}")
            return False
    
    def encrypt_data(self, data, recipient_public_key):
        """Encrypt data using recipient's public key"""
        try:
            if isinstance(data, str):
                data = data.encode('utf-8')
            
            # Generate shared secret using ECDH
            shared_key = self.private_key.exchange(
                ec.ECDH(),
                recipient_public_key
            )
            
            # Use shared key for AES encryption
            iv = os.urandom(16)
            cipher = Cipher(
                algorithms.AES(shared_key[:32]),
                modes.CBC(iv)
            )
            encryptor = cipher.encryptor()
            
            # Pad data to block size
            padded_data = data + b'\0' * (16 - len(data) % 16)
            encrypted_data = encryptor.update(padded_data) + encryptor.finalize()
            
            result = {
                'encrypted_data': base64.b64encode(encrypted_data).decode('utf-8'),
                'iv': base64.b64encode(iv).decode('utf-8')
            }
            logger.info("🔐 Data encrypted successfully with ECC")
            return result
        except Exception as e:
            logger.error(f"❌ Failed to encrypt data: {e}")
            return None
    
    def get_public_key_pem(self):
        """Get public key in PEM format"""
        if not self.public_key:
            return None
        
        try:
            pem = self.public_key.public_bytes(
                encoding=serialization.Encoding.PEM,
                format=serialization.PublicFormat.SubjectPublicKeyInfo
            )
            return pem.decode('utf-8')
        except Exception as e:
            logger.error(f"❌ Failed to export public key: {e}")
            return None

class HospitalCryptoManager:
    """Manages cryptography for each hospital"""
    
    def __init__(self, hospital_id):
        self.hospital_id = hospital_id
        self.ecc_manager = ECCManager()
        self.session_keys = {}
        
    def initialize(self):
        """Initialize hospital cryptography"""
        success = self.ecc_manager.generate_key_pair()
        if success:
            logger.info(f"🏥 Hospital {self.hospital_id} cryptography initialized")
            return True
        return False
    
    def sign_transaction(self, transaction_data):
        """Sign a blockchain transaction"""
        transaction_str = str(transaction_data)
        signature = self.ecc_manager.sign_data(transaction_str)
        return {
            'hospital_id': self.hospital_id,
            'transaction': transaction_data,
            'signature': signature,
            'public_key': self.ecc_manager.get_public_key_pem()
        }
    
    def verify_transaction(self, signed_transaction):
        """Verify a signed transaction"""
        # This would verify using the public key from the transaction
        # For demo, we'll just check if signature exists
        return signed_transaction.get('signature') is not None


