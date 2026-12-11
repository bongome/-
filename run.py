# Запуск ИС «Авиакасса» одной командой.
#
#   python run.py         — проверить окружение, установить зависимости и запустить сервер
#   python run.py --test  — вместо сервера запустить тесты
#
# Если окружение или зависимости отсутствуют, программа создаёт их автоматически.

import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
VENV = os.path.join(ROOT, ".venv")


def find_python() -> str:
    # Предпочитаем интерпретатель из виртуального окружения, если оно есть
    exe = os.path.join(VENV, "bin", "python") if os.name != "nt" else os.path.join(VENV, "Scripts", "python.exe")
    if os.path.exists(exe):
        return exe
    return sys.executable


def run(cmd):
    print("$ " + " ".join(cmd))
    return subprocess.call(cmd)


def main():
    python = find_python()
    os.chdir(ROOT)

    # 1. Виртуальное окружение — создаём, если его нет
    if not os.path.exists(VENV):
        print("[1/3] Создаю виртуальное окружение...")
        if run([sys.executable, "-m", "venv", VENV]) != 0:
            print("Ошибка создания окружения. Проверьте, что Python 3.10+ установлен.")
            sys.exit(1)
        python = find_python()
    else:
        print("[1/3] Окружение .venv найдено.")

    # 2. Проверяем зависимости — ставим только то, чего не хватает
    print("[2/3] Проверяю зависимости...")
    check = "import flask, matplotlib, docx" if "--test" not in sys.argv else "import flask"
    if subprocess.call([python, "-c", check]) != 0:
        print("      Устанавливаю зависимости из requirements.txt...")
        if run([python, "-m", "pip", "install", "-r", "requirements.txt"]) != 0:
            print("Ошибка установки зависимостей.")
            sys.exit(1)
    else:
        print("      Зависимости в порядке.")

    # 3. Запуск
    if "--test" in sys.argv:
        print("[3/3] Запуск тестов...")
        sys.exit(run([python, "-m", "unittest", "tests.test_services", "-v"]))

    print("[3/3] Запуск сервера...")
    print("       Адрес: http://localhost:5000  (для остановки — Ctrl+C)")
    sys.exit(run([python, "app.py"]))


if __name__ == "__main__":
    main()
