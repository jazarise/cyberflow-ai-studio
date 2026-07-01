# Deployment with Docker

CyberFlow AI Studio is designed to be deployed using Docker and Docker Compose. This ensures a consistent environment regardless of your hosting provider.

## Prerequisites
- Docker
- Docker Compose

## Steps

1. **Clone the repository:**
   ```bash
   git clone https://github.com/yourusername/cyberflow-ai-studio.git
   cd cyberflow-ai-studio
   ```

2. **Configure Environment Variables:**
   Copy `.env.example` to `.env` and fill in your API keys (Gemini, YouTube, etc.).

3. **Launch the Stack:**
   ```bash
   cd deployment/docker
   docker compose up -d
   ```

4. **Verify:**
   Access the dashboard at `http://localhost:8000`.
