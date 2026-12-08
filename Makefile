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

render-start:
	uv run gunicorn task_manager.wsgi

.PHONY: install build-css collectstatic migrate build setup render-start

test:
	uv run python manage.py test

lint:
	uv run ruff check .
