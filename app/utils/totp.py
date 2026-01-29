import pyotp
import base64
import time

def generate_totp_code(hex_seed: str) -> dict:
    """
    Generate current TOTP code from hex seed
    Returns dict with code and remaining validity
    """
    # 1. Convert hex seed to bytes then base32
    seed_bytes = bytes.fromhex(hex_seed)
    base32_seed = base64.b32encode(seed_bytes).decode('utf-8')
    
    # 2. Create TOTP object
    totp = pyotp.TOTP(base32_seed, digits=6, digest='sha1', interval=30)
    
    # 3. Generate code
    code = totp.now()
    
    # 4. Calculate validity
    time_remaining = totp.interval - (int(time.time()) % totp.interval)
    
    return {
        "code": code,
        "valid_for": time_remaining
    }

def verify_totp_code(hex_seed: str, code: str, valid_window: int = 1) -> bool:
    """
    Verify TOTP code with time window tolerance
    """
    try:
        seed_bytes = bytes.fromhex(hex_seed)
        base32_seed = base64.b32encode(seed_bytes).decode('utf-8')
        
        totp = pyotp.TOTP(base32_seed, digits=6, digest='sha1', interval=30)
        
        # verify returns True/False
        return totp.verify(code, valid_window=valid_window)
    except Exception:
        return False
