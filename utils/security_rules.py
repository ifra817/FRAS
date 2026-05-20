import os
import json
from datetime import datetime, timedelta

FAILED_ATTEMPTS_FILE = "failed_attempts.json"
MAX_FAILED_ATTEMPTS = 5
LOCKOUT_DURATION = 300  # 5 minutes

def log_failed_attempt(username):
    """Track failed login attempts"""
    data = {}
    if os.path.exists(FAILED_ATTEMPTS_FILE):
        with open(FAILED_ATTEMPTS_FILE, 'r') as f:
            data = json.load(f)
    
    if username not in data:
        data[username] = {"attempts": 0, "locked_until": None}
    
    data[username]["attempts"] += 1
    
    if data[username]["attempts"] >= MAX_FAILED_ATTEMPTS:
        lock_until = (datetime.now() + timedelta(seconds=LOCKOUT_DURATION)).isoformat()
        data[username]["locked_until"] = lock_until
        with open(FAILED_ATTEMPTS_FILE, 'w') as f:
            json.dump(data, f)
        return "LOCKED"
    
    with open(FAILED_ATTEMPTS_FILE, 'w') as f:
        json.dump(data, f)
    return "TRACKED"

def is_account_locked(username):
    """Check if account is locked due to failed attempts"""
    if not os.path.exists(FAILED_ATTEMPTS_FILE):
        return False
    
    with open(FAILED_ATTEMPTS_FILE, 'r') as f:
        data = json.load(f)
    
    if username in data and data[username]["locked_until"]:
        locked_until = datetime.fromisoformat(data[username]["locked_until"])
        if datetime.now() < locked_until:
            return True
        else:
            # Unlock
            data[username]["locked_until"] = None
            data[username]["attempts"] = 0
            with open(FAILED_ATTEMPTS_FILE, 'w') as f:
                json.dump(data, f)
    
    return False

def reset_failed_attempts(username):
    """Reset after successful login"""
    if os.path.exists(FAILED_ATTEMPTS_FILE):
        with open(FAILED_ATTEMPTS_FILE, 'r') as f:
            data = json.load(f)
        if username in data:
            data[username] = {"attempts": 0, "locked_until": None}
            with open(FAILED_ATTEMPTS_FILE, 'w') as f:
                json.dump(data, f)