"""Сканер репозитория: сбор путей (обход папки или импорт списка файлов/папок) и запуск проверок."""

from __future__ import annotations

import os
import time
from pathlib import Path

from .checks import (
    check_directory,
    check_filename,
    check_forbidden,
    check_weight_and_texture,
    classify_asset,
    find_duplicates,
)
from .models import FileEntry, RulesConfig, ScanReport


def _should_skip_file(rel_path: Path, config: RulesConfig) -> bool:
    if any(part in config.ignore_dirs for part in rel_path.parts[:-1]):
        return True
    ext = rel_path.suffix.lower()
    if ext in config.ignore_extensions:
        return True
    return False


def _safe_rel(abs_path: Path, root_resolved: Path) -> Path:
    try:
        return abs_path.relative_to(root_resolved)
    except ValueError:
        return Path(abs_path.name)


def collect_from_dir(
    root: Path,
    config: RulesConfig,
) -> tuple[list[FileEntry], list[tuple[Path, bool]]]:
    """Рекурсивно собирает файлы и подпапки в директории с учётом исключений."""
    entries: list[FileEntry] = []
    dirs: list[tuple[Path, bool]] = []
    root_resolved = root.resolve()

    for dirpath, dirnames, filenames in os.walk(root_resolved):
        raw_has_subdirs = bool(dirnames)
        dirnames[:] = sorted(d for d in dirnames if d not in config.ignore_dirs)
        current_dir = Path(dirpath)

        if current_dir != root_resolved:
            rel_dir = current_dir.relative_to(root_resolved)
            is_empty = not raw_has_subdirs and not filenames
            dirs.append((rel_dir, is_empty))

        for fname in sorted(filenames):
            abs_path = current_dir / fname
            rel_path = abs_path.relative_to(root_resolved)
            if _should_skip_file(rel_path, config):
                continue
            try:
                size = abs_path.stat().st_size
            except OSError:
                continue
            entries.append(
                FileEntry(
                    abs_path=abs_path,
                    rel_path=rel_path,
                    size_bytes=size,
                    category=classify_asset(abs_path),
                )
            )
    return entries, dirs


def collect_entries_from_dir(root: Path, config: RulesConfig) -> list[FileEntry]:
    """Совместимая обёртка: возвращает только список файлов из директории."""
    entries, _ = collect_from_dir(root, config)
    return entries


def collect_from_paths(
    paths: list[Path],
    root: Path,
    config: RulesConfig,
) -> tuple[list[FileEntry], list[tuple[Path, bool]]]:
    """Собирает файлы и подпапки из списка путей (поддерживает и файлы, и папки)."""
    entries: list[FileEntry] = []
    dirs: list[tuple[Path, bool]] = []
    root_resolved = root.resolve()
    seen_files: set[Path] = set()
    seen_dirs: set[Path] = set()

    for raw_path in paths:
        candidate = raw_path if raw_path.is_absolute() else (root_resolved / raw_path)
        abs_path = candidate.resolve()

        if abs_path.is_dir():
            if abs_path != root_resolved and abs_path not in seen_dirs and abs_path.name not in config.ignore_dirs:
                seen_dirs.add(abs_path)
                rel_dir = _safe_rel(abs_path, root_resolved)
                try:
                    is_empty = not any(abs_path.iterdir())
                except OSError:
                    is_empty = False
                dirs.append((rel_dir, is_empty))

            sub_entries, sub_dirs = collect_from_dir(abs_path, config)
            for s_rel_dir, s_empty in sub_dirs:
                s_abs = (abs_path / s_rel_dir).resolve()
                if s_abs not in seen_dirs:
                    seen_dirs.add(s_abs)
                    try:
                        mapped_dir = s_abs.relative_to(root_resolved)
                    except ValueError:
                        mapped_dir = Path(abs_path.name) / s_rel_dir
                    dirs.append((mapped_dir, s_empty))

            for entry in sub_entries:
                if entry.abs_path in seen_files:
                    continue
                seen_files.add(entry.abs_path)
                try:
                    mapped_file = entry.abs_path.relative_to(root_resolved)
                except ValueError:
                    mapped_file = Path(abs_path.name) / entry.rel_path
                entries.append(
                    FileEntry(
                        abs_path=entry.abs_path,
                        rel_path=mapped_file,
                        size_bytes=entry.size_bytes,
                        category=entry.category,
                    )
                )
            continue

        if abs_path in seen_files or not abs_path.is_file():
            continue
        seen_files.add(abs_path)

        rel_path = _safe_rel(abs_path, root_resolved)
        if _should_skip_file(rel_path, config):
            continue

        try:
            size = abs_path.stat().st_size
        except OSError:
            continue

        entries.append(
            FileEntry(
                abs_path=abs_path,
                rel_path=rel_path,
                size_bytes=size,
                category=classify_asset(abs_path),
            )
        )

    return entries, dirs


def collect_entries_from_paths(
    paths: list[Path],
    root: Path,
    config: RulesConfig,
) -> list[FileEntry]:
    """Совместимая обёртка: возвращает только FileEntry из списка путей."""
    entries, _ = collect_from_paths(paths, root, config)
    return entries


def run_scan(
    root: Path,
    config: RulesConfig,
    explicit_paths: list[Path] | None = None,
    check_pixel_dups: bool = False,
) -> ScanReport:
    """Выполняет полный цикл проверки (файлы + папки) и возвращает ScanReport."""
    started = time.perf_counter()

    if explicit_paths is not None:
        entries, dirs = collect_from_paths(explicit_paths, root, config)
    else:
        entries, dirs = collect_from_dir(root, config)

    issues = []
    for rel_dir, is_empty in dirs:
        issues.extend(check_directory(rel_dir, config, is_empty=is_empty))

    for entry in entries:
        forbidden = check_forbidden(entry, config)
        if forbidden:
            issues.extend(forbidden)
            continue
        issues.extend(check_filename(entry, config))
        issues.extend(check_weight_and_texture(entry, config))

    dup_issues, wasted_bytes = find_duplicates(entries, config, check_pixel_dups=check_pixel_dups)
    issues.extend(dup_issues)

    # Сортируем отчёт по пути и серьёзности
    issues.sort(key=lambda item: (item.path.as_posix().lower(), item.severity.value, item.issue_type.value))

    elapsed = time.perf_counter() - started
    total_bytes = sum(e.size_bytes for e in entries)

    return ScanReport(
        root=root.resolve(),
        total_files=len(entries),
        total_bytes=total_bytes,
        elapsed_seconds=elapsed,
        issues=issues,
        duplicate_wasted_bytes=wasted_bytes,
        total_dirs=len(dirs),
    )
