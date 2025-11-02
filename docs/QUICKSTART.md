# Licensing System - Quick Start Guide

This is a condensed quick-start guide for the licensing system. For complete details, see [licensing.md](licensing.md).

## 🚀 Setup in 5 Minutes

### 1. Backend Setup

```bash
# Clone and navigate
cd backend/

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Start server
flask run --host=0.0.0.0 --port=5000
```

**Verify**: Visit http://localhost:5000/api/health

### 2. Frontend Setup

```bash
# Navigate to frontend
cd frontend/

# Install dependencies
npm install

# Start development server
npm run dev
```

**Verify**: Visit http://localhost:3000

### 3. Generate License

```bash
# Navigate to tools
cd tools/

# First time: Generate RSA key pair
python generate_keypair.py --key-size 2048 --output-dir keys/

# Generate a license
python generate_license.py \
    --mac-address "00:11:22:33:44:55" \
    --expiry-date "2025-12-31" \
    --private-key keys/private.pem \
    --output license.dat
```

### 4. Deploy License

**Option A - Via UI**:
1. Open frontend in browser
2. Click "Upload License"
3. Select `license.dat` file
4. Submit

**Option B - Via API**:
```bash
curl -X POST http://localhost:5000/api/license/upload -F "file=@license.dat"
```

**Option C - Manual**:
```bash
cp license.dat backend/data/license.dat
```

## 📋 Essential Commands

### Get System MAC Address
```bash
# Via API
curl http://localhost:5000/api/system/mac

# Via system tools (Linux)
ip link show

# Via system tools (Windows)
ipconfig /all

# Via system tools (macOS)
ifconfig
```

### Check License Status
```bash
curl http://localhost:5000/api/license/status
```

### Generate New License
```bash
python tools/generate_license.py \
    --mac-address "XX:XX:XX:XX:XX:XX" \
    --expiry-date "2025-12-31" \
    --private-key tools/keys/private.pem \
    --output new_license.dat
```

## 🔑 Key Files

| File | Location | Purpose | Commit? |
|------|----------|---------|---------|
| `public.pem` | `backend/keys/` | RSA public key for validation | ✅ Yes |
| `private.pem` | `tools/keys/` | RSA private key for generation | ❌ NEVER |
| `license.dat` | `backend/data/` | Current license file | ❌ No |
| `last_check.json` | `backend/data/` | Validation state | ❌ No |

## ⚠️ Common Errors

### "MAC address mismatch"
```bash
# Get correct MAC address
curl http://localhost:5000/api/system/mac

# Generate new license with correct MAC
```

### "Invalid signature"
- Re-download original license file (may be corrupted)
- Verify public key matches private key used for generation

### "License expired"
- Generate new license with future expiry date
- Upload via UI or API

### "Time rollback detected"
```bash
# Delete last check file (requires server access)
rm backend/data/last_check.json

# Re-upload license
```

## 🔒 Security Checklist

- [ ] Private key stored securely offline (NOT on production server)
- [ ] Private key encrypted with strong passphrase
- [ ] Public key deployed to backend
- [ ] `.gitignore` configured (already done)
- [ ] License files excluded from version control
- [ ] Backend runs over HTTPS in production
- [ ] Access controls configured on API endpoints

## 📁 Directory Structure

```
project/
├── backend/                # Flask API
│   ├── app.py
│   ├── requirements.txt
│   ├── keys/
│   │   └── public.pem     # RSA public key
│   └── data/
│       ├── license.dat    # Current license (gitignored)
│       └── last_check.json # Validation state (gitignored)
├── frontend/              # React UI
│   ├── package.json
│   ├── .env              # Config (gitignored)
│   └── src/
├── tools/                # License generation
│   ├── generate_keypair.py
│   ├── generate_license.py
│   └── keys/
│       ├── private.pem   # RSA private key (gitignored)
│       └── public.pem    # Copy for reference
└── docs/
    ├── licensing.md      # Complete documentation
    └── QUICKSTART.md     # This file
```

## 🔄 Typical Workflow

1. **Client requests license**
   - Get MAC address: `curl http://server/api/system/mac`
   - Email MAC to admin

2. **Admin generates license**
   ```bash
   python generate_license.py \
       --mac-address "client-mac" \
       --expiry-date "2025-12-31" \
       --private-key keys/private.pem
   ```

3. **Admin sends license to client**
   - Email `license.dat` (secure channel)

4. **Client uploads license**
   - Via UI or API

5. **System validates and activates**
   - Automatic validation
   - Access granted

## 🆘 Need Help?

- **Setup issues**: See [Backend Setup](licensing.md#backend-setup) or [Frontend Setup](licensing.md#frontend-setup)
- **License generation**: See [Offline License Generation](licensing.md#offline-license-generation)
- **Error messages**: See [Troubleshooting](licensing.md#troubleshooting)
- **Security questions**: See [Security Considerations](licensing.md#security-considerations)
- **Best practices**: See [Best Practices](licensing.md#best-practices)

## 📖 Full Documentation

This is a quick reference. For complete details, see:
- **[licensing.md](licensing.md)** - Complete documentation (100+ pages)
- **[README.md](../README.md)** - Project overview

## 🎯 Next Steps

1. ✅ Complete backend and frontend setup
2. ✅ Generate RSA key pair
3. ✅ Secure private key (offline, encrypted)
4. ✅ Deploy public key to backend
5. ✅ Generate first license
6. ✅ Test license upload and validation
7. ✅ Configure production environment
8. ✅ Set up monitoring and alerts
9. ✅ Document internal processes
10. ✅ Train team on license generation

---

**Remember**: The private key is the foundation of security. If compromised, all licenses can be forged. Store it securely offline!
