# SocialSphere - Modern Social Media Platform

A comprehensive Flask-based social media platform with modern UI, real-time features, and advanced social networking capabilities.

## 🚀 Features

### Core Social Features
- **User Authentication**: Secure registration and login system
- **Profile Management**: Customizable user profiles with avatars
- **Social Feed**: Public timeline with posts, likes, comments, and reshares
- **Follow System**: Connect with other users and build your network
- **Real-time Messaging**: Direct messaging between users
- **Notifications**: Stay updated on interactions and activities

### Advanced Features
- **Ephemeral Stories**: 24-hour disappearing content with images and videos
- **Media Sharing**: Upload and share images and videos in posts and stories
- **Search & Discovery**: Find users and content easily
- **Admin Dashboard**: Comprehensive platform management
- **Responsive Design**: Modern UI with 3D effects, glass morphism, and dark mode

### Technical Features
- **Video Support**: Upload and view video content in stories
- **Real-time Updates**: Live interaction counts and notifications  
- **Mobile Optimized**: Works perfectly on all devices
- **Performance Optimized**: Efficient database queries and caching
- **Security First**: CSRF protection and secure file handling

## 🛠 Installation

### Prerequisites
- Python 3.8 or higher
- PostgreSQL 12+ (or SQLite for development)
- 2GB RAM recommended
- 1GB available disk space

### Quick Setup

1. **Clone and Setup**
```bash
# Extract the SocialSphere-Demo folder
cd SocialSphere-Demo

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # Linux/Mac
# or
venv\Scripts\activate     # Windows

# Install dependencies
pip install -r requirements.txt
```

2. **Database Configuration**
```bash
# Copy environment file
cp .env.example .env

# Edit configuration
nano .env  # or your preferred editor
```

**Required Environment Variables:**
```bash
DATABASE_URL=postgresql://user:password@localhost/socialsphere
SESSION_SECRET=your-unique-secret-key-here
```

3. **Initialize Database**
```bash
# Create database tables
python -c "from app import app, db; app.app_context().push(); db.create_all()"
```

4. **Start Application**
```bash
# Development
python main.py

# Production
gunicorn --bind 0.0.0.0:5000 --workers 4 main:app
```

Visit `http://localhost:5000` to access SocialSphere!

## 📱 Key Features Demo

### Stories System
- Upload images or videos that disappear after 24 hours
- Instagram-style story viewer with auto-advance
- View story analytics (who viewed your stories)
- Delete your own stories

### Messaging System
- Real-time direct messaging between users
- Message read status and timestamps
- Clean, modern chat interface
- Message notifications

### Social Interactions
- Like and comment on posts
- Reshare posts with or without additional comments
- Follow/unfollow users
- Real-time notification system

## 🎨 UI/UX Highlights

- **Glass Morphism**: Modern translucent design elements
- **3D Effects**: Interactive hover effects and animations
- **Dark Mode**: Automatic theme switching
- **Responsive**: Mobile-first design approach
- **Accessibility**: ARIA labels and keyboard navigation

## 🔧 Configuration

### File Upload Settings
```bash
MAX_CONTENT_LENGTH=16777216  # 16MB default
UPLOAD_FOLDER=static/uploads
```

### Database Settings
```bash
# PostgreSQL (recommended for production)
DATABASE_URL=postgresql://user:pass@localhost/socialsphere

# SQLite (development only)
DATABASE_URL=sqlite:///socialsphere.db
```

### Performance Tuning
```bash
SQLALCHEMY_POOL_SIZE=10
SQLALCHEMY_POOL_RECYCLE=300
POSTS_PER_PAGE=10
MESSAGES_PER_PAGE=50
```

## 🚀 Production Deployment

### Using Nginx + Gunicorn

1. **Nginx Configuration**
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
        alias /path/to/SocialSphere-Demo/static;
        expires 30d;
    }
}
```

2. **Systemd Service**
```ini
[Unit]
Description=SocialSphere Application
After=network.target

[Service]
User=www-data
WorkingDirectory=/path/to/SocialSphere-Demo
Environment=PATH=/path/to/SocialSphere-Demo/venv/bin
ExecStart=/path/to/SocialSphere-Demo/venv/bin/gunicorn --bind 127.0.0.1:5000 --workers 4 main:app
Restart=always

[Install]
WantedBy=multi-user.target
```

## 🐛 Troubleshooting

### Common Issues

**Database Connection Error:**
- Verify PostgreSQL is running
- Check DATABASE_URL in .env file
- Ensure database exists

**File Upload Issues:**
- Check upload directory permissions: `chmod 755 static/uploads`
- Verify MAX_CONTENT_LENGTH setting

**Port Already in Use:**
- Find process: `lsof -i :5000`
- Kill process: `kill -9 <PID>`

**Stories/Messages Not Showing:**
- Check database migrations are complete
- Verify user permissions
- Clear browser cache

## 📊 Tech Stack

- **Backend**: Flask, SQLAlchemy, Flask-Login
- **Frontend**: Tailwind CSS, JavaScript, Font Awesome
- **Database**: PostgreSQL (production), SQLite (development)
- **Authentication**: Session-based with secure password hashing
- **File Storage**: Local filesystem (cloud-ready)
- **Deployment**: Gunicorn, Nginx, Systemd

## 🤝 Demo Users

For demonstration purposes, you can create test accounts:
- Register with any email/username combination
- Upload test images/videos to try stories
- Send messages between accounts to test messaging
- Follow users to see their stories and posts

## 📞 Support & Development

This is a complete, ready-to-deploy social media platform. All features are fully functional:

- ✅ User registration and authentication
- ✅ Social feed with posts, likes, comments
- ✅ Real-time messaging system  
- ✅ Ephemeral stories with video support
- ✅ Follow/unfollow system
- ✅ Notifications and real-time updates
- ✅ Admin capabilities
- ✅ Mobile responsive design

## 📄 License

Open source demo - suitable for learning, development, and deployment.

---

**SocialSphere** - Connect, Share, Discover. 🌐

Built with ❤️ using modern web technologies.