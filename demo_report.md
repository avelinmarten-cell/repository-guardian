# Отчёт проверки репозитория (TuderDev Asset Guard)

- **Корень:** `C:\Users\User\.gemini\antigravity\scratch\tuderdev-asset-guard\demo_game_repo`
- **Проверено файлов:** 13 (6.07 МБ)
- **Проблемных файлов:** 8
- **Ошибок:** 8 | **Предупреждений:** 1

| Файл | Тип | Уровень | Описание | Рекомендация |
|---|---|---|---|---|
| `assets/audio/Boss Battle Theme Final.wav` | Неверное имя | ERROR | содержит пробелы; мусорные слова: final; не соответствует snake_case (ожидаются строчные латинские буквы, цифры и '_') | Переименуйте в: boss_battle_theme.wav |
| `assets/old_backup/wood_copy.png` | Дубликат | ERROR | Точный дубликат файла 'assets/textures/t_wood_floor_d.png' (32.9 КБ, SHA-256) | Удалите дубликат и используйте ссылку на 'assets/textures/t_wood_floor_d.png' |
| `assets/old_backup/wood_copy.png` | Неверное имя | ERROR | мусорные слова: copy | Переименуйте в: wood.png |
| `assets/textures/character_concept.psd` | Запрещённый файл | ERROR | Исходный или временный файл 'character_concept.psd' не должен храниться в репозитории | Удалите файл или добавьте его расширение в .gitignore |
| `assets/textures/env_sky_4k.png` | Слишком большой вес | ERROR | Разрешение текстуры 4096x4096 (PNG) превышает лимит 2048x2048 px (~63.8 МБ в VRAM) | Уменьшите текстуру до 2048px или ниже |
| `assets/textures/ground_npot.png` | Слишком большой вес | WARNING | Размер текстуры 1500x1500 не является степенью двойки (NPOT) | Приведите стороны к 256/512/1024/2048 для корректных mipmap и GPU-сжатия |
| `assets/textures/raw_noise_heavy.png` | Слишком большой вес | ERROR | Вес файла 5.37 МБ превышает лимит для 'texture' (5.0 МБ) | Сожмите ассет (WebP/BC7/OGG/Draco) или уменьшите битрейт/разрешение |
| `assets/textures/texture_final_v2_new.png` | Неверное имя | ERROR | мусорные слова: final, new; содержит суффикс ручного версионирования/копии | Переименуйте в: texture.png |
| `assets/textures/Герой Финальный (1).png` | Неверное имя | ERROR | содержит кириллицу; содержит пробелы; мусорные слова: финальный; содержит суффикс ручного версионирования/копии; не соответствует snake_case (ожидаются строчные латинские буквы, цифры и '_') | Переименуйте в: geroy.png |
