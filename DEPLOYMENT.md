# Deployment Guide

Comprehensive guide to deploy the Job Portal to production using free/low-cost hosting options.

## Deployment Platforms Comparison

| Platform | Tier | PostgreSQL | Redis | Pricing | Recommendation |
|----------|------|------------|-------|---------|-----------------|
| **Render** | Hobby | Free (500MB) | Free (100MB) | Free | ⭐ Best for beginners |
| **Fly.io** | Hobby | Free | Free | Free | ⭐ Good performance |
| **Railway** | Free | Free (1GB) | Free | Free | ⭐ Easy setup |
| **Heroku** | Free (Deprecated) | N/A | N/A | Removed | ❌ No longer free |

## Option 1: Deploy to Render (Recommended)

### Prerequisites
- GitHub account with repository pushed
- Render account (free)

### Step 1: Connect to Render

1. Visit https://render.com
2. Click "Sign Up" with GitHub
3. Authorize render.com

### Step 2: Create PostgreSQL Database

1. Go to Dashboard → New → PostgreSQL
2. Name: `jobportal-db`
3. Database name: `jobportal`
4. Region: Choose closest to you
5. Click "Create Database"
6. Copy connection string (you'll need it)

### Step 3: Create Redis Service

1. Go to Dashboard → New → Redis
2. Name: `jobportal-redis`
3. Region: Same as database
4. Click "Create Redis"
5. Copy connection URL

### Step 4: Create Web Service

1. Go to Dashboard → New → Web Service
2. Connect your GitHub repository
3. Fill in details:
   - **Name**: `jobportal` or similar
   - **Region**: Same as DB
   - **Branch**: `main`
   - **Runtime**: `Python 3.10`
   - **Build Command**:
     ```bash
     pip install -r requirements.txt && python manage.py migrate && python manage.py collectstatic --noinput
     ```
   - **Start Command**:
     ```bash
     daphne -b 0.0.0.0 -p $PORT jobs.asgi:application
     ```

### Step 5: Configure Environment Variables

In Render dashboard, add these environment variables:

```env
DEBUG=False
SECRET_KEY=your-long-random-secret-key-here
ALLOWED_HOSTS=your-app-name.onrender.com,yourdomain.com

# Database from Step 2
DATABASE_URL=postgresql://...  # Copy from PostgreSQL service

# Redis from Step 3
REDIS_URL=redis://...  # Copy from Redis service

# Email (get SMTP credentials)
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=app-specific-password

# OAuth (optional)
SOCIAL_AUTH_GOOGLE_OAUTH2_KEY=your-key
SOCIAL_AUTH_GOOGLE_OAUTH2_SECRET=your-secret

# Disable Postgres for now (use SQLite if needed)
USE_POSTGRES=True
```

### Step 6: Deploy

1. Click "Create Web Service"
2. Render will automatically start deploying
3. Once deployed, get your URL from the dashboard

### Step 7: Post-Deployment Setup

```bash
# SSH into render or use Render Shell
python manage.py createsuperuser

# Load initial data (optional)
python manage.py loaddata accounts/fixtures/accounts_initial_data.json
```

### Render Deployment Complete! ✅

Visit: https://your-app-name.onrender.com

---

## Option 2: Deploy to Fly.io

### Prerequisites
- GitHub account
- Fly.io account (free)
- Fly CLI installed

### Step 1: Install Fly CLI

```bash
# macOS
brew install flyctl

# Windows (PowerShell)
iwr https://fly.io/install.ps1 -useb | iex

# Linux
curl -L https://fly.io/install.sh | sh
```

### Step 2: Login to Fly

```bash
flyctl auth login
```

### Step 3: Initialize Fly App

```bash
cd job_portal
flyctl launch
```

Answer prompts:
- App name: `jobportal` (or your choice)
- Region: Choose closest to you
- Postgres: Yes
- Redis: Yes

### Step 4: Configure fly.toml

Edit `fly.toml` and update:

```toml
[env]
  DEBUG = "False"
  ALLOWED_HOSTS = "jobportal.fly.dev"
  SECRET_KEY = "your-secret-key"

[[services]]
  protocol = "tcp"
  internal_port = 8000
  processes = ["app"]

  [services.concurrency]
    type = "connections"
    hard_limit = 25
    soft_limit = 20

[deploy]
  release_command = "python manage.py migrate"
```

### Step 5: Deploy

```bash
flyctl deploy
```

### Step 6: Create Superuser

```bash
flyctl ssh console -C "python manage.py createsuperuser"
```

### Fly.io Deployment Complete! ✅

Visit: https://jobportal.fly.dev

---

## Option 3: Deploy to Railway

### Prerequisites
- GitHub account
- Railway account (free)

### Step 1: Connect to Railway

1. Visit https://railway.app
2. Click "Start a New Project"
3. Select "Deploy from GitHub repo"
4. Authorize GitHub
5. Select your repository

### Step 2: Add Services

1. Click "Add Service"
2. Choose "PostgreSQL"
3. Click "Add Service" again
4. Choose "Redis"

### Step 3: Configure Django Service

1. Back to main project view
2. Click on repo branch
3. Fill in:
   - **Root Directory**: (leave blank or `.`)
   - **Runtime**: `Python 3.10`
   - **Start Command**:
     ```bash
     python manage.py migrate && daphne -b 0.0.0.0 -p $PORT jobs.asgi:application
     ```

### Step 4: Set Environment Variables

Click "Variables" and add:

```env
DEBUG=False
SECRET_KEY=your-secret-key
ALLOWED_HOSTS=*.railway.app

# Railway auto-sets DATABASE_URL and REDIS_URL
USE_POSTGRES=True

# Email & OAuth...
```

### Step 5: Deploy

Railway auto-deploys on push to main branch.

### Railway Deployment Complete! ✅

URL: https://your-project.railway.app

---

## Post-Deployment Checklist

### Security

- [ ] Set `DEBUG=False` in production
- [ ] Use strong `SECRET_KEY` (generate with `python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"`)
- [ ] Enable HTTPS (most platforms do automatically)
- [ ] Set `SECURE_SSL_REDIRECT=True`
- [ ] Update `ALLOWED_HOSTS` with your domain
- [ ] Set up email for notifications

### Database

- [ ] Run migrations: `python manage.py migrate`
- [ ] Create superuser: `python manage.py createsuperuser`
- [ ] Backup database regularly

### Static Files & Media

- [ ] Collect static files: `python manage.py collectstatic`
- [ ] Set up storage service for media files (S3, etc.)
- [ ] Configure CORS headers for frontend

### Monitoring

- [ ] Set up error tracking (Sentry recommended)
- [ ] Monitor logs for errors
- [ ] Set up alerts for downtime

### Performance

- [ ] Enable caching (Redis)
- [ ] Enable gzip compression
- [ ] Set up CDN for static files (optional)
- [ ] Monitor response times

---

## Custom Domain Setup

### Add Custom Domain to Render

1. In Render dashboard, go to your Web Service
2. Click "Custom Domains"
3. Enter your domain
4. Follow CNAME instructions from your registrar
5. Wait for DNS propagation (can take 24 hours)

### Add Custom Domain to Fly.io

```bash
flyctl certs create your-domain.com
flyctl certs create www.your-domain.com
```

Then update DNS records as instructed.

### Add Custom Domain to Railway

1. Go to project settings
2. Click "Domain" section
3. Add custom domain
4. Update DNS CNAME record

---

## Troubleshooting Deployment

### Database Connection Error

```bash
# Check database URL format
# PostgreSQL: postgresql://user:password@host:port/db

# For Render
# Should be automatically set

# Test connection
python manage.py dbshell
```

### Static Files Not Loading

```bash
# Collect static files on server
python manage.py collectstatic --noinput

# Check STATIC_URL and STATIC_ROOT in settings
# For production, consider S3 storage
```

### WebSocket Connection Error

```bash
# Ensure Daphne is running (not Gunicorn)
# Check WebSocket routes in ai/routing.py
# Verify ASGI_APPLICATION in settings.py
```

### Email Not Sending

```bash
# Check EMAIL_* settings
# For Gmail: use app-specific password
# Check spam folder
# Enable less secure apps (if Gmail)
```

### Memory/Performance Issues

```bash
# Optimize database queries
# Enable Redis caching
# Scale up resources (paid tier)
# Use CDN for static files
```

---

## Backup & Disaster Recovery

### Backup Database

**Render:**
```bash
# Use Render's automatic backups
# Or manual export from dashboard
```

**Fly.io:**
```bash
flyctl postgres backup create
flyctl postgres backup list
```

**Railway:**
```bash
# Use Railway's backup feature in dashboard
```

### Backup Media Files

```bash
# If using S3
aws s3 sync s3://bucket-name ./backup

# If using local storage
# Keep regular file backups
```

---

## Scaling & Optimization

### Render

```bash
# Upgrade to paid tier
# Increase instance size
# Add more Postgres connections
```

### Fly.io

```bash
# Scale instances
flyctl scale count 3

# Upgrade database
flyctl postgres upgrade
```

### Railway

```bash
# Switch to paid plan
# Increase resources via dashboard
```

---

## Monitoring & Logging

### View Logs

**Render:**
```bash
# Via dashboard: Settings → Logs
```

**Fly.io:**
```bash
flyctl logs
```

**Railway:**
```bash
# Via dashboard: Deployments → Logs
```

### Set Up Error Tracking

```bash
# Install Sentry
pip install sentry-sdk

# Update settings.py
import sentry_sdk
from sentry_sdk.integrations.django import DjangoIntegration

sentry_sdk.init(
    dsn="your-sentry-dsn",
    integrations=[DjangoIntegration()],
    traces_sample_rate=1.0,
)
```

---

## Cost Optimization Tips

1. **Use Free Tier**: All 3 platforms offer free tiers
2. **Monitor Usage**: Set up billing alerts
3. **Optimize Queries**: Use database indexes, select_related, prefetch_related
4. **Cache Aggressively**: Use Redis for frequently accessed data
5. **Compress Assets**: Minify CSS/JS in production build
6. **Use CDN**: Serve static files from CDN
7. **Schedule Tasks**: Run Huey tasks during off-peak hours

---

## Summary

| Task | Render | Fly.io | Railway |
|------|--------|--------|---------|
| Setup Time | 10 min | 15 min | 5 min |
| Ease | Easy | Medium | Very Easy |
| Performance | Good | Excellent | Good |
| Support | Good | Excellent | Good |
| Cost | Free | Free | Free |

**Recommendation**: Start with **Railway** (easiest), migrate to **Fly.io** (best perf) as you scale.

---

Happy deploying! 🚀
