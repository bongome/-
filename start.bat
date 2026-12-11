@echo off
REM Запуск ИС «Авиакасса» одним кликом (двойной клик по файлу)
REM Сервер откроется по адресу http://localhost:5000
cd /d "%~dp0"

set PY=python
if exist .venv\Scripts\python.exe set PY=.venv\Scripts\python.exe

%PY% run.py
pause
