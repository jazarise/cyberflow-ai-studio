# CyberFlow AI Studio Architecture

## Overview
CyberFlow AI Studio is an automated video production and content generation platform. The architecture is designed to be highly modular, scalable, and resilient, built to handle end-to-end media generation workflows.

## Core Components (MVP)
- **FastAPI Backend**: The core orchestration API that manages workflows, state, and tasks.
- **Next.js Frontend**: The user interface for interacting with the studio, dashboards, and manual review stages.
- **SQLite**: The primary relational database for persistent storage of users, projects, and metadata (optimized for MVP simplicity without the overhead of PostgreSQL).
- **EventBus**: An in-memory thread pool executor used as a task broker (replaces Redis for MVP).
- **Local Storage**: Object storage for large media files, assets, generated videos, and scripts stored in the `data/` directory (replaces MinIO for MVP).
- **Nginx**: Reverse proxy to route traffic between frontend and backend in production configurations.

## System Workflow
1. **Research**: Gathers initial data and trends based on user prompts.
2. **Generate Script**: Uses LLMs to draft video scripts and narratives.
3. **QA Validation**: Automated quality assurance of generated text.
4. **Storyboard**: Breaks the script into scenes and visualizes assets.
5. **Render Video**: Composites assets, voiceovers, and transitions into a final video file.
6. **Human Review**: Pauses workflow for human validation before publishing.
7. **Publish**: Distributes the finalized video to configured channels.
8. **Analytics**: Collects performance metrics.

## Design Principles
- **Event-Driven**: Tasks are triggered asynchronously to prevent blocking the main API.
- **Stateless Services**: Where possible, services are stateless to allow horizontal scaling.
- **Observability**: Comprehensive logging, metrics, and tracing across all components.
- **Fail-safe**: Workflows can resume from the last successful stage in case of failure.
