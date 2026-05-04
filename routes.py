import re
from datetime import timedelta

from flask import Blueprint, request, jsonify
from flask_login import login_user, logout_user, login_required, current_user
from itsdangerous import URLSafeTimedSerializer, SignatureExpired, BadSignature
from werkzeug.security import generate_password_hash, check_password_hash

from models import db, Admin, Opportunity

# ── Blueprints ────────────────────────────────────────────────────────────────
auth_bp = Blueprint('auth', __name__)
opportunity_bp = Blueprint('opportunity', __name__)

# ── Constants ─────────────────────────────────────────────────────────────────
ALLOWED_CATEGORIES = ['technology', 'business', 'design', 'marketing', 'data', 'other']

CATEGORY_DISPLAY = {
    'technology': 'Technology',
    'business':   'Business',
    'design':     'Design',
    'marketing':  'Marketing',
    'data':       'Data Science',
    'other':      'Other',
}


# ── Helpers ───────────────────────────────────────────────────────────────────
def valid_email(email: str) -> bool:
    return bool(re.match(r'^[^\s@]+@[^\s@]+\.[^\s@]+$', email))


# ══════════════════════════════════════════════════════════════════════════════
#  TASK 1 — AUTHENTICATION
# ══════════════════════════════════════════════════════════════════════════════

# US-1.1 — Admin Sign Up
@auth_bp.route('/api/signup', methods=['POST'])
def signup():
    data = request.get_json() or {}

    full_name        = data.get('full_name', '').strip()
    email            = data.get('email', '').strip().lower()
    password         = data.get('password', '')
    confirm_password = data.get('confirm_password', '')

    # Validate all fields present
    if not full_name or not email or not password or not confirm_password:
        return jsonify({'error': 'All fields are required'}), 400

    # Validate email format
    if not valid_email(email):
        return jsonify({'error': 'Invalid email format'}), 400

    # Validate password length
    if len(password) < 8:
        return jsonify({'error': 'Password must be at least 8 characters'}), 400

    # Validate passwords match
    if password != confirm_password:
        return jsonify({'error': 'Passwords do not match'}), 400

    # Check if email already registered
    if Admin.query.filter_by(email=email).first():
        return jsonify({'error': 'An account with this email already exists'}), 409

    # Hash and save
    hashed_pw = generate_password_hash(password)
    new_admin = Admin(full_name=full_name, email=email, password_hash=hashed_pw)
    db.session.add(new_admin)
    db.session.commit()

    return jsonify({'message': 'Account created successfully'}), 201


# US-1.2 — Admin Login
@auth_bp.route('/api/login', methods=['POST'])
def login():
    data = request.get_json() or {}

    email       = data.get('email', '').strip().lower()
    password    = data.get('password', '')
    remember_me = data.get('remember_me', False)

    # Generic error — never reveal which field is wrong
    GENERIC_ERROR = 'Invalid email or password'

    if not email or not password:
        return jsonify({'error': GENERIC_ERROR}), 401

    user = Admin.query.filter_by(email=email).first()

    if not user or not check_password_hash(user.password_hash, password):
        return jsonify({'error': GENERIC_ERROR}), 401

    duration = timedelta(days=30) if remember_me else None
    login_user(user, remember=remember_me, duration=duration)

    return jsonify({
        'message': 'Login successful',
        'user': {
            'id':        user.id,
            'full_name': user.full_name,
            'email':     user.email,
        }
    }), 200


# US-1.2 — Logout
@auth_bp.route('/api/logout', methods=['POST'])
@login_required
def logout():
    logout_user()
    return jsonify({'message': 'Signed out successfully'}), 200


# US-1.3 — Forgot Password
@auth_bp.route('/api/forgot-password', methods=['POST'])
def forgot_password():
    from flask import current_app
    data  = request.get_json() or {}
    email = data.get('email', '').strip().lower()

    # Always return the same message (prevents email enumeration)
    SUCCESS_MSG = 'If this email is registered, a reset link has been sent.'

    user = Admin.query.filter_by(email=email).first()
    if user:
        s     = URLSafeTimedSerializer(current_app.config['SECRET_KEY'])
        token = s.dumps(email, salt='password-reset-salt')
        link  = f'http://localhost:5000/api/reset-password?token={token}'
        # Log to console instead of sending a real email
        print(f'\n[PASSWORD RESET LINK for {email}]\n{link}\n')

    return jsonify({'message': SUCCESS_MSG}), 200


