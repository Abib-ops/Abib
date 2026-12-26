# Abib
# Copyright (C) 2003–2026 <Contributors>
# SPDX-License-Identifier: GPL-3.0-or-later

# -*- coding: utf-8 -*-


import logging
import os
import re
import tempfile
from collections import Counter
from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path

from abib.core import shared as sh
from abib.services.verse_list_text import (
    VerseRange,
    format_references,
    parse_references,
)

_INVALID_NAME_CHARACTERS = set('<>:"/\\|?*')
_RESERVED_NAME = re.compile(r"^(?:CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9])$", re.IGNORECASE)
logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class VerseList:
    name: str
    ranges: tuple[VerseRange, ...]
    unread_lines: tuple[str, ...] = ()


class VerseListStore:
    """Store each named verse list as a references file in its own directory."""

    def __init__(self, directory: str | Path | None = None) -> None:
        self.directory = Path(directory) if directory is not None else Path(sh.user_settings_dir) / "Verse Lists"

    def names(self) -> list[str]:
        if not self.directory.exists():
            return []
        self._migrate_legacy_files()
        return sorted(
            (
                path.stem
                for path in self.directory.iterdir()
                if path.is_file() and path.suffix.casefold() == ".refs" and self._valid_name(path.stem)
            ),
            key=str.casefold,
        )

    def load(self, name: str) -> VerseList:
        actual_name = self._find_existing_name(name)
        if actual_name is None:
            raise FileNotFoundError(self._path(name))
        text = self._path(actual_name).read_text(encoding="utf-8-sig")
        return self.parse_text(actual_name, text)

    def save(self, verse_list: VerseList) -> None:
        self._validate_name(verse_list.name)
        self._validate_ranges(verse_list.ranges)
        self._validate_unread_lines(verse_list.unread_lines)
        existing_name = self._find_existing_name(verse_list.name)
        if existing_name is not None and existing_name != verse_list.name:
            raise ValueError(f"A verse list named {existing_name!r} already exists")
        path = self._path(existing_name or verse_list.name)
        self._write_lines(path, self._lines(verse_list))

    def create(self, name: str) -> VerseList:
        self._validate_name(name)
        if self._find_existing_name(name) is not None:
            raise ValueError(f"A verse list named {name!r} already exists")
        verse_list = VerseList(name, ())
        self._write_lines(self._path(name), ())
        return verse_list

    def rename(self, old: str, new: str) -> None:
        self._validate_name(new)
        actual_old = self._find_existing_name(old)
        if actual_old is None:
            raise FileNotFoundError(self._path(old))
        if new == actual_old:
            return
        existing_new = self._find_existing_name(new)
        if existing_new is not None:
            raise ValueError(f"A verse list named {existing_new!r} already exists")
        self._path(actual_old).rename(self._path(new))

    def delete(self, name: str) -> None:
        actual_name = self._find_existing_name(name)
        if actual_name is None:
            raise FileNotFoundError(self._path(name))
        self._path(actual_name).unlink()

    def add(self, name: str, ranges: Iterable[VerseRange]) -> int:
        verse_list = self.load(name)
        additions = tuple(ranges)
        self._validate_ranges(additions)
        seen = set(verse_list.ranges)
        added_ranges: list[VerseRange] = []
        for verse_range in additions:
            if verse_range not in seen:
                seen.add(verse_range)
                added_ranges.append(verse_range)
        added = tuple(added_ranges)
        if not added:
            return 0
        updated = VerseList(
            verse_list.name,
            verse_list.ranges + added,
            verse_list.unread_lines,
        )
        self.save(updated)
        return len(added)

    def import_file(self, path: Path) -> VerseList:
        source = Path(path)
        imported = self.parse_text(source.stem, source.read_text(encoding="utf-8-sig"))
        try:
            name = self._validate_name(source.stem) or source.stem
        except ValueError:
            name = "Imported Verses"
        base_name = name
        suffix = 2
        while self._find_existing_name(name) is not None:
            name = f"{base_name} ({suffix})"
            suffix += 1
        verse_list = VerseList(name, imported.ranges, imported.unread_lines)
        self.save(verse_list)
        return verse_list

    def export_file(self, name: str, path: Path) -> None:
        verse_list = self.load(name)
        self._write_lines(Path(path), self._lines(verse_list))

    def _find_existing_name(self, name: str) -> str | None:
        self._validate_name(name)
        folded_name = name.casefold()
        return next((existing for existing in self.names() if existing.casefold() == folded_name), None)

    def _path(self, name: str) -> Path:
        self._validate_name(name)
        return self.directory / f"{name}.refs"

    def _migrate_legacy_files(self) -> None:
        reference_names = {
            path.stem.casefold()
            for path in self.directory.iterdir()
            if path.is_file() and path.suffix.casefold() == ".refs"
        }
        for path in self.directory.iterdir():
            if (
                not path.is_file()
                or path.suffix.casefold() != ".txt"
                or not self._valid_name(path.stem)
                or path.stem.casefold() in reference_names
            ):
                continue
            destination = path.with_suffix(".refs")
            try:
                path.rename(destination)
            except OSError as error:
                logger.warning("Could not migrate verse list %s to %s: %s", path, destination, error)
            else:
                reference_names.add(path.stem.casefold())

    @staticmethod
    def parse_text(name: str, text: str) -> VerseList:
        parsed = parse_references(text)
        unread_counts = Counter(parsed.unrecognised)
        unread_lines: list[str] = []
        for piece in re.split(r"[;,\r\n]+", text.lstrip("\ufeff")):
            key = piece.strip()
            if unread_counts[key]:
                unread_lines.append(piece)
                unread_counts[key] -= 1
        return VerseList(name, parsed.ranges, tuple(unread_lines))

    @staticmethod
    def reference_text(verse_list: VerseList) -> str:
        return "\n".join(VerseListStore._lines(verse_list))

    @staticmethod
    def _parse_file_text(text: str) -> tuple[tuple[VerseRange, ...], tuple[str, ...]]:
        verse_list = VerseListStore.parse_text("", text)
        return verse_list.ranges, verse_list.unread_lines

    @staticmethod
    def _valid_name(name: str) -> bool:
        try:
            VerseListStore._validate_name(name)
        except ValueError:
            return False
        return True

    @staticmethod
    def _validate_name(name: str) -> str:
        if not isinstance(name, str) or not name or not name.strip():
            raise ValueError("Verse list name must not be empty")
        if name[-1] in ". " or name in {".", ".."}:
            raise ValueError("Verse list names cannot end in a dot or space")
        if any(ord(character) < 32 or character in _INVALID_NAME_CHARACTERS for character in name):
            raise ValueError("Verse list name contains a character Windows does not allow")
        device_name = name.split(".", 1)[0]
        if _RESERVED_NAME.fullmatch(device_name):
            raise ValueError("Verse list name is reserved by Windows")
        return name

    @staticmethod
    def _validate_ranges(ranges: Iterable[VerseRange]) -> None:
        for verse_range in ranges:
            if (
                not isinstance(verse_range, VerseRange)
                or isinstance(verse_range.start, bool)
                or isinstance(verse_range.end, bool)
                or not isinstance(verse_range.start, int)
                or not isinstance(verse_range.end, int)
                or verse_range.start < 0
                or verse_range.end < verse_range.start
                or verse_range.end > sh.LAST_VERSE_IN_BIBLE
            ):
                raise ValueError(f"Invalid verse range: {verse_range!r}")

    @staticmethod
    def _validate_unread_lines(unread_lines: Iterable[str]) -> None:
        for line in unread_lines:
            if not isinstance(line, str) or "\n" in line or "\r" in line:
                raise ValueError("Unread verse-list entries must each be a single line of text")

    @staticmethod
    def _lines(verse_list: VerseList) -> tuple[str, ...]:
        references = format_references(verse_list.ranges)
        reference_lines = tuple(references.splitlines()) if references else ()
        return verse_list.unread_lines + reference_lines

    @staticmethod
    def _write_lines(path: Path, lines: Iterable[str]) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        file_descriptor, temporary_name = tempfile.mkstemp(
            dir=path.parent,
            prefix=f"{path.name}.",
            suffix=".tmp",
        )
        temporary_path = Path(temporary_name)
        try:
            with os.fdopen(file_descriptor, "w", encoding="utf-8", newline="\n") as temporary_file:
                for line in lines:
                    temporary_file.write(f"{line}\n")
                temporary_file.flush()
                os.fsync(temporary_file.fileno())
            temporary_path.replace(path)
        finally:
            if temporary_path.exists():
                temporary_path.unlink()
