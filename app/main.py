from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel
import os
from .utils import crypto, totp

app = FastAPI(title="PKI 2FA Microservice")

# Constants
PRIVATE_KEY_PATH = "student_private.pem"
SEED_FILE_PATH = "/data/seed.txt"
# For local dev fallback if not running in docker/no volume
LOCAL_SEED_FILE_PATH = "seed.txt" 

def get_seed_path():
    if os.path.exists("/data"):
        return SEED_FILE_PATH
    return LOCAL_SEED_FILE_PATH

class EncryptedSeedRequest(BaseModel):
    encrypted_seed: str

class VerifyRequest(BaseModel):
    code: str

@app.post("/decrypt-seed", status_code=status.HTTP_200_OK)
async def decrypt_seed_endpoint(request: EncryptedSeedRequest):
    try:
        if not os.path.exists(PRIVATE_KEY_PATH):
            # Try looking in root if running from app dir
            if os.path.exists(f"../{PRIVATE_KEY_PATH}"):
               pk_path = f"../{PRIVATE_KEY_PATH}"
            elif os.path.exists(f"/app/{PRIVATE_KEY_PATH}"):
               pk_path = f"/app/{PRIVATE_KEY_PATH}"
            else:
               raise HTTPException(status_code=500, detail="Private key not found")
        else:
            pk_path = PRIVATE_KEY_PATH

        private_key = crypto.load_private_key(pk_path)
        decrypted_seed = crypto.decrypt_seed(request.encrypted_seed, private_key)
        
        # Save seed
        seed_path = get_seed_path()
        with open(seed_path, "w") as f:
            f.write(decrypted_seed)
            
        return {"status": "ok"}
    except Exception as e:
        # Check if it was a crypto error or something else
        print(f"Decryption error: {e}")
        raise HTTPException(status_code=500, detail="Decryption failed")

@app.get("/generate-2fa")
async def generate_2fa_endpoint():
    seed_path = get_seed_path()
    if not os.path.exists(seed_path):
        raise HTTPException(status_code=500, detail="Seed not decrypted yet")
        
    try:
        with open(seed_path, "r") as f:
            hex_seed = f.read().strip()
            
        return totp.generate_totp_code(hex_seed)
    except Exception as e:
        print(f"Generation error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/verify-2fa")
async def verify_2fa_endpoint(request: VerifyRequest):
    if not request.code:
        raise HTTPException(status_code=400, detail="Missing code")
        
    seed_path = get_seed_path()
    if not os.path.exists(seed_path):
        raise HTTPException(status_code=500, detail="Seed not decrypted yet")
        
    try:
        with open(seed_path, "r") as f:
            hex_seed = f.read().strip()
            
        is_valid = totp.verify_totp_code(hex_seed, request.code)
        return {"valid": is_valid}
    except Exception as e:
         print(f"Verification error: {e}")
         raise HTTPException(status_code=500, detail=str(e))
