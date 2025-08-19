import os
import secrets
from datetime import datetime, timedelta
from flask import render_template, request, redirect, url_for, flash, abort, jsonify, current_app
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from werkzeug.utils import secure_filename
from werkzeug.security import generate_password_hash
from app import app, db
from models import User, Post, Like, Comment, Notification, Message, Story, StoryView
from forms import RegistrationForm, LoginForm, EditProfileForm, PostForm, CommentForm, SearchForm, StoryForm, ForgotPasswordForm, ResetPasswordForm
from utils import save_avatar, save_post_image, save_story_media

# Initialize Flask-Login
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'
login_manager.login_message_category = 'info'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

@app.context_processor
def inject_search_form():
    """Make search form available in all templates"""
    return dict(search_form=SearchForm())

@app.before_request
def before_request():
    """Update last seen time for authenticated users"""
    if current_user.is_authenticated:
        current_user.last_seen = datetime.utcnow()
        db.session.commit()

@app.route('/')
def index():
    """Home page with public feed for all users"""
    if current_user.is_authenticated:
        page = request.args.get('page', 1, type=int)
        # Show all public posts, not just followed posts
        posts = Post.query.order_by(Post.created_at.desc()).paginate(
            page=page, per_page=10, error_out=False)
        return render_template('index.html', posts=posts)
    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    """User registration"""
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    
    form = RegistrationForm()
    if form.validate_on_submit():
        user = User(
            username=form.username.data,
            email=form.email.data.lower(),
            first_name=form.first_name.data,
            last_name=form.last_name.data
        )
        user.set_password(form.password.data)
        db.session.add(user)
        db.session.commit()
        
        flash('Registration successful! You can now sign in.', 'success')
        return redirect(url_for('login'))
    
    return render_template('register.html', form=form)

@app.route('/login', methods=['GET', 'POST'])
def login():
    """User login"""
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    
    form = LoginForm()
    if form.validate_on_submit():
        # Try to find user by username or email
        user = User.query.filter(
            (User.username == form.username_or_email.data) |
            (User.email == form.username_or_email.data.lower())
        ).first()
        
        if user and user.check_password(form.password.data):
            login_user(user)
            next_page = request.args.get('next')
            flash(f'Welcome back, {user.username}!', 'success')
            return redirect(next_page) if next_page else redirect(url_for('index'))
        else:
            flash('Invalid username/email or password', 'danger')
    
    return render_template('login.html', form=form)

@app.route('/logout')
@login_required
def logout():
    """User logout"""
    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('index'))

@app.route('/forgot_password', methods=['GET', 'POST'])
def forgot_password():
    """Forgot password - request reset"""
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    
    form = ForgotPasswordForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data.lower()).first()
        if user:
            # Generate reset token
            token = secrets.token_urlsafe(32)
            user.reset_token = token
            user.reset_token_expiry = datetime.utcnow() + timedelta(hours=1)
            db.session.commit()
            
            # In a real app, you would send an email here
            # For demo purposes, we'll just show the reset link
            reset_url = url_for('reset_password', token=token, _external=True)
            flash(f'Password reset link: {reset_url}', 'info')
            flash('Check the message above for your reset link (in production, this would be sent to your email)', 'warning')
        else:
            flash('No account found with that email address.', 'error')
        
        return redirect(url_for('login'))
    
    return render_template('forgot_password.html', form=form)

@app.route('/reset_password/<token>', methods=['GET', 'POST'])
def reset_password(token):
    """Reset password with valid token"""
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    
    user = User.query.filter_by(reset_token=token).first()
    
    if not user or not user.reset_token_expiry or user.reset_token_expiry < datetime.utcnow():
        flash('Invalid or expired reset token.', 'error')
        return redirect(url_for('forgot_password'))
    
    form = ResetPasswordForm()
    if form.validate_on_submit():
        user.password_hash = generate_password_hash(form.password.data)
        user.reset_token = None
        user.reset_token_expiry = None
        db.session.commit()
        
        flash('Your password has been reset successfully. You can now log in.', 'success')
        return redirect(url_for('login'))
    
    return render_template('reset_password.html', form=form, token=token)

