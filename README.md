<div align="center">

<img src="docs/images/banner.webp" alt="Smart Life Planner: tasks, habits, focus and prayer times in one daily plan" width="100%" />

# Smart Life Planner

**A mobile app that plans your day around your tasks, your energy and your prayer times.**

[![CI](https://github.com/MahmoudNagiubX/Smart-Life-Planner/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/MahmoudNagiubX/Smart-Life-Planner/actions/workflows/ci.yml)

<img src="https://img.shields.io/badge/Flutter-6A3DF0?style=for-the-badge&logo=flutter&logoColor=white" alt="Flutter" />
<img src="https://img.shields.io/badge/Riverpod-6A3DF0?style=for-the-badge" alt="Riverpod" />
<img src="https://img.shields.io/badge/FastAPI-6A3DF0?style=for-the-badge&logo=fastapi&logoColor=white" alt="FastAPI" />
<img src="https://img.shields.io/badge/PostgreSQL-6A3DF0?style=for-the-badge&logo=postgresql&logoColor=white" alt="PostgreSQL" />
<img src="https://img.shields.io/badge/SQLAlchemy-6A3DF0?style=for-the-badge&logo=sqlalchemy&logoColor=white" alt="SQLAlchemy" />

[Screenshots](#screenshots) · [Features](#features) · [Daily plan](#how-the-daily-plan-works) · [Architecture](#architecture) · [Run it](#run-it-locally)

</div>

## Overview

Most people keep tasks, habits, notes, a focus timer and prayer times in separate apps. Smart Life Planner puts them together, then uses all of it to suggest a realistic plan for the day. It works in English and Arabic.

## Screenshots

| Home | Daily plan | Prayer times | Tasks |
|---|---|---|---|
| ![Home screen with today's tasks, next prayer and focus timer](docs/images/home.webp) | ![Daily plan with scored focus blocks from 6:30 in the morning](docs/images/daily-plan.webp) | ![Prayer screen showing Isha next and four prayers completed](docs/images/prayer.webp) | ![Task list with priorities and progress for today](docs/images/tasks.webp) |

| Habits | Focus | Notes |
|---|---|---|
| ![Habit list with streaks and categories](docs/images/habits.webp) | ![Focus timer set to a 25 minute session](docs/images/focus.webp) | ![Notes grid with tags and a checklist](docs/images/notes.webp) |

These show the real app and backend, run on a desktop with made-up data.

## Features

| Area | What you can do |
|---|---|
| **Tasks** | Use lists, a calendar, a Kanban board, GTD buckets, the Eisenhower matrix and project timelines |
| **Quick capture** | Add tasks, notes and checklists by typing or by voice |
| **Habits** | Track streaks, set reminders and see weekly progress |
| **Focus** | Run timed sessions and review your focus history |
| **Notes** | Write text notes, checklists and voice notes, with tags and links to tasks |
| **Prayer** | See prayer times, log prayers, find the Qibla and set Quran and Ramadan goals |
| **Reminders** | Snooze, reschedule or dismiss reminders from one place |

## How the daily plan works

The planner is called H-ASAE, short for Human-Aware Adaptive Scheduling and Automation Engine. It uses fixed rules rather than a trained model, so the same day always gives the same plan.

1. It starts with the hours between your wake and sleep times.
2. It sets aside prayer times and anything you already scheduled.
3. It scores each task on priority, deadline, energy and other factors.
4. It fits the best-scoring tasks into the free time and shows the score beside each one.
5. You review the plan. Nothing is saved until you accept it.

## Architecture

```mermaid
%%{init: {'theme':'base','themeVariables':{'primaryColor':'#efe9ff','primaryTextColor':'#1b1f24','primaryBorderColor':'#6a3df0','lineColor':'#6a3df0','edgeLabelBackground':'#ffffff'}}}%%
flowchart LR
    A[Flutter app<br/>Riverpod] -->|REST + JWT| B[FastAPI]
    B --> C[Scheduling engine]
    B --> D[(PostgreSQL)]
    B --> E[Prayer time calculation]
    B -.optional.-> F[Groq<br/>voice and task parsing]
    B -.optional.-> G[Email, Google and Apple sign-in]
```

```text
backend/   FastAPI routes, services, models, migrations and tests
mobile/    Flutter app and tests
docs/      Design notes, algorithms and feature audits
```

## Run it locally

You need Docker, Python 3.12, and Flutter 3.47.

**1. Start the database**

```bash
git clone https://github.com/MahmoudNagiubX/Smart-Life-Planner.git
cd Smart-Life-Planner
cp backend/.env.example backend/.env
docker compose -f infrastructure/docker-compose.yml up -d db
```

**2. Start the backend**

```bash
cd backend
python -m venv .venv
source .venv/bin/activate        # Windows: .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m alembic upgrade head
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

Check it at <http://localhost:8000/health>.

**3. Start the app**

```bash
cd mobile
flutter pub get
flutter run --dart-define=API_BASE_URL=http://10.0.2.2:8000/api/v1
```

`10.0.2.2` is how the Android emulator reaches your computer. On a real phone, use your computer's local network address instead. Only debug builds allow plain HTTP; release builds need an HTTPS backend.

### Optional settings

Add these to `backend/.env`, and keep that file out of Git.

| Setting | Turns on |
|---|---|
| `GROQ_API_KEY` | Voice transcription and smarter task parsing |
| `SMTP_*` | Real verification and password reset emails |
| `GOOGLE_CLIENT_ID` | Google sign-in |
| `APPLE_APP_BUNDLE_ID` | [Apple sign-in](docs/apple_sign_in.md) |

Without email settings, development mode shows the verification code in the app. Set `ENVIRONMENT=production` and a long random `SECRET_KEY` before exposing the backend to anyone else.

### Run the tests

```bash
cd backend && pip install -r requirements-dev.txt && python -m pytest -q
cd mobile && flutter test
```

## Status

This is a working student project, not a published app.

- There is no app download yet, because release builds don't have their own signing key and there is no hosted backend.
- The AI coach detail pages and the separate journal screen aren't finished.
- Voice features, email, and Google and Apple sign-in each need their own keys and aren't covered by the automated tests end to end.

## Author

[Mahmoud Nagiub](https://github.com/MahmoudNagiubX), Software Engineering student at the Egyptian Chinese University.
