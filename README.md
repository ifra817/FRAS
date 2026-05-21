# 🔐 BioCrypt - Secure Face Recognition Attendance System

![Version](https://img.shields.io/badge/Version-1.0-blue)
![License](https://img.shields.io/badge/License-MIT-green)
![Python](https://img.shields.io/badge/Python-3.8+-blue)
![Status](https://img.shields.io/badge/Status-Production--Ready-brightgreen)

A **production-grade, cybersecurity-focused** biometric attendance system using face recognition with end-to-end encryption, audit logging, and comprehensive access controls.

## 🎯 Overview

BioCrypt is a **local-only, secure attendance management system** that combines:
- **Biometric Authentication** - Multi-angle face recognition (front, left, right)
- **Data Encryption** - Fernet AES-128 encryption for all biometric data
- **Password Security** - Bcrypt hashing with 12-round cost factor
- **Audit Trail** - JSON-based security event logging for compliance
- **Access Control** - Role-based admin dashboard with brute-force protection
- **Privacy-First** - No raw images stored, only encrypted 128-D embeddings

### Key Highlights
✅ **Zero Cloud Dependency** - All processing local, no external transmission  
✅ **Military-Grade Encryption** - Fernet symmetric encryption (AES-128)  
✅ **Brute-Force Protection** - Account lockout after 5 failed attempts (5 min)  
✅ **Multi-Angle Enrollment** - 3-angle face capture improves accuracy  
✅ **Real-Time Monitoring** - Live security dashboard with event metrics  
✅ **Compliance-Ready** - Audit logs for regulatory requirements  
✅ **Production Code** - Error handling, validation, logging throughout  

---

## 🔐 Security Features

### 1. **Biometric Security**
- **Multi-Angle Enrollment**: Users register from 3 angles (front, left, right)
- **128-D Embeddings**: Captures subtle facial features, never stores raw images
- **Distance Threshold**: Dynamic matching threshold (0.38-0.50) prevents false positives
- **Liveness Detection**: 10-second scan timeout prevents forced authentication

### 2. **Data Encryption**
```
Biometric Data Flow:
Face Capture → Extract 128-D Embedding → Serialize to bytes → 
Encrypt with Fernet (AES-128) → Store in SQLite BLOB
```
- **Algorithm**: Fernet (symmetric encryption, AES-128-CBC)
- **Key Storage**: `.env` file (never committed to git)
- **Serialization**: Pickle protocol for numpy array compatibility

### 3. **Authentication Security**
- **Password Hashing**: Bcrypt with 12-round cost factor (175ms per hash)
- **Account Lockout**: 5 failed attempts → 5-minute account lock
- **Failed Attempt Tracking**: JSON file-based attempt logging
- **Secure Reset**: Auto-unlock after lockout period

### 4. **Audit & Compliance**
```
Every Security Event Logged:
✅ User Registration (success/failure)
✅ Face Recognition (match/no match)
✅ Admin Login (success/failed/blocked)
✅ Attendance Marks
✅ System Lifecycle (startup/shutdown)
✅ Data Exports
```
- **Format**: JSON lines (one event per line)
- **Fields**: timestamp, event_type, user_id, status, details
- **Retention**: All events preserved indefinitely
- **Compliance**: Non-repudiation, accountability, audit trail

### 5. **Access Control**
- **Role-Based**: User (register/scan) vs Admin (manage system)
- **Admin Dashboard**: View logs, export records, manage users
- **Session Isolation**: Admin actions tracked with timestamps
- **Token Revocation**: Logout clears admin context

---

## 📁 Project Structure

```
BioCrypt/
│
├── 📄 main.py                          # CLI Entry point with menu system
├── 📄 face_register.py                 # User registration workflow
├── 📄 face_recogniser.py               # Attendance marking workflow
├── 📄 config.py                        # Configuration & encryption key mgmt
├── 📄 requirements.txt                 # Python dependencies
│
├── 📁 utils/
│   ├── 📄 capture_utils.py             # Webcam & face detection (HOG model)
│   ├── 📄 storage_utils.py             # SQLite CRUD operations
│   ├── 📄 security_utils.py            # Fernet encryption/decryption
│   ├── 📄 admin_utils.py               # Admin auth & dashboard functions
│   ├── 📄 audit_logger.py              # Security event logging
│   ├── 📄 security_rules.py            # Brute-force protection
│   └── 📄 __init__.py
│
├── 📁 data/
│   └── 🗄️  AttendanceDB                # SQLite database (auto-created)
│
├── 📄 .env                             # Encryption key (⚠️ NEVER COMMIT)
├── 📄 .gitignore                       # Git exclusions
├── 📄 .env.example                     # Template for .env
│
├── 📄 README.md                        # This file
├── 📄 SECURITY.md                      # Security architecture details
├── 📄 DEPLOYMENT.md                    # Deployment guide
│
└── 📄 security_audit.log               # Audit trail (auto-created)
```

---

## 🛠️ Tech Stack

| Component | Technology | Purpose |
|-----------|-----------|---------|
| **Runtime** | Python 3.8+ | Core application |
| **Database** | SQLite3 | Local data storage |
| **Encryption** | cryptography (Fernet) | AES-128 encryption |
| **Password Hashing** | bcrypt | Secure credential storage |
| **Face Detection** | dlib (HOG model) | CPU-friendly face detection |
| **Face Recognition** | face_recognition library | 128-D embedding extraction |
| **Computer Vision** | OpenCV (cv2) | Webcam & frame processing |
| **CLI UI** | colorama | Cross-platform terminal colors |
| **Data Format** | JSON | Audit log serialization |

---

## 📋 Database Schema

### Students Table
```sql
CREATE TABLE Students (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    registrationNo TEXT UNIQUE NOT NULL
);
```

### Encodings Table (Encrypted Embeddings)
```sql
CREATE TABLE Encodings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    face_id INTEGER REFERENCES Students(id),
    embeddings BLOB,                    -- Fernet-encrypted 128-D vector
    angle_number INTEGER DEFAULT 1     -- 1=front, 2=left, 3=right
);
```

### Attendance Table (Audit Trail)
```sql
CREATE TABLE Attendance (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER REFERENCES Students(id),
    timestamp TEXT NOT NULL
);
```

### Admin Table (Credentials)
```sql
CREATE TABLE Admin (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL         -- bcrypt hash
);
```

---

## 🚀 Quick Start

### Prerequisites
- Python 3.8 or higher
- Webcam/USB camera
- 500MB disk space
- Windows/Linux/macOS

### Installation

**1. Clone Repository**
```bash
git clone https://github.com/ifra817/BioCrypt.git
cd BioCrypt
```

**2. Create Virtual Environment**
```bash
python -m venv env
```

**3. Activate Virtual Environment**
```bash
# Windows
env\Scripts\activate

# Linux/macOS
source env/bin/activate
```

**4. Install Dependencies**
```bash
pip install -r requirements.txt
```

**5. Create Admin Account (First Run)**
```bash
python
>>> from utils.admin_utils import create_admin_account
>>> create_admin_account("admin", "YourSecurePassword123!")
>>> exit()
```

**6. Run Application**
```bash
python main.py
```

---

## 📖 Usage Guide

### Main Menu
```
╔══════════════════════════════════════════════════╗
║   🔐 BioCrypt - Face Recognition System v1.0   ║
╚══════════════════════════════════════════════════╝
 1. 📝 Register New User
 2. ✅ Mark Attendance (Live Scan)
 3. 🔒 Secure Admin Login
 4. ❌ Exit Terminal Suite
```

### Workflow 1: User Registration
1. Select **Option 1** from main menu
2. Enter **Full Name** and **Registration Number**
3. Capture face from **3 angles**:
   - Angle 1: Look straight (front)
   - Angle 2: Turn 45° left
   - Angle 3: Turn 45° right
4. System encrypts and stores 3 embeddings
5. ✅ Registration complete

### Workflow 2: Mark Attendance
1. Select **Option 2** from main menu
2. Look directly at camera
3. System recognizes face from any angle
4. ✅ Attendance marked with timestamp
5. Event logged to audit trail

### Workflow 3: Admin Dashboard
1. Select **Option 3** from main menu
2. Enter admin username & password
3. Access admin options:
   - 📋 View attendance logs
   - 📊 Export records to CSV
   - 👥 View enrolled users
   - 🔍 View security audit log
   - 🛡️ Security settings & monitoring
   - 🚪 Logout

---

## 🔒 Security Best Practices

### For Deployment

1. **Protect .env File**
   ```bash
   # Never commit encryption key to git
   echo ".env" >> .gitignore
   ```

2. **Strong Admin Password**
   - Minimum 12 characters
   - Mix of uppercase, lowercase, numbers, symbols
   - Example: `P@ssw0rd_BioCrypt_Secure!`

3. **Regular Backups**
   ```bash
   # Backup database weekly
   cp data/AttendanceDB data/AttendanceDB.backup.$(date +%Y%m%d)
   ```

4. **Audit Log Review**
   - Check `security_audit.log` regularly
   - Monitor for failed attempts
   - Export attendance logs monthly

5. **Database Security**
   ```bash
   # Set file permissions (Linux/Mac)
   chmod 600 data/AttendanceDB
   chmod 600 .env
   ```

### For Users

1. **Face Registration**
   - Use good lighting
   - Keep face 30-50cm from camera
   - All 3 angles required for best accuracy

2. **Attendance Scanning**
   - Look directly at camera
   - Good lighting improves recognition
   - Hold face steady for 2 seconds

---

## 📊 Monitoring & Compliance

### Security Audit Log
Every action is logged in `security_audit.log`:

```json
{"timestamp": "2026-05-21 10:15:23", "event_type": "REGISTRATION", "user_id": 1, "status": "SUCCESS", "details": "User: John Doe, RegNo: FA23-001, Templates: 3"}
{"timestamp": "2026-05-21 10:16:45", "event_type": "ATTENDANCE_MARK", "user_id": 1, "status": "SUCCESS", "details": "Match confidence: 95.2%"}
{"timestamp": "2026-05-21 10:17:12", "event_type": "ADMIN_LOGIN", "username": "admin", "status": "SUCCESS", "details": ""}
```

### Metrics Available in Admin Dashboard
- Total security events logged
- Failed authentication attempts
- Today's events count
- Number of enrolled students
- System encryption status

---

## 🧪 Testing

### Test Registration
```bash
python main.py
# Option 1 → Register test user → Capture 3 angles
```

### Test Attendance
```bash
# Option 2 → Should recognize test user
```

### Test Admin Login
```bash
# Option 3 → Username: admin → Password: (your admin password)
# Option 4 → View Security Audit Log
```

### Test Brute Force Protection
```bash
# Try wrong password 5 times
# On 6th attempt → Account locked for 5 minutes
```

---

## 🐛 Troubleshooting

| Issue | Solution |
|-------|----------|
| Webcam not opening | Check permissions, `pip install --upgrade opencv-python` |
| Face not detected | Ensure good lighting, position 30-50cm from camera |
| Encryption error | Delete `data/` folder, regenerate `.env` on next run |
| Admin login fails | Ensure admin account created with `create_admin_account()` |
| Database locked | Close all instances, delete `.db-journal` file |
| Slow recognition | Reduce number of enrolled users or improve lighting |

---

## 📚 Documentation

- **[SECURITY.md](SECURITY.md)** - Detailed security architecture
- **[DEPLOYMENT.md](DEPLOYMENT.md)** - Production deployment guide

---

## 🎓 Cybersecurity Learning Outcomes

This project covers enterprise cybersecurity concepts:

✅ **Biometric Authentication** - Face recognition as auth factor  
✅ **Encryption at Rest** - Fernet AES-128 for data protection  
✅ **Password Security** - Bcrypt hashing best practices  
✅ **Access Control** - Role-based authorization (User vs Admin)  
✅ **Audit Logging** - Non-repudiation & compliance trails  
✅ **Threat Mitigation** - Brute-force protection, timeout logic  
✅ **Secure Coding** - Input validation, error handling, privacy-by-design  
✅ **Database Security** - Proper schema design, FK relationships  

---

## 📝 License

This project is licensed under the MIT License - see LICENSE file for details.

---

## 👥 Contributing

Pull requests welcome! Areas for enhancement:
- Liveness detection (prevent photo spoofing)
- Multi-device enrollment
- Attendance templates (morning/evening sessions)
- Web dashboard (Flask/React)
- Mobile app support

---

## 📞 Support

For issues or questions:
1. Check [Troubleshooting](#-troubleshooting) section
2. Review [SECURITY.md](SECURITY.md) and [DEPLOYMENT.md](DEPLOYMENT.md)
3. Open an issue on GitHub

---

## 🙏 Acknowledgments

- **dlib** - Face detection & recognition engine
- **OpenCV** - Computer vision library
- **cryptography** - Fernet encryption implementation
- **bcrypt** - Secure password hashing
- **colorama** - Cross-platform terminal colors

---

**Version**: 1.0  
**Status**: Production Ready  
**Last Updated**: May 21, 2026  

🔐 *BioCrypt: Secure, Local, Privacy-First Face Recognition Attendance System*
