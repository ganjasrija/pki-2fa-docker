from cryptography.hazmat.primitives import serialization, hashes
from cryptography.hazmat.primitives.asymmetric import padding, rsa
import base64
import os

def load_private_key(path: str = "student_private.pem"):
    with open(path, "rb") as f:
        return serialization.load_pem_private_key(
            f.read(),
            password=None
        )

def load_public_key(path: str):
    with open(path, "rb") as f:
        return serialization.load_pem_public_key(f.read())

def decrypt_seed(encrypted_seed_b64: str, private_key) -> str:
    """
    Decrypt base64-encoded encrypted seed using RSA/OAEP
    """
    try:
        # 1. Base64 decode
        encrypted_data = base64.b64decode(encrypted_seed_b64)
        
        # 2. Decrypt
        decrypted_data = private_key.decrypt(
            encrypted_data,
            padding.OAEP(
                mgf=padding.MGF1(algorithm=hashes.SHA256()),
                algorithm=hashes.SHA256(),
                label=None
            )
        )
        
        # 3. Decode bytes to utf-8
        seed_hex = decrypted_data.decode('utf-8')
        
        # 4. Validate
        if len(seed_hex) != 64:
            raise ValueError(f"Invalid seed length: {len(seed_hex)}")
        
        try:
            int(seed_hex, 16) # Check if hex
        except ValueError:
            raise ValueError("Seed is not valid hex")
            
        return seed_hex
        
    except Exception as e:
        raise ValueError(f"Decryption failed: {str(e)}")

def sign_message(message: str, private_key) -> bytes:
    """
    Sign a message using RSA-PSS with SHA-256
    """
    # 1. Encode message to bytes (ASCII/UTF-8)
    message_bytes = message.encode('utf-8')
    
    # 2. Sign
    signature = private_key.sign(
        message_bytes,
        padding.PSS(
            mgf=padding.MGF1(hashes.SHA256()),
            salt_length=padding.PSS.MAX_LENGTH
        ),
        hashes.SHA256()
    )
    
    return signature

def encrypt_with_public_key(data: bytes, public_key) -> bytes:
    """
    Encrypt data using RSA/OAEP with public key
    """
    ciphertext = public_key.encrypt(
        data,
        padding.OAEP(
            mgf=padding.MGF1(algorithm=hashes.SHA256()),
            algorithm=hashes.SHA256(),
            label=None
        )
    )
    return ciphertext
