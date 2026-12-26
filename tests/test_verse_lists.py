# Abib
# Copyright (C) 2003–2026 <Contributors>
# SPDX-License-Identifier: GPL-3.0-or-later

# -*- coding: utf-8 -*-


from pathlib import Path

import pytest

from abib.core import shared as sh
from abib.core.config import get_default_settings
from abib.core.scripture import normalize_book_input
from abib.domain.scripture_refs import calculate_book_line
from abib.services.verse_list_text import VerseRange
from abib.services.verse_lists import VerseList, VerseListStore


def _position(book: str, chapter: int, verse: int) -> int:
    return calculate_book_line(sh.bibledict[normalize_book_input(book)], chapter, verse, 0)


def test_store_create_add_reload_and_keep_order(tmp_path, monkeypatch):
    monkeypatch.setattr(sh, "user_settings_dir", tmp_path)
    store = VerseListStore()
    created = store.create("Grace")
    later = VerseRange(_position("Romans", 5, 8), _position("Romans", 5, 8))
    first = VerseRange(_position("Romans", 3, 23), _position("Romans", 3, 25))

    assert created == VerseList("Grace", ())
    assert store.add("Grace", (later, first, later)) == 2
    assert store.names() == ["Grace"]
    assert store.load("Grace").ranges == (later, first)
    assert (tmp_path / "Verse Lists" / "Grace.refs").read_text(encoding="utf-8").splitlines() == [
        "Romans 5:8",
        "Romans 3:23-25",
    ]
    assert VerseListStore(tmp_path / "Verse Lists").load("Grace").ranges == (later, first)


def test_list_names_follow_windows_rules_and_reject_case_duplicates(tmp_path):
    store = VerseListStore(tmp_path)

    for name in ("", "  ", "bad/name", "bad\\name", "bad?name", "trailing.", "trailing ", "CON", "NUL.txt"):
        with pytest.raises(ValueError):
            store.create(name)

    store.create("Study Notes")
    with pytest.raises(ValueError):
        store.create("study notes")
    with pytest.raises(ValueError):
        store.rename("Study Notes", "STUDY NOTES")


def test_import_export_keeps_unreadable_text_and_uses_unique_names(tmp_path):
    store = VerseListStore(tmp_path / "lists")
    source = tmp_path / "Notes.txt"
    source.write_text(
        "\ufeffRom 3:16\n\nJohn 3:17\n  not a scripture reference  \n",
        encoding="utf-8",
    )

    imported = store.import_file(source)

    assert imported.name == "Notes"
    assert imported.ranges == (
        VerseRange(_position("Romans", 3, 16), _position("Romans", 3, 16)),
        VerseRange(_position("John", 3, 17), _position("John", 3, 17)),
    )
    assert imported.unread_lines == ("  not a scripture reference  ",)

    second_import = store.import_file(source)
    assert second_import.name == "Notes (2)"
    exported = tmp_path / "export.refs"
    store.export_file("Notes", exported)
    assert exported.read_text(encoding="utf-8").splitlines() == [
        "  not a scripture reference  ",
        "Romans 3:16",
        "John 3:17",
    ]


def test_rename_and_delete_persist_store_changes(tmp_path):
    store = VerseListStore(tmp_path)
    store.create("Sermon")
    verse_range = VerseRange(_position("Jude", 1, 5), _position("Jude", 1, 7))
    store.add("Sermon", (verse_range,))

    store.rename("Sermon", "Outline")

    assert store.names() == ["Outline"]
    assert store.load("Outline").ranges == (verse_range,)
    with pytest.raises(FileNotFoundError):
        store.load("Sermon")
    store.delete("Outline")
    assert store.names() == []


