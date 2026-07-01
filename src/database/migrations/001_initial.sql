CREATE TABLE IF NOT EXISTS schema_migrations (
    version INTEGER PRIMARY KEY,
    applied_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS lessons (
    lesson_id TEXT PRIMARY KEY,
    topic TEXT NOT NULL,
    category TEXT NOT NULL,
    difficulty TEXT,
    curriculum_position INTEGER,
    generated_date TEXT,
    published_date TEXT,
    status TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS jobs (
    job_id TEXT PRIMARY KEY,
    lesson_id TEXT NOT NULL,
    current_state TEXT NOT NULL,
    retry_count INTEGER DEFAULT 0,
    queue_position TEXT,
    start_time TEXT,
    finish_time TEXT,
    execution_duration INTEGER,
    assigned_platforms TEXT
);

CREATE TABLE IF NOT EXISTS generated_content (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    lesson_id TEXT NOT NULL,
    script TEXT,
    storyboard TEXT,
    subtitle_file TEXT,
    metadata TEXT,
    thumbnail_path TEXT,
    video_path TEXT,
    prompt_version TEXT,
    created_at TEXT NOT NULL,
    FOREIGN KEY(lesson_id) REFERENCES lessons(lesson_id)
);

CREATE TABLE IF NOT EXISTS publishing_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    lesson_id TEXT NOT NULL,
    platform TEXT NOT NULL,
    upload_status TEXT NOT NULL,
    publish_time TEXT,
    video_url TEXT,
    response_code INTEGER,
    error_message TEXT,
    retry_count INTEGER DEFAULT 0,
    FOREIGN KEY(lesson_id) REFERENCES lessons(lesson_id)
);

CREATE TABLE IF NOT EXISTS settings (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
