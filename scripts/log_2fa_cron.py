#!/usr/bin/env python3
import sys
import os
import datetime
# Add parent directory to path to import app modules if needed
# But for simplicity we might just re-implement or call the module logic
# Since this script is running from /app via cron

# We need to import the totp logic. 
# Inside docker, we are at /app. So app.utils should be available if we add /app to path
sys.path.append('/app')

try:
    from app.utils import totp
except ImportError:
    # Fallback for local testing relative path
    sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
    from app.utils import totp

SEED_FILE = "/data/seed.txt"
LOG_FILE = "/cron/last_code.txt"

# Local fallback
if not os.path.exists("/data"):
    SEED_FILE = "seed.txt"
    LOG_FILE = "cron_log.txt"

def main():
    if not os.path.exists(SEED_FILE):
        print(f"Seed file not found at {SEED_FILE}", file=sys.stderr)
        return

    try:
        with open(SEED_FILE, "r") as f:
            hex_seed = f.read().strip()
            
        result = totp.generate_totp_code(hex_seed)
        code = result["code"]
        
        # Get UTC timestamp
        now = datetime.datetime.now(datetime.timezone.utc)
        timestamp = now.strftime("%Y-%m-%d %H:%M:%S")
        
        log_entry = f"{timestamp} - 2FA Code: {code}"
        print(log_entry) # This goes to stdout, which cron redirects to the log file per our config
        
    except Exception as e:
        print(f"Error generating cron log: {e}", file=sys.stderr)

if __name__ == "__main__":
    main()
