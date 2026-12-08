# Менеджер задач (Python)

[![hexlet-check](https://github.com/PanfilovYE/fullstack-python-project-52/actions/workflows/hexlet-check.yml/badge.svg)](https://github.com/PanfilovYE/fullstack-python-project-52/actions)

Веб-приложение для управления задачами, статусами, метками и пользователями с поддержкой фильтрации и мониторинга ошибок.

## Демо

Приложение развёрнуто и доступно по адресу: https://task-manager-panfilovye.msk1.amvera.tech/

## Стек

- Python 3.12+ / uv
- Django (ORM, CBV, формы, аутентификация, шаблонизатор)
- PostgreSQL (в продакшене) / SQLite (локально)
- django-filter
- Tailwind CSS (`django-tailwind-cli`)
- WhiteNoise, Gunicorn
- Bugsink (`sentry-sdk`)
- Ruff

## Установка и локальный запуск

1. Клонируйте репозиторий и перейдите в директорию проекта:

```bash
git clone https://github.com/PanfilovYE/fullstack-python-project-52.git
cd fullstack-python-project-52
```

2. Создайте файл `.env` на основе `.env.example` и укажите переменные окружения:

```bash
cp .env.example .env
```

3. Установите зависимости, соберите стили, статику и выполните миграции:

```bash
make setup
```

4. Запустите локальный сервер разработки:

```bash
uv run python manage.py runserver
```

## Тестирование и линтер

Запуск автоматических тестов и проверки линтера:

```bash
make test
make lint
```
