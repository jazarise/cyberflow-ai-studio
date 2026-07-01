# Deployment Guide

This guide outlines how to deploy CyberFlow AI Studio to a production-like environment using the MVP Architecture (Phase 5).

## Local Production (Docker Compose)

For testing a production-like setup locally, we use a comprehensive `docker-compose.yml` file that orchestrates the Next.js frontend, FastAPI backend, and an Nginx reverse proxy. 

> [!NOTE]
> The current MVP architecture uses a local **SQLite** database (`workflow.db`) and local file storage (`data/`). These are mapped as volumes directly into the API container to ensure persistence without the overhead of heavy external databases like PostgreSQL or MinIO.

### Starting the Stack

1. **Configure Environment:** Ensure `.env` is fully populated with production-safe secrets (e.g., `GEMINI_API_KEY`, `TELEGRAM_BOT_TOKEN`).
2. **Build and Run:**
   ```bash
   make up
   ```
   (This runs `docker compose up --build -d` in the background).

### Verifying the Stack
- **Dashboard:** Accessible at `http://localhost` (routed via Nginx)
- **API Docs:** Accessible at `http://localhost/api/docs`

### Backup and Recovery
- **Database:** Since the system uses SQLite for the MVP, simply back up the `workflow.db` file in the project root.
- **Storage:** All generated videos, audio, and thumbnails are stored in the `data/` directory. Back this directory up to save your assets.

## Cloud Production (Future)
Future deployments (Phase 7) will utilize Kubernetes (K8s) or managed cloud services (e.g., AWS ECS, RDS, S3). At that point, the system will switch back to PostgreSQL and object storage.
