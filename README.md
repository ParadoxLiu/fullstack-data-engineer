# Data Engineering & Web Development Examples

A comprehensive collection of tutorial-style examples spanning data engineering, machine learning, and web development.

## Repository Structure

```
project/
├── codes/           # Independent Python scripts and applications
├── data/            # Datasets and analysis notebooks
└── docs/            # Documentation
```

## Contents

### Web Scraping & Data Processing
- Web scraping with `urllib2` and `BeautifulSoup`
- Text processing with `jieba` and `gensim`
- Database operations with MySQL

### Machine Learning
- ML demos with scikit-learn
- Custom convolution implementations
- XGBoost tuning notebooks

### Full-Stack Applications

#### Easy Blog (Flask)
Flask-based blog application using Jinja templates and MySQLdb.

#### Easy Blog (ThinkPHP)
ThinkPHP MVC implementation backed by MySQL.

### Front-End Visualizations
- HTML/CSS/JS patterns
- D3.js visualizations
- jQuery and ECharts examples

## Licensing System

This repository includes a comprehensive licensing system for software access control with cryptographic validation.

### 📚 Full Documentation

**For complete setup, usage, and operational details, see:**
**[docs/licensing.md](docs/licensing.md)**

The licensing documentation covers:
- **Architecture & Security**: RSA cryptography, MAC binding, time rollback detection
- **Backend Setup**: Python/Flask environment, dependencies, configuration
- **Frontend Setup**: Node.js environment, build process, deployment
- **License Generation**: Offline key pair generation and license creation
- **Workflow**: Complete end-to-end licensing process
- **UI Operation**: Uploading licenses and viewing status
- **Troubleshooting**: Common issues and solutions
- **Best Practices**: Security, backup, and operational guidelines

### Quick Start

#### Prerequisites
- **Backend**: Python 3.7+, pip
- **Frontend**: Node.js 16+, npm/yarn
- **License Generation**: Python 3.7+, RSA key pair

#### Backend Setup
```bash
cd backend/
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
flask run --host=0.0.0.0 --port=5000
```

#### Frontend Setup
```bash
cd frontend/
npm install
npm run dev  # Development mode
# or
npm run build  # Production build
```

#### Generate License
```bash
cd tools/
python generate_license.py \
    --mac-address "00:11:22:33:44:55" \
    --expiry-date "2025-12-31" \
    --private-key keys/private.pem \
    --output license.dat
```

### Key Features

- ✅ **Offline Validation**: No internet required
- ✅ **Hardware Binding**: MAC address enforcement
- ✅ **Cryptographic Security**: RSA-2048/4096 signatures
- ✅ **Time Control**: Expiration dates and rollback detection
- ✅ **Web UI**: Easy license upload and status viewing

### Security Architecture

```
License Generator (Offline) → Signed License → Backend Validation → Access Control
      ↓                                              ↓
  Private Key                                  Public Key
  (Secured)                                   (On Server)
```

- **Private Key**: Stored securely offline, used only for license generation
- **Public Key**: Distributed to servers for license verification
- **License File**: Cryptographically signed, binds to specific hardware
- **Validation**: Automatic signature, MAC, expiration, and time consistency checks

### Common Tasks

**Get System MAC Address**:
```bash
curl http://localhost:5000/api/system/mac
```

**Check License Status**:
```bash
curl http://localhost:5000/api/license/status
```

**Upload License via API**:
```bash
curl -X POST http://localhost:5000/api/license/upload -F "file=@license.dat"
```

### Documentation Sections

- **[Architecture](docs/licensing.md#architecture)**: System design and data flow
- **[Backend Setup](docs/licensing.md#backend-setup)**: Complete installation guide
- **[Frontend Setup](docs/licensing.md#frontend-setup)**: UI setup and deployment
- **[License Generation](docs/licensing.md#offline-license-generation)**: Creating licenses offline
- **[Workflow](docs/licensing.md#license-workflow)**: End-to-end process
- **[Troubleshooting](docs/licensing.md#troubleshooting)**: Common issues and solutions
- **[Best Practices](docs/licensing.md#best-practices)**: Security and operations

### Support

For detailed information on any aspect of the licensing system, including:
- Installation and configuration
- License generation process
- Error messages and troubleshooting
- Security considerations
- Best practices

Please refer to the **[complete licensing documentation](docs/licensing.md)**.

## Development

### Technology Stack

**Backend**:
- Python 3.7+
- Flask 2.3.0
- Cryptography library
- netifaces (MAC address detection)

**Frontend**:
- React 18.2.0
- Vite (build tool)
- Axios (HTTP client)

**Tooling**:
- RSA key generation
- License signing and validation

## License

This project is a collection of tutorial examples for educational purposes.

## Contributing

Contributions, issues, and feature requests are welcome. For major changes, please open an issue first to discuss what you would like to change.
