# 🚀 BioCrypt Deployment Guide

## System Requirements
- Python 3.8+
- Webcam
- 500MB disk space
- Windows/Linux/macOS

## Installation
```bash
git clone https://github.com/ifra817/BioCrypt.git
cd BioCrypt
python -m venv env

# Activate
# Windows: env\Scripts\activate
# Linux/Mac: source env/bin/activate

pip install -r requirements.txt
```

## Initial Setup
```bash
# First run: Creates encryption key & database
python main.py

# Register admin account
# Username: admin
# Password: (create strong password)
```

## Running the System
```bash
python main.py
```

## Security Checklist
- [ ] Encryption key stored in .env (never commit)
- [ ] Database file not in version control
- [ ] Admin password is strong (12+ chars, mixed case)
- [ ] Regular audit log reviews
- [ ] Backup database weekly

## Troubleshooting
- **Webcam not opening**: Check permissions, try `python -m pip install --upgrade opencv-python`
- **Face not detected**: Ensure good lighting, face 30cm from camera
- **Encryption error**: Delete `data/` folder, regenerate .env