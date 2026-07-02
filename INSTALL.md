# Installation Guide

This guide covers setting up CyberFlow AI Studio for local development.

## Prerequisites
- Docker & Docker Compose
- Node.js (v18+)
- Python (3.10+)
- Make

## Steps

1. **Clone the repository:**
   ```bash
   git clone https://github.com/your-org/CyberFlow-AI-Studio.git
   cd CyberFlow-AI-Studio
   ```

2. **Environment Variables:**
   Copy the example environment file and adjust the settings as needed.
   ```bash
   cp .env.example .env
   ```

3. **Backend Setup (Python):**
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # On Windows use `.venv\Scripts\activate`
   pip install -r requirements.txt
   ```

4. **Frontend Setup (Node.js):**
   ```bash
   cd dashboard
   npm install
   cd ..
   ```

5. **Start Infrastructure Services:**
   We recommend using Docker Compose to start the entire stack (Nginx, API Backend, Next.js Frontend).
   ```bash
   docker compose up -d
   ```

6. **Run the Application Locally:**
   You can start the backend API and frontend separately, or use the provided Makefile:
   ```bash
   make run
   ```

## Troubleshooting
- Ensure ports `8000` (FastAPI), `3000` (Next.js), `5432` (Postgres), `6379` (Redis), and `9000` (MinIO) are available on your host machine.
- Verify your `.env` credentials match the docker-compose environment variables.
