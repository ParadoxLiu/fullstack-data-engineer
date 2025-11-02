# Licensing System - Troubleshooting Quick Reference

One-page quick reference for common licensing issues. For detailed information, see [licensing.md](licensing.md#troubleshooting).

## Quick Diagnosis

```bash
# Check backend status
systemctl status license-backend
curl http://localhost:5000/api/health

# Check license status
curl http://localhost:5000/api/license/status

# Get system MAC
curl http://localhost:5000/api/system/mac

# View backend logs
tail -f /opt/license-backend/logs/error.log
journalctl -u license-backend -n 50

# Check file permissions
ls -la /opt/license-backend/data/
ls -la /opt/license-backend/keys/
```

## Common Errors & Quick Fixes

| Error | Quick Fix |
|-------|-----------|
| **MAC_MISMATCH** | `curl http://localhost:5000/api/system/mac` → Get correct MAC → Generate new license |
| **LICENSE_EXPIRED** | Generate new license with future expiry date → Upload via UI |
| **SIGNATURE_INVALID** | Re-download original license file (may be corrupted) |
| **TIME_ROLLBACK** | `rm /opt/license-backend/data/last_check.json` → Re-upload license |
| **FILE_NOT_FOUND** | Upload license via UI or `cp license.dat /opt/license-backend/data/` |
| **Backend won't start** | Check logs: `journalctl -u license-backend -n 50` |
| **Frontend 404** | Check Nginx: `sudo nginx -t && sudo systemctl status nginx` |
| **Upload fails** | Check file size < 1MB, verify backend is running |

## Emergency Commands

### Reset License System
```bash
# Stop backend
systemctl stop license-backend

# Clear validation state (CAUTION: Only if time rollback issue)
rm /opt/license-backend/data/last_check.json

# Restart backend
systemctl start license-backend

# Re-upload license via UI
```

### Check System Health
```bash
# All-in-one health check
curl http://localhost:5000/api/health && \
curl http://localhost:5000/api/license/status && \
systemctl is-active license-backend && \
echo "System OK" || echo "System FAILED"
```

### View Real-Time Logs
```bash
# Backend logs
journalctl -u license-backend -f

# Nginx logs
tail -f /var/log/nginx/license-backend-error.log
```

### Quick Restart
```bash
# Restart backend
systemctl restart license-backend

# Restart Nginx
systemctl restart nginx

# Restart both
systemctl restart license-backend nginx
```

## License File Issues

### Validate License File
```bash
# Check file exists
ls -la /opt/license-backend/data/license.dat

# Check JSON format
cat /opt/license-backend/data/license.dat | python3 -m json.tool

# Check permissions
stat /opt/license-backend/data/license.dat
```

### Fix Permissions
```bash
# License file
chmod 644 /opt/license-backend/data/license.dat
chown appuser:appuser /opt/license-backend/data/license.dat

# Public key
chmod 444 /opt/license-backend/keys/public.pem

# Data directory
chmod 755 /opt/license-backend/data/
```

## MAC Address Issues

### Get All MAC Addresses
```bash
# Linux
ip link show

# Or
ifconfig

# Via API
curl http://localhost:5000/api/system/mac | python3 -m json.tool
```

### Generate License with Multiple MACs
```bash
python generate_license.py \
    --mac-address "MAC1,MAC2,MAC3" \
    --expiry-date "2025-12-31" \
    --private-key keys/private.pem
```

## Time Rollback Issues

### Check System Time
```bash
# Current time
date

# Last validation time
cat /opt/license-backend/data/last_check.json | python3 -m json.tool

# Compare
```

### Fix Time Sync
```bash
# Sync with NTP
sudo timedatectl set-ntp true
sudo systemctl restart systemd-timesyncd

# Verify
timedatectl status
```

### Reset Validation State
```bash
# ONLY if legitimate time adjustment
systemctl stop license-backend
rm /opt/license-backend/data/last_check.json
systemctl start license-backend
# Re-upload license via UI
```

## Backend Issues

### Backend Not Starting
```bash
# Check Python version
python3 --version  # Need 3.7+

# Check dependencies
cd /opt/license-backend
source venv/bin/activate
pip list

# Test manually
python3 app.py

# Check port
lsof -i :5000

# Check logs
journalctl -u license-backend -n 50 --no-pager
```

### Backend Crashes
```bash
# View recent crashes
journalctl -u license-backend --since "1 hour ago" | grep -i error

# Check resources
top
df -h

# Restart
systemctl restart license-backend
```

### Port Already in Use
```bash
# Find process
lsof -i :5000

# Kill process
kill -9 <PID>

# Or use different port
# Edit systemd service to use --bind 0.0.0.0:5001
```

## Frontend Issues

### Frontend Not Loading
```bash
# Check Nginx
nginx -t
systemctl status nginx

# Check build
ls -la /var/www/license-frontend/

# Check permissions
ls -la /var/www/license-frontend/index.html

# Restart Nginx
systemctl restart nginx
```

### API Connection Failed
```bash
# Check backend is running
curl http://localhost:5000/api/health

# Check CORS
curl -I http://localhost:5000/api/license/status

# Check frontend env
cat /var/www/license-frontend/.env | grep API_URL

# Check Nginx proxy
cat /etc/nginx/sites-available/license-backend | grep proxy_pass
```

## SSL/HTTPS Issues

### Certificate Problems
```bash
# Check certificate
openssl x509 -in /etc/ssl/certs/your-cert.crt -text -noout

# Check expiry
openssl x509 -in /etc/ssl/certs/your-cert.crt -noout -dates

# Test SSL connection
openssl s_client -connect yourdomain.com:443
```

### Force HTTPS Not Working
```bash
# Check Nginx redirect
cat /etc/nginx/sites-available/license-frontend | grep "return 301"

# Test redirect
curl -I http://yourdomain.com
```

## Database Issues (if applicable)

### Connection Failed
```bash
# Check database is running
systemctl status postgresql  # or mysql

# Test connection
psql -U user -d database -c "SELECT 1"  # PostgreSQL
mysql -u user -p -e "SELECT 1"          # MySQL

# Check credentials in .env
```

## Performance Issues

### Slow Response
```bash
# Check resources
top
htop
free -h
df -h

# Check logs for errors
journalctl -u license-backend --since "10 minutes ago" | grep -i error

# Check worker count
ps aux | grep gunicorn | wc -l

# Increase workers if needed (edit systemd service)
```

### High Memory Usage
```bash
# Check memory
free -h

# Restart backend
systemctl restart license-backend

# Check for memory leaks in logs
```

## Recovery Procedures

### Restore from Backup
```bash
# List backups
ls -lht /backup/license-backend/

# Stop backend
systemctl stop license-backend

# Restore license
cp /backup/license-backend/license_YYYYMMDD_HHMMSS.dat \
   /opt/license-backend/data/license.dat

# Restore validation state
cp /backup/license-backend/last_check_YYYYMMDD_HHMMSS.json \
   /opt/license-backend/data/last_check.json

# Start backend
systemctl start license-backend

# Verify
curl http://localhost:5000/api/license/status
```

### Complete Reset (LAST RESORT)
```bash
# Backup current state
cp /opt/license-backend/data/license.dat ~/license.dat.backup
cp /opt/license-backend/data/last_check.json ~/last_check.json.backup

# Stop backend
systemctl stop license-backend

# Clear data
rm /opt/license-backend/data/license.dat
rm /opt/license-backend/data/last_check.json

# Start backend
systemctl start license-backend

# Upload fresh license via UI
```

## Testing Commands

### Test API Endpoints
```bash
# Health
curl http://localhost:5000/api/health

# License status
curl http://localhost:5000/api/license/status

# System MAC
curl http://localhost:5000/api/system/mac

# Upload license
curl -X POST http://localhost:5000/api/license/upload \
     -F "file=@license.dat"
```

### Load Testing
```bash
# Simple load test
for i in {1..100}; do
    curl -s http://localhost:5000/api/health > /dev/null &
done
wait
```

## Contact Support

If issue persists after trying above fixes:

1. Gather information:
   ```bash
   # System info
   uname -a
   python3 --version
   
   # Service status
   systemctl status license-backend
   
   # Recent logs
   journalctl -u license-backend -n 100 > ~/license-logs.txt
   
   # License status
   curl http://localhost:5000/api/license/status > ~/license-status.txt
   ```

2. Check full documentation: [licensing.md](licensing.md)
3. Contact system administrator with gathered information

## Quick Reference Card

```
╔═══════════════════════════════════════════════════════════╗
║               LICENSING SYSTEM QUICK REF                  ║
╠═══════════════════════════════════════════════════════════╣
║ Health Check:  curl localhost:5000/api/health            ║
║ License Status: curl localhost:5000/api/license/status    ║
║ System MAC:    curl localhost:5000/api/system/mac        ║
║ Backend Logs:  journalctl -u license-backend -f          ║
║ Restart:       systemctl restart license-backend         ║
║ Reset Time:    rm data/last_check.json                   ║
╚═══════════════════════════════════════════════════════════╝
```

---

**Remember**: Most issues are resolved by checking logs first!
