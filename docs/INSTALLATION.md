# Installation & Setup Guide

Complete step-by-step guide to set up the upgraded Job Portal with all new features.

## Table of Contents

1. [Prerequisites](#prerequisites)
2. [Backend Setup](#backend-setup)
3. [Frontend Setup](#frontend-setup)
4. [Database Setup](#database-setup)
5. [Redis & Services](#redis--services)
6. [Running the Application](#running-the-application)
7. [Verification](#verification)
8. [Troubleshooting](#troubleshooting)

## Prerequisites

### System Requirements

- **OS**: Windows 10+, macOS 10.14+, or Ubuntu 18.04+
- **Python**: 3.8 or higher
- **Node.js**: 16.0 or higher
- **npm**: 8.0 or higher
- **Docker**: (Optional, but recommended)

### Software to Install

```bash
# Python (if not already installed)
# Windows: Download from https://www.python.org/
# macOS: brew install python@3.10
# Ubuntu: sudo apt-get install python3.10

# Node.js
# Download from https://nodejs.org/

# Git
# Download from https://git-scm.com/

# Docker (Optional)
# Download from https://www.docker.com/products/docker-desktop/
```

## Backend Setup

### Step 1: Clone Repository

```bash
git clone <repository-url>
cd job_portal
```

### Step 2: Create Virtual Environment

**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**macOS/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install Python Dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt

# Download spaCy model for NLP
python -m spacy download en_core_web_sm
```

### Step 4: Set Up Environment Variables

```bash
# Copy sample .env file
cp .env.sample .env  # macOS/Linux
copy .env.sample .env  # Windows

# Edit .env with your settings (see .env.sample for all options)
```

### Step 5: Set Up Database

For **development** (SQLite):
```bash
python manage.py migrate
python manage.py createsuperuser
python manage.py loaddata accounts/fixtures/accounts_initial_data.json
```

For **production** (PostgreSQL):

First, install PostgreSQL and update `.env`:
```env
USE_POSTGRES=True
DB_NAME=jobportal
DB_USER=postgres
DB_PASSWORD=your_password
DB_HOST=localhost
DB_PORT=5432
```

Then run:
```bash
python manage.py migrate
python manage.py createsuperuser
```

### Step 6: Collect Static Files

```bash
python manage.py collectstatic --noinput
```

### Step 7: Verify Backend Setup

```bash
python manage.py check
```

Expected output: `System check identified no issues (0 silenced).`

## Frontend Setup

### Step 1: Navigate to Frontend Directory

```bash
cd frontend
```

### Step 2: Install Dependencies

```bash
npm install
```

### Step 3: Create Environment File

```bash
# Create .env file in frontend directory
echo "VITE_API_URL=http://localhost:8000/api" > .env
echo "VITE_WS_URL=ws://localhost:8000/ws" >> .env

# Windows (use notepad instead)
```

### Step 4: Verify Frontend Installation

```bash
npm run build
```

Should complete without errors.

## Database Setup

### Option A: SQLite (Development)

No additional setup needed! SQLite is embedded in Python.

### Option B: PostgreSQL (Production)

**macOS:**
```bash
brew install postgresql
brew services start postgresql
createdb jobportal
```

**Ubuntu:**
```bash
sudo apt-get install postgresql postgresql-contrib
sudo -u postgres createdb jobportal
```

**Windows:**
Download PostgreSQL installer from https://www.postgresql.org/download/windows/

After installation:
```bash
psql -U postgres -c "CREATE DATABASE jobportal;"
```

## Redis & Services

### Install Redis

**macOS:**
```bash
brew install redis
brew services start redis
```

**Ubuntu:**
```bash
sudo apt-get install redis-server
sudo systemctl start redis-server
```

**Windows:**
- Download from: https://github.com/microsoftarchive/redis/releases
- Or use Windows Subsystem for Linux (WSL)

### Verify Redis is Running

```bash
redis-cli ping
# Should return: PONG
```

## Running the Application

### Method 1: Traditional Development (Recommended for Learning)

**Terminal 1 - Django Server:**
```bash
# In project root, with venv activated
python manage.py runserver 0.0.0.0:8000
```

**Terminal 2 - Huey Task Worker:**
```bash
python manage.py run_huey
```

**Terminal 3 - React Frontend:**
```bash
cd frontend
npm run dev
```

### Method 2: Docker Compose (Recommended for Production)

```bash
# Build images
docker-compose build

# Start all services
docker-compose up

# In another terminal, run migrations
docker-compose exec web python manage.py migrate

# Create superuser
docker-compose exec web python manage.py createsuperuser
```

### Method 3: Makefile (If Available)

```bash
make install
make run
```

## Verification

### Backend Health Check

1. **API Available:**
   ```bash
   curl http://localhost:8000/api/
   ```

2. **Admin Panel:**
   Open http://localhost:8000/admin in browser
   - Username: (superuser email)
   - Password: (superuser password)

3. **API Documentation (Swagger):**
   http://localhost:8000/api/swagger

### Frontend Health Check

1. **React App:**
   Open http://localhost:3000 in browser

2. **API Connection:**
   Check browser console for any errors

### Voice Assistant

1. **Test Voice Endpoint:**
   ```bash
   curl -X POST http://localhost:8000/api/ai/voice/ \
     -H "Authorization: Bearer <token>" \
     -H "Content-Type: application/json" \
     -d '{"audio":"base64_encoded_audio"}'
   ```

2. **Test Chat Endpoint:**
   ```bash
   curl -X POST http://localhost:8000/api/ai/chat/ \
     -H "Authorization: Bearer <token>" \
     -H "Content-Type: application/json" \
     -d '{"text":"Find me Python jobs"}'
   ```

## Common Issues & Troubleshooting

### Python Issues

**Error: `ModuleNotFoundError: No module named 'django'`**
```bash
# Solution: Activate virtual environment and install requirements
source venv/bin/activate
pip install -r requirements.txt
```

**Error: `DJANGO_SETTINGS_MODULE not set`**
```bash
# Solution: Run manage.py from project root
cd job_portal
python manage.py runserver
```

### Database Issues

**Error: `psycopg2 import error`**
```bash
# Solution: Install PostgreSQL adapter
pip install psycopg2-binary
```

**Error: `database does not exist`**
```bash
# Solution: Create database
createdb jobportal  # macOS/Linux
```

### Redis Issues

**Error: `ConnectionError: Error 111 connecting to localhost:6379`**
```bash
# Solution: Start Redis server
redis-server  # macOS/Linux
# Or use Docker: docker run -p 6379:6379 redis:latest
```

### Node/npm Issues

**Error: `npm: command not found`**
```bash
# Solution: Install Node.js from https://nodejs.org/
```

**Error: `npm ERR! code EACCES`**
```bash
# Solution: Fix npm permissions
mkdir ~/.npm-global
npm config set prefix '~/.npm-global'
export PATH=~/.npm-global/bin:$PATH
```

### Port Already in Use

**Error: `Address already in use`**
```bash
# Find process using port
lsof -i :8000  # macOS/Linux
netstat -ano | findstr :8000  # Windows

# Kill process
kill <PID>  # macOS/Linux
taskkill /PID <PID> /F  # Windows
```

### SSL/TLS Issues

**Error: `SSL: CERTIFICATE_VERIFY_FAILED`**
```bash
# Solution: Disable SSL verification for development (NOT for production)
export PYTHONHTTPSVERIFY=0
# Or check your certificate installation
```

## Next Steps

1. **Create Admin Account:**
   ```bash
   python manage.py createsuperuser
   ```

2. **Add Sample Data:**
   - Go to http://localhost:8000/admin
   - Add job categories, tags, companies

3. **Configure Social Auth:**
   - Go to admin and set up OAuth2 credentials
   - Add Google/GitHub keys from their developer consoles

4. **Test API Endpoints:**
   - Visit http://localhost:8000/api/jobs/
   - Try creating an application

5. **Deploy:**
   - Follow deployment guide in README_UPGRADE.md
   - Set up CI/CD with GitHub Actions
   - Deploy to Render, Fly.io, or Railway

## Support & Help

- **Documentation**: Check README_UPGRADE.md
- **Issues**: File an issue on GitHub
- **Tests**: Run `python manage.py test`
- **Logs**: Check console output and log files

## Quick Commands Reference

```bash
# Backend
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
python manage.py collectstatic
python manage.py test
python manage.py run_huey

# Frontend
npm install
npm run dev
npm run build
npm run lint

# Database
python manage.py shell
python manage.py dbshell

# Docker
docker-compose up
docker-compose down
docker-compose logs web
```

---

**Happy coding! 🚀**
