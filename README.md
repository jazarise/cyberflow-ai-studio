# CyberFlow AI Studio

AI-powered educational content automation system.

## Architecture Summary
The system relies on GitHub Actions to schedule a Curriculum Engine that uses Gemini for content generation, followed by video generation, Telegram review, and YouTube upload.

## Installation Instructions
1. Clone the repository.
2. Install dependencies: `pip install -r requirements.txt`
3. Copy `.env.example` to `.env` and fill in the required variables.

## Development Workflow
1. Develop features in `src/`.
2. Run tests in `tests/`.
3. Check `logs/` and `output/` for execution artifacts.

## Roadmap
See [Roadmap](docs/roadmap.md).
