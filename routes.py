import os
import secrets
import hashlib
from datetime import datetime, timedelta
from PIL import Image
from flask import render_template, url_for, flash, redirect, request, jsonify, session, current_app
from flask_login import LoginManager, login_user, current_user, logout_user, login_required
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from sqlalchemy import or_, func, desc, and_

from app import app, db
from models import User, Post, Like, Comment, Notification, Message, Story, StoryView
from models import followers
from forms import RegistrationForm, LoginForm, PostForm, CommentForm, StoryForm, ForgotPasswordForm, ResetPasswordForm
from utils import allowed_file

# Login manager configuration
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Home route
@app.route('/')
@app.route('/home')
def index():
    # Check if user is authenticated
    if current_user.is_authenticated:
        # Get posts for the user's feed (using the User model's followed_posts method)
        page = request.args.get('page', 1, type=int)
        posts = current_user.followed_posts().paginate(
            page=page, per_page=10, error_out=False
        )
        
        return render_template('index.html', posts=posts)
    else:
        # Show landing page for non-authenticated users
        return render_template('index.html')

# Registration route
@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    
    form = RegistrationForm()
    if form.validate_on_submit():
        # Check if user already exists
        existing_user = User.query.filter(
            or_(User.username == form.username.data.lower(), 
                User.email == form.email.data.lower())
        ).first()
        
        if existing_user:
            flash('Username or email already exists!', 'danger')
            return render_template('register.html', form=form)
        
        # Create new user
        hashed_password = generate_password_hash(form.password.data)
        user = User(
            username=form.username.data.lower(),
            email=form.email.data.lower(),
            first_name=form.first_name.data,
            last_name=form.last_name.data,
            password_hash=hashed_password
        )
        
        db.session.add(user)
        db.session.commit()
        flash('Account created successfully!', 'success')
        return redirect(url_for('login'))
    
    return render_template('register.html', form=form)

# Login route
@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    
    form = LoginForm()
    if form.validate_on_submit():
        # Try to find user by username or email
        user = User.query.filter(
            or_(User.username == form.username_or_email.data.lower(), 
                User.email == form.username_or_email.data.lower())
        ).first()
        
        if user and check_password_hash(user.password_hash, form.password.data):
            login_user(user)
            next_page = request.args.get('next')
            return redirect(next_page) if next_page else redirect(url_for('index'))
        else:
            flash('Invalid username/email or password!', 'danger')
    
    return render_template('login.html', form=form)

# Logout route
@app.route('/logout')
def logout():
    logout_user()
    return redirect(url_for('index'))

# Password reset request
@app.route('/forgot-password', methods=['GET', 'POST'])
def forgot_password():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    
    form = ForgotPasswordForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data.lower()).first()
        if user:
            # Generate reset token
            token = secrets.token_urlsafe(32)
            expires_at = datetime.utcnow() + timedelta(hours=1)
            
            # Store reset token in user model
            user.reset_token = token
            user.reset_token_expiry = expires_at
            db.session.commit()
            
            flash(f'Password reset link: {url_for("reset_password", token=token, _external=True)}', 'info')
        else:
            flash('If an account with that email exists, you will receive a reset link.', 'info')
    
    return render_template('forgot_password.html', form=form)

# Password reset
@app.route('/reset-password/<token>', methods=['GET', 'POST'])
def reset_password(token):
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    
    # Verify token
    user = User.query.filter_by(reset_token=token).first()
    
    if not user or not user.reset_token_expiry or user.reset_token_expiry < datetime.utcnow():
        flash('Invalid or expired reset token!', 'danger')
        return redirect(url_for('forgot_password'))
    
    form = ResetPasswordForm()
    if form.validate_on_submit():
        user.password_hash = generate_password_hash(form.password.data)
        user.reset_token = None
        user.reset_token_expiry = None
        db.session.commit()
        
        flash('Password has been reset successfully!', 'success')
        return redirect(url_for('login'))
    
    return render_template('reset_password.html', form=form)

