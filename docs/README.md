# Licensing System Documentation

Complete documentation for the cryptographic licensing system with offline validation, MAC binding, and time rollback detection.

## 🚀 Getting Started

**New to the licensing system?** Start here:

1. Read the [Project README](../README.md) for an overview
2. Follow the [Quick Start Guide](QUICKSTART.md) to get running in 5 minutes
3. Refer to the [Complete Documentation](licensing.md) for detailed information

## 📚 Documentation Structure

### Core Documentation

| Document | Description | Audience |
|----------|-------------|----------|
| **[licensing.md](licensing.md)** | Complete technical documentation (100+ pages) | All users |
| **[QUICKSTART.md](QUICKSTART.md)** | Quick setup guide and common tasks | Developers, Operators |
| **[DEPLOYMENT.md](DEPLOYMENT.md)** | Production deployment guide | DevOps, SysAdmins |
| **[TROUBLESHOOTING-QUICK-REF.md](TROUBLESHOOTING-QUICK-REF.md)** | One-page troubleshooting reference | Operators, Support |
| **[INDEX.md](INDEX.md)** | Complete documentation index | All users |

### Configuration Examples

Located in [`examples/`](examples/):

- **[backend-config.py](examples/backend-config.py)** - Backend configuration template
- **[frontend-env-example](examples/frontend-env-example)** - Frontend environment variables
- **[requirements.txt](examples/requirements.txt)** - Python dependencies
- **[package.json](examples/package.json)** - Node.js dependencies

## 🎯 Quick Navigation

### By Task

