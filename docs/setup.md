# Setup CyberFlow AI Studio

## Local Setup

1. **Clone the repo**
   ```bash
   git clone https://github.com/yourusername/cyberflow-ai-studio.git
   cd cyberflow-ai-studio
   ```

2. **Install Dependencies**
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # On Windows: .\.venv\Scripts\activate
   pip install -r requirements.txt
   ```

3. **Configure Secrets**
   Create a `.env` file in the root directory:
   ```env
   GEMINI_API_KEY=your_key_here
   TELEGRAM_BOT_TOKEN=your_token_here
   ```

4. **Verify Health**
   You can run tests to verify FFmpeg and DB logic is working:
   ```bash
   pytest tests/
   ```

## Production Deployment (GitHub Actions)

1. Go to your repository settings on GitHub.
2. Navigate to **Secrets and variables** > **Actions**.
3. Add the following repository secrets:
   - `GEMINI_API_KEY`
   - `TELEGRAM_BOT_TOKEN`
   - `YOUTUBE_CLIENT_SECRET` (if publishing)
   - `INSTAGRAM_ACCESS_TOKEN` (if publishing)
4. The system will automatically run every day at 8 AM UTC via `.github/workflows/daily-generation.yml`.