@app.route('/profile/<username>')
def profile(username):
    """User profile page"""
    user = User.query.filter_by(username=username).first_or_404()
    page = request.args.get('page', 1, type=int)
    posts = user.posts.order_by(Post.created_at.desc()).paginate(
        page=page, per_page=10, error_out=False)
    return render_template('profile.html', user=user, posts=posts)

@app.route('/edit_profile', methods=['GET', 'POST'])
@login_required
def edit_profile():
    """Edit user profile"""
    form = EditProfileForm()
    if form.validate_on_submit():
        current_user.first_name = form.first_name.data
        current_user.last_name = form.last_name.data
        current_user.bio = form.bio.data
        current_user.website = form.website.data
        current_user.location = form.location.data
        
        if form.avatar.data:
            try:
                avatar_filename = save_avatar(form.avatar.data)
                current_user.avatar_filename = avatar_filename
            except Exception as e:
                flash('Error uploading avatar. Please try again.', 'danger')
        
        db.session.commit()
        flash('Your profile has been updated!', 'success')
        return redirect(url_for('profile', username=current_user.username))
    
    elif request.method == 'GET':
        form.first_name.data = current_user.first_name
        form.last_name.data = current_user.last_name
        form.bio.data = current_user.bio
        form.website.data = current_user.website
        form.location.data = current_user.location
    
    return render_template('edit_profile.html', form=form)

@app.route('/create_post', methods=['GET', 'POST'])
@login_required
def create_post():
    """Create a new post"""
    form = PostForm()
    if form.validate_on_submit():
        post = Post(content=form.content.data, author=current_user)
        
        if form.image.data:
            try:
                image_filename = save_post_image(form.image.data)
                post.image_filename = image_filename
            except Exception as e:
                flash('Error uploading image. Please try again.', 'danger')
                return render_template('create_post.html', form=form)
        
        db.session.add(post)
        db.session.commit()
        flash('Your post has been created!', 'success')
        return redirect(url_for('index'))
    
    return render_template('create_post.html', form=form)

@app.route('/post/<int:id>')
def post_detail(id):
    """Post detail page with comments"""
    post = Post.query.get_or_404(id)
    form = CommentForm()
    comments = Comment.query.filter_by(post_id=id).order_by(Comment.created_at.asc()).all()
    return render_template('post_detail.html', post=post, form=form, comments=comments)

@app.route('/like/<int:post_id>', methods=['POST'])
@login_required
def toggle_like(post_id):
    """Toggle like on a post"""
    post = Post.query.get_or_404(post_id)
    like = Like.query.filter_by(user_id=current_user.id, post_id=post_id).first()
    
    if like:
        # Unlike
        db.session.delete(like)
        action = 'unliked'
    else:
        # Like
        like = Like(user_id=current_user.id, post_id=post_id)
        db.session.add(like)
        action = 'liked'
        
        # Create notification for post author (if not self-like)
        if post.author != current_user:
            notification = Notification(
                user_id=post.user_id,
                type='like',
                message=f'{current_user.username} liked your post',
                related_user_id=current_user.id,
                related_post_id=post_id
            )
            db.session.add(notification)
    
    db.session.commit()
    
    return jsonify({
        'success': True,
        'liked': action == 'liked',
        'like_count': post.like_count()
    })

