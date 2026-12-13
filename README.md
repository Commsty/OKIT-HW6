# OKIT-HW6

Домашнее задание 6: статический анализ Python-клиента.

- `src/` — исправленный код.
- `tests/` — модульные, интеграционные и системные тесты.
- `server/` — исходный сервер и его зависимости.
- `.github/` — автоматические проверки и вспомогательные скрипты.
- `defects.md` — найденные проблемы и исправления.

## Подготовка

Нужны Python 3.12 и Java 17; команды `python3.12` и `java` должны быть в PATH.
Все команды выполняются из папки проекта. Виртуальная среда создаётся рядом с ней:

```sh
python3.12 -m venv ../.venv-testing-hw6
source ../.venv-testing-hw6/bin/activate
export PYTHONDONTWRITEBYTECODE=1
export BLACK_CACHE_DIR="$VIRTUAL_ENV/cache/black"
python -m pip install --no-cache-dir --no-compile -r requirements-dev.txt
```

## Локальные проверки

```sh
black --check --diff src tests vulture_whitelist.py .github/run_check.py .github/check_test_warnings.py
flake8 src --extend-ignore=CCR001,E203 --statistics --count
flake8 src --select=CCR001 --max-cognitive-complexity=7 --statistics --count
pyrefly check --config pyrefly.toml
vulture src vulture_whitelist.py
bandit -r src
python -B -m pytest -p no:cacheprovider -ra --tb=short
vulture tests vulture_whitelist.py
python .github/check_test_warnings.py
```

Системные тесты автоматически запускают Java-сервер на свободном порту.
Временная база сервера и кеши остаются вне проекта.
