# Licensing System Documentation

## Table of Contents

1. [Overview](#overview)
2. [Architecture](#architecture)
3. [Security Considerations](#security-considerations)
4. [Backend Setup](#backend-setup)
5. [Frontend Setup](#frontend-setup)
6. [Offline License Generation](#offline-license-generation)
7. [License Workflow](#license-workflow)
8. [Operating the UI](#operating-the-ui)
9. [Troubleshooting](#troubleshooting)
10. [Best Practices](#best-practices)

---

## Overview

The licensing system provides a secure, offline-capable mechanism for controlling software access through cryptographically signed licenses. It supports:

- **MAC Address Binding**: Licenses are tied to specific hardware
- **Time-Based Expiration**: Licenses expire after a specified date
- **Time Rollback Detection**: Prevents circumvention via system clock manipulation
- **RSA Cryptography**: Ensures license integrity and authenticity
- **Offline Validation**: No internet connection required for license verification

### Key Components

- **Backend API** (Python/Flask): Validates licenses and enforces licensing rules
- **Frontend UI** (Node.js/React): Provides interface for license upload and status viewing
- **License Generator** (Python): Offline tool for creating signed licenses
- **RSA Key Pair**: Public key on servers, private key secured offline

---

## Architecture

### System Components

```
┌─────────────────┐
│ License         │
│ Generator       │ (Offline, with private key)
│ (Python CLI)    │
└────────┬────────┘
         │ Generates signed license
         ▼
┌─────────────────┐
│ license.dat     │
│ (Signed file)   │
└────────┬────────┘
         │ Uploaded via UI or copied to server
         ▼
┌─────────────────┐      ┌─────────────────┐
│ Frontend UI     │◄────►│ Backend API     │
│ (React/Vue)     │      │ (Flask)         │
└─────────────────┘      └────────┬────────┘
                                  │
                         Validates with public key
                                  │
                         ┌────────▼────────┐
                         │ license.dat     │
                         │ + public.pem    │
                         └─────────────────┘
```

### Data Flow

1. **License Request**: Client identifies MAC address(es) for licensing
2. **License Generation**: Operator uses offline generator with private key
3. **License Distribution**: `license.dat` file distributed to client
4. **License Upload**: Client uploads license via UI or places file on server
5. **Validation**: Backend validates signature, MAC, expiration, and time consistency
6. **Access Control**: Backend grants/denies access based on license status

### File Structure

```
project/
├── backend/
│   ├── app.py                    # Flask application entry point
│   ├── requirements.txt          # Python dependencies
│   ├── config.py                 # Configuration settings
│   ├── license/
│   │   ├── __init__.py
│   │   ├── validator.py          # License validation logic
│   │   ├── models.py             # License data models
│   │   └── exceptions.py         # Custom exceptions
│   ├── api/
│   │   ├── __init__.py
│   │   ├── routes.py             # API endpoints
│   │   └── middleware.py         # License check middleware
│   ├── keys/
│   │   └── public.pem            # RSA public key (committed)
│   └── data/
│       ├── license.dat           # Current license file (gitignored)
│       └── last_check.json       # Last validation timestamp (gitignored)
├── frontend/
│   ├── package.json              # Node dependencies
│   ├── .env.example              # Environment template
│   ├── src/
│   │   ├── components/
│   │   │   ├── LicenseUpload.jsx # Upload component
│   │   │   └── LicenseStatus.jsx # Status display
│   │   ├── services/
│   │   │   └── api.js            # API client
│   │   └── App.jsx               # Main application
│   └── public/
├── tools/
│   ├── generate_license.py       # License generation script
│   ├── generate_keypair.py       # RSA key pair generator
│   └── keys/
│       └── private.pem           # RSA private key (NEVER commit)
└── docs/
    └── licensing.md              # This file
```

---

## Security Considerations

### RSA Cryptography

- **Algorithm**: RSA-2048 or RSA-4096 for signing
- **Public Key**: Embedded in backend, used for verification
- **Private Key**: Stored securely offline, used only for license generation
- **Digital Signature**: License data is signed with private key, verified with public key

### MAC Address Binding

- **Purpose**: Ties license to specific hardware to prevent unauthorized copying
- **Collection**: Backend collects MAC address(es) of network interface(s)
- **Validation**: License must contain valid MAC address matching server
- **Multi-NIC Support**: License can include multiple MAC addresses for redundancy

### Time Rollback Detection

- **Mechanism**: Backend stores timestamp of last successful validation
- **Detection**: Compares current time with last validation timestamp
- **Prevention**: Rejects license if current time is earlier than last check
- **Storage**: `last_check.json` persists validation history

**Security Note**: Time rollback detection prevents users from:
1. Setting system clock back to extend expired licenses
2. Circumventing time-based restrictions
3. Reusing old license states

### Threat Model

**Protected Against**:
- Unauthorized license copying
- License tampering or modification
- System clock manipulation
- Hardware migration without re-licensing
- License generation without private key

**Not Protected Against** (by design):
- System compromise with root access
- Memory-based attacks on running process
- Social engineering for private key access
- Physical access to private key storage

---

## Backend Setup

### Prerequisites

- Python 3.7 or higher
- pip (Python package manager)
- Virtual environment tool (venv or virtualenv)

### Installation Steps

#### 1. Navigate to Backend Directory

```bash
cd backend/
```

#### 2. Create Virtual Environment

```bash
# Create virtual environment
python3 -m venv venv

# Activate virtual environment
# On Linux/macOS:
source venv/bin/activate

# On Windows:
venv\Scripts\activate
```

#### 3. Install Dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

**Key Dependencies** (`requirements.txt`):
```
Flask==2.3.0
Flask-CORS==4.0.0
cryptography==41.0.0
netifaces==0.11.0
```

#### 4. Configure Environment

Create `.env` file or set environment variables:

```bash
# .env
FLASK_APP=app.py
FLASK_ENV=development
SECRET_KEY=your-secret-key-here
PUBLIC_KEY_PATH=keys/public.pem
LICENSE_FILE_PATH=data/license.dat
LAST_CHECK_PATH=data/last_check.json
```

#### 5. Place RSA Public Key

Copy the RSA public key to the backend:

```bash
# Create keys directory if it doesn't exist
mkdir -p keys/

# Copy public key from license generator
cp /path/to/public.pem keys/public.pem

# Set appropriate permissions (read-only)
chmod 444 keys/public.pem
```

#### 6. Initialize Data Directory

```bash
# Create data directory for license and validation state
mkdir -p data/

# Set appropriate permissions
chmod 755 data/
```

#### 7. Database Initialization (if applicable)

If your backend uses a database for license history:

```bash
# Initialize database
python manage.py db init

# Run migrations
python manage.py db migrate
python manage.py db upgrade
```

#### 8. Run Flask Application

**Development Mode**:
```bash
flask run --host=0.0.0.0 --port=5000
```

**Production Mode** (with Gunicorn):
```bash
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

#### 9. Verify Installation

Test the health endpoint:

```bash
curl http://localhost:5000/api/health
```

Expected response:
```json
{
  "status": "ok",
  "version": "1.0.0"
}
```

### Backend API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/health` | Health check |
| GET | `/api/license/status` | Current license status |
| POST | `/api/license/upload` | Upload license file |
| GET | `/api/license/info` | License details (MAC, expiry) |
| GET | `/api/system/mac` | Get system MAC address(es) |

### Configuration Options

**config.py**:
```python
import os

class Config:
    # Flask settings
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key'
    
    # License settings
    PUBLIC_KEY_PATH = os.environ.get('PUBLIC_KEY_PATH', 'keys/public.pem')
    LICENSE_FILE_PATH = os.environ.get('LICENSE_FILE_PATH', 'data/license.dat')
    LAST_CHECK_PATH = os.environ.get('LAST_CHECK_PATH', 'data/last_check.json')
    
    # Validation settings
    STRICT_TIME_CHECK = True  # Enable time rollback detection
    GRACE_PERIOD_SECONDS = 300  # 5 minutes grace for clock skew
    
    # MAC address settings
    INTERFACE_BLACKLIST = ['lo', 'docker0']  # Ignore these interfaces
```

---

## Frontend Setup

### Prerequisites

- Node.js 16.x or higher
- npm or yarn package manager

### Installation Steps

#### 1. Navigate to Frontend Directory

```bash
cd frontend/
```

#### 2. Install Dependencies

Using npm:
```bash
npm install
```

Using yarn:
```bash
yarn install
```

**Key Dependencies** (`package.json`):
```json
{
  "dependencies": {
    "react": "^18.2.0",
    "react-dom": "^18.2.0",
    "axios": "^1.4.0",
    "react-router-dom": "^6.14.0"
  },
  "devDependencies": {
    "vite": "^4.4.0",
    "@vitejs/plugin-react": "^4.0.0"
  }
}
```

#### 3. Environment Configuration

Create `.env` file from template:

```bash
cp .env.example .env
```

Edit `.env` with your settings:

```bash
# Backend API URL
VITE_API_BASE_URL=http://localhost:5000/api

# Application settings
VITE_APP_TITLE=License Management System
VITE_MAX_FILE_SIZE=1048576  # 1MB
```

#### 4. Development Build

Start development server with hot reload:

```bash
npm run dev
# or
yarn dev
```

Access at: `http://localhost:3000`

#### 5. Production Build

Build optimized production bundle:

```bash
npm run build
# or
yarn build
```

Output directory: `dist/`

Serve production build:

```bash
npm run preview
# or
yarn preview
```

#### 6. Production Deployment

**Option A: Static Hosting (Nginx, Apache)**

```bash
# Build production bundle
npm run build

# Copy to web server
cp -r dist/* /var/www/html/

# Nginx configuration example
server {
    listen 80;
    server_name example.com;
    root /var/www/html;
    
    location / {
        try_files $uri $uri/ /index.html;
    }
    
    location /api {
        proxy_pass http://localhost:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

**Option B: Docker Container**

```dockerfile
# Dockerfile
FROM node:16-alpine AS build
WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY . .
RUN npm run build

FROM nginx:alpine
COPY --from=build /app/dist /usr/share/nginx/html
COPY nginx.conf /etc/nginx/conf.d/default.conf
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
```

### Frontend Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `VITE_API_BASE_URL` | Backend API base URL | `http://localhost:5000/api` |
| `VITE_APP_TITLE` | Application title | `License Management` |
| `VITE_MAX_FILE_SIZE` | Max upload file size (bytes) | `1048576` (1MB) |
| `VITE_POLLING_INTERVAL` | Status polling interval (ms) | `30000` (30s) |

---

## Offline License Generation

### Overview

License generation is performed **offline** using a secure workstation with access to the RSA private key. This ensures the private key never exists on production servers.

### Prerequisites

- Python 3.7 or higher
- RSA private key (`private.pem`)
- License generation script (`generate_license.py`)

### Step 1: Generate RSA Key Pair

**First-time setup only** - generate a new RSA key pair:

```bash
cd tools/
python generate_keypair.py
```

Script options:
```bash
python generate_keypair.py --key-size 4096 --output-dir keys/
```

**Output**:
- `keys/private.pem` - Private key (keep secure!)
- `keys/public.pem` - Public key (distribute to servers)

**Key Size Recommendations**:
- **RSA-2048**: Adequate security for most use cases
- **RSA-4096**: Enhanced security for high-value systems (slower)

### Step 2: Secure Private Key Storage

**Critical**: Store private key securely!

```bash
# Set restrictive permissions
chmod 400 keys/private.pem

# Recommended: Encrypt with password
openssl rsa -aes256 -in keys/private.pem -out keys/private_encrypted.pem

# Recommended: Store on encrypted volume or HSM
# - Hardware Security Module (HSM)
# - Encrypted USB drive
# - Password-protected encrypted file system
```

### Step 3: Distribute Public Key

Copy public key to all servers that need to validate licenses:

```bash
# Copy to backend server
scp keys/public.pem user@backend-server:/app/backend/keys/public.pem

# Or include in version control (safe - public key)
git add backend/keys/public.pem
git commit -m "Add RSA public key for license validation"
```

### Step 4: Run License Generator

Generate a license for a specific MAC address and expiration date:

```bash
cd tools/
python generate_license.py \
    --mac-address "00:11:22:33:44:55" \
    --expiry-date "2025-12-31" \
    --private-key keys/private.pem \
    --output license.dat
```

**Parameters**:

| Parameter | Required | Description | Example |
|-----------|----------|-------------|---------|
| `--mac-address` | Yes | Target MAC address(es), comma-separated | `"00:11:22:33:44:55,AA:BB:CC:DD:EE:FF"` |
| `--expiry-date` | Yes | License expiration date | `"2025-12-31"` or `"2025-12-31 23:59:59"` |
| `--private-key` | Yes | Path to RSA private key | `keys/private.pem` |
| `--output` | No | Output file path | `license.dat` (default) |
| `--license-type` | No | License type/tier | `standard`, `enterprise` |
| `--metadata` | No | Additional JSON metadata | `'{"client": "ACME Corp"}'` |

**Example with Multiple MACs**:
```bash
python generate_license.py \
    --mac-address "00:11:22:33:44:55,AA:BB:CC:DD:EE:FF" \
    --expiry-date "2025-12-31 23:59:59" \
    --private-key keys/private.pem \
    --license-type enterprise \
    --metadata '{"client": "ACME Corp", "max_users": 100}' \
    --output acme_corp_license.dat
```

**Interactive Mode** (if implemented):
```bash
python generate_license.py --interactive
```

Will prompt for:
1. MAC address(es)
2. Expiration date
3. License type
4. Additional metadata
5. Output filename

### Step 5: Verify Generated License

Optionally verify the license before distribution:

```bash
python verify_license.py \
    --license license.dat \
    --public-key ../backend/keys/public.pem \
    --mac-address "00:11:22:33:44:55"
```

**Expected Output**:
```
✓ Signature valid
✓ MAC address matches
✓ License not expired
✓ Time rollback check passed

License Details:
  MAC Address(es): 00:11:22:33:44:55
  Expiry Date: 2025-12-31 23:59:59
  License Type: enterprise
  Issued: 2024-01-15 10:30:00
```

### License File Format

The `license.dat` file contains:

```
{
  "mac_addresses": ["00:11:22:33:44:55"],
  "expiry_date": "2025-12-31T23:59:59",
  "license_type": "enterprise",
  "issued_at": "2024-01-15T10:30:00",
  "metadata": {
    "client": "ACME Corp",
    "max_users": 100
  },
  "signature": "base64-encoded-rsa-signature"
}
```

**Important**: Do not manually edit `license.dat` - any modification will invalidate the signature.

---

## License Workflow

### Complete End-to-End Process

#### Phase 1: License Request

1. **Client identifies hardware**:
   - Access backend API: `GET /api/system/mac`
   - Note down MAC address(es) shown
   
2. **Client submits license request**:
   - Email/ticket to license administrator
   - Include: MAC address(es), desired expiration, organization details

#### Phase 2: License Generation (Administrator)

3. **Administrator generates license offline**:
   ```bash
   cd tools/
   python generate_license.py \
       --mac-address "client-mac-address" \
       --expiry-date "2025-12-31" \
       --private-key keys/private.pem \
       --output client_license.dat
   ```

4. **Administrator distributes license**:
   - Email `client_license.dat` to client (secure channel)
   - Or provide via secure file sharing (SFTP, encrypted storage)

#### Phase 3: License Installation (Client)

**Option A: Via Web UI**
5. **Client uploads license through frontend**:
   - Navigate to License Management page
   - Click "Upload License" button
   - Select `license.dat` file
   - Click "Submit"
   - View confirmation message

**Option B: Manual File Placement**
5. **Client places license file on server**:
   ```bash
   # Copy to backend data directory
   scp license.dat user@server:/app/backend/data/license.dat
   
   # Set appropriate permissions
   chmod 644 /app/backend/data/license.dat
   
   # Restart backend to reload license
   systemctl restart backend-api
   ```

#### Phase 4: Validation

6. **Backend validates license automatically**:
   - Verifies RSA signature with public key
   - Checks MAC address matches system
   - Checks expiration date
   - Checks for time rollback
   - Updates `last_check.json`

7. **Frontend displays license status**:
   - Green: "Licensed - Valid until 2025-12-31"
   - Yellow: "License expiring soon (< 30 days)"
   - Red: "No valid license" or error message

#### Phase 5: Ongoing Operation

8. **Automatic validation on each request**:
   - Backend middleware validates license for protected endpoints
   - Returns 403 Forbidden if license invalid
   - Updates last validation timestamp

9. **License expiration handling**:
   - Warning notifications 30, 14, 7, 1 days before expiry
   - Grace period (configurable) after expiration
   - Hard cutoff after grace period

### Renewal Process

When license is expiring:

1. Client requests renewal (Phase 1)
2. Administrator generates new license with extended expiry (Phase 2)
3. Client uploads new license - **overwrites old one** (Phase 3)
4. No service interruption if done before expiration

---

## Operating the UI

### Accessing the Interface

Navigate to the frontend URL (e.g., `http://localhost:3000` or `https://your-domain.com`)

### License Status Dashboard

**Main Dashboard View**:

```
┌─────────────────────────────────────────┐
│  License Management System              │
├─────────────────────────────────────────┤
│  Current Status: ● LICENSED             │
│  Expires: 2025-12-31 23:59:59          │
│  Days Remaining: 687                    │
│                                         │
│  System MAC: 00:11:22:33:44:55         │
│  License Type: Enterprise               │
│                                         │
│  [View Details] [Upload New License]   │
└─────────────────────────────────────────┘
```

**Status Indicators**:
- 🟢 **LICENSED** (Green): Valid license, not expiring soon
- 🟡 **EXPIRING_SOON** (Yellow): Valid but expires within 30 days
- 🔴 **EXPIRED** (Red): License has expired
- 🔴 **INVALID** (Red): License validation failed
- ⚪ **NO_LICENSE** (Gray): No license file found

### Uploading a License

1. **Click "Upload New License" button**
2. **File selection dialog appears**:
   - Select `license.dat` file from disk
   - Maximum file size: 1MB
   - Only `.dat` files accepted

3. **Upload progress**:
   - Progress bar shows upload status
   - "Validating license..." message during backend validation

4. **Result messages**:
   - ✅ **Success**: "License uploaded and validated successfully"
   - ❌ **Error**: Specific error message (see Status Codes below)

### Viewing License Details

Click "View Details" to see:

```
License Information
─────────────────────────────────────────
MAC Address(es):     00:11:22:33:44:55
Issued Date:         2024-01-15 10:30:00
Expiry Date:         2025-12-31 23:59:59
Days Remaining:      687
License Type:        enterprise
Client:              ACME Corp

Validation History
─────────────────────────────────────────
Last Checked:        2024-01-16 14:23:45
Status:              Valid
Signature:           Verified ✓
MAC Match:           Verified ✓
Time Rollback:       Not Detected ✓
```

### Status Codes and Messages

| Code | Message | Meaning | Action Required |
|------|---------|---------|----------------|
| `LICENSE_VALID` | License is valid | All checks passed | None |
| `LICENSE_EXPIRING` | License expires in X days | Approaching expiration | Request renewal |
| `LICENSE_EXPIRED` | License has expired | Past expiration date | Upload new license |
| `SIGNATURE_INVALID` | Invalid signature | File tampered or wrong key | Get valid license |
| `MAC_MISMATCH` | MAC address does not match | License for different hardware | Request correct license |
| `TIME_ROLLBACK` | System time rollback detected | Clock set backwards | Contact support |
| `FILE_NOT_FOUND` | No license file found | No license uploaded | Upload license |
| `PARSE_ERROR` | Cannot parse license file | Corrupted file | Re-upload license |

### Interpreting Error Messages

**"Invalid signature"**:
- License file has been modified
- Wrong public key on server
- File corrupted during transfer
- **Solution**: Re-download and re-upload original license file

**"MAC address mismatch"**:
- License was issued for different hardware
- Multiple network interfaces - wrong one selected
- **Solution**: Request new license with correct MAC address(es)

**"License expired"**:
- Past expiration date
- **Solution**: Request renewal license

**"System time rollback detected"**:
- Server clock was set backwards
- Possible tampering attempt
- **Solution**: 
  1. Verify system time is correct
  2. If legitimate time adjustment, delete `last_check.json` (requires server access)
  3. Contact support for assistance

**"Upload failed"**:
- Network error
- Backend not reachable
- File too large
- **Solution**: Check network connection, verify backend is running

---

## Troubleshooting

### Common Issues and Solutions

#### 1. MAC Address Mismatch

**Symptom**: `MAC_MISMATCH` error when uploading license

**Causes**:
- License generated for different MAC address
- Server has multiple network interfaces
- Network interface changed (hardware replaced)

**Solutions**:

```bash
# Check all MAC addresses on system
curl http://localhost:5000/api/system/mac

# Output example:
{
  "mac_addresses": {
    "eth0": "00:11:22:33:44:55",
    "eth1": "AA:BB:CC:DD:EE:FF",
    "wlan0": "11:22:33:44:55:66"
  }
}

# Request new license with correct MAC address(es)
# Recommend including all physical interfaces in license
```

#### 2. Expired License

**Symptom**: `LICENSE_EXPIRED` status, API returns 403 Forbidden

**Solutions**:
- Request renewal license from administrator
- Upload new license file before expiration to avoid downtime
- Check if grace period is configured in `config.py`

#### 3. Time Rollback Detection

**Symptom**: `TIME_ROLLBACK` error after system time change

**Causes**:
- System clock set backwards (manual or NTP correction)
- Restore from backup with old timestamp
- Time zone change

**Solutions**:

**Option A: Reset last check (requires server access)**
```bash
# Stop backend
systemctl stop backend-api

# Delete last check file
rm /app/backend/data/last_check.json

# Start backend
systemctl start backend-api

# Re-upload license via UI
```

**Option B: Disable strict time checking (not recommended for production)**
```python
# config.py
STRICT_TIME_CHECK = False
```

**Option C: Adjust grace period for legitimate clock drift**
```python
# config.py
GRACE_PERIOD_SECONDS = 3600  # Allow 1 hour grace
```

#### 4. Invalid Signature

**Symptom**: `SIGNATURE_INVALID` error

**Causes**:
- License file modified or corrupted
- Wrong public key on server
- Different key pair used for generation

**Solutions**:

```bash
# Verify public key is correct
cat backend/keys/public.pem

# Should match public key from license generation
# Re-download license file from administrator
# Verify file integrity (checksum)
sha256sum license.dat

# Upload unmodified license file
```

#### 5. Backend Not Starting

**Symptom**: Flask app crashes or won't start

**Common Causes & Solutions**:

**Missing dependencies**:
```bash
pip install -r requirements.txt
```

**Public key not found**:
```bash
# Check path in config.py matches actual location
ls -la backend/keys/public.pem

# Create keys directory if missing
mkdir -p backend/keys/
```

**Port already in use**:
```bash
# Check what's using port 5000
lsof -i :5000

# Use different port
flask run --port=5001
```

**Permission errors**:
```bash
# Ensure proper permissions
chmod 755 backend/data/
chmod 644 backend/data/license.dat
chmod 444 backend/keys/public.pem
```

#### 6. Frontend Cannot Connect to Backend

**Symptom**: UI shows "Cannot connect to server" or network errors

**Solutions**:

```bash
# Check backend is running
curl http://localhost:5000/api/health

# Check CORS configuration in backend
# backend/app.py should have:
from flask_cors import CORS
CORS(app)

# Update frontend .env with correct API URL
# frontend/.env
VITE_API_BASE_URL=http://correct-backend-url:5000/api

# Rebuild frontend
cd frontend/
npm run build
```

#### 7. License File Upload Fails

**Symptom**: Upload button doesn't work or file rejected

**Solutions**:

```bash
# Check file size (should be < 1MB)
ls -lh license.dat

# Verify file format (should be JSON)
cat license.dat | python -m json.tool

# Check browser console for JavaScript errors
# F12 -> Console tab

# Try manual upload via API
curl -X POST http://localhost:5000/api/license/upload \
  -F "file=@license.dat"
```

#### 8. License Generation Fails

**Symptom**: `generate_license.py` script errors

**Solutions**:

```bash
# Check Python version (3.7+)
python --version

# Install cryptography library
pip install cryptography

# Verify private key format
openssl rsa -in keys/private.pem -check

# Check private key permissions (should be readable)
chmod 400 keys/private.pem

# Run with verbose output
python generate_license.py --verbose --mac-address "..." --expiry-date "..."
```

### Debug Mode

Enable debug mode for detailed logging:

**Backend (config.py)**:
```python
DEBUG = True
LOG_LEVEL = "DEBUG"
```

**Run with debug output**:
```bash
export FLASK_DEBUG=1
flask run
```

**View logs**:
```bash
tail -f /var/log/backend-api.log
```

### Health Check Endpoints

Verify system health:

```bash
# Backend health
curl http://localhost:5000/api/health

# License status
curl http://localhost:5000/api/license/status

# System information
curl http://localhost:5000/api/system/mac
```

---

## Best Practices

### Private Key Security

**Critical: Protecting the Private Key**

The private key is the foundation of license security. Compromise means anyone can generate valid licenses.

**Storage**:
- ✅ **DO**: Store on encrypted, offline system
- ✅ **DO**: Use Hardware Security Module (HSM) for enterprise
- ✅ **DO**: Encrypt with strong passphrase
- ✅ **DO**: Limit access to authorized personnel only
- ❌ **DON'T**: Store on production servers
- ❌ **DON'T**: Commit to version control
- ❌ **DON'T**: Email or transfer unencrypted
- ❌ **DON'T**: Store on shared drives

**Access Control**:
```bash
# Set restrictive permissions
chmod 400 private.pem
chown license-admin:license-admin private.pem

# Audit access
auditctl -w /path/to/private.pem -p rwa
```

**Backup**:
```bash
# Encrypted backup to secure location
gpg --encrypt --recipient admin@company.com private.pem
# Store private.pem.gpg in safe location

# Multiple copies in different secure locations
# - Encrypted USB in safe
# - Encrypted backup server
# - Key escrow service
```

### License File Security

**Storage**:
- ✅ **DO**: Add `license.dat` to `.gitignore`
- ✅ **DO**: Set read-only permissions: `chmod 444 license.dat`
- ✅ **DO**: Backup licenses with expiration tracking
- ❌ **DON'T**: Commit licenses to public repositories
- ❌ **DON'T**: Share licenses between installations without authorization

**.gitignore**:
```gitignore
# License files
backend/data/license.dat
backend/data/last_check.json
tools/keys/private.pem
*.dat
last_check.json
```

### Validation State Security

**`last_check.json` Protection**:
- Store in protected directory (not web-accessible)
- Regular backups to prevent time rollback exploits
- Monitor for unauthorized modifications

```bash
# Set immutable flag (Linux)
chattr +i /app/backend/data/last_check.json

# Remove immutable when legitimate update needed
chattr -i /app/backend/data/last_check.json
```

### Operational Security

**License Distribution**:
- Use secure channels (encrypted email, SFTP, secure file sharing)
- Verify recipient identity before sending
- Document license distribution (audit trail)
- Use unique identifiers or watermarks if possible

**License Management**:
- Maintain registry of issued licenses (offline)
- Track: Client, MAC address, issue date, expiry date, renewal status
- Set reminders for upcoming expirations
- Establish renewal process and communication plan

**Access Control**:
- Restrict backend API access (firewall, authentication)
- Implement API authentication for sensitive endpoints
- Log all license validation attempts
- Monitor for unusual patterns (repeated failures)

### Monitoring and Alerting

**Set up monitoring for**:

```python
# Example monitoring checks
- License expiration alerts (30, 14, 7, 1 days before)
- Time rollback detection events
- Failed validation attempts (potential attack)
- MAC address mismatches (hardware change)
- Backend service health
```

**Alerting**:
```bash
# Example cron job for expiration alerts
0 9 * * * /app/scripts/check_license_expiry.sh

# Email alert if < 30 days remaining
```

### Deployment Checklist

Before deploying to production:

- [ ] Public key deployed to backend
- [ ] Private key secured offline (never on server)
- [ ] `.gitignore` configured for sensitive files
- [ ] `license.dat` and `last_check.json` directories created with correct permissions
- [ ] Backend configuration reviewed (secret key, paths)
- [ ] Frontend environment variables configured
- [ ] CORS configured correctly for production domain
- [ ] SSL/TLS enabled (HTTPS)
- [ ] Firewall rules configured
- [ ] Backup procedures established
- [ ] Monitoring and alerting configured
- [ ] Documentation reviewed by team
- [ ] License administrator trained on generation process
- [ ] End users trained on license upload process

### Backup and Disaster Recovery

**What to Backup**:
1. **Private Key** (encrypted, multiple secure locations)
2. **Public Key** (safe to store in version control)
3. **License Files** (`license.dat` with metadata)
4. **Validation State** (`last_check.json`)
5. **License Registry** (offline spreadsheet/database)

**Backup Frequency**:
- Private key: One-time secure storage
- License files: After each new license generation
- Validation state: Daily automated backups
- License registry: After each license issued/renewed

**Recovery Scenarios**:

**Lost Private Key**:
- ⚠️ **Critical**: Cannot generate new licenses
- **Recovery**: Restore from encrypted backup
- **Prevention**: Multiple encrypted backups in secure locations

**Lost Public Key**:
- 🔧 **Low Impact**: Can regenerate from private key
- **Recovery**: `openssl rsa -in private.pem -pubout -out public.pem`

**Server Compromise**:
- ⚠️ **High Impact**: Assume license files may be compromised
- **Recovery**: 
  1. Restore from clean backup
  2. Consider regenerating key pair if private key was on server (shouldn't be!)
  3. Audit all issued licenses

**Time Rollback State Corruption**:
- 🔧 **Medium Impact**: Delete `last_check.json` and re-upload license
- **Prevention**: Regular backups of `last_check.json`

### Maintenance

**Regular Tasks**:

| Task | Frequency | Responsibility |
|------|-----------|----------------|
| Review expiring licenses | Weekly | License Admin |
| Process renewal requests | As needed | License Admin |
| Backup license registry | Weekly | Ops Team |
| Review validation logs | Monthly | Security Team |
| Update dependencies | Quarterly | Dev Team |
| Security audit | Annually | Security Team |
| Test disaster recovery | Annually | Ops Team |

**Quarterly Maintenance**:
```bash
# Update backend dependencies
cd backend/
pip list --outdated
pip install --upgrade package-name

# Update frontend dependencies
cd frontend/
npm outdated
npm update

# Review and test
npm run build
flask run
```

### Security Auditing

**Regular Security Checks**:

```bash
# Check file permissions
find backend/ -type f -name "*.py" -exec ls -l {} \;

# Review access logs
grep "license" /var/log/backend-api.log | grep "FAIL"

# Check for exposed keys
git log --all --full-history -- "*.pem"

# Dependency vulnerability scan
pip-audit
npm audit
```

### Key Rotation

If private key compromise suspected:

1. **Generate new key pair**
2. **Deploy new public key to all servers**
3. **Regenerate all active licenses with new private key**
4. **Distribute new licenses to clients**
5. **Revoke old public key after transition period**
6. **Document incident and lessons learned**

---

## Appendix

### File Templates

**backend/requirements.txt**:
```
Flask==2.3.0
Flask-CORS==4.0.0
cryptography==41.0.0
netifaces==0.11.0
python-dotenv==1.0.0
gunicorn==21.2.0
```

**frontend/.env.example**:
```bash
VITE_API_BASE_URL=http://localhost:5000/api
VITE_APP_TITLE=License Management System
VITE_MAX_FILE_SIZE=1048576
VITE_POLLING_INTERVAL=30000
```

**backend/.gitignore**:
```gitignore
# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
venv/
env/

# License files
data/license.dat
data/last_check.json
keys/private.pem

# Environment
.env
.env.local

# IDE
.vscode/
.idea/
*.swp
```

### Reference Commands

**Quick Reference Card**:

```bash
# Backend
cd backend/
source venv/bin/activate
flask run --host=0.0.0.0 --port=5000

# Frontend
cd frontend/
npm install
npm run dev

# License Generation
cd tools/
python generate_license.py --mac-address "XX:XX:XX:XX:XX:XX" \
    --expiry-date "YYYY-MM-DD" --private-key keys/private.pem

# Check License Status
curl http://localhost:5000/api/license/status

# Get System MAC
curl http://localhost:5000/api/system/mac

# Upload License via API
curl -X POST http://localhost:5000/api/license/upload \
    -F "file=@license.dat"
```

### Support and Contact

For questions or issues:

1. **Check this documentation first**
2. **Review troubleshooting section**
3. **Check application logs**
4. **Contact system administrator**
5. **For license generation issues**: Contact license administrator

### Version History

| Version | Date | Changes |
|---------|------|---------|
| 1.0.0 | 2024-01-15 | Initial documentation |

---

## Summary

This licensing system provides robust, offline-capable software licensing with:

- **Security**: RSA-2048/4096 cryptographic signatures
- **Hardware Binding**: MAC address enforcement
- **Time Control**: Expiration dates and rollback detection
- **Ease of Use**: Web UI for license management
- **Offline Operation**: No internet dependency for validation

**Key Takeaways**:
1. Private key must be secured offline - compromise invalidates security
2. License generation is offline process with secured workstation
3. Time rollback detection prevents clock manipulation
4. MAC binding prevents unauthorized license copying
5. Regular monitoring and renewal processes ensure continuous operation

For any questions or clarifications, refer to the specific sections above or contact your system administrator.