@app.route('/reshare/<int:post_id>', methods=['POST'])
@login_required
def reshare_post(post_id):
    """Reshare a post"""
    original_post = Post.query.get_or_404(post_id)
    
    # Check if user already reshared this post
    existing_reshare = Post.query.filter_by(
        user_id=current_user.id, 
        original_post_id=post_id, 
        is_reshare=True
    ).first()
    
    if existing_reshare:
        # Remove reshare
        db.session.delete(existing_reshare)
        action = 'unreshared'
    else:
        # Create reshare
        reshare = Post(
            content="",  # Empty content for pure reshare
            user_id=current_user.id,
            original_post_id=post_id,
            is_reshare=True
        )
        db.session.add(reshare)
        action = 'reshared'
        
        # Create notification for original post author (if not self-reshare)
        if original_post.author != current_user:
            notification = Notification(
                user_id=original_post.user_id,
                type='reshare',
                message=f'{current_user.username} reshared your post',
                related_user_id=current_user.id,
                related_post_id=post_id
            )
            db.session.add(notification)
    
    db.session.commit()
    
    return jsonify({
        'success': True,
        'reshared': action == 'reshared',
        'reshare_count': original_post.reshare_count()
    })

@app.route('/share_post/<int:post_id>', methods=['POST'])
@login_required
def share_post_with_comment(post_id):
    """Create a new post that references/shares another post"""
    original_post = Post.query.get_or_404(post_id)
    comment = request.form.get('comment', '').strip()
    
    if not comment:
        flash('Please add a comment when sharing a post.', 'warning')
        return redirect(url_for('index'))
    
    # Create new post with reference to original
    post_content = f"{comment}\n\nSharing: {request.url_root}post/{post_id}"
    
    new_post = Post(
        content=post_content,
        user_id=current_user.id
    )
    
    db.session.add(new_post)
    
    # Create notification for original post author
    if original_post.author != current_user:
        notification = Notification(
            user_id=original_post.user_id,
            type='share',
            message=f'{current_user.username} shared your post',
            related_user_id=current_user.id,
            related_post_id=post_id
        )
        db.session.add(notification)
    
    db.session.commit()
    flash('Post shared successfully!', 'success')
    return redirect(url_for('index'))

@app.route('/comment/<int:post_id>', methods=['POST'])
@login_required
def add_comment(post_id):
    """Add a comment to a post"""
    post = Post.query.get_or_404(post_id)
    form = CommentForm()
    
    if form.validate_on_submit():
        comment = Comment(
            content=form.content.data,
            author=current_user,
            post=post
        )
        db.session.add(comment)
        
        # Create notification for post author (if not self-comment)
        if post.author != current_user:
            notification = Notification(
                user_id=post.user_id,
                type='comment',
                message=f'{current_user.username} commented on your post',
                related_user_id=current_user.id,
                related_post_id=post_id
            )
            db.session.add(notification)
        
        db.session.commit()
        flash('Your comment has been added!', 'success')
    else:
        flash('Error adding comment. Please try again.', 'danger')
    
    return redirect(url_for('post_detail', id=post_id))

@app.route('/follow/<username>')
@login_required
def follow(username):
    """Follow a user"""
    user = User.query.filter_by(username=username).first()
    if user is None:
        flash('User not found.', 'danger')
        return redirect(url_for('index'))
    if user == current_user:
        flash('You cannot follow yourself!', 'warning')
        return redirect(url_for('profile', username=username))
    
    current_user.follow(user)
    
    # Create notification for the followed user
    notification = Notification(
        user_id=user.id,
        type='follow',
        message=f'{current_user.username} started following you',
        related_user_id=current_user.id
    )
    db.session.add(notification)
    
    db.session.commit()
    flash(f'You are now following {username}!', 'success')
    return redirect(url_for('profile', username=username))

@app.route('/unfollow/<username>')
@login_required
def unfollow(username):
    """Unfollow a user"""
    user = User.query.filter_by(username=username).first()
    if user is None:
        flash('User not found.', 'danger')
        return redirect(url_for('index'))
    if user == current_user:
        flash('You cannot unfollow yourself!', 'warning')
        return redirect(url_for('profile', username=username))
    
    current_user.unfollow(user)
    
    # Create notification for the unfollowed user
    notification = Notification(
        user_id=user.id,
        type='unfollow',
        message=f'{current_user.username} unfollowed you',
        related_user_id=current_user.id
    )
    db.session.add(notification)
    
    db.session.commit()
    flash(f'You are no longer following {username}.', 'info')
    return redirect(url_for('profile', username=username))

