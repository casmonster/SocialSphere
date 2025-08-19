import os
import secrets
from PIL import Image
from flask import current_app

def save_picture(form_picture, folder='uploads', size=(800, 800)):
    """Save and resize uploaded picture"""
    random_hex = secrets.token_hex(8)
    _, f_ext = os.path.splitext(form_picture.filename)
    picture_fn = random_hex + f_ext
    picture_path = os.path.join(current_app.root_path, 'static', folder, picture_fn)
    
    # Create directory if it doesn't exist
    os.makedirs(os.path.dirname(picture_path), exist_ok=True)
    
    # Resize image
    img = Image.open(form_picture)
    img.thumbnail(size)
    
    # Convert to RGB if necessary (for PNG with transparency)
    if img.mode in ("RGBA", "P"):
        img = img.convert("RGB")
    
    img.save(picture_path, optimize=True, quality=85)
    return picture_fn

def save_video(form_video, folder='uploads'):
    """Save video file without processing"""
    random_hex = secrets.token_hex(8)
    _, f_ext = os.path.splitext(form_video.filename)
    video_fn = random_hex + f_ext
    video_path = os.path.join(current_app.root_path, 'static', folder, video_fn)
    
    # Create directory if it doesn't exist
    os.makedirs(os.path.dirname(video_path), exist_ok=True)
    
    # Save video file directly
    form_video.save(video_path)
    return video_fn

def save_story_media(form_file):
    """Save story media (image or video)"""
    if not form_file:
        return None
        
    # Check file type
    filename = form_file.filename.lower()
    
    # Video extensions
    video_extensions = ['.mp4', '.webm', '.ogg', '.mov', '.avi']
    # Image extensions  
    image_extensions = ['.jpg', '.jpeg', '.png', '.gif', '.webp']
    
    # Determine if it's video or image
    is_video = any(filename.endswith(ext) for ext in video_extensions)
    is_image = any(filename.endswith(ext) for ext in image_extensions)
    
    if is_video:
        return save_video(form_file, 'uploads/stories')
    elif is_image:
        return save_picture(form_file, 'uploads/stories', (800, 800))
    else:
        return None

def save_avatar(form_picture):
    """Save and resize avatar to 300x300"""
    return save_picture(form_picture, 'uploads/avatars', (300, 300))

def save_post_image(form_picture):
    """Save and resize post image to 800x800"""
    return save_picture(form_picture, 'uploads/posts', (800, 800))

def allowed_file(filename):
    """Check if the uploaded file has an allowed extension"""
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS
