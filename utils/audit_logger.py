import os
import json
from datetime import datetime

AUDIT_LOG_FILE = "security_audit.log"

def log_security_event(event_type, user_id=None, username=None, status="SUCCESS", details=""):
    """
    Logs all security-critical events for audit trail.
    event_type: 'LOGIN_ATTEMPT', 'REGISTRATION', 'ATTENDANCE_MARK', 'ADMIN_ACCESS', etc.
    """
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    log_entry = {
        "timestamp": timestamp,
        "event_type": event_type,
        "user_id": user_id,
        "username": username,
        "status": status,
        "details": details
    }
    
    # Write to audit log
    with open(AUDIT_LOG_FILE, 'a') as f:
        f.write(json.dumps(log_entry) + "\n")
    
    print(f"📝 [AUDIT] {event_type}: {status}")

def get_audit_logs():
    """Retrieve all audit logs"""
    if not os.path.exists(AUDIT_LOG_FILE):
        return []
    
    logs = []
    with open(AUDIT_LOG_FILE, 'r') as f:
        for line in f:
            try:
                logs.append(json.loads(line))
            except:
                pass
    return logs