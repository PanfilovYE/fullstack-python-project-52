install:
	uv sync

collectstatic:
	uv run python manage.py collectstatic --noinput

migrate:
	uv run python manage.py migrate

build:
	./build.sh

setup: install collectstatic migrate

render-start:
	uv run gunicorn task_manager.wsgi

.PHONY: install collectstatic migrate build setup render-start