@app.route('/explore')
def explore():
    """Explore page with recent posts from all users"""
    page = request.args.get('page', 1, type=int)
    posts = Post.query.order_by(Post.created_at.desc()).paginate(
        page=page, per_page=10, error_out=False)
    return render_template('explore.html', posts=posts)

@app.route('/search')
def search():
    """Search for users"""
    form = SearchForm()
    users = []
    
    if form.validate() and form.query.data:
        query = form.query.data
        users = User.query.filter(
            User.username.contains(query) |
            User.first_name.contains(query) |
            User.last_name.contains(query)
        ).all()
    
    return render_template('explore.html', users=users, search_query=form.query.data if form.query.data else '')

@app.route('/notifications')
@login_required
def notifications():
    """User notifications"""
    page = request.args.get('page', 1, type=int)
    notifications = current_user.notifications.order_by(Notification.created_at.desc()).paginate(
        page=page, per_page=20, error_out=False)
    
    # Mark notifications as read
    unread_notifications = current_user.notifications.filter_by(is_read=False).all()
    for notification in unread_notifications:
        notification.is_read = True
    db.session.commit()
    
    return render_template('notifications.html', notifications=notifications)

@app.route('/followers/<username>')
def followers(username):
    """Show user's followers"""
    user = User.query.filter_by(username=username).first_or_404()
    page = request.args.get('page', 1, type=int)
    # Get all followers with proper pagination
    followers_query = User.query.join(
        followers, (followers.c.follower_id == User.id)
    ).filter(followers.c.followed_id == user.id)
    followers_paginated = followers_query.paginate(page=page, per_page=20, error_out=False)
    return render_template('followers.html', user=user, followers=followers_paginated)

@app.route('/following/<username>')
def following(username):
    """Show who user is following"""
    user = User.query.filter_by(username=username).first_or_404()
    page = request.args.get('page', 1, type=int)
    following = user.followed.paginate(page=page, per_page=20, error_out=False)
    return render_template('following.html', user=user, following=following)

@app.errorhandler(404)
def not_found_error(error):
    return render_template('404.html'), 404

@app.route('/messages')
@login_required
def messages():
    """Messages inbox"""
    page = request.args.get('page', 1, type=int)
    
    # Get all messages involving current user
    all_messages = db.session.query(Message).filter(
        db.or_(
            Message.sender_id == current_user.id,
            Message.recipient_id == current_user.id
        )
    ).order_by(Message.created_at.desc()).all()
    
    # Group by conversation partners
    conversation_partners = {}
    for message in all_messages:
        partner_id = message.sender_id if message.sender_id != current_user.id else message.recipient_id
        if partner_id not in conversation_partners:
            partner = User.query.get(partner_id)
            if partner:  # Ensure partner exists
                unread_count = Message.query.filter(
                    Message.sender_id == partner_id,
                    Message.recipient_id == current_user.id,
                    Message.is_read == False
                ).count()
                
                conversation_partners[partner_id] = {
                    'user': partner,
                    'last_message': message,
                    'unread_count': unread_count
                }
    
    return render_template('messages.html', conversations=list(conversation_partners.values()))

