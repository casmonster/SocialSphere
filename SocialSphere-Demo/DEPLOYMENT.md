# SocialSphere - Deployment Guide

## Quick Deploy to GitHub

### 1. Create GitHub Repository
```bash
# Create new repository on GitHub
# Clone your new repository
git clone https://github.com/yourusername/socialsphere.git
cd socialsphere

# Extract and copy SocialSphere-Demo files
unzip SocialSphere-Demo-v1.0.zip
cp -r SocialSphere-Demo/* .
```

### 2. Push to GitHub
```bash
git add .
git commit -m "Initial commit: SocialSphere social media platform"
git push origin main
```

## Deploy to Heroku

### 1. Create Heroku App
```bash
# Install Heroku CLI if needed
# Login to Heroku
heroku login

# Create new app
heroku create your-socialsphere-app

# Add PostgreSQL addon
heroku addons:create heroku-postgresql:mini
```

### 2. Configure Environment Variables
```bash
# Set required environment variables
heroku config:set SESSION_SECRET=$(openssl rand -base64 32)
heroku config:set FLASK_ENV=production
heroku config:set MAX_CONTENT_LENGTH=16777216
```

### 3. Create Procfile
```bash
echo "web: gunicorn --bind 0.0.0.0:\$PORT --workers 4 main:app" > Procfile
```

### 4. Deploy
```bash
git add .
git commit -m "Add Heroku configuration"
git push heroku main

# Run database migrations
heroku run python -c "from app import app, db; app.app_context().push(); db.create_all()"
```

## Deploy to Railway

### 1. Connect GitHub Repository
- Go to railway.app
- Click "Deploy from GitHub repo"
- Select your SocialSphere repository

### 2. Configure Environment Variables
Add these variables in Railway dashboard:
```
SESSION_SECRET=your-secret-key-here
FLASK_ENV=production
DATABASE_URL=postgresql://... (auto-provided by Railway)
```

### 3. Deploy
Railway will automatically detect Flask and deploy using gunicorn.

## Deploy to DigitalOcean App Platform

### 1. Create App
- Go to DigitalOcean App Platform
- Create new app from GitHub repository

### 2. Configure Build Settings
```yaml
name: socialsphere
services:
- name: web
  source_dir: /
  github:
    repo: yourusername/socialsphere
    branch: main
  run_command: gunicorn --bind 0.0.0.0:$PORT main:app
  environment_slug: python
  instance_count: 1
  instance_size_slug: basic-xxs
  envs:
  - key: SESSION_SECRET
    value: your-secret-key
  - key: FLASK_ENV
    value: production
databases:
- name: socialsphere-db
  engine: PG
  version: "13"
```

## Deploy to Render

### 1. Create Web Service
- Connect GitHub repository
- Set build command: `pip install -r requirements.txt`
- Set start command: `gunicorn --bind 0.0.0.0:$PORT main:app`

### 2. Add Environment Variables
```
SESSION_SECRET=your-secret-key
FLASK_ENV=production
DATABASE_URL=postgresql://... (from Render PostgreSQL)
```

### 3. Create PostgreSQL Database
- Add PostgreSQL service
- Copy connection string to DATABASE_URL

## Environment Variables Reference

### Required Variables
```bash
DATABASE_URL=postgresql://user:pass@host:port/database
SESSION_SECRET=your-very-secure-secret-key
```

### Optional Variables
```bash
FLASK_ENV=production
FLASK_DEBUG=False
MAX_CONTENT_LENGTH=16777216
UPLOAD_FOLDER=static/uploads
POSTS_PER_PAGE=10
MESSAGES_PER_PAGE=50
STORIES_EXPIRE_HOURS=24
```

## Database Setup

### Initialize Database
```python
from app import app, db
with app.app_context():
    db.create_all()
```

### Backup Database
```bash
# PostgreSQL backup
pg_dump $DATABASE_URL > backup.sql

# Restore backup
psql $DATABASE_URL < backup.sql
```

## Production Checklist

### Security
- [ ] Change SESSION_SECRET to random secure value
- [ ] Set FLASK_DEBUG=False
- [ ] Use HTTPS in production
- [ ] Set up proper CORS headers
- [ ] Configure CSP headers

### Performance
- [ ] Enable gzip compression
- [ ] Set up CDN for static files
- [ ] Configure database connection pooling
- [ ] Add Redis for caching (optional)

### Monitoring
- [ ] Set up error logging
- [ ] Configure health checks
- [ ] Monitor database performance
- [ ] Set up backup schedule

## Troubleshooting

### Common Issues

**Database Connection Error:**
```bash
# Check DATABASE_URL format
echo $DATABASE_URL
# Should be: postgresql://user:password@host:port/database
```

**File Upload Issues:**
```bash
# Ensure upload directory exists and is writable
mkdir -p static/uploads/{avatars,posts,stories}
chmod 755 static/uploads
```

**Session Issues:**
```bash
# Generate new SESSION_SECRET
openssl rand -base64 32
```

### Performance Issues
- Check database query performance
- Monitor memory usage
- Optimize image uploads
- Enable caching headers

### Support
For deployment issues:
1. Check application logs
2. Verify environment variables
3. Test database connectivity
4. Ensure all dependencies are installed

---

**SocialSphere** - Ready for production deployment! 🚀