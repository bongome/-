#!/usr/bin/env bash
# Запуск ИС «Авиакасса» одним кликом (двойной клик по файлу или команда ./start.sh)
# Сервер откроется по адресу http://localhost:5000
set -e
cd "$(dirname "$0")"

PY=python3
# Если окружение есть — используем его Python
if [ -x .venv/bin/python ]; then
    PY=.venv/bin/python
fi

exec "$PY" run.py
