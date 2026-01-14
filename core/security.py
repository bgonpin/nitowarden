import os
import base64
from cryptography.hazmat.primitives.kdf.argon2 import Argon2id
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives import hashes
from cryptography.exceptions import InvalidSignature

class SecurityManager:
    """
    Handles encryption, decryption, and key derivation.
    """
    def __init__(self):
        self.master_key = None
        self.salt_size = 16
        self.nonce_size = 12

    def derive_key(self, password: str, salt: bytes) -> bytes:
        """
        Derives a 32-byte key from the password and salt using Argon2id.
        This is a resource-intensive operation intentionally.
        
        Security parameters (2026 recommendations):
        - Iterations: 4 (increased from 2 for better resistance)
        - Memory: 128 MB (increased from 64MB)
        - Parallelism: 4 threads
        
        Trade-off: ~1-2 seconds on login for significantly better security
        against brute-force attacks.
        """
        kdf = Argon2id(
            salt=salt,
            length=32,
            iterations=4,  # Increased for better security
            lanes=4,
            memory_cost=131072,  # 128MB (doubled from 64MB)
        )
        return kdf.derive(password.encode('utf-8'))

    def generate_salt(self) -> bytes:
        return os.urandom(self.salt_size)

    def set_master_key(self, password: str, salt: bytes):
        """
        Sets the session's master key derived from the given password and salt.
        """
        self.master_key = self.derive_key(password, salt)

    def verify_password(self, password: str, stored_hash: bytes, salt: bytes) -> bool:
        """
        Verifies if the derived key from the logical password matches the stored verification hash.
        Wait, we don't store the key. We usually store a hash of the key or try to decrypt something.
        
        Better approach for verification:
        We store a 'verification_hash' which is SHA256(derived_key).
        If SHA256(derived_new_key) == stored_hash, then the password is correct.
        This way we never store the actual key, and we don't store the password.
        """
        derived_key = self.derive_key(password, salt)
        digest = hashes.Hash(hashes.SHA256())
        digest.update(derived_key)
        computed_hash = digest.finalize()
        return computed_hash == stored_hash

    def get_verification_hash(self, password: str, salt: bytes) -> bytes:
        """
        Returns the hash of the derived key to perform verification.
        """
        derived_key = self.derive_key(password, salt)
        digest = hashes.Hash(hashes.SHA256())
        digest.update(derived_key)
        return digest.finalize()
    
    def encrypt_data(self, plaintext: str) -> str:
        """
        Encrypts plaintext using AES-GCM.
        Returns base64 encoded string containing nonce + ciphertext.
        """
        if not self.master_key:
            raise ValueError("Master key not set. User must login first.")
        
        aesgcm = AESGCM(self.master_key)
        nonce = os.urandom(self.nonce_size)
        ciphertext = aesgcm.encrypt(nonce, plaintext.encode('utf-8'), None)
        
        # Combine nonce + ciphertext and encode to base64 for storage
        return base64.b64encode(nonce + ciphertext).decode('utf-8')

    def decrypt_data(self, encrypted_data: str) -> str:
        """
        Decrypts base64 encoded string.
        Expects nonce + ciphertext.
        """
        if not self.master_key:
            raise ValueError("Master key not set. User must login first.")
        
        try:
            raw_data = base64.b64decode(encrypted_data)
            nonce = raw_data[:self.nonce_size]
            ciphertext = raw_data[self.nonce_size:]
            
            aesgcm = AESGCM(self.master_key)
            plaintext = aesgcm.decrypt(nonce, ciphertext, None)
            return plaintext.decode('utf-8')
        except (InvalidSignature, ValueError):
            return "[Error: Decryption Failed]"

