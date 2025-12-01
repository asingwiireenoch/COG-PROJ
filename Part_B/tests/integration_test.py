import requests
import json
import time

BASE = 'http://127.0.0.1:5000'

session = requests.Session()

print('1) Register user')
try:
    r = session.post(BASE + '/api/auth/register', json={'username': 'inttester', 'password': 'pass1234'})
    print('  Register status:', r.status_code, r.text)
except Exception as e:
    print('  Register failed (maybe already exists):', e)

print('\n2) Login user')
r = session.post(BASE + '/api/auth/login', json={'username': 'inttester', 'password': 'pass1234'})
print('  Login status:', r.status_code, r.text)
if r.status_code != 200:
    raise SystemExit('Login failed')

payload = r.json()
access = payload.get('token')
print('  Access token length:', len(access) if access else 0)

# Use access token in header for protected route
session.headers.update({'Authorization': f'Bearer {access}'})

print('\n3) Call protected enrich endpoint (should succeed)')
r = session.post(BASE + '/api/data/enrich', json={'topics': ['quantum computing']})
print('  Status:', r.status_code)
print('  Body:', r.text[:200])

print('\n4) Test refresh (server uses refresh cookie)')
# expire access (simulate by invalidating) - we will clear header
session.headers.pop('Authorization', None)

# call protected: should return 401 and client must call /api/auth/refresh
r = session.post(BASE + '/api/data/enrich', json={'topics': ['ai']})
print('  Without auth status:', r.status_code)

print('  Attempting refresh via cookie...')
r = session.post(BASE + '/api/auth/refresh', json={})
print('  Refresh status:', r.status_code, r.text[:200])
if r.status_code == 200:
    new_access = r.json().get('token')
    print('  New token len:', len(new_access))
    session.headers.update({'Authorization': f'Bearer {new_access}'})
    r2 = session.post(BASE + '/api/data/enrich', json={'topics': ['ml']})
    print('  Retry after refresh status:', r2.status_code)

print('\n5) Get quiz list and fetch sample quiz')
r = session.get(BASE + '/api/quizzes')
print('  List status:', r.status_code, r.text)

r = session.get(BASE + '/api/quizzes/quiz-ml-basics')
print('  Quiz fetch status:', r.status_code, r.text[:300])

print('\nIntegration test complete')