# Create post route
@app.route('/create', methods=['GET', 'POST'])
@login_required
def create_post():
    form = PostForm()
    if form.validate_on_submit():
        image_filename = None
        if form.image.data:
            if allowed_file(form.image.data.filename):
                filename = secure_filename(form.image.data.filename)
                unique_filename = f"{secrets.token_hex(16)}_{filename}"
                image_path = os.path.join(current_app.config['UPLOAD_FOLDER'], 'posts', unique_filename)
                os.makedirs(os.path.dirname(image_path), exist_ok=True)
                
                # Save and resize image
                image = Image.open(form.image.data)
                image.thumbnail((800, 800), Image.Resampling.LANCZOS)
                image.save(image_path, optimize=True, quality=85)
                image_filename = unique_filename
        
        post = Post(
            content=form.content.data,
            author_id=current_user.id,
            image_filename=image_filename
        )
        db.session.add(post)
        db.session.commit()
        flash('Post created successfully!', 'success')
        return redirect(url_for('index'))
    
    return render_template('create_post.html', form=form)

# Post detail route
@app.route('/post/<int:id>')
def post_detail(id):
    post = Post.query.get_or_404(id)
    display_post = post.get_display_post()
    comments = Comment.query.filter_by(post_id=display_post.id).order_by(Comment.created_at.desc()).all()
    form = CommentForm()
    return render_template('post_detail.html', post=post, display_post=display_post, comments=comments, form=form)

# Like post route
@app.route('/like/<int:post_id>', methods=['POST'])
@login_required
def like_post(post_id):
    post = Post.query.get_or_404(post_id)
    existing_like = Like.query.filter_by(user_id=current_user.id, post_id=post_id).first()
    
    if existing_like:
        db.session.delete(existing_like)
        liked = False
    else:
        like = Like(user_id=current_user.id, post_id=post_id)
        db.session.add(like)
        liked = True
        
        # Create notification
        if post.user_id != current_user.id:
            notification = Notification(
                user_id=post.user_id,
                type='like',
                message=f'{current_user.username} liked your post',
                related_user_id=current_user.id,
                related_post_id=post_id
            )
            db.session.add(notification)
    
    db.session.commit()
    return jsonify({'liked': liked, 'like_count': post.like_count()})

# Reshare post route
@app.route('/reshare/<int:post_id>', methods=['POST'])
@login_required
def reshare_post(post_id):
    original_post = Post.query.get_or_404(post_id)
    
    # Check if user already reshared this post
    existing_reshare = Post.query.filter_by(
        user_id=current_user.id,
        original_post_id=post_id,
        is_reshare=True
    ).first()
    
    if existing_reshare:
        db.session.delete(existing_reshare)
        reshared = False
    else:
        reshare = Post(
            user_id=current_user.id,
            original_post_id=post_id,
            is_reshare=True
        )
        db.session.add(reshare)
        reshared = True
        
        # Create notification
        if original_post.user_id != current_user.id:
            notification = Notification(
                user_id=original_post.user_id,
                type='reshare',
                message=f'{current_user.username} reshared your post',
                related_user_id=current_user.id,
                related_post_id=post_id
            )
            db.session.add(notification)
    
    db.session.commit()
    return jsonify({'reshared': reshared, 'reshare_count': original_post.reshare_count()})

# Share post as new post route
@app.route('/share/<int:post_id>', methods=['POST'])
@login_required
def share_post(post_id):
    original_post = Post.query.get_or_404(post_id)
    content = request.json.get('content', '')
    
    new_post = Post(
        content=content,
        user_id=current_user.id,
        shared_post_id=post_id
    )
    db.session.add(new_post)
    
    # Create notification
    if original_post.user_id != current_user.id:
        notification = Notification(
            user_id=original_post.user_id,
            type='share',
            message=f'{current_user.username} shared your post',
            related_user_id=current_user.id,
            related_post_id=post_id
        )
        db.session.add(notification)
    
    db.session.commit()
    return jsonify({'success': True})

# Add comment route
@app.route('/comment/<int:post_id>', methods=['POST'])
@login_required
def add_comment(post_id):
    post = Post.query.get_or_404(post_id)
    form = CommentForm()
    
    if form.validate_on_submit():
        comment = Comment(
            content=form.content.data,
            user_id=current_user.id,
            post_id=post_id
        )
        db.session.add(comment)
        
        # Create notification
        if post.user_id != current_user.id:
            notification = Notification(
                user_id=post.user_id,
                type='comment',
                message=f'{current_user.username} commented on your post',
                related_user_id=current_user.id,
                related_post_id=post_id
            )
            db.session.add(notification)
        
        db.session.commit()
        flash('Comment added successfully!', 'success')
    
    return redirect(url_for('post_detail', id=post_id))

