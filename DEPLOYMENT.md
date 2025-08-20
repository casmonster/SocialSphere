# SocialSphere Deployment Guide

## Replit Deployment (Recommended)

### 1. Fork to GitHub
1. Push your local code to a GitHub repository
2. Make sure all sensitive data is removed from the codebase

### 2. Create Replit Project
1. Go to [Replit](https://replit.com)
2. Click "Create Repl"
3. Select "Import from GitHub"
4. Enter your repository URL

### 3. Configure Environment
Set the following secrets in Replit:
- `SESSION_SECRET`: A secure random string for session management
- `DATABASE_URL`: Automatically provided by Replit PostgreSQL

### 4. Deploy
1. Click the "Deploy" button in Replit
2. Choose "Autoscale Deployment"
3. Your app will be available at `https://yourproject.replit.app`

## Local Development

### Prerequisites
- Python 3.11+
- PostgreSQL (optional, SQLite used by default)

### Setup
```bash
# Clone repository
git clone https://github.com/yourusername/socialsphere.git
cd socialsphere

# Install dependencies
pip install -r requirements.txt

# Set environment variables
export SESSION_SECRET="your-secret-key"
export DATABASE_URL="sqlite:///socialsphere.db"

# Run application
python main.py
```

## Production Deployment

### Heroku
```bash
# Install Heroku CLI
# Create Heroku app
heroku create your-app-name

# Add PostgreSQL
heroku addons:create heroku-postgresql:hobby-dev

# Set environment variables
heroku config:set SESSION_SECRET="your-secret-key"

# Deploy
git push heroku main
```

### DigitalOcean App Platform
1. Connect your GitHub repository
2. Set environment variables in the control panel
3. Deploy with automatic builds

### VPS Deployment
```bash
# Install dependencies
sudo apt update
sudo apt install python3 python3-pip postgresql nginx

# Clone repository
git clone https://github.com/yourusername/socialsphere.git
cd socialsphere

# Install Python dependencies
pip3 install -r requirements.txt

# Configure PostgreSQL
sudo -u postgres createdb socialsphere
sudo -u postgres createuser socialsphere_user

# Set up Gunicorn
gunicorn --bind 0.0.0.0:8000 main:app

# Configure Nginx (optional)
# Set up SSL certificate
```

## Environment Variables

### Required
- `SESSION_SECRET`: Secure random string for Flask sessions
- `DATABASE_URL`: Database connection string

### Optional
- `FLASK_ENV`: Set to 'development' for debug mode
- `PORT`: Port number (default: 5000)

## Database Setup

### SQLite (Development)
```bash
export DATABASE_URL="sqlite:///socialsphere.db"
```

### PostgreSQL (Production)
```bash
export DATABASE_URL="postgresql://user:password@localhost/socialsphere"
```

The application automatically creates all necessary tables on first run.

## File Upload Configuration

Create upload directory:
```bash
mkdir -p static/uploads/profiles
mkdir -p static/uploads/posts
mkdir -p static/uploads/stories
```

## Security Considerations

1. **Session Secret**: Use a strong, random SESSION_SECRET
2. **Database**: Use PostgreSQL in production, not SQLite
3. **File Uploads**: Validate file types and sizes
4. **HTTPS**: Always use HTTPS in production
5. **Environment Variables**: Never commit secrets to version control

## Monitoring and Maintenance

### Health Check Endpoint
The application includes basic health monitoring. Access logs are available through your hosting provider.

### Database Maintenance
- Regular backups recommended
- Monitor storage usage
- Consider connection pooling for high traffic

## Troubleshooting

### Common Issues
1. **Database Connection**: Check DATABASE_URL format
2. **File Uploads**: Verify upload directory permissions
3. **Session Issues**: Ensure SESSION_SECRET is set
4. **Static Files**: Check static file serving configuration

### Debug Mode
Enable debug mode for development:
```bash
export FLASK_ENV="development"
```

## Performance Optimization

1. **Database Indexing**: Ensure proper indexes on foreign keys
2. **Image Optimization**: Implement image compression
3. **Caching**: Consider Redis for session storage
4. **CDN**: Use CDN for static assets in production

---

For additional support, check the main README.md or create an issue on GitHub.