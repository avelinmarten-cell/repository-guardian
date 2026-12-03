# TuderDev Asset Guard

Лёгкая локальная CLI-утилита на Python для автоматической проверки игрового репозитория:
1. **Контроль имён**: проверка стиля (`snake_case`, `PascalCase`, `kebab-case`), запрет кириллицы, пробелов, мусорных суффиксов (`final`, `new`, `v2`, `(1)`), обязательные префиксы (`T_`, `SM_`, `SFX_` для Unreal).
2. **Поиск дубликатов**: быстрый 3-ступенчатый поиск побайтовых дубликатов (`size -> partial blake2b -> SHA-256`), коллизий регистра путей и (с Pillow) визуальных дубликатов пикселей.
3. **Контроль тяжёлых ассетов и текстур**: лимиты размера в МБ по категориям, проверка разрешения (`width x height`) без полной декодировки, оценка веса в VRAM и проверка степени двойки (Power-of-Two).

## Быстрый старт

Запуск без установки зависимостей (Python 3.11+):

```powershell
python create_demo_repo.py
python -m asset_guard demo_game_repo
```

Полезные флаги:

```powershell
# Использовать пресет под Unreal Engine или Unity
python -m asset_guard demo_game_repo --preset unreal
python -m asset_guard demo_game_repo --preset unity

# Импортировать конкретные пути к файлам (аргументами, из файла или stdin)
python -m asset_guard demo_game_repo --files assets/textures/texture_final_v2_new.png
python -m asset_guard demo_game_repo --paths-file changed_files.txt

# Сохранить отчёты для команды
python -m asset_guard demo_game_repo --json report.json --markdown report.md

# Создать конфиг .assetguard.toml в своём проекте
python -m asset_guard path/to/your/game --init

# Установить Git pre-commit hook (проверяет только изменённые файлы перед коммитом)
python -m asset_guard path/to/your/game --install-hook
```

## Запуск тестов

```powershell
python -m unittest discover -s tests -v
```
