# CyberFlow AI Studio

![License](https://img.shields.io/badge/license-MIT-blue)
![Build](https://img.shields.io/badge/build-passing-brightgreen)
![Python Version](https://img.shields.io/badge/python-3.12-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-0.100.0-green)

An automated, event-driven video production and content generation platform. CyberFlow orchestrates research, script generation, storyboard creation, rendering, and cross-platform publishing into a fully automated pipeline.

## Features
- **End-to-End Workflow**: Research -> Script -> QA -> Storyboard -> Render -> Human Review -> Publish -> Analytics
- **AI-Powered**: Integrates with Google Gemini LLMs for high-quality scriptwriting and generation.
- **Event-Driven Architecture**: Highly reliable background job processing using an EventBus and ThreadPoolExecutor.
- **Resilient**: Automatic retries for external APIs, StateMachine-enforced transitions, and recovery mechanisms for interrupted jobs.
- **A/B Testing Engine**: Dynamically generates thumbnail and title variants and evaluates performance.
- **Integrations**: Auto-publishes to YouTube and Instagram; requests human review via Telegram.

## Quickstart

Start the entire stack (FastAPI Backend + Next.js Dashboard) with a single command:
```bash
docker compose up -d
```
Access the Dashboard at `http://localhost:3000` and API Docs at `http://localhost:8000/api/docs`.

## Documentation
- [Architecture](ARCHITECTURE.md)
- [Roadmap](ROADMAP.md)
- [Installation Guide](INSTALL.md)
- [Deployment Guide](DEPLOYMENT.md)
- [Contributing](CONTRIBUTING.md)
- [Changelog](CHANGELOG.md)

## License
This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
