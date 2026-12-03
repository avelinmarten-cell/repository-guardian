"""Упрощённый интерактивный запуск TuderDev Asset Guard (меню + выбор папки мышкой + drag-and-drop)."""

from __future__ import annotations

import os
import sys
import unittest
from pathlib import Path

_ROOT = Path(__file__).resolve().parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from asset_guard.cli import _configure_stdio, main
from asset_guard.reporter import _c, _enable_windows_ansi, _garland


def _pick_folder_dialog() -> Path | None:
    """Открывает стандартное окно Windows для выбора папки мышкой."""
    try:
        import tkinter as tk
        from tkinter import filedialog

        root = tk.Tk()
        root.withdraw()
        root.attributes("-topmost", True)
        root.lift()
        root.focus_force()
        root.update()
        selected = filedialog.askdirectory(
            parent=root,
            title="Выберите папку проекта / репозитория для проверки",
        )
        root.destroy()
        return Path(selected) if selected else None
    except Exception:
        return None


def _ask_folder_path(default_dir: Path) -> Path | None:
    print("\nОткрываю окно выбора папки... (если окно не появилось — просто закрой и введи путь)")
    picked = _pick_folder_dialog()
    if picked is not None:
        return picked
    try:
        raw = input(f"Вставь или перетащи путь к папке (Enter = {default_dir.name}): ").lstrip("\ufeff").strip().strip('"')
    except (EOFError, KeyboardInterrupt):
        return None
    return Path(raw) if raw else default_dir


def _run_drag_and_drop(raw_args: list[str]) -> int:
    """Режим, когда на ЗАПУСК.bat перетащили папку, несколько папок или файлы мышкой."""
    paths = [Path(arg.strip('"')) for arg in raw_args if arg.strip()]
    if not paths:
        return 0
    if len(paths) == 1 and paths[0].is_dir():
        return main([str(paths[0]), "--color"])

    existing = [p for p in paths if p.exists()]
    if existing:
        parents = [str(p.resolve() if p.is_dir() else p.resolve().parent) for p in existing]
        common = Path(os.path.commonpath(parents))
        return main([str(common), "--files", *[str(p) for p in existing], "--color"])

    return main([str(paths[0]), "--color"])


def _print_menu(color: bool) -> None:
    print()
    print(_c("╭── ", "36", color) + _garland(42, color) + _c(" ──╮", "36", color))
    print(f"{_c('│', '36', color)} {_c('  TUDERDEV ASSET GUARD  ', '1;44;97', color)}  {_c('Быстрый запуск в 1 клик', '1;36', color)}")
    print(_c("╰── ", "36", color) + _garland(42, color) + _c(" ──╯", "36", color))
    print(f"  {_c('[1]', '1;32', color)} Проверить демо-проект (demo_game_repo)")
    print(f"  {_c('[2]', '1;36', color)} Проверить демо-проект в стиле Unreal Engine (--preset unreal)")
    print(f"  {_c('[3]', '1;33', color)} Проверить СВОЮ папку (выбрать мышкой в Проводнике)")
    print(f"  {_c('[4]', '1;35', color)} Включить АВТОСЛЕЖЕНИЕ за папкой (--watch)")
    print(f"  {_c('[5]', '1;34', color)} Запустить все автотесты (проверка кода)")
    print(f"  {_c('[6]', '1;36', color)} Сохранить отчёты demo_report.md и demo_report.json")
    print(f"  {_c('[0]', '31', color)} Выход (можно также ввести q или exit)")
    print()


def interactive_menu() -> int:
    _configure_stdio()
    _enable_windows_ansi()
    demo_dir = _ROOT / "demo_game_repo"
    color = True
    exit_words = {"0", "q", "quit", "exit", "выход"}

    while True:
        _print_menu(color)
        try:
            choice = input("Выбери цифру и нажми Enter [1]: ").lstrip("\ufeff").strip().lower() or "1"
        except (EOFError, KeyboardInterrupt):
            print("\nВыход.")
            return 0
        print()

        if choice in exit_words:
            print("До встречи! Удачной защиты на хакатоне!")
            return 0
        elif choice == "1":
            main([str(demo_dir), "--color"])
        elif choice == "2":
            main([str(demo_dir), "--preset", "unreal", "--color"])
        elif choice == "3":
            target = _ask_folder_path(demo_dir)
            if target is not None:
                main([str(target), "--color"])
            else:
                print("Выбор папки отменён.")
        elif choice == "4":
            target = _ask_folder_path(demo_dir)
            if target is not None:
                main([str(target), "--watch", "--color"])
                continue
            else:
                print("Выбор папки отменён.")
        elif choice == "5":
            suite = unittest.defaultTestLoader.discover(str(_ROOT / "tests"), pattern="test_*.py")
            unittest.TextTestRunner(verbosity=2).run(suite)
        elif choice == "6":
            md_out = _ROOT / "demo_report.md"
            json_out = _ROOT / "demo_report.json"
            main([str(demo_dir), "--markdown", str(md_out), "--json", str(json_out), "--color"])
            print(f"\nОтчёты сохранены:\n  - {md_out}\n  - {json_out}")
        else:
            print("Неизвестная команда — введи цифру от 0 до 6.")

        try:
            after = input("\nНажми Enter для меню (или 0 / q для выхода): ").lstrip("\ufeff").strip().lower()
            if after in exit_words:
                print("До встречи! Удачной защиты на хакатоне!")
                return 0
        except (EOFError, KeyboardInterrupt):
            return 0


if __name__ == "__main__":
    _configure_stdio()
    _enable_windows_ansi()
    if len(sys.argv) > 1:
        raise SystemExit(_run_drag_and_drop(sys.argv[1:]))
    raise SystemExit(interactive_menu())
