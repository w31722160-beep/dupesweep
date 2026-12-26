from __future__ import annotations

import hashlib
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, Iterator


@dataclass(frozen=True)
class DuplicateGroup:
    size: int
    digest: str
    paths: tuple[Path, ...]


def _parse_size(value: str) -> int:
    text = value.strip().lower()
    units = {"kb": 1024, "mb": 1024**2, "gb": 1024**3, "b": 1}
    for suffix, multiplier in units.items():
        if text.endswith(suffix):
            number = text[: -len(suffix)].strip()
            return int(float(number) * multiplier)
    return int(text)


def _iter_files(roots: Iterable[Path], excluded_names: set[str]) -> Iterator[Path]:
    for root in roots:
        if not root.exists():
            raise FileNotFoundError(f"Path does not exist: {root}")
        if root.is_file():
            yield root
            continue
        for directory, dirnames, filenames in os.walk(root):
            dirnames[:] = [
                name for name in dirnames
                if name.lower() not in excluded_names
                and name not in {".git", ".hg", ".svn"}
            ]
            for filename in filenames:
                path = Path(directory) / filename
                if path.name.lower() not in excluded_names:
                    yield path


def _hash_file(path: Path, chunk_size: int = 1024 * 1024) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        while chunk := stream.read(chunk_size):
            digest.update(chunk)
    return digest.hexdigest()


def find_duplicates(
    roots: Iterable[Path],
    min_size: int = 1,
    excluded_names: Iterable[str] = (),
) -> list[DuplicateGroup]:
    """Find duplicate files beneath roots without modifying the filesystem."""
    excluded = {name.lower() for name in excluded_names}
    size_groups: dict[int, list[Path]] = {}

    for path in _iter_files(roots, excluded):
        try:
            size = path.stat().st_size
            if size >= min_size:
                size_groups.setdefault(size, []).append(path)
        except (FileNotFoundError, PermissionError, OSError):
            continue

    groups: list[DuplicateGroup] = []
    for size, candidates in size_groups.items():
        if len(candidates) < 2:
            continue
        digest_groups: dict[str, list[Path]] = {}
        for path in candidates:
            try:
                digest = _hash_file(path)
            except (FileNotFoundError, PermissionError, OSError):
                continue
            digest_groups.setdefault(digest, []).append(path)
        for digest, paths in digest_groups.items():
            if len(paths) > 1:
                groups.append(DuplicateGroup(size=size, digest=digest, paths=tuple(sorted(paths))))

    return sorted(groups, key=lambda group: (-group.size, str(group.paths[0])))
