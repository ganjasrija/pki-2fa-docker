import sys
import os
import base64
import subprocess

# Add parent dir to path to find app
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

try:
    from app.utils import crypto
except ImportError:
    print("Could not import app.utils.crypto. Make sure you are in the project root or scripts folder.")
    sys.exit(1)

def generate_proof():
    # 1. Get current commit hash
    try:
        commit_hash = subprocess.check_output(['git', 'log', '-1', '--format=%H']).decode('utf-8').strip()
    except subprocess.CalledProcessError:
        print("Error: Not a git repository or no commits found.")
        sys.exit(1)
        
    print(f"Commit Hash: {commit_hash}")
    
    # 2. Load private key
    try:
        private_key = crypto.load_private_key("student_private.pem")
    except FileNotFoundError:
        print("Error: student_private.pem not found.")
        sys.exit(1)
        
    # 3. Sign commit hash
    signature = crypto.sign_message(commit_hash, private_key)
    
    # 4. Encrypt signature with instructor public key
    try:
        instructor_pub_key = crypto.load_public_key("instructor_public.pem")
    except FileNotFoundError:
        print("Error: instructor_public.pem not found. Please download it and save it to the project root.")
        return

    encrypted_signature = crypto.encrypt_with_public_key(signature, instructor_pub_key)
    
    # 5. Base64 encode
    encoded_sig = base64.b64encode(encrypted_signature).decode('utf-8')
    
    # Remove newlines just in case
    encoded_sig = encoded_sig.replace('\n', '')
    
    print("\n=== COMMIT PROOF ===")
    print(f"Commit Hash: {commit_hash}")
    print(f"Encrypted Signature: {encoded_sig}")
    print("====================")
    
    # Verify we can encode/decode
    print(f"\nSignature Length: {len(encoded_sig)}")

if __name__ == "__main__":
    generate_proof()
