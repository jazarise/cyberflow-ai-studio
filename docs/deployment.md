# Deployment Guide

CyberFlow AI Studio is designed to run completely serverless via GitHub Actions.

## Step-by-Step GitHub Actions Deployment

1. **Push your code to `main`.**
2. **Add Secrets**:
   - `GEMINI_API_KEY`: Required to generate scripts.
   - `TELEGRAM_BOT_TOKEN`: Required for the review gateway.
   - `YOUTUBE_CLIENT_ID` and `YOUTUBE_CLIENT_SECRET`: Required for shorts uploading.
3. **Artifacts**:
   - Every time the workflow runs, it modifies the SQLite database (`cyberflow.db`).
   - The workflow automatically zips and uploads this database back to the GitHub Action run as an artifact (`cyberflow-db`).
   - On the *next* run, the workflow downloads the previous day's database before executing, maintaining state without needing a dedicated cloud database.

## Migrating to a VPS (Future)

If you outgrow GitHub Actions (e.g., rendering takes longer than GitHub's free tier allows), the codebase is modular.
1. Provision a VPS (e.g., DigitalOcean Droplet, AWS EC2).
2. Install Python 3.11 and FFmpeg.
3. Clone the repo, configure `.env`, and run `python -m src.workflow.orchestrator` via a systemd timer or cron job.