@app.route('/messages/<int:user_id>')
@login_required
def conversation(user_id):
    """View conversation with specific user"""
    partner = User.query.get_or_404(user_id)
    page = request.args.get('page', 1, type=int)
    
    # Get messages between current user and partner with proper query
    messages_query = Message.query.filter(
        db.or_(
            db.and_(Message.sender_id == current_user.id, Message.recipient_id == user_id),
            db.and_(Message.sender_id == user_id, Message.recipient_id == current_user.id)
        )
    ).order_by(Message.created_at.asc())
    
    messages = messages_query.paginate(page=page, per_page=50, error_out=False)
    
    # Mark messages from partner as read
    unread_messages = Message.query.filter_by(
        sender_id=user_id, 
        recipient_id=current_user.id, 
        is_read=False
    ).all()
    
    for msg in unread_messages:
        msg.is_read = True
    
    db.session.commit()
    
    return render_template('conversation.html', partner=partner, messages=messages)

@app.route('/send_message/<int:user_id>', methods=['POST'])
@login_required
def send_message(user_id):
    """Send a message to a user"""
    recipient = User.query.get_or_404(user_id)
    content = request.form.get('content', '').strip()
    
    if not content:
        flash('Message cannot be empty', 'danger')
        return redirect(url_for('conversation', user_id=user_id))
    
    message = Message(
        sender_id=current_user.id,
        recipient_id=user_id,
        content=content
    )
    
    # Create notification for recipient
    notification = Notification(
        user_id=user_id,
        type='message',
        message=f'{current_user.username} sent you a message',
        related_user_id=current_user.id
    )
    
    db.session.add(message)
    db.session.add(notification)
    db.session.commit()
    
    flash('Message sent!', 'success')
    return redirect(url_for('conversation', user_id=user_id))

@app.errorhandler(404)
def not_found_error(error):
    return render_template('404.html'), 404

@app.route('/stories')
@login_required
def stories():
    """Stories feed - show stories from followed users"""
    # Get followed users
    followed_users = current_user.followed.all()
    followed_user_ids = [user.id for user in followed_users] + [current_user.id]
    
    # Get stories from last 24 hours from followed users and current user
    cutoff_time = datetime.utcnow() - timedelta(hours=24)
    
    # Get all active stories
    active_stories = Story.query.filter(
        Story.user_id.in_(followed_user_ids),
        Story.created_at > cutoff_time
    ).order_by(Story.created_at.desc()).all()
    
    # Group stories by user
    user_stories = {}
    for story in active_stories:
        if story.user_id not in user_stories:
            user_stories[story.user_id] = {
                'user': story.author,
                'stories': [],
                'unseen_count': 0
            }
        user_stories[story.user_id]['stories'].append(story)
        
        # Count unseen stories (not for own stories)
        if story.user_id != current_user.id:
            story_view = StoryView.query.filter_by(
                story_id=story.id, 
                user_id=current_user.id
            ).first()
            if not story_view:
                user_stories[story.user_id]['unseen_count'] += 1
    
    return render_template('stories.html', user_stories=list(user_stories.values()))

@app.route('/create_story', methods=['GET', 'POST'])
@login_required
def create_story():
    """Create a new story"""
    form = StoryForm()
    
    if form.validate_on_submit():
        # Validate that either content or image is provided
        if not form.content.data and not form.image.data:
            flash('Please add either text or an image to your story', 'danger')
            return render_template('create_story.html', form=form)
        
        story = Story(
            user_id=current_user.id,
            content=form.content.data,
            background_color=form.background_color.data or '#4F46E5'
        )
        
        # Handle media upload (image or video)
        if form.image.data:
            filename = save_story_media(form.image.data)
            if filename:
                story.image_filename = filename
            else:
                flash('Unsupported file type. Please upload an image or video.', 'danger')
                return render_template('create_story.html', form=form)
        
        db.session.add(story)
        db.session.commit()
        
        flash('Story shared successfully!', 'success')
        return redirect(url_for('stories'))
    
    return render_template('create_story.html', form=form)

