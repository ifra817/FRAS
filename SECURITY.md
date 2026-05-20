# 🔐 BioCrypt Security Architecture

## Data Protection
- **Encryption**: Fernet symmetric encryption for face embeddings (AES-128)
- **Hashing**: Bcrypt salted hashing for admin passwords (12-round cost factor)
- **Storage**: SQLite database with no sensitive data in plain text

## Access Control
- **Admin Authentication**: Multi-factor validation with bcrypt
- **Account Lockout**: 5-attempt limit with 5-minute lockout period
- **Audit Trail**: JSON-based security event logging for compliance

## Biometric Security
- **Multi-angle Enrollment**: 3-angle face capture (front, left, right) reduces spoofing
- **Distance Threshold**: Configurable matching threshold (0.38-0.50) prevents false positives
- **Timeout Protection**: 10-second scan timeout prevents forced authentication

## Privacy Compliance
- **No Raw Images**: Only 128-D embeddings stored, never raw face images
- **Local-Only**: No cloud transmission, all data stays on device
- **User Consent**: Explicit registration consent before enrollment

## Audit & Monitoring
- Real-time security event logging
- Admin activity tracking
- Failed authentication monitoring
- Attendance audit trail for accountability