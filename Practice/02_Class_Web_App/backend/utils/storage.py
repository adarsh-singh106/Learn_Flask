import os
import uuid
from werkzeug.utils import secure_filename
from flask import current_app

def save_uploaded_file(file, folder):
    if not file:
        return None
    
    # Create upload directory if it doesn't exist
    upload_dir = os.path.join(current_app.config['UPLOAD_FOLDER'], folder)
    os.makedirs(upload_dir, exist_ok=True)
    
    # Generate a unique filename
    filename = secure_filename(file.filename)
    unique_filename = f"{uuid.uuid4().hex}_{filename}"
    file_path = os.path.join(upload_dir, unique_filename)
    
    # Save the file
    file.save(file_path)
    
    return os.path.join(folder, unique_filename)

def get_file_path(relative_path):
    return os.path.join(current_app.config['UPLOAD_FOLDER'], relative_path)

def delete_file(relative_path):
    file_path = get_file_path(relative_path)
    if os.path.exists(file_path):
        os.remove(file_path)
        return True
    return False