# Follow user route
@app.route('/follow/<username>')
@login_required
def follow(username):
    user = User.query.filter_by(username=username).first()
    if user is None:
        flash('User not found.', 'danger')
        return redirect(url_for('index'))
    
    if user == current_user:
        flash('You cannot follow yourself!', 'warning')
        return redirect(url_for('profile', username=username))
    
    current_user.follow(user)
    db.session.commit()
    
    # Create notification
    notification = Notification(
        user_id=user.id,
        type='follow',
        message=f'{current_user.username} started following you',
        related_user_id=current_user.id
    )
    db.session.add(notification)
    db.session.commit()
    
    flash(f'You are now following {user.username}!', 'success')
    return redirect(url_for('profile', username=username))

# Unfollow user route
@app.route('/unfollow/<username>')
@login_required
def unfollow(username):
    user = User.query.filter_by(username=username).first()
    if user is None:
        flash('User not found.', 'danger')
        return redirect(url_for('index'))
    
    if user == current_user:
        flash('You cannot unfollow yourself!', 'warning')
        return redirect(url_for('profile', username=username))
    
    current_user.unfollow(user)
    db.session.commit()
    flash(f'You are no longer following {user.username}.', 'info')
    return redirect(url_for('profile', username=username))

# Search users route
@app.route('/search')
def search():
    query = request.args.get('q', '', type=str)
    page = request.args.get('page', 1, type=int)
    
    if query:
        users = User.query.filter(
            or_(User.username.contains(query), 
                User.first_name.contains(query), 
                User.last_name.contains(query))
        ).paginate(page=page, per_page=20, error_out=False)
    else:
        users = User.query.paginate(page=page, per_page=20, error_out=False)
    
    return render_template('search.html', users=users, query=query)

# Messages routes
@app.route('/messages')
@login_required
def messages():
    # Get all conversations for the current user
    conversations = db.session.query(
        Message.sender_id,
        Message.recipient_id,
        func.max(Message.created_at).label('last_message_time')
    ).filter(
        or_(Message.sender_id == current_user.id, 
            Message.recipient_id == current_user.id)
    ).group_by(Message.sender_id, Message.recipient_id).order_by(desc('last_message_time')).all()
    
    conversation_users = []
    for conv in conversations:
        other_user_id = conv.sender_id if conv.recipient_id == current_user.id else conv.recipient_id
        other_user = User.query.get(other_user_id)
        if other_user:
            conversation_users.append(other_user)
    
    return render_template('messages.html', conversations=conversation_users)

@app.route('/messages/<username>')
@login_required
def conversation(username):
    user = User.query.filter_by(username=username).first_or_404()
    page = request.args.get('page', 1, type=int)
    
    # Get messages between current user and the target user
    messages = Message.query.filter(
        or_(
            and_(Message.sender_id == current_user.id, Message.recipient_id == user.id),
            and_(Message.sender_id == user.id, Message.recipient_id == current_user.id)
        )
    ).order_by(Message.created_at.desc()).paginate(
        page=page, per_page=20, error_out=False
    )
    
    form = CommentForm()  # Using CommentForm for messages
    return render_template('conversation.html', user=user, messages=messages, form=form)

@app.route('/send_message/<username>', methods=['POST'])
@login_required
def send_message(username):
    user = User.query.filter_by(username=username).first_or_404()
    form = CommentForm()  # Using CommentForm for messages
    
    if form.validate_on_submit():
        message = Message(
            sender_id=current_user.id,
            recipient_id=user.id,
            content=form.content.data
        )
        db.session.add(message)
        
        # Create notification
        notification = Notification(
            user_id=user.id,
            type='message',
            message=f'{current_user.username} sent you a message',
            related_user_id=current_user.id
        )
        db.session.add(notification)
        db.session.commit()
        
        flash('Message sent!', 'success')
    
    return redirect(url_for('conversation', username=username))

# Stories routes
@app.route('/stories')
@login_required
def stories():
    # Get stories from followed users and self
    followed_user_ids = [user.id for user in current_user.followed.all()]
    followed_user_ids.append(current_user.id)  # Include own stories
    stories = Story.query.filter(Story.user_id.in_(followed_user_ids))\
                        .filter(Story.expires_at > datetime.utcnow())\
                        .filter(Story.is_active == True)\
                        .order_by(Story.created_at.desc()).all()
    
    return render_template('stories.html', stories=stories)

@app.route('/create_story', methods=['GET', 'POST'])
@login_required
def create_story():
    form = StoryForm()
    if form.validate_on_submit():
        image_filename = None
        if form.image.data:
            if allowed_file(form.image.data.filename):
                filename = secure_filename(form.image.data.filename)
                unique_filename = f"{secrets.token_hex(16)}_{filename}"
                image_path = os.path.join(current_app.config['UPLOAD_FOLDER'], 'stories', unique_filename)
                os.makedirs(os.path.dirname(image_path), exist_ok=True)
                
                # Save and resize image
                image = Image.open(form.image.data)
                image.thumbnail((600, 800), Image.Resampling.LANCZOS)
                image.save(image_path, optimize=True, quality=85)
                image_filename = unique_filename
        
        story = Story(
            content=form.content.data,
            user_id=current_user.id,
            image_filename=image_filename,
            background_color=form.background_color.data,
            expires_at=datetime.utcnow() + timedelta(hours=24)
        )
        db.session.add(story)
        db.session.commit()
        flash('Story created successfully!', 'success')
        return redirect(url_for('index'))
    
    return render_template('create_story.html', form=form)

@app.route('/story/<int:story_id>')
@login_required
def view_story(story_id):
    story = Story.query.get_or_404(story_id)
    
    # Check if story is still active
    if story.expires_at <= datetime.utcnow():
        flash('This story has expired.', 'info')
        return redirect(url_for('index'))
    
    # Add story view if not already viewed
    existing_view = StoryView.query.filter_by(
        story_id=story_id,
        user_id=current_user.id
    ).first()
    
    if not existing_view and story.user_id != current_user.id:
        view = StoryView(
            story_id=story_id,
            user_id=current_user.id
        )
        db.session.add(view)
        db.session.commit()
    
    # For story navigation context
    user_stories = Story.query.filter_by(user_id=story.user_id)\
                             .filter(Story.expires_at > datetime.utcnow())\
                             .order_by(Story.created_at.asc()).all()
    
    current_index = next((i for i, s in enumerate(user_stories) if s.id == story.id), 0)
    
    return render_template('view_story.html', story=story, user_stories=user_stories, current_index=current_index)

@app.route('/user_stories/<username>')
@login_required
def user_stories(username):
    user = User.query.filter_by(username=username).first_or_404()
    stories = Story.query.filter_by(user_id=user.id)\
                        .filter(Story.expires_at > datetime.utcnow())\
                        .order_by(Story.created_at.asc()).all()
    
    if not stories:
        flash('No active stories from this user.', 'info')
        return redirect(url_for('index'))
    
    return render_template('user_stories.html', user=user, stories=stories)

# Delete post route
@app.route('/delete_post/<int:post_id>', methods=['POST'])
@login_required
def delete_post(post_id):
    post = Post.query.get_or_404(post_id)
    
    # Check if current user is the author
    if post.author_id != current_user.id:
        flash('You can only delete your own posts!', 'danger')
        return redirect(url_for('index'))
    
    # Delete associated files
    if post.image_filename:
        image_path = os.path.join(current_app.config['UPLOAD_FOLDER'], 'posts', post.image_filename)
        if os.path.exists(image_path):
            os.remove(image_path)
    
    # Delete the post (cascade will handle related records)
    db.session.delete(post)
    db.session.commit()
    flash('Post deleted successfully!', 'success')
    return redirect(url_for('index'))

# Profile routes
@app.route('/profile/<username>')
def profile(username):
    user = User.query.filter_by(username=username).first_or_404()
    page = request.args.get('page', 1, type=int)
    posts = Post.query.filter_by(user_id=user.id, is_reshare=False)\
                     .order_by(Post.created_at.desc())\
                     .paginate(page=page, per_page=10, error_out=False)
    return render_template('profile.html', user=user, posts=posts)

@app.route('/followers/<username>')
def followers(username):
    user = User.query.filter_by(username=username).first_or_404()
    page = request.args.get('page', 1, type=int)
    followers = user.followers.paginate(page=page, per_page=20, error_out=False)
    return render_template('followers.html', user=user, followers=followers)

@app.route('/following/<username>')
def following(username):
    user = User.query.filter_by(username=username).first_or_404()
    page = request.args.get('page', 1, type=int)
    following = user.followed.paginate(page=page, per_page=20, error_out=False)
    return render_template('following.html', user=user, following=following)

