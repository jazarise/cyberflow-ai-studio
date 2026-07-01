# CyberFlow AI Studio Architecture

## Overview
CyberFlow AI Studio is an autonomous video generation and publishing pipeline.

## Core Modules
1. **Curriculum Engine (`src/curriculum`)**: Plans the educational path.
2. **AI Content Engine (`src/ai`)**: Interfaces with Gemini to generate storyboards and scripts.
3. **Renderer (`src/renderer`)**: Composes frames using Pillow and pipes them to FFmpeg.
4. **Publishing (`src/publishing`)**: Uploads to YouTube and Instagram.
5. **Workflow Orchestrator (`src/workflow`)**: The brain. Event-driven State Machine that ensures jobs move cleanly from generation to publishing.
6. **Database (`src/database`)**: The central persistence layer (SQLite) using the Repository Pattern.
7. **Queue Engine (`src/queue`)**: Handles priorities and intelligent retry backoffs.

## Data Flow
`Cron/Manual Trigger -> Dispatcher -> Gemini -> Scene Composer -> FFmpeg -> Telegram Review -> Publishing Engine -> Analytics`
