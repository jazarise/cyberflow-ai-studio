# Deployment Guide

This guide outlines how to deploy CyberFlow AI Studio to a production environment using Docker Compose with automated Let's Encrypt SSL.

## Local Testing (No SSL)

For testing the stack locally without SSL:

```bash
docker compose up -d
```
The Dashboard is accessible at `http://localhost:3000` and API at `http://localhost:8000`.

## Production Deployment (VPS with SSL)

For a public-facing deployment (Phase 8 architecture), we use Nginx as a reverse proxy with automated SSL certificate generation via Certbot.

### Prerequisites
- A Linux VPS (e.g., Ubuntu on DigitalOcean, AWS EC2, or Hetzner).
- Docker and Docker Compose V2 installed.
- A registered domain name pointing to your VPS's IP address (A Record).

### Starting the Production Stack

1. **Configure Environment:** 
   Ensure `.env` is fully populated with production-safe secrets. You **must** specify your domain and email for SSL:
   ```env
   DOMAIN_NAME=studio.yourdomain.com
   LETSENCRYPT_EMAIL=admin@yourdomain.com
   ENVIRONMENT=production
   ```

2. **Run the Let's Encrypt Bootstrap Script:**
   This script spins up a temporary Nginx configuration to solve the Let's Encrypt ACME challenge, provisions the certificates, and then starts the permanent Nginx SSL reverse proxy.
   ```bash
   chmod +x deployment/init-letsencrypt.sh
   ./deployment/init-letsencrypt.sh
   ```

3. **Verify:**
   - **Dashboard:** `https://studio.yourdomain.com`
   - **API Docs:** `https://studio.yourdomain.com/docs`

> [!TIP]
> The `certbot` container in `docker-compose.prod.yml` runs a background task that automatically renews the SSL certificates before they expire every 90 days.

### Backup and Recovery
- **Database:** Since the system uses SQLite for the MVP, simply back up the `workflow.db` file in the project root.
- **Storage:** All generated videos, audio, and thumbnails are stored in the `data/` directory. Back this directory up to save your assets.
- **SSL Certificates:** Your SSL certificates are persisted in `./deployment/certbot/conf/`.

## Cloud Scale (Future)
Future deployments will migrate from the local SQLite/EventBus topology to a Kubernetes (K8s) orchestrated environment with distributed PostgreSQL and MinIO object storage.
