#!/usr/bin/env bash
set -o errexit

# скачиваем uv
curl -LsSf https://astral.sh/uv/install.sh | sh
source $HOME/.local/bin/env

# установка зависимостей, сборка стилей, статики и миграции
make install && make build-css && make collectstatic && make migrate
