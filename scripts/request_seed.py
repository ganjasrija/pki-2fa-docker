import requests
import json
import sys
import os

API_URL = "https://eajeyq4r3zljoq4rpovy2nthda0vtjqf.lambda-url.ap-south-1.on.aws"

def request_seed(student_id: str, github_repo_url: str):
    """
    Request encrypted seed from instructor API
    """
    public_key_path = "student_public.pem"
    if not os.path.exists(public_key_path):
        print(f"Error: {public_key_path} not found. Run generate_keys.py first.")
        sys.exit(1)

    with open(public_key_path, "r") as f:
        public_key_pem = f.read()

    # Ensure the key format is what the API expects (with newlines)
    # The instructions say "single line with \n characters", but usually json dump handles this.
    # Let's trust json.dumps to handle the newlines correctly as \n in the string.
    
    payload = {
        "student_id": student_id,
        "github_repo_url": github_repo_url,
        "public_key": public_key_pem
    }

    print(f"Requesting seed for {student_id}...")
    try:
        response = requests.post(API_URL, json=payload, timeout=10)
        response.raise_for_status()
        
        data = response.json()
        if "encrypted_seed" in data:
            with open("encrypted_seed.txt", "w") as f:
                f.write(data["encrypted_seed"])
            print("Success! Saved encrypted_seed.txt")
        else:
            print("Error: API did not return encrypted_seed")
            print(data)
            
    except requests.exceptions.RequestException as e:
        print(f"Request failed: {e}")
        if hasattr(e, 'response') and e.response is not None:
             print(f"Response: {e.response.text}")

if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python request_seed.py <student_id> <github_repo_url>")
        sys.exit(1)
    
    request_seed(sys.argv[1], sys.argv[2])
