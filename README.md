# AZ-104 Study Lab

A **personal Microsoft Azure Administrator (AZ-104)** exam preparation quiz with 42 **original scenario questions**, built using Flask, Python, SQLite, HTML/CSS/JavaScript, and Docker. Not part of Code Platoon or Mi Camino Español.

> Independent study aid; not affiliated with Microsoft. These are original learning scenarios, not leaked exam questions. Review the official [AZ-104 study guide](https://learn.microsoft.com/en-us/credentials/certifications/resources/study-guides/az-104) for current objectives.

## Features

- Five exam domains based on the April 17, 2026 Microsoft Learn objectives
- Randomized 10-, 20-, or 40-question quizzes
- Topic/domain filter and instant server-side grading
- Explanation after each submitted answer
- Saved-question and missed-question review modes
- Overall accuracy and breakdown by exam domain
- Dark mode and responsive mobile-friendly UI
- Browser-only study history (no account required)
- Flask JSON API and SQLite-backed question bank
- Unit tests; local Python or Docker startup

## Start locally (WSL Ubuntu)

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python app.py
```

Open **http://127.0.0.1:5000** in your browser. Do not use Flask's development server for public deployment.

## Alternative: Docker

```bash
docker compose up --build -d
```

Open **http://127.0.0.1:5001**. Docker Compose binds only to localhost by default; it does **not** publish the app publicly.

## Run tests

```bash
python -m unittest discover -s tests -v
```

## API

| Endpoint | Behavior |
| --- | --- |
| `GET /` | HTML quiz |
| `GET /api/health` | Health status |
| `GET /api/domains` | Exam domains and question counts |
| `GET /api/questions?domain=Compute&limit=10&shuffle=1` | Questions without correct answers |
| `POST /api/grade` | Grade `{ "question_id": 1, "answer": "A" }` with explanation |

Add original questions to `questions.json`. The SQLite bank synchronizes IDs at startup. History is local to each browser and does not require a database account.

## GitHub publishing (your own repo)

In your local project directory with GitHub CLI already authenticated:

```bash
git init
 git add .
git commit -m "Build personal AZ-104 scenario quiz app"
git branch -M main
gh repo create az104-study-lab --public --source=. --remote=origin --push
```

If a repository named `az104-study-lab` already exists, use `git remote add origin https://github.com/YOUR_USERNAME/az104-study-lab.git` and `git push -u origin main` instead. Do not commit `.env`, credentials, or TLS private keys.

## Notes

- Do not treat local quiz accuracy as an official exam-readiness score.
- This app is deliberately separate from your existing Spanish project.
- Original implementation inspired by the general quiz concept in [AssafWaknin/quiz-app](https://github.com/AssafWaknin/quiz-app); the app uses its own question bank and implementation.