- **Setup Development Environment** → [QUICKSTART.md](QUICKSTART.md)
- **Deploy to Production** → [DEPLOYMENT.md](DEPLOYMENT.md)
- **Generate License** → [licensing.md#offline-license-generation](licensing.md#offline-license-generation)
- **Fix an Error** → [TROUBLESHOOTING-QUICK-REF.md](TROUBLESHOOTING-QUICK-REF.md)
- **Understand Security** → [licensing.md#security-considerations](licensing.md#security-considerations)
- **Configure System** → [examples/](examples/)

### By Topic

- **Architecture** → [licensing.md#architecture](licensing.md#architecture)
- **Backend Setup** → [licensing.md#backend-setup](licensing.md#backend-setup)
- **Frontend Setup** → [licensing.md#frontend-setup](licensing.md#frontend-setup)
- **License Workflow** → [licensing.md#license-workflow](licensing.md#license-workflow)
- **Best Practices** → [licensing.md#best-practices](licensing.md#best-practices)
- **Troubleshooting** → [licensing.md#troubleshooting](licensing.md#troubleshooting)

## 🔑 Key Concepts

### System Overview

```
┌─────────────────┐
│ License         │
│ Generator       │ (Offline, with private key)
│ (Python CLI)    │
└────────┬────────┘
         │
         ▼
┌─────────────────┐      ┌─────────────────┐
│ Frontend UI     │◄────►│ Backend API     │
│ (React)         │      │ (Flask)         │
└─────────────────┘      └────────┬────────┘
                                  │
                         Validates with public key
```

### Security Features

- ✅ **RSA-2048/4096** cryptographic signatures
- ✅ **MAC Address Binding** - Hardware-locked licenses
- ✅ **Time Rollback Detection** - Prevents clock manipulation
- ✅ **Offline Validation** - No internet required
- ✅ **Expiration Management** - Time-based access control

### Technology Stack

- **Backend**: Python 3.7+, Flask, Cryptography
- **Frontend**: React 18, Vite, Axios
- **Tooling**: RSA key generation, License signing

## 📖 Documentation Contents

### [licensing.md](licensing.md) - Complete Documentation

The comprehensive reference covering:

1. **Overview** - System introduction and key components
2. **Architecture** - System design and data flow
3. **Security Considerations** - RSA, MAC binding, time rollback
4. **Backend Setup** - Python/Flask installation and configuration
5. **Frontend Setup** - Node.js/React installation and deployment
6. **Offline License Generation** - Key pair generation and license creation
7. **License Workflow** - End-to-end process from request to activation
8. **Operating the UI** - Using the web interface
9. **Troubleshooting** - Common issues and solutions
10. **Best Practices** - Security, backup, and operational guidelines

**Length**: ~100 pages
**Format**: Detailed explanations with code examples

### [QUICKSTART.md](QUICKSTART.md) - Quick Reference

Essential information for rapid setup:

- 5-minute setup guide
- Essential commands
- Common errors and fixes
- Typical workflow
- Quick troubleshooting

**Length**: ~5 pages
**Format**: Condensed commands and quick reference

### [DEPLOYMENT.md](DEPLOYMENT.md) - Production Guide

Production deployment covering:

- Pre-deployment checklist
- Traditional server deployment (systemd)
- Docker deployment
- Nginx/Apache configuration
- Security hardening
- Monitoring and alerting
- Backup and disaster recovery

**Length**: ~30 pages
**Format**: Step-by-step deployment procedures

### [TROUBLESHOOTING-QUICK-REF.md](TROUBLESHOOTING-QUICK-REF.md) - Problem Solving

One-page reference for:

- Quick diagnosis commands
- Common errors and fixes
- Emergency procedures
- Recovery steps

**Length**: 1-2 pages
**Format**: Quick reference card

### [INDEX.md](INDEX.md) - Documentation Index

Complete navigation guide:

- Documentation overview
- Quick navigation by task/role
- Search by topic
- Checklists
- Quick links

**Length**: ~5 pages
**Format**: Navigation and reference

## 🛠️ Common Tasks

### Get System MAC Address
```bash
curl http://localhost:5000/api/system/mac
```

### Generate License
```bash
python tools/generate_license.py \
    --mac-address "00:11:22:33:44:55" \
    --expiry-date "2025-12-31" \
    --private-key tools/keys/private.pem
```

### Check License Status
```bash
curl http://localhost:5000/api/license/status
```

### Upload License
Via UI or:
```bash
curl -X POST http://localhost:5000/api/license/upload \
    -F "file=@license.dat"
```

## 🔒 Security Highlights

### Critical Security Rules

1. **Private Key**: NEVER commit or place on production servers
2. **Offline Generation**: License generation happens offline only
3. **Public Key**: Safe to distribute and commit to repositories
4. **License Files**: Add to .gitignore, don't commit
5. **HTTPS**: Always use HTTPS in production
6. **Backups**: Encrypt private key backups, store in multiple secure locations

### Security Checklist

- [ ] Private key encrypted and stored offline
- [ ] Public key deployed to backend
- [ ] .gitignore configured
- [ ] HTTPS enabled
- [ ] File permissions set correctly
- [ ] Monitoring configured
- [ ] Backup procedures in place

## 📋 Setup Checklist

### Initial Setup

- [ ] Read [QUICKSTART.md](QUICKSTART.md)
- [ ] Install backend dependencies
- [ ] Install frontend dependencies
- [ ] Generate RSA key pair
- [ ] Secure private key
- [ ] Deploy public key
- [ ] Configure environments
- [ ] Generate test license
- [ ] Test upload and validation

### Production Deployment

- [ ] Read [DEPLOYMENT.md](DEPLOYMENT.md)
- [ ] Complete pre-deployment checklist
- [ ] Configure production environment
- [ ] Set up SSL/TLS certificates
- [ ] Configure reverse proxy
- [ ] Set up monitoring
- [ ] Configure backups
- [ ] Perform security hardening
- [ ] Test deployment
- [ ] Document configuration

## 🆘 Getting Help

### Problem Resolution Flow

1. **Quick Issue?** → [TROUBLESHOOTING-QUICK-REF.md](TROUBLESHOOTING-QUICK-REF.md)
2. **Need Details?** → [licensing.md#troubleshooting](licensing.md#troubleshooting)
3. **Still Stuck?** → Check logs and contact support

### Common Questions

| Question | Answer |
|----------|--------|
| How do I start? | [QUICKSTART.md](QUICKSTART.md) |
| How do I generate a license? | [licensing.md#offline-license-generation](licensing.md#offline-license-generation) |
| How do I deploy? | [DEPLOYMENT.md](DEPLOYMENT.md) |
| I got error X? | [TROUBLESHOOTING-QUICK-REF.md](TROUBLESHOOTING-QUICK-REF.md) |
| How secure is this? | [licensing.md#security-considerations](licensing.md#security-considerations) |
| Where's the index? | [INDEX.md](INDEX.md) |

## 📊 Documentation Stats

| Metric | Value |
|--------|-------|
| Total documentation | ~150 pages |
| Core documents | 5 |
| Example files | 4 |
| Code examples | 100+ |
| Topics covered | 50+ |

## 🔄 Documentation Maintenance

This documentation is maintained alongside the licensing system codebase.

**Version**: 1.0.0
**Last Updated**: 2024-01-15

## 📝 Contributing to Documentation

When updating documentation:

1. Keep examples up-to-date with code
2. Maintain consistent formatting
3. Test all commands and code examples
4. Update version history
5. Cross-reference related sections
6. Keep navigation current

## 🎓 Learning Path

### For Beginners

1. Read [Project README](../README.md)
2. Follow [QUICKSTART.md](QUICKSTART.md)
3. Explore UI and test license upload
4. Read [licensing.md#architecture](licensing.md#architecture)

### For Developers

1. Complete beginner path
2. Study [licensing.md#backend-setup](licensing.md#backend-setup)
3. Study [licensing.md#frontend-setup](licensing.md#frontend-setup)
4. Review [examples/](examples/)
5. Set up development environment

### For DevOps

1. Complete beginner path
2. Read [DEPLOYMENT.md](DEPLOYMENT.md)
3. Study [licensing.md#best-practices](licensing.md#best-practices)
4. Review security hardening
5. Set up monitoring and backups

### For License Admins

1. Complete beginner path
2. Read [licensing.md#offline-license-generation](licensing.md#offline-license-generation)
3. Study [licensing.md#license-workflow](licensing.md#license-workflow)
4. Practice key management
5. Learn [TROUBLESHOOTING-QUICK-REF.md](TROUBLESHOOTING-QUICK-REF.md)

## 📚 External Resources

- Python Cryptography Library: https://cryptography.io/
- Flask Documentation: https://flask.palletsprojects.com/
- React Documentation: https://react.dev/
- RSA Algorithm: https://en.wikipedia.org/wiki/RSA_(cryptosystem)

## ✨ Key Takeaways

1. **Security First**: Private key security is paramount
2. **Offline Generation**: Licenses are generated offline with private key
3. **Hardware Binding**: MAC addresses lock licenses to specific hardware
4. **Time Protection**: Time rollback detection prevents manipulation
5. **Comprehensive Docs**: Everything you need is documented here

---

**Ready to get started?** → [QUICKSTART.md](QUICKSTART.md)

**Need the full story?** → [licensing.md](licensing.md)

**Deploying to production?** → [DEPLOYMENT.md](DEPLOYMENT.md)

**Having issues?** → [TROUBLESHOOTING-QUICK-REF.md](TROUBLESHOOTING-QUICK-REF.md)

---

*For questions or support, contact your system administrator.*
