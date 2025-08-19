# SocialSphere - Social Media Platform

## Overview

This is a Flask-based social media platform called "SocialSphere" that provides comprehensive social networking features including user profiles, posts with image uploads, likes, comments, reshares/reposts, following/followers system, notifications, real-time interactions, and ephemeral stories. The platform features a public feed where all users can see and interact with posts regardless of follow status, Google OAuth integration for seamless sign-in, story-like content that disappears after 24 hours, and modern Tailwind CSS styling with 3D effects and a sleek neon-inspired design.

## User Preferences

Preferred communication style: Simple, everyday language.
User Account: Trinityu (consolidated from duplicate Trinity account on Aug 19, 2025)

## System Architecture

### Backend Framework
- **Flask** with SQLAlchemy ORM for the web application framework
- **Flask-Login** for user session management and authentication
- **Flask-WTF** for form handling and CSRF protection
- Modular architecture with separate files for routes, models, forms, and utilities

### Database Design
- **SQLite** as the default database (configurable via DATABASE_URL environment variable)
- User model with profile information, authentication, and social relationships
- Post model for user-generated content with optional image attachments
- Like, Comment, and Notification models for social interactions
- **Story and StoryView models** for ephemeral content with 24-hour expiration
- Many-to-many relationship for followers using an association table
- Cascade delete relationships to maintain data integrity

### Authentication & Authorization
- **Dual Authentication System**: Email/password and Google OAuth integration
- Password hashing using Werkzeug's security utilities for traditional accounts
- Session-based authentication with Flask-Login
- Google OAuth using Flask-Dance with automatic user creation
- User registration with email and username uniqueness validation
- Login supports both username and email for traditional accounts
- Google users can sign in without passwords using OAuth tokens

### File Upload System
- Image upload handling for user avatars and post images
- PIL (Pillow) for image processing and resizing
- Secure filename handling with random hex tokens
- Organized file storage in static/uploads directory structure
- Size optimization and format conversion for web display

### Frontend Architecture
- **Bootstrap 5** for responsive UI components and styling
- **Font Awesome** icons for consistent visual elements
- Custom CSS with CSS variables for theme support
- JavaScript for interactive features like theme toggling and AJAX requests
- Template inheritance using Jinja2 for consistent layouts

### Social Features
- Follow/unfollow system with bidirectional relationships
- Post creation with text content and optional image attachments
- Like and comment system with real-time count updates
- **Reshare/Repost functionality** with proper attribution and counts
- **Advanced Share System** with modal popup offering two sharing options:
  - Quick reshare (repost without additional content)
  - Share as new post (with user's comment/commentary)
- **Public feed** where all users can see and interact with posts
- **Ephemeral Stories System** with 24-hour expiration:
  - Text stories with customizable background colors
  - Image/video story support with text overlays
  - Story views tracking and viewer lists
  - Auto-advancing story viewer like Instagram
  - Stories feed showing followed users' active stories
- Notification system for social interactions (likes, comments, follows, reshares, shares)
- User search and discovery functionality
- Real-time interaction updates via JavaScript/AJAX

### UI/UX Design
- Responsive design supporting mobile and desktop devices
- Dark/light theme toggle with localStorage persistence
- Card-based layout for posts and user profiles
- Hover effects and smooth transitions for enhanced user experience
- Pagination for feeds and user lists

## External Dependencies

### Python Packages
- **Flask** - Web application framework
- **Flask-SQLAlchemy** - Database ORM integration
- **Flask-Login** - User session management
- **Flask-WTF** - Form handling and validation
- **WTForms** - Form field definitions and validation
- **Werkzeug** - Security utilities and WSGI middleware
- **Pillow (PIL)** - Image processing and manipulation

### Frontend Libraries
- **Bootstrap 5** - CSS framework for responsive design
- **Font Awesome 6** - Icon library for UI elements
- **JavaScript** - Client-side interactivity (vanilla JS, no frameworks)

### Infrastructure
- **SQLite** - Default database (production can use PostgreSQL via DATABASE_URL)
- **File system** - Static file storage for uploads (can be extended to cloud storage)
- **ProxyFix middleware** - For handling proxy headers in deployment environments