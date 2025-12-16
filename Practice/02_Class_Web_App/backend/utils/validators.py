import re
from flask import request, jsonify

def validate_email(email):
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def validate_password(password):
    # At least 8 characters, one uppercase, one lowercase, one number
    if len(password) < 8:
        return False
    if not re.search(r'[A-Z]', password):
        return False
    if not re.search(r'[a-z]', password):
        return False
    if not re.search(r'[0-9]', password):
        return False
    return True

def validate_request_json(schema):
    def decorator(f):
        def decorated_function(*args, **kwargs):
            if not request.is_json:
                return jsonify({'message': 'Request must be JSON'}), 400
            
            data = request.get_json()
            missing_fields = []
            
            for field, field_type in schema.items():
                if field not in data:
                    missing_fields.append(field)
                elif not isinstance(data[field], field_type):
                    return jsonify({'message': f'Field {field} must be of type {field_type.__name__}'}), 400
            
            if missing_fields:
                return jsonify({'message': f'Missing fields: {", ".join(missing_fields)}'}), 400
            
            return f(*args, **kwargs)
        return decorated_function
    return decorator