# Licensing System - Deployment Guide

This guide covers deploying the licensing system to production environments.

## Table of Contents

- [Pre-Deployment Checklist](#pre-deployment-checklist)
- [Backend Deployment](#backend-deployment)
- [Frontend Deployment](#frontend-deployment)
- [Security Hardening](#security-hardening)
- [Monitoring Setup](#monitoring-setup)
- [Backup Configuration](#backup-configuration)

---

## Pre-Deployment Checklist

Before deploying to production:

### Security
- [ ] RSA key pair generated (minimum 2048-bit, recommend 4096-bit)
- [ ] Private key secured offline (encrypted, backed up to multiple locations)
- [ ] Public key ready for deployment
- [ ] `.gitignore` configured to exclude sensitive files
- [ ] Environment variables configured (no secrets in code)
- [ ] HTTPS/SSL certificates obtained and configured

### Backend
- [ ] All dependencies listed in `requirements.txt`
- [ ] Configuration file reviewed (no debug mode, proper secret key)
- [ ] Database migrations prepared (if applicable)
- [ ] Health check endpoint tested
- [ ] API endpoints tested
- [ ] Error handling reviewed

### Frontend
- [ ] Environment variables configured for production
- [ ] API endpoints point to production backend
- [ ] Build tested locally
- [ ] Assets optimized
- [ ] Browser compatibility tested

### Infrastructure
- [ ] Server provisioned (adequate CPU, RAM, storage)
- [ ] Firewall rules configured
- [ ] Reverse proxy configured (Nginx/Apache)
- [ ] Backup system in place
- [ ] Monitoring tools ready

---

## Backend Deployment

### Option 1: Traditional Server (Systemd)

#### 1. Server Setup

```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install Python 3.8+
sudo apt install python3 python3-pip python3-venv -y

# Create application user
sudo useradd -m -s /bin/bash appuser
```

#### 2. Application Deployment

```bash
# Create application directory
sudo mkdir -p /opt/license-backend
sudo chown appuser:appuser /opt/license-backend

# Switch to app user
sudo su - appuser

# Clone/copy application
cd /opt/license-backend
# (copy your backend files here)

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install --upgrade pip
pip install -r requirements.txt
pip install gunicorn
```

#### 3. Configuration

```bash
# Create data directories
mkdir -p data logs keys

# Copy public key
cp /path/to/public.pem keys/public.pem
chmod 444 keys/public.pem

# Set permissions
chmod 755 data/
chmod 755 logs/

# Create environment file
cat > .env << EOF
FLASK_ENV=production
SECRET_KEY=$(python3 -c 'import secrets; print(secrets.token_hex(32))')
PUBLIC_KEY_PATH=/opt/license-backend/keys/public.pem
LICENSE_FILE_PATH=/opt/license-backend/data/license.dat
LAST_CHECK_PATH=/opt/license-backend/data/last_check.json
LOG_FILE=/opt/license-backend/logs/backend.log
STRICT_TIME_CHECK=true
GRACE_PERIOD_SECONDS=300
EOF

chmod 600 .env
```

#### 4. Systemd Service

```bash
# Create systemd service file
sudo tee /etc/systemd/system/license-backend.service << EOF
[Unit]
Description=License Management Backend
After=network.target

[Service]
Type=notify
User=appuser
Group=appuser
WorkingDirectory=/opt/license-backend
Environment="PATH=/opt/license-backend/venv/bin"
ExecStart=/opt/license-backend/venv/bin/gunicorn \
    --bind 127.0.0.1:5000 \
    --workers 4 \
    --timeout 120 \
    --access-logfile /opt/license-backend/logs/access.log \
    --error-logfile /opt/license-backend/logs/error.log \
    app:app
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF

# Enable and start service
sudo systemctl daemon-reload
sudo systemctl enable license-backend
sudo systemctl start license-backend

# Check status
sudo systemctl status license-backend
```

#### 5. Nginx Reverse Proxy

```bash
# Install Nginx
sudo apt install nginx -y

# Create Nginx configuration
sudo tee /etc/nginx/sites-available/license-backend << EOF
server {
    listen 80;
    server_name api.yourdomain.com;

    # Redirect HTTP to HTTPS
    return 301 https://\$server_name\$request_uri;
}

server {
    listen 443 ssl http2;
    server_name api.yourdomain.com;

    # SSL Configuration
    ssl_certificate /etc/ssl/certs/your-cert.crt;
    ssl_certificate_key /etc/ssl/private/your-key.key;
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers HIGH:!aNULL:!MD5;

    # Security headers
    add_header X-Frame-Options "SAMEORIGIN" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header X-XSS-Protection "1; mode=block" always;

    # Logging
    access_log /var/log/nginx/license-backend-access.log;
    error_log /var/log/nginx/license-backend-error.log;

    # API proxy
    location /api {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto \$scheme;
        
        # Timeouts
        proxy_connect_timeout 60s;
        proxy_send_timeout 60s;
        proxy_read_timeout 60s;
    }

    # Health check
    location /health {
        proxy_pass http://127.0.0.1:5000/api/health;
        access_log off;
    }

    # Upload size limit
    client_max_body_size 2M;
}
EOF

# Enable site
sudo ln -s /etc/nginx/sites-available/license-backend /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

#### 6. Firewall Configuration

```bash
# Configure UFW
sudo ufw allow 22/tcp  # SSH
sudo ufw allow 80/tcp  # HTTP
sudo ufw allow 443/tcp # HTTPS
sudo ufw enable
sudo ufw status
```

### Option 2: Docker Deployment

#### Dockerfile

```dockerfile
FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt gunicorn

# Copy application
COPY . .

# Create necessary directories
RUN mkdir -p data logs keys

# Copy public key
COPY keys/public.pem keys/public.pem

# Set permissions
RUN chmod 444 keys/public.pem && \
    chmod 755 data logs

# Expose port
EXPOSE 5000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD python -c "import requests; requests.get('http://localhost:5000/api/health')"

# Run application
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "4", "--timeout", "120", "app:app"]
```

#### docker-compose.yml

```yaml
version: '3.8'

services:
  backend:
    build: ./backend
    container_name: license-backend
    restart: unless-stopped
    ports:
      - "5000:5000"
    environment:
      - FLASK_ENV=production
      - SECRET_KEY=${SECRET_KEY}
      - PUBLIC_KEY_PATH=/app/keys/public.pem
      - LICENSE_FILE_PATH=/app/data/license.dat
      - LAST_CHECK_PATH=/app/data/last_check.json
    volumes:
      - ./backend/data:/app/data
      - ./backend/logs:/app/logs
      - ./backend/keys/public.pem:/app/keys/public.pem:ro
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:5000/api/health"]
      interval: 30s
      timeout: 10s
      retries: 3
    networks:
      - license-network

networks:
  license-network:
    driver: bridge
```

#### Deploy with Docker

```bash
# Build and start
docker-compose up -d

# View logs
docker-compose logs -f backend

# Check status
docker-compose ps

# Restart
docker-compose restart backend
```

---

## Frontend Deployment

### Option 1: Static Hosting with Nginx

#### 1. Build Production Bundle

```bash
cd frontend/

# Set production environment variables
cat > .env.production << EOF
VITE_API_BASE_URL=https://api.yourdomain.com/api
VITE_APP_TITLE=License Management System
VITE_DEBUG_MODE=false
VITE_LOG_LEVEL=warn
VITE_FORCE_HTTPS=true
EOF

# Install dependencies
npm ci --production

# Build
npm run build

# Output is in dist/
```

#### 2. Deploy to Nginx

```bash
# Copy build to web root
sudo mkdir -p /var/www/license-frontend
sudo cp -r dist/* /var/www/license-frontend/
sudo chown -R www-data:www-data /var/www/license-frontend

# Create Nginx configuration
sudo tee /etc/nginx/sites-available/license-frontend << EOF
server {
    listen 80;
    server_name yourdomain.com www.yourdomain.com;

    # Redirect HTTP to HTTPS
    return 301 https://\$server_name\$request_uri;
}

server {
    listen 443 ssl http2;
    server_name yourdomain.com www.yourdomain.com;

    # SSL Configuration
    ssl_certificate /etc/ssl/certs/your-cert.crt;
    ssl_certificate_key /etc/ssl/private/your-key.key;
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers HIGH:!aNULL:!MD5;

    # Root directory
    root /var/www/license-frontend;
    index index.html;

    # Security headers
    add_header X-Frame-Options "SAMEORIGIN" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header X-XSS-Protection "1; mode=block" always;
    add_header Referrer-Policy "no-referrer-when-downgrade" always;
    add_header Content-Security-Policy "default-src 'self' https://api.yourdomain.com; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline';" always;

    # Caching
    location ~* \.(js|css|png|jpg|jpeg|gif|ico|svg|woff|woff2|ttf|eot)$ {
        expires 1y;
        add_header Cache-Control "public, immutable";
    }

    # SPA routing
    location / {
        try_files \$uri \$uri/ /index.html;
    }

    # Disable access to sensitive files
    location ~ /\. {
        deny all;
    }

    # Logging
    access_log /var/log/nginx/license-frontend-access.log;
    error_log /var/log/nginx/license-frontend-error.log;
}
EOF

# Enable site
sudo ln -s /etc/nginx/sites-available/license-frontend /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

### Option 2: Docker Deployment

#### Dockerfile

```dockerfile
# Build stage
FROM node:16-alpine AS build

WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY . .
RUN npm run build

# Production stage
FROM nginx:alpine

# Copy build
COPY --from=build /app/dist /usr/share/nginx/html

# Copy Nginx configuration
COPY nginx.conf /etc/nginx/conf.d/default.conf

EXPOSE 80

CMD ["nginx", "-g", "daemon off;"]
```

#### nginx.conf (for Docker)

```nginx
server {
    listen 80;
    server_name _;

    root /usr/share/nginx/html;
    index index.html;

    # SPA routing
    location / {
        try_files $uri $uri/ /index.html;
    }

    # Caching
    location ~* \.(js|css|png|jpg|jpeg|gif|ico|svg|woff|woff2|ttf|eot)$ {
        expires 1y;
        add_header Cache-Control "public, immutable";
    }

    # Security headers
    add_header X-Frame-Options "SAMEORIGIN" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header X-XSS-Protection "1; mode=block" always;
}
```

---

## Security Hardening

### Backend Security

```bash
# 1. Restrict file permissions
chmod 400 /opt/license-backend/.env
chmod 444 /opt/license-backend/keys/public.pem
chmod 755 /opt/license-backend/data/
chmod 644 /opt/license-backend/data/license.dat

# 2. Enable fail2ban for API protection
sudo apt install fail2ban -y
sudo tee /etc/fail2ban/jail.local << EOF
[license-backend]
enabled = true
port = http,https
filter = license-backend
logpath = /opt/license-backend/logs/error.log
maxretry = 5
bantime = 3600
EOF

# 3. Setup log rotation
sudo tee /etc/logrotate.d/license-backend << EOF
/opt/license-backend/logs/*.log {
    daily
    missingok
    rotate 14
    compress
    delaycompress
    notifempty
    create 0644 appuser appuser
    sharedscripts
    postrotate
        systemctl reload license-backend > /dev/null 2>&1 || true
    endscript
}
EOF
```

### SSL/TLS Configuration

```bash
# Generate strong DH parameters
sudo openssl dhparam -out /etc/ssl/certs/dhparam.pem 4096

# Add to Nginx SSL configuration:
# ssl_dhparam /etc/ssl/certs/dhparam.pem;
```

### Environment Isolation

```python
# config.py - Production security
class ProductionConfig(Config):
    # Disable debug
    DEBUG = False
    TESTING = False
    
    # Force HTTPS
    PREFERRED_URL_SCHEME = 'https'
    SESSION_COOKIE_SECURE = True
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'
    
    # Security headers
    SEND_FILE_MAX_AGE_DEFAULT = 31536000  # 1 year
```

---

## Monitoring Setup

### Health Checks

```bash
# Systemd health check service
sudo tee /etc/systemd/system/license-health-check.service << EOF
[Unit]
Description=License Backend Health Check
After=network.target

[Service]
Type=oneshot
ExecStart=/usr/bin/curl -f http://localhost:5000/api/health || /bin/systemctl restart license-backend

[Install]
WantedBy=multi-user.target
EOF

# Systemd timer (runs every 5 minutes)
sudo tee /etc/systemd/system/license-health-check.timer << EOF
[Unit]
Description=License Backend Health Check Timer

[Timer]
OnBootSec=5min
OnUnitActiveSec=5min

[Install]
WantedBy=timers.target
EOF

sudo systemctl daemon-reload
sudo systemctl enable license-health-check.timer
sudo systemctl start license-health-check.timer
```

### Prometheus Metrics (Optional)

Install `prometheus-flask-exporter`:

```python
# app.py
from prometheus_flask_exporter import PrometheusMetrics

app = Flask(__name__)
metrics = PrometheusMetrics(app)

# Metrics available at /metrics
```

### Log Monitoring

```bash
# Install Logwatch
sudo apt install logwatch -y

# Configure for license logs
sudo tee /etc/logwatch/conf/services/license-backend.conf << EOF
Title = "License Backend"
LogFile = /opt/license-backend/logs/*.log
EOF
```

---

## Backup Configuration

### Automated Backup Script

```bash
#!/bin/bash
# /opt/license-backend/backup.sh

BACKUP_DIR="/backup/license-backend"
DATE=$(date +%Y%m%d_%H%M%S)
APP_DIR="/opt/license-backend"

# Create backup directory
mkdir -p "$BACKUP_DIR"

# Backup license file
cp "$APP_DIR/data/license.dat" "$BACKUP_DIR/license_$DATE.dat" 2>/dev/null

# Backup validation state
cp "$APP_DIR/data/last_check.json" "$BACKUP_DIR/last_check_$DATE.json" 2>/dev/null

# Backup logs
tar -czf "$BACKUP_DIR/logs_$DATE.tar.gz" -C "$APP_DIR" logs/

# Keep only last 30 days of backups
find "$BACKUP_DIR" -name "*.dat" -mtime +30 -delete
find "$BACKUP_DIR" -name "*.json" -mtime +30 -delete
find "$BACKUP_DIR" -name "*.tar.gz" -mtime +30 -delete

echo "Backup completed: $DATE"
```

### Cron Job

```bash
# Add to crontab
sudo -u appuser crontab -e

# Backup every 6 hours
0 */6 * * * /opt/license-backend/backup.sh >> /opt/license-backend/logs/backup.log 2>&1
```

---

## Post-Deployment Verification

### 1. Backend Checks

```bash
# Health check
curl https://api.yourdomain.com/health

# License status
curl https://api.yourdomain.com/api/license/status

# System MAC
curl https://api.yourdomain.com/api/system/mac
```

### 2. Frontend Checks

```bash
# Access homepage
curl -I https://yourdomain.com

# Check HTTPS redirect
curl -I http://yourdomain.com
```

### 3. SSL/TLS Verification

```bash
# Test SSL
openssl s_client -connect yourdomain.com:443 -showcerts

# Check SSL rating (external)
# Visit: https://www.ssllabs.com/ssltest/
```

### 4. Performance Testing

```bash
# Apache Bench
ab -n 1000 -c 10 https://api.yourdomain.com/api/health

# Monitor resource usage
top
htop
```

---

## Troubleshooting Deployment

### Backend won't start
```bash
# Check logs
sudo journalctl -u license-backend -n 50 --no-pager

# Check permissions
ls -la /opt/license-backend/

# Test manually
cd /opt/license-backend
source venv/bin/activate
python app.py
```

### Frontend not loading
```bash
# Check Nginx
sudo nginx -t
sudo systemctl status nginx

# Check logs
sudo tail -f /var/log/nginx/license-frontend-error.log
```

### SSL issues
```bash
# Verify certificates
sudo openssl x509 -in /etc/ssl/certs/your-cert.crt -text -noout

# Check certificate expiry
sudo openssl x509 -in /etc/ssl/certs/your-cert.crt -noout -dates
```

---

## Maintenance

### Regular Tasks

```bash
# Update system packages
sudo apt update && sudo apt upgrade -y

# Update Python dependencies
cd /opt/license-backend
source venv/bin/activate
pip list --outdated
pip install --upgrade package-name

# Restart services
sudo systemctl restart license-backend
sudo systemctl restart nginx

# Check logs
sudo journalctl -u license-backend --since "1 hour ago"
```

### License Renewal Process

1. Generate new license (offline)
2. Upload via UI or API
3. Verify activation
4. Monitor for issues

---

## Rollback Procedure

If deployment fails:

```bash
# Stop services
sudo systemctl stop license-backend
sudo systemctl stop nginx

# Restore from backup
cp /backup/license-backend/license_YYYYMMDD_HHMMSS.dat /opt/license-backend/data/license.dat
cp /backup/license-backend/last_check_YYYYMMDD_HHMMSS.json /opt/license-backend/data/last_check.json

# Start services
sudo systemctl start license-backend
sudo systemctl start nginx

# Verify
curl http://localhost:5000/api/health
```

---

## Support

For deployment issues, refer to:
- [Main Documentation](licensing.md)
- [Quick Start](QUICKSTART.md)
- [Troubleshooting Section](licensing.md#troubleshooting)
