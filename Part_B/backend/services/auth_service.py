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


def register_user(username: str, password: str) -> dict:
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
    payload = {
        'sub': user.get('username'),
        'iat': datetime.utcnow(),
        'exp': datetime.utcnow() + timedelta(seconds=JWT_EXP_SECONDS)
    }
    token = jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)
    return token


def generate_refresh_token(user: dict) -> str:
    payload = {
        'sub': user.get('username'),
        'iat': datetime.utcnow(),
        'exp': datetime.utcnow() + timedelta(seconds=JWT_REFRESH_EXP_SECONDS),
        'type': 'refresh'
    }
    token = jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)

    # store refresh token (allow multiple tokens per user)
    users = _load_users()
    u = users.get(user.get('username'))
    if u is not None:
        u.setdefault('refresh_tokens', []).append({'token': token, 'created_at': datetime.utcnow().isoformat()})
        _save_users(users)
    return token


def revoke_refresh_token(token: str) -> bool:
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
    payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
    return payload

