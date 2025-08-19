# LocalDiscountMart - Installation Guide

## 📋 Prerequisites

Before installing LocalDiscountMart, ensure you have:

- Python 3.8 or higher
- PostgreSQL 12 or higher
- Valid license key (obtain from https://localdiscountmart.com)
- 2GB RAM minimum (4GB recommended)
- 1GB available disk space

## 🚀 Quick Installation

### Step 1: Database Setup
```bash
# Create PostgreSQL database
sudo -u postgres createdb localdiscountmart
sudo -u postgres createuser -P localdiscountmart_user
```

### Step 2: Python Environment
```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # Linux/Mac
# or
venv\Scripts\activate     # Windows

# Install dependencies
pip install -r requirements.txt
```

### Step 3: Configuration
```bash
# Copy environment file
cp .env.example .env

# Edit configuration (required)
nano .env
```

**Required Settings in `.env`:**
```bash
DATABASE_URL=postgresql://localdiscountmart_user:password@localhost/localdiscountmart
SESSION_SECRET=your-unique-secret-key-here
LICENSE_KEY=your-purchased-license-key
```

### Step 4: Initialize Database
```bash
# Run migrations
python -c "from app import app, db; app.app_context().push(); db.create_all()"
```

### Step 5: Start Application
```bash
# Development
python main.py

# Production (recommended)
gunicorn --bind 0.0.0.0:5000 --workers 4 main:app
```

## 🌐 Production Deployment

### Nginx Configuration
```nginx
server {
    listen 80;
    server_name yourdomain.com;
    
    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
    
    location /static {
        alias /path/to/LocalDiscountMart/static;
        expires 30d;
    }
}
```

### Systemd Service
Create `/etc/systemd/system/localdiscountmart.service`:
```ini
[Unit]
Description=LocalDiscountMart Application
After=network.target

[Service]
User=www-data
Group=www-data
WorkingDirectory=/path/to/LocalDiscountMart
Environment=PATH=/path/to/LocalDiscountMart/venv/bin
ExecStart=/path/to/LocalDiscountMart/venv/bin/gunicorn --bind 127.0.0.1:5000 --workers 4 main:app
Restart=always

[Install]
WantedBy=multi-user.target
```

Start service:
```bash
sudo systemctl daemon-reload
sudo systemctl enable localdiscountmart
sudo systemctl start localdiscountmart
```

## 🔧 Configuration Options

### File Upload Limits
```bash
# In .env file
MAX_CONTENT_LENGTH=16777216  # 16MB default
UPLOAD_FOLDER=static/uploads
```

### Email Settings (Optional)
```bash
MAIL_SERVER=smtp.gmail.com
MAIL_PORT=587
MAIL_USE_TLS=True
MAIL_USERNAME=notifications@yourdomain.com
MAIL_PASSWORD=app-specific-password
```

### Performance Tuning
```bash
# Database connections
SQLALCHEMY_POOL_SIZE=10
SQLALCHEMY_POOL_RECYCLE=300
SQLALCHEMY_POOL_TIMEOUT=20

# Session settings
PERMANENT_SESSION_LIFETIME=3600
```

## 🛠 Troubleshooting

### Common Issues

**Database Connection Error:**
```bash
# Check PostgreSQL service
sudo systemctl status postgresql
# Check database exists
sudo -u postgres psql -l | grep localdiscountmart
```

**Permission Errors:**
```bash
# Fix upload directory permissions
sudo chown -R www-data:www-data static/uploads
sudo chmod -R 755 static/uploads
```

**License Key Error:**
- Verify license key is correctly set in `.env`
- Check license is active at https://localdiscountmart.com/license
- Contact support if issues persist

**Port Already in Use:**
```bash
# Find process using port 5000
sudo lsof -i :5000
# Kill process if needed
sudo kill -9 <PID>
```

## 📊 Health Checks

### Application Status
```bash
curl http://localhost:5000/health
```

### Database Connection
```bash
python -c "from app import db; print('Database OK' if db.engine.execute('SELECT 1').fetchone() else 'Database Error')"
```

## 🔄 Updates

Updates are delivered automatically to licensed installations:

1. **Automatic Updates**: Enabled by default
2. **Manual Updates**: Download from customer portal
3. **Rollback**: Previous version backup created automatically

## 📞 Support

- **Documentation**: Full docs included in download
- **Email**: support@localdiscountmart.com  
- **Emergency**: +1-800-DISCOUNT (enterprise only)
- **License Issues**: licensing@localdiscountmart.com

---

**Need Help?** Our support team is available 24/7 for licensed users.