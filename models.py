from datetime import datetime, timedelta
from app import db
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import UserMixin
from flask_dance.consumer.storage.sqla import OAuthConsumerMixin
from typing import Optional

# Association table for followers
followers = db.Table('followers',
    db.Column('follower_id', db.Integer, db.ForeignKey('user.id'), primary_key=True),
    db.Column('followed_id', db.Integer, db.ForeignKey('user.id'), primary_key=True)
)

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=True)  # Allow null for Google users
    google_id = db.Column(db.String(100), unique=True, nullable=True)  # Google OAuth ID
    avatar_url = db.Column(db.String(500))  # Google profile picture URL
    first_name = db.Column(db.String(50))
    last_name = db.Column(db.String(50))
    bio = db.Column(db.Text)
    avatar_filename = db.Column(db.String(255))
    website = db.Column(db.String(255))
    location = db.Column(db.String(100))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_seen = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Password reset fields
    reset_token = db.Column(db.String(255), nullable=True)
    reset_token_expiry = db.Column(db.DateTime, nullable=True)
    
    # Relationships
    posts = db.relationship('Post', backref='author', lazy='dynamic', cascade='all, delete-orphan')
    likes = db.relationship('Like', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    comments = db.relationship('Comment', backref='author', lazy='dynamic', cascade='all, delete-orphan')
    notifications = db.relationship('Notification', foreign_keys='Notification.user_id', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    stories = db.relationship('Story', backref='author', lazy='dynamic', cascade='all, delete-orphan')
    story_views = db.relationship('StoryView', backref='viewer', lazy='dynamic', cascade='all, delete-orphan')
    
    # Self-referential many-to-many relationship for followers
    followed = db.relationship(
        'User', secondary=followers,
        primaryjoin=(followers.c.follower_id == id),
        secondaryjoin=(followers.c.followed_id == id),
        backref=db.backref('followers', lazy='dynamic'), lazy='dynamic')
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        if not self.password_hash:  # Google users don't have password
            return False
        return check_password_hash(self.password_hash, password)
    
    def follow(self, user):
        if not self.is_following(user):
            self.followed.append(user)
            
            # Create notification for the followed user (using globals to avoid forward reference issues)
            notification_cls = globals().get('Notification')
            if notification_cls:
                notification = notification_cls()
                notification.user_id = user.id
                notification.type = 'follow'
                notification.message = f'{self.username} started following you'
                notification.related_user_id = self.id
                db.session.add(notification)
            return True
        return False
    
    def unfollow(self, user):
        if self.is_following(user):
            self.followed.remove(user)
            return True
        return False
    
    def is_following(self, user):
        return self.followed.filter(followers.c.followed_id == user.id).count() > 0
    
    def followed_posts(self):
        followed = Post.query.join(
            followers, (followers.c.followed_id == Post.user_id)).filter(
                followers.c.follower_id == self.id)
        own = Post.query.filter_by(user_id=self.id)
        return followed.union(own).order_by(Post.created_at.desc())
    
    def get_full_name(self):
        if self.first_name and self.last_name:
            return f"{self.first_name} {self.last_name}"
        return self.username
    
    def follower_count(self):
        return db.session.query(followers).filter(followers.c.followed_id == self.id).count()
    
    def following_count(self):
        return self.followed.count()
    
    def post_count(self):
        return self.posts.count()
    
    def unread_notifications_count(self):
        return self.notifications.filter_by(is_read=False).count()
    
    def unread_messages_count(self):
        return Message.query.filter_by(recipient_id=self.id, is_read=False).count()
    
    def active_stories(self):
        """Get user's active (non-expired) stories"""
        return self.stories.filter(
            Story.expires_at > datetime.utcnow(),
            Story.is_active
        ).order_by(Story.created_at.desc())
    
    def has_active_story(self):
        """Check if user has any active stories"""
        return self.active_stories().count() > 0
    
    def has_liked_post(self, post):
        return self.likes.filter_by(post_id=post.id).first() is not None

class Post(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    content = db.Column(db.Text, nullable=False)
    image_filename = db.Column(db.String(255))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    
    # Reshare functionality
    original_post_id = db.Column(db.Integer, db.ForeignKey('post.id'), nullable=True)
    is_reshare = db.Column(db.Boolean, default=False)
    reshare_comment = db.Column(db.Text)  # Optional comment when resharing
    
    # Relationships
    likes = db.relationship('Like', backref='post', lazy='dynamic', cascade='all, delete-orphan')
    comments = db.relationship('Comment', backref='post', lazy='dynamic', cascade='all, delete-orphan')
    
    # Self-referential relationship for post reshares
    original_post = db.relationship('Post', remote_side=[id], foreign_keys=[original_post_id])
    reshares = db.relationship('Post', backref=db.backref('parent_post', remote_side=[id], overlaps="original_post"), foreign_keys=[original_post_id], lazy='dynamic', cascade='all, delete-orphan', overlaps="original_post")
    
    def like_count(self):
        return self.likes.count()
    
    def comment_count(self):
        return self.comments.count()
    
    def is_liked_by(self, user):
        if not user.is_authenticated:
            return False
        return self.likes.filter_by(user_id=user.id).first() is not None
    
    def reshare_count(self):
        return self.reshares.count()
    
    def is_reshared_by(self, user):
        if not user.is_authenticated:
            return False
        return self.reshares.filter_by(user_id=user.id).first() is not None
    
    def get_display_post(self):
        """Returns the original post if this is a reshare, otherwise returns self"""
        if self.is_reshare and self.original_post:
            return self.original_post
        return self

class Like(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    post_id = db.Column(db.Integer, db.ForeignKey('post.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    __table_args__ = (db.UniqueConstraint('user_id', 'post_id', name='unique_user_post_like'),)

class Comment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    content = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    post_id = db.Column(db.Integer, db.ForeignKey('post.id'), nullable=False)

class Notification(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    type = db.Column(db.String(50), nullable=False)  # 'like', 'comment', 'follow'
    message = db.Column(db.String(255), nullable=False)
    is_read = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    related_user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    related_post_id = db.Column(db.Integer, db.ForeignKey('post.id'))
    
    related_user = db.relationship('User', foreign_keys=[related_user_id])
    related_post = db.relationship('Post', foreign_keys=[related_post_id])

class OAuth(OAuthConsumerMixin, db.Model):
    provider_user_id = db.Column(db.String(256), unique=True, nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey(User.id), nullable=False)
    user = db.relationship("User")

class Message(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    sender_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    recipient_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    content = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    is_read = db.Column(db.Boolean, default=False)
    
    sender = db.relationship('User', foreign_keys=[sender_id], backref='sent_messages')
    recipient = db.relationship('User', foreign_keys=[recipient_id], backref='received_messages')

class Story(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    content = db.Column(db.Text)  # Text content (optional)
    image_filename = db.Column(db.String(255))  # Image/video filename (optional)
    background_color = db.Column(db.String(7), default='#4F46E5')  # Hex color for text stories
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    expires_at = db.Column(db.DateTime, nullable=False)
    is_active = db.Column(db.Boolean, default=True)
    
    # Story views tracking
    views = db.relationship('StoryView', backref='story', lazy='dynamic', cascade='all, delete-orphan')
    
    def __init__(self, **kwargs):
        super(Story, self).__init__(**kwargs)
        # Set expiration to 24 hours from creation
        if not self.expires_at:
            if self.created_at:
                self.expires_at = self.created_at + timedelta(hours=24)
            else:
                self.expires_at = datetime.utcnow() + timedelta(hours=24)
    
    def is_expired(self):
        return datetime.utcnow() > self.expires_at
    
    def view_count(self):
        return self.views.count()
    
    def is_viewed_by(self, user):
        if not user.is_authenticated:
            return False
        return self.views.filter_by(user_id=user.id).first() is not None
    
    def time_remaining(self):
        """Returns time remaining in hours"""
        if self.is_expired():
            return 0
        remaining = self.expires_at - datetime.utcnow()
        return max(0, remaining.total_seconds() / 3600)

class StoryView(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    story_id = db.Column(db.Integer, db.ForeignKey('story.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    viewed_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    __table_args__ = (db.UniqueConstraint('story_id', 'user_id', name='unique_story_view'),)
