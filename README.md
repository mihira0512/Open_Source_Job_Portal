# AI Job Portal: Django + semantic job matching + voice assistant

A Django job portal for job seekers and employers, extended with an **AI module**:
- semantic job recommendations
- a chatbot
- voice search over WebSockets
- role-based analytics APIs

> **Built on open source.** The core portal (accounts, job posting and applying, resume builder, tags, GraphQL and REST APIs, templates) comes from [manjurulhoque/django-job-portal](https://github.com/manjurulhoque/django-job-portal) by Manjurul Hoque Rumi, MIT licence. This repository adds the modules listed under **What I added**.

![Python](https://img.shields.io/badge/Python-3.8+-3776AB?logo=python&logoColor=white)
![Django](https://img.shields.io/badge/Django-REST%20%7C%20Channels-092E20?logo=django&logoColor=white)
![React](https://img.shields.io/badge/React-Vite-61DAFB?logo=react&logoColor=black)
![License](https://img.shields.io/badge/license-MIT-green)

## What I added

| Module | What it does | Key files |
|---|---|---|
| **Semantic job recommendations** | Embeds a job seeker's profile (skills, experience, resume text) and every open job with `sentence-transformers/all-MiniLM-L6-v2`, ranks jobs by cosine similarity (with a minimum-similarity threshold), caches embeddings, and stores recommendations. It also finds similar jobs and gives a per-job skill-match breakdown. | `ai/ai_job_matcher.py`, `ai/models.py` |
| **Chatbot** | An intent classifier (keywords, plus a semantic fallback using the same embedding model) and a conversational bot that keeps per-user context (e.g. "show my applications"). | `ai/chatbot_logic.py` |
| **Voice assistant** | Browser audio streamed over **Django Channels WebSockets**, transcribed with **OpenAI Whisper** (`tiny`), passed to the chatbot, and logged as `VoiceInteraction` records. Also has notification and chat consumers. | `ai/consumers.py`, `ai/voice_transcription.py`, `ai/routing.py`, `jobs/asgi.py` |
| **Dashboard APIs** | DRF endpoints with role-specific statistics for job seekers, employers and admins (applications, postings, trends), using cached aggregate queries | `dashboard/views.py` |
| **React frontend** | A Vite + React + Tailwind client: job list and detail, applications, profile, auth pages, and a 3D dashboard (react-three-fiber) | `frontend/` |
| **SQLite compatibility** | Lets the project run on SQLite without PostgreSQL-only fields | `utils/sqlite_*.py` |

## Architecture

```
Browser (Django templates or React/Vite client)
   │  HTTP (REST / GraphQL)          WebSocket (/ws/...)
   ▼                                  ▼
Django + DRF + Graphene         Django Channels (Daphne, Redis channel layer)
   │                                  │
   ├── jobsapp / accounts / resume_cv / tags   (upstream portal)
   ├── dashboard  (role-based stats APIs)
   └── ai ──► sentence-transformers (job matching, intents)
           └► Whisper (speech-to-text)
   ▼
SQLite (dev) / PostgreSQL
```

## Tech stack

- **Backend:** Python, Django, Django REST Framework, Graphene (GraphQL), Django Channels, Daphne, simple-JWT, django-allauth.
- **AI:** sentence-transformers, OpenAI Whisper, scikit-learn, NumPy.
- **Frontend:** Django templates; React 18 + Vite + Tailwind CSS (`frontend/`).
- **Infra:** Redis (channel layer), Docker, Procfile.

## Run locally

```bash
git clone https://github.com/mihira0512/Open_Source_Job_Portal.git
cd Open_Source_Job_Portal
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp .env.dev.sample .env          # then set SECRET_KEY and any OAuth keys
python manage.py migrate
python manage.py loaddata accounts_initial_data   # optional sample data
python manage.py runserver        # http://127.0.0.1:8000
```

- **Voice and WebSockets:** need Redis running (`redis-server`) and the ASGI server (`daphne jobs.asgi:application`). Whisper downloads its model on first use.
- **React client:** `cd frontend && npm install && npm run dev`.

Setup notes and earlier upgrade logs are in [`docs/`](docs/).

## Screenshots

These show the base portal's UI, which comes from the upstream project.

| Home | Job details | API docs (Swagger) |
|---|---|---|
| ![Home](screenshots/one.png) | ![Job details](screenshots/three.png) | ![Swagger](screenshots/four.png) |

## Limitations and next steps

- The AI module has no automated tests yet; the `tests/` suite covers the upstream portal.
- Recommendations use profile text only. Adding application history (implicit feedback) is the next step.

## Credits and licence

- Base project: [django-job-portal](https://github.com/manjurulhoque/django-job-portal), © 2019 Manjurul Hoque Rumi, MIT.
- Additions © 2025 Mihira Puja, under the same MIT licence. See [LICENSE](LICENSE).

**Author of the additions:** Mihira Puja · [LinkedIn](https://www.linkedin.com/in/mihira051214) · [GitHub](https://github.com/mihira0512)
