import json
from pathlib import Path
from datetime import datetime, timedelta
import os

import jwt
from werkzeug.security import generate_password_hash, check_password_hash
from dotenv import load_dotenv

load_dotenv()

ROOT = Path(__file__).parent.parent
USERS_FILE = ROOT / 'users.json'

JWT_SECRET = os.environ.get('JWT_SECRET', 'dev-secret-change-me')
JWT_ALGORITHM = 'HS256'
JWT_EXP_SECONDS = int(os.environ.get('JWT_EXP_SECONDS', 3600))
JWT_REFRESH_EXP_SECONDS = int(os.environ.get('JWT_REFRESH_EXP_SECONDS', 60*60*24*7))


def _load_users():
    if not USERS_FILE.exists():
        return {}
    try:
        with open(USERS_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception:
        return {}


def _save_users(users):
    with open(USERS_FILE, 'w', encoding='utf-8') as f:
        json.dump(users, f, indent=2)


def validate_username(username: str):
    """Validate username format and length"""
    if not username or not isinstance(username, str):
        return False, 'Username is required'
    username = username.strip()
    if len(username) < 3:
        return False, 'Username must be at least 3 characters long'
    if len(username) > 50:
        return False, 'Username must be less than 50 characters'
    if not username.replace('_', '').replace('-', '').isalnum():
        return False, 'Username can only contain letters, numbers, underscores, and hyphens'
    return True, ''


def validate_password(password: str):
    """Validate password strength"""
    if not password or not isinstance(password, str):
        return False, 'Password is required'
    if len(password) < 6:
        return False, 'Password must be at least 6 characters long'
    if len(password) > 128:
        return False, 'Password must be less than 128 characters'
    return True, ''


def register_user(username: str, password: str) -> dict:
    """Register a new user with validation"""
    # Validate username
    username_valid, username_error = validate_username(username)
    if not username_valid:
        raise ValueError(username_error)
    
    # Validate password
    password_valid, password_error = validate_password(password)
    if not password_valid:
        raise ValueError(password_error)
    
    username = username.strip()
    users = _load_users()
    if username in users:
        raise ValueError('User already exists')

    pw_hash = generate_password_hash(password)
    user = {
        'username': username,
        'password_hash': pw_hash,
        'created_at': datetime.utcnow().isoformat()
    }
    users[username] = user
    _save_users(users)
    return user


def verify_user(username: str, password: str) -> dict | None:
    users = _load_users()
    user = users.get(username)
    if not user:
        return None
    if check_password_hash(user.get('password_hash', ''), password):
        return user
    return None


def generate_token(user: dict) -> str:
    username = user.get('username')
    if not username:
        raise ValueError('User must have a username')
    
    payload = {
        'sub': username,
        'iat': datetime.utcnow(),
        'exp': datetime.utcnow() + timedelta(seconds=JWT_EXP_SECONDS)
    }
    token = jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)
    return token


def generate_refresh_token(user: dict) -> str:
    username = user.get('username')
    if not username:
        raise ValueError('User must have a username')
    
    payload = {
        'sub': username,
        'iat': datetime.utcnow(),
        'exp': datetime.utcnow() + timedelta(seconds=JWT_REFRESH_EXP_SECONDS),
        'type': 'refresh'
    }
    token = jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)

    # store refresh token (allow multiple tokens per user)
    try:
        users = _load_users()
        u = users.get(username)
        if u is not None:
            u.setdefault('refresh_tokens', []).append({'token': token, 'created_at': datetime.utcnow().isoformat()})
            _save_users(users)
    except Exception as e:
        # Log error but don't fail token generation
        print(f"Warning: Could not save refresh token to users.json: {e}")
    return token


def revoke_refresh_token(token: str) -> bool:
    try:
        users = _load_users()
        changed = False
        for uname, u in users.items():
            tokens = u.get('refresh_tokens', [])
            newt = [t for t in tokens if t.get('token') != token]
            if len(newt) != len(tokens):
                u['refresh_tokens'] = newt
                changed = True
        if changed:
            _save_users(users)
        return changed
    except Exception as e:
        print(f"Warning: Could not revoke refresh token: {e}")
        return False


def verify_refresh_token(token: str) -> dict | None:
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        if payload.get('type') != 'refresh':
            return None
        uname = payload.get('sub')
        users = _load_users()
        u = users.get(uname)
        if not u:
            return None
        tokens = [t.get('token') for t in u.get('refresh_tokens', [])]
        if token in tokens:
            return u
    except Exception:
        return None
    return None


def decode_token(token: str) -> dict:
    """Decode and validate JWT token"""
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        return payload
    except jwt.ExpiredSignatureError:
        raise ValueError('Token has expired')
    except jwt.InvalidTokenError as e:
        raise ValueError(f'Invalid token: {str(e)}')


def verify_token(token: str) -> dict | None:
    """Verify access token and return user info"""
    try:
        payload = decode_token(token)
        # Ensure it's not a refresh token
        if payload.get('type') == 'refresh':
            return None
        username = payload.get('sub')
        if not username:
            return None
        users = _load_users()
        user = users.get(username)
        return user
    except Exception:
        return None