# US-1.3 — Reset Password (use token from the console link)
@auth_bp.route('/api/reset-password', methods=['POST'])
def reset_password():
    from flask import current_app
    data         = request.get_json() or {}
    token        = data.get('token', '')
    new_password = data.get('new_password', '')

    if not token or not new_password:
        return jsonify({'error': 'Token and new password are required'}), 400

    if len(new_password) < 8:
        return jsonify({'error': 'Password must be at least 8 characters'}), 400

    s = URLSafeTimedSerializer(current_app.config['SECRET_KEY'])
    try:
        email = s.loads(token, salt='password-reset-salt', max_age=3600)  # 1-hour expiry
    except SignatureExpired:
        return jsonify({'error': 'Reset link has expired. Please request a new one.'}), 400
    except BadSignature:
        return jsonify({'error': 'Invalid reset link.'}), 400

    user = Admin.query.filter_by(email=email).first()
    if not user:
        return jsonify({'error': 'User not found'}), 404

    user.password_hash = generate_password_hash(new_password)
    db.session.commit()
    return jsonify({'message': 'Password reset successfully'}), 200


# ══════════════════════════════════════════════════════════════════════════════
#  TASK 2 — OPPORTUNITY MANAGEMENT
# ══════════════════════════════════════════════════════════════════════════════

def _validate_opportunity(data: dict):
    """Returns (error_msg, cleaned_data) — error_msg is None if valid."""
    name               = data.get('name', '').strip()
    duration           = data.get('duration', '').strip()
    start_date         = data.get('start_date', '').strip()
    description        = data.get('description', '').strip()
    skills             = data.get('skills', '').strip()
    category           = data.get('category', '').strip()
    future_opps        = data.get('future_opportunities', '').strip()
    max_applicants_raw = data.get('max_applicants')

    if not all([name, duration, start_date, description, skills, category, future_opps]):
        return 'All required fields must be filled', None

    if category not in ALLOWED_CATEGORIES:
        return f'Category must be one of: {", ".join(ALLOWED_CATEGORIES)}', None

    # Convert posted shortcode (e.g., "data") to display label for storage.
    category = CATEGORY_DISPLAY.get(category, category)

    max_applicants = None
    if max_applicants_raw not in (None, ''):
        try:
            max_applicants = int(max_applicants_raw)
            if max_applicants < 1:
                return 'Max applicants must be a positive number', None
        except (ValueError, TypeError):
            return 'Max applicants must be a valid number', None

    return None, {
        'name':                 name,
        'duration':             duration,
        'start_date':           start_date,
        'description':          description,
        'skills':               skills,
        'category':             category,
        'future_opportunities': future_opps,
        'max_applicants':       max_applicants,
    }


# US-2.1 — View all opportunities (for the logged-in admin only)
@opportunity_bp.route('/api/opportunities', methods=['GET'])
@login_required
def get_opportunities():
    ops = Opportunity.query.filter_by(admin_id=current_user.id).all()
    return jsonify({'status': 'success', 'data': [op.to_dict() for op in ops]}), 200


# US-2.2 — Add a new opportunity
@opportunity_bp.route('/api/opportunities', methods=['POST'])
@login_required
def create_opportunity():
    data = request.get_json() or {}
    error, cleaned = _validate_opportunity(data)
    if error:
        return jsonify({'error': error}), 400

    op = Opportunity(**cleaned, admin_id=current_user.id)
    db.session.add(op)
    db.session.commit()
    return jsonify({'status': 'success', 'data': op.to_dict()}), 201


# US-2.4 — View a single opportunity's details
@opportunity_bp.route('/api/opportunities/<int:op_id>', methods=['GET'])
@login_required
def get_opportunity(op_id):
    op = Opportunity.query.filter_by(id=op_id, admin_id=current_user.id).first()
    if not op:
        return jsonify({'error': 'Opportunity not found or access denied'}), 404
    return jsonify({'status': 'success', 'data': op.to_dict()}), 200


# US-2.5 — Edit an opportunity
@opportunity_bp.route('/api/opportunities/<int:op_id>', methods=['PUT'])
@login_required
def update_opportunity(op_id):
    op = Opportunity.query.filter_by(id=op_id, admin_id=current_user.id).first()
    if not op:
        return jsonify({'error': 'Opportunity not found or access denied'}), 404

    data = request.get_json() or {}
    error, cleaned = _validate_opportunity(data)
    if error:
        return jsonify({'error': error}), 400

    for key, value in cleaned.items():
        setattr(op, key, value)

    db.session.commit()
    return jsonify({'status': 'success', 'data': op.to_dict()}), 200


# US-2.6 — Delete an opportunity
@opportunity_bp.route('/api/opportunities/<int:op_id>', methods=['DELETE'])
@login_required
def delete_opportunity(op_id):
    op = Opportunity.query.filter_by(id=op_id, admin_id=current_user.id).first()
    if not op:
        return jsonify({'error': 'Opportunity not found or access denied'}), 404

    db.session.delete(op)
    db.session.commit()
    return jsonify({'status': 'success', 'message': 'Opportunity deleted successfully'}), 200