@app.route('/story/<int:story_id>')
@login_required
def view_story(story_id):
    """View a specific story"""
    story = Story.query.get_or_404(story_id)
    
    # Check if story is expired
    if story.is_expired():
        flash('This story has expired', 'info')
        return redirect(url_for('stories'))
    
    # Check if user can view this story (must follow the author or be the author)
    if story.author != current_user and not current_user.is_following(story.author):
        abort(403)
    
    # Record view (but not for the author viewing their own story)
    if story.author != current_user:
        existing_view = StoryView.query.filter_by(story_id=story.id, user_id=current_user.id).first()
        if not existing_view:
            view = StoryView(story_id=story.id, user_id=current_user.id)
            db.session.add(view)
            db.session.commit()
    
    # Get other stories from the same user
    user_stories = Story.query.filter_by(
        user_id=story.author.id
    ).filter(
        Story.expires_at > datetime.utcnow(),
        Story.is_active == True
    ).order_by(Story.created_at.asc()).all()
    
    current_index = user_stories.index(story) if story in user_stories else 0
    
    # Convert stories to serializable format
    stories_data = []
    for s in user_stories:
        stories_data.append({
            'id': s.id,
            'content': s.content,
            'image_filename': s.image_filename,
            'background_color': s.background_color,
            'created_at': s.created_at.isoformat(),
            'author': {
                'id': s.author.id,
                'username': s.author.username
            }
        })
    
    return render_template('view_story.html', 
                         story=story, 
                         user_stories=stories_data,
                         current_index=current_index)

@app.route('/user_stories/<username>')
@login_required
def user_stories(username):
    """View all active stories from a specific user"""
    user = User.query.filter_by(username=username).first_or_404()
    
    # Check if current user can view stories (must follow or be the user)
    if user != current_user and not current_user.is_following(user):
        abort(403)
    
    stories = user.active_stories().all()
    if not stories:
        flash('This user has no active stories', 'info')
        return redirect(url_for('stories'))
    
    return render_template('user_stories.html', user=user, stories=stories)

@app.route('/story/<int:story_id>/viewers')
@login_required
def story_viewers(story_id):
    """View who has seen a story (only story owner can see this)"""
    story = Story.query.get_or_404(story_id)
    
    if story.author != current_user:
        abort(403)
    
    viewers = StoryView.query.filter_by(story_id=story.id).order_by(StoryView.viewed_at.desc()).all()
    
    return render_template('story_viewers.html', story=story, viewers=viewers)

@app.route('/delete_story/<int:story_id>', methods=['POST'])
@login_required
def delete_story(story_id):
    """Delete a story"""
    story = Story.query.get_or_404(story_id)
    
    if story.author != current_user:
        abort(403)
    
    # Delete media file if exists
    if story.image_filename:
        try:
            # Try stories folder first, then posts folder for backward compatibility
            stories_path = os.path.join(current_app.root_path, 'static', 'uploads', 'stories', story.image_filename)
            posts_path = os.path.join(current_app.root_path, 'static', 'uploads', 'posts', story.image_filename)
            
            if os.path.exists(stories_path):
                os.remove(stories_path)
            elif os.path.exists(posts_path):
                os.remove(posts_path)
        except:
            pass  # File might not exist
    
    db.session.delete(story)
    db.session.commit()
    
    flash('Story deleted successfully', 'success')
    return redirect(url_for('stories'))

@app.route('/delete_post/<int:post_id>', methods=['POST'])
@login_required
def delete_post(post_id):
    """Delete a post"""
    post = Post.query.get_or_404(post_id)
    
    if post.author != current_user:
        abort(403)
    
    # Delete image file if exists
    if post.image_filename:
        try:
            image_path = os.path.join(current_app.root_path, 'static', 'uploads', 'posts', post.image_filename)
            if os.path.exists(image_path):
                os.remove(image_path)
        except:
            pass  # File might not exist
    
    db.session.delete(post)
    db.session.commit()
    
    flash('Post deleted successfully', 'success')
    return redirect(url_for('index'))

@app.errorhandler(500)
def internal_error(error):
    db.session.rollback()
    return render_template('500.html'), 500
