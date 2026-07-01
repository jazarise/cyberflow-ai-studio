.PHONY: test lint build up down install clean

test:
	.\.venv\Scripts\python -m pytest tests/ -v

lint:
	.\.venv\Scripts\python -m flake8 src/ tests/

build:
	docker compose build

up:
	docker compose up --build -d

down:
	docker compose down

install:
	python -m venv .venv
	.\.venv\Scripts\python -m pip install -r requirements.txt
	cd dashboard && npm install

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} +
	rm -rf .venv