# Edit profile route
@app.route('/edit_profile', methods=['GET', 'POST'])
@login_required
def edit_profile():
    if request.method == 'POST':
        current_user.first_name = request.form.get('first_name')
        current_user.last_name = request.form.get('last_name')
        current_user.bio = request.form.get('bio')
        
        # Handle avatar upload
        if 'avatar' in request.files:
            file = request.files['avatar']
            if file and allowed_file(file.filename):
                filename = secure_filename(file.filename)
                unique_filename = f"{secrets.token_hex(16)}_{filename}"
                avatar_path = os.path.join(current_app.config['UPLOAD_FOLDER'], 'avatars', unique_filename)
                os.makedirs(os.path.dirname(avatar_path), exist_ok=True)
                
                # Save and resize avatar
                image = Image.open(file)
                image.thumbnail((200, 200), Image.Resampling.LANCZOS)
                image.save(avatar_path, optimize=True, quality=85)
                current_user.avatar_filename = unique_filename
        
        db.session.commit()
        flash('Profile updated successfully!', 'success')
        return redirect(url_for('profile', username=current_user.username))
    
    # Create a simple form object for the template
    class SimpleForm:
        def hidden_tag(self):
            return ''
    
    form = SimpleForm()
    return render_template('edit_profile.html', form=form)

# Explore route
@app.route('/explore')
def explore():
    page = request.args.get('page', 1, type=int)
    posts = Post.query.filter_by(is_reshare=False)\
                     .order_by(Post.created_at.desc())\
                     .paginate(page=page, per_page=10, error_out=False)
    return render_template('explore.html', posts=posts)

# Notifications route
@app.route('/notifications')
@login_required
def notifications():
    page = request.args.get('page', 1, type=int)
    notifications = Notification.query.filter_by(user_id=current_user.id)\
                                    .order_by(Notification.created_at.desc())\
                                    .paginate(page=page, per_page=20, error_out=False)
    
    # Mark notifications as read
    Notification.query.filter_by(user_id=current_user.id, is_read=False).update({'is_read': True})
    db.session.commit()
    
    return render_template('notifications.html', notifications=notifications)

# Testimonials route
@app.route('/testimonials')
@login_required
def testimonials():
    """Demo testimonials page for authenticated users"""
    # Sample testimonials data that could be from database
    demo_testimonials = [
        {
            'id': 1,
            'user_name': 'Emma Rodriguez',
            'user_title': 'Photographer',
            'user_avatar_color': 'from-blue-400 to-blue-600',
            'content': 'SocialSphere has completely transformed how I share my photography work. The image quality is amazing and the engagement from the community is incredible!',
            'rating': 5,
            'date': '2 days ago',
            'verified': True
        },
        {
            'id': 2,
            'user_name': 'James Park',
            'user_title': 'Small Business Owner',
            'user_avatar_color': 'from-green-400 to-green-600',
            'content': 'As a small business owner, SocialSphere has helped me connect with customers in a more authentic way. The messaging feature is perfect for customer service.',
            'rating': 5,
            'date': '1 week ago',
            'verified': True
        },
        {
            'id': 3,
            'user_name': 'Lisa Thompson',
            'user_title': 'Travel Blogger',
            'user_avatar_color': 'from-purple-400 to-pink-500',
            'content': 'The story feature is perfect for my travel content! I love how easy it is to share experiences and the 24-hour format keeps my content fresh.',
            'rating': 5,
            'date': '3 days ago',
            'verified': True
        },
        {
            'id': 4,
            'user_name': 'David Kim',
            'user_title': 'Fitness Coach',
            'user_avatar_color': 'from-red-400 to-orange-500',
            'content': 'SocialSphere has the best community feel of any platform I\'ve used. My fitness tips reach the right audience and the interaction is genuinely helpful.',
            'rating': 5,
            'date': '5 days ago',
            'verified': True
        },
        {
            'id': 5,
            'user_name': 'Maria Garcia',
            'user_title': 'Art Teacher',
            'user_avatar_color': 'from-teal-400 to-cyan-500',
            'content': 'I use SocialSphere to share my students\' artwork and connect with other educators. The platform makes collaboration so much easier.',
            'rating': 5,
            'date': '1 week ago',
            'verified': True
        },
        {
            'id': 6,
            'user_name': 'Alex Chen',
            'user_title': 'Music Producer',
            'user_avatar_color': 'from-indigo-400 to-purple-600',
            'content': 'The audio and video sharing capabilities are top-notch. I can share my music production process and get real feedback from fellow musicians.',
            'rating': 5,
            'date': '4 days ago',
            'verified': True
        }
    ]
    
    return render_template('testimonials.html', testimonials=demo_testimonials)

# Error handlers
@app.errorhandler(404)
def not_found_error(error):
    return render_template('404.html'), 404

@app.errorhandler(500)
def internal_error(error):
    db.session.rollback()
    return render_template('500.html'), 500