import os
from flask import redirect, url_for, flash, session
from flask_dance.contrib.google import make_google_blueprint, google
from flask_dance.consumer.storage.sqla import OAuthConsumerMixin, SQLAlchemyStorage
from flask_login import login_user, current_user
from app import db
from models import User, OAuth

# Create Google OAuth blueprint
google_bp = make_google_blueprint(
    client_id=os.environ.get("GOOGLE_OAUTH_CLIENT_ID"),
    client_secret=os.environ.get("GOOGLE_OAUTH_CLIENT_SECRET"),
    scope=["openid", "email", "profile"],
    storage=SQLAlchemyStorage(OAuth, db.session, user=current_user)
)

@google_bp.route("/")
def google_login():
    """Handle Google OAuth login"""
    if not google.authorized:
        return redirect(url_for("google.login"))
    
    # Get user info from Google
    resp = google.get("/oauth2/v2/userinfo")
    if not resp.ok:
        flash("Failed to fetch user info from Google.", "error")
        return redirect(url_for("login"))
    
    google_info = resp.json()
    google_user_id = str(google_info["id"])
    email = google_info["email"]
    
    # Check if user already exists by Google ID or email
    user = User.query.filter(
        (User.google_id == google_user_id) | (User.email == email)
    ).first()
    
    if user:
        # Update Google ID if not set
        if not user.google_id:
            user.google_id = google_user_id
            db.session.commit()
        login_user(user)
        flash(f"Welcome back, {user.username}!", "success")
    else:
        # Create new user from Google info
        username = google_info.get("email", "").split("@")[0]
        # Ensure username is unique
        base_username = username
        counter = 1
        while User.query.filter_by(username=username).first():
            username = f"{base_username}{counter}"
            counter += 1
        
        user = User(
            username=username,
            email=email,
            first_name=google_info.get("given_name", ""),
            last_name=google_info.get("family_name", ""),
            google_id=google_user_id,
            avatar_url=google_info.get("picture", "")
        )
        
        db.session.add(user)
        db.session.commit()
        login_user(user)
        flash(f"Welcome to SocialHub, {user.username}!", "success")
    
    return redirect(url_for("index"))