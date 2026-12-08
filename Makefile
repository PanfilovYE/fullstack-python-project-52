install:
	uv sync

build-css:
	uv run python manage.py tailwind build --force

collectstatic:
	uv run python manage.py collectstatic --noinput

migrate:
	uv run python manage.py migrate

build:
	./build.sh

setup: install build-css collectstatic migrate

start:
	uv run gunicorn task_manager.wsgi:application --bind 0.0.0.0:$${PORT:-8000}

render-start: start

test:
	uv run python manage.py test

lint:
	uv run ruff check .

.PHONY: install build-css collectstatic migrate build setup start render-start test lint