def test_failed_atomic_write_leaves_previous_list_unchanged(tmp_path, monkeypatch):
    store = VerseListStore(tmp_path)
    store.create("Stable")
    first = VerseRange(_position("John", 3, 16), _position("John", 3, 16))
    store.add("Stable", (first,))
    path = tmp_path / "Stable.refs"
    original = path.read_bytes()

    def fail_replace(_path: Path, _target: Path) -> Path:
        raise PermissionError("simulated replace failure")

    monkeypatch.setattr(Path, "replace", fail_replace)
    with pytest.raises(PermissionError):
        store.add("Stable", (VerseRange(first.end + 1, first.end + 1),))

    assert path.read_bytes() == original
    assert store.load("Stable").ranges == (first,)


def test_legacy_txt_is_renamed_without_changing_bytes(tmp_path):
    store = VerseListStore(tmp_path)
    legacy = tmp_path / "Legacy.txt"
    original = b"\xef\xbb\xbfRom 3:16\r\nJohn 3:17\r\n"
    legacy.write_bytes(original)

    assert store.names() == ["Legacy"]

    migrated = tmp_path / "Legacy.refs"
    assert not legacy.exists()
    assert migrated.read_bytes() == original
    assert store.load("Legacy").ranges == (
        VerseRange(_position("Romans", 3, 16), _position("Romans", 3, 16)),
        VerseRange(_position("John", 3, 17), _position("John", 3, 17)),
    )


def test_legacy_txt_migration_retries_after_a_rename_error(tmp_path, monkeypatch, caplog):
    store = VerseListStore(tmp_path)
    legacy = tmp_path / "Legacy.txt"
    legacy.write_text("John 3:16\n", encoding="utf-8")
    original_rename = Path.rename
    attempts = 0

    def fail_once(path: Path, target: Path) -> Path:
        nonlocal attempts
        attempts += 1
        if attempts == 1:
            raise PermissionError("simulated rename failure")
        return original_rename(path, target)

    monkeypatch.setattr(Path, "rename", fail_once)

    assert store.names() == []
    assert "Could not migrate verse list" in caplog.text
    assert store.names() == ["Legacy"]
    assert (tmp_path / "Legacy.refs").read_text(encoding="utf-8") == "John 3:16\n"


def test_existing_refs_file_wins_over_legacy_txt(tmp_path):
    store = VerseListStore(tmp_path)
    legacy = tmp_path / "Grace.txt"
    legacy.write_text("John 3:16\n", encoding="utf-8")
    references = tmp_path / "Grace.refs"
    references.write_text("Romans 3:23\n", encoding="utf-8")

    assert store.names() == ["Grace"]
    assert store.load("Grace").ranges == (
        VerseRange(_position("Romans", 3, 23), _position("Romans", 3, 23)),
    )
    assert legacy.read_text(encoding="utf-8") == "John 3:16\n"


def test_unread_reference_text_is_kept_before_valid_references(tmp_path):
    store = VerseListStore(tmp_path / "lists")
    source = tmp_path / "Study.txt"
    source.write_text("3:16\nJohn 1:1\n", encoding="utf-8")

    imported = store.import_file(source)

    assert imported.unread_lines == ("3:16",)
    assert imported.ranges == (
        VerseRange(_position("John", 1, 1), _position("John", 1, 1)),
    )
    assert (tmp_path / "lists" / "Study.refs").read_text(encoding="utf-8").splitlines() == [
        "3:16",
        "John 1:1",
    ]
    assert store.load("Study") == imported
    assert store.reference_text(imported) == "3:16\nJohn 1:1"


def test_parse_text_and_reference_text_keep_unread_lines(tmp_path):
    store = VerseListStore(tmp_path)
    text = "bad reference\nRomans 3:23-25\n"

    parsed = store.parse_text("Outline", text)

    assert parsed == VerseList(
        "Outline",
        (VerseRange(_position("Romans", 3, 23), _position("Romans", 3, 25)),),
        ("bad reference",),
    )
    assert store.reference_text(parsed) == "bad reference\nRomans 3:23-25"


def test_verse_list_settings_have_persistent_list_defaults():
    defaults = get_default_settings()

    assert defaults["current_verse_list"] == ""
    assert defaults["verse_lists_window"] == {"x": 100, "y": 100, "width": 760, "height": 560}
