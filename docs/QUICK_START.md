# ⚡ Quick Start Guide (5 Minutes)

Get the upgraded Job Portal running locally in minutes!

## For the Impatient

### Prerequisites
- Python 3.8+
- Node.js 16+
- Docker (optional but recommended)

### Option A: Docker (Easiest - 3 minutes)

```bash
# Clone and navigate
git clone <repo-url> && cd job_portal

# Start everything with Docker
docker-compose up

# In another terminal
docker-compose exec web python manage.py createsuperuser

# Visit:
# Backend: http://localhost:8000
# Admin: http://localhost:8000/admin
# API Docs: http://localhost:8000/api/swagger
# Frontend: http://localhost:3000
```

### Option B: Local Installation (5 minutes)

```bash
# Clone
git clone <repo-url> && cd job_portal

# Python setup
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
python -m spacy download en_core_web_sm

# Redis (must be running)
# macOS: brew install redis && redis-server
# Linux: sudo apt-get install redis-server && redis-server
# Windows: Download from https://github.com/microsoftarchive/redis/releases

# Database
python manage.py migrate
python manage.py createsuperuser

# Frontend setup
cd frontend && npm install && cd ..

# Start backend (Terminal 1)
python manage.py runserver

# Start tasks (Terminal 2)
python manage.py run_huey

# Start frontend (Terminal 3)
cd frontend && npm run dev
```

---

## First Time Setup Checklist

- [ ] Clone repository
- [ ] Install dependencies
- [ ] Create .env file
- [ ] Run migrations
- [ ] Create superuser
- [ ] Start Redis
- [ ] Start servers
- [ ] Visit http://localhost:8000

---

## Key URLs

| Service | URL | Purpose |
|---------|-----|---------|
| Django Admin | http://localhost:8000/admin | Manage data |
| API Docs | http://localhost:8000/api/swagger | API documentation |
| API Root | http://localhost:8000/api/ | API endpoints |
| Frontend | http://localhost:3000 | React app |

---

## Test the AI Voice Assistant

### Via cURL

```bash
# Get auth token
TOKEN=$(curl -X POST http://localhost:8000/api/accounts/token/ \
  -H "Content-Type: application/json" \
  -d '{"email":"your@email.com","password":"password"}' \
  | grep -o '"access":"[^"]*' | cut -d'"' -f4)

# Test chat endpoint
curl -X POST http://localhost:8000/api/ai/chat/ \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"text":"Find me Python developer jobs"}'
```

### Via Python

```python
import requests

# Get token
resp = requests.post('http://localhost:8000/api/accounts/token/', json={
    'email': 'your@email.com',
    'password': 'password'
})
token = resp.json()['access']

# Test chat
headers = {'Authorization': f'Bearer {token}'}
resp = requests.post(
    'http://localhost:8000/api/ai/chat/',
    headers=headers,
    json={'text': 'Find me Python developer jobs'}
)
print(resp.json())
```

---

## Common Tasks

### Create Test Data

```bash
python manage.py shell
>>> from jobsapp.models import Job
>>> from accounts.models import User
>>> user = User.objects.first()
>>> Job.objects.create(
...     user=user,
...     title="Senior Python Developer",
...     description="We need an experienced Python dev",
...     location="San Francisco",
...     type="1",
...     category="Technology"
... )
```

### Run Tests

```bash
python manage.py test
```

### Check Status

```bash
# Backend
python manage.py check

# Database
python manage.py dbshell

# Redis
redis-cli ping  # Should return PONG
```

---

## Troubleshooting

### "Connection refused" on port 8000
- Make sure Django server is running: `python manage.py runserver`

### "redis.exceptions.ConnectionError"
- Start Redis: `redis-server` (macOS: `brew services start redis`)

### "ModuleNotFoundError: No module named 'django'"
- Activate venv: `source venv/bin/activate`
- Install deps: `pip install -r requirements.txt`

### "Port already in use"
- Kill process: `lsof -i :8000` then `kill <PID>`
- Or use different port: `python manage.py runserver 8001`

### Frontend won't load
- Check frontend running: `cd frontend && npm run dev`
- Clear cache: `rm -rf node_modules && npm install`

---

## Next Steps

1. **Read Full Documentation**: `README_UPGRADE.md`
2. **Setup Frontend**: Create React components in `frontend/src/`
3. **Add Features**: Build on the API endpoints
4. **Deploy**: Follow `DEPLOYMENT.md` for free hosting

---

## Architecture at a Glance

```
Browser
  ↓
React Frontend (port 3000)
  ↓ (API calls)
Django REST API (port 8000)
  ↓
PostgreSQL Database
Redis Cache
Huey Task Queue
  ↓
AI Models (Whisper, Sentence-Transformers)
spaCy NLP
```

---

## Environment Variables You Might Need

```env
# Create .env file with these
DEBUG=True
SECRET_KEY=dev-secret-key
DATABASE_URL=sqlite:///db.sqlite3  # or PostgreSQL connection
REDIS_URL=redis://localhost:6379/0
```

---

## Pro Tips

💡 **Use pgAdmin** for database management:
- URL: http://localhost:5050
- Email: admin@example.com
- Password: admin

💡 **View Huey tasks**:
- Run: `python manage.py run_huey`
- Lists all background jobs

💡 **Mock audio for voice testing**:
- Web Speech API in browser doesn't require actual audio in dev

💡 **Hot reload**:
- Backend: Django development server auto-reloads
- Frontend: Vite hot reloading enabled
- Just save files!

---

## Commands Cheat Sheet

```bash
# Database
python manage.py migrate
python manage.py makemigrations
python manage.py shell
python manage.py dbshell

# Server
python manage.py runserver
python manage.py runserver 0.0.0.0:8000

# Admin
python manage.py createsuperuser
python manage.py changepassword <username>

# Static files
python manage.py collectstatic --noinput

# Tests
python manage.py test
python manage.py test ai

# Tasks
python manage.py run_huey

# Fixtures
python manage.py loaddata <fixture_name>
python manage.py dumpdata > backup.json
```

---

## File Structure Reference

```
job_portal/
├── ai/                      # NEW: AI & Voice module
├── dashboard/               # NEW: Dashboard & stats
├── analytics/               # NEW: Analytics tracking
├── jobsapp/
│   └── utils/
│       └── resume_parser.py # NEW: Resume parsing
├── frontend/                # NEW: React app
├── jobs/
│   ├── settings.py         # UPDATED: New configs
│   ├── urls.py             # UPDATED: New routes
│   ├── asgi.py             # NEW: WebSocket config
│   └── tasks.py            # NEW: Background jobs
├── docker-compose.yml       # UPDATED: Multi-service
├── Dockerfile               # UPDATED: Optimized build
├── requirements.txt         # UPDATED: New packages
├── .github/
│   └── workflows/
│       └── ci.yml          # NEW: CI/CD pipeline
├── README_UPGRADE.md        # NEW: Full docs
├── INSTALLATION.md          # NEW: Setup guide
├── DEPLOYMENT.md            # NEW: Deploy guide
└── UPGRADE_SUMMARY.md       # NEW: What changed
```

---

## Support Resources

- **Full Docs**: README_UPGRADE.md
- **Setup Help**: INSTALLATION.md
- **Deployment**: DEPLOYMENT.md
- **What Changed**: UPGRADE_SUMMARY.md
- **API Reference**: http://localhost:8000/api/swagger

---

**You're all set! Start building! 🚀**

*Questions? Check INSTALLATION.md for troubleshooting or README_UPGRADE.md for full documentation.*
