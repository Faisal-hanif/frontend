from flask import Blueprint, request, jsonify
import hashlib
from database import get_db

auth_bp = Blueprint('auth', __name__)

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

# ✅ REGISTER
@auth_bp.route('/api/auth/register', methods=['POST'])
def register():
    data = request.get_json()
    username = data.get('username', '').strip()
    email = data.get('email', '').strip()
    password = data.get('password', '')

    if not username or not email or not password:
        return jsonify({'error': 'All fields required'}), 400

    conn = get_db()
    cursor = conn.cursor()
    try:
        cursor.execute(
    'INSERT INTO users (username, email, password_hash, role) VALUES (?, ?, ?, ?)',
    (username, email, hash_password(password), 'user')
)
        conn.commit()
        return jsonify({'message': 'User registered!'}), 201
    except:
        return jsonify({'error': 'Username or email already exists'}), 409
    finally:
        conn.close()


# ✅ LOGIN
@auth_bp.route('/api/auth/login', methods=['POST'])
def login():
    data = request.get_json()
    email = data.get('email', '').strip()
    password = data.get('password', '')

    conn = get_db()
    cursor = conn.cursor()

    cursor.execute('SELECT * FROM users WHERE email = ?', (email,))
    user = cursor.fetchone()
    conn.close()

    if not user:
        return jsonify({'error': 'User not found'}), 404

    if hash_password(password) != user['password_hash']:
        return jsonify({'error': 'Wrong password'}), 401
    
    

    return jsonify({
        'message': 'Login successful',
        'user_id': user['id'],
        'username': user['username'],
        'email': user['email'],
        'role': user['role']
    }), 200


# ✅ HISTORY (ONLY ONE TIME)
@auth_bp.route('/api/auth/history/<int:user_id>', methods=['GET'])
def get_history(user_id):
    from models import get_user_history
    history = get_user_history(user_id)
    return jsonify(history), 200