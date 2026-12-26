# Abib
# Copyright (C) 2003–2026 <Contributors>
# SPDX-License-Identifier: GPL-3.0-or-later

# -*- coding: utf-8 -*-


from pathlib import Path
from typing import Any, cast

# noinspection PyPackageRequirements
from PySide6.QtCore import Qt

# noinspection PyPackageRequirements
from PySide6.QtTest import QTest

# noinspection PyPackageRequirements
from PySide6.QtWidgets import QApplication, QFileDialog, QInputDialog, QMessageBox

from abib.core import shared as sh
from abib.core.config import get_default_settings
from abib.core.scripture import normalize_book_input
from abib.domain.scripture_refs import calculate_book_line
from abib.services.printing import PrintingService
from abib.services.settings import SettingsService
from abib.services.verse_list_text import VerseRange, render_list
from abib.services.verse_lists import VerseList, VerseListStore
from abib.ui.verse_lists_window import VerseListsWindow


class _MemorySettingsService:
    def __init__(self) -> None:
        self.settings: dict[str, Any] = get_default_settings()
        self.saved_geometry: tuple[str, tuple[int, ...]] | None = None

    @staticmethod
    def get_window_geometry(_window_name: str) -> tuple[int, int, int, int]:
        return 100, 100, 760, 560

    def save_window_geometry(self, window_name: str, *geometry: int) -> None:
        self.saved_geometry = window_name, geometry

    def save(self, data: dict[str, Any]) -> None:
        self.settings = data


def _position(book: str, chapter: int, verse: int) -> int:
    return calculate_book_line(sh.bibledict[normalize_book_input(book)], chapter, verse, 0)


def _verse_text(position: int) -> str:
    return f"Verse text for {position}"


def _window(
    store: VerseListStore,
    settings: _MemorySettingsService | None = None,
) -> tuple[VerseListsWindow, _MemorySettingsService]:
    settings_service = settings or _MemorySettingsService()
    window = VerseListsWindow(
        store,
        _verse_text,
        settings_service=cast(SettingsService, cast(object, settings_service)),
    )
    return window, settings_service


def _two_entry_window(
    tmp_path: Path,
) -> tuple[VerseListsWindow, tuple[VerseRange, VerseRange], list[int]]:
    romans = _position("Romans", 3, 23)
    john = _position("John", 3, 16)
    ranges = (VerseRange(romans, romans), VerseRange(john, john))
    store = VerseListStore(tmp_path)
    store.create("Study")
    store.add("Study", ranges)
    window, _settings = _window(store)
    activated: list[int] = []
    window.verseActivated.connect(activated.append)
    return window, ranges, activated


def _select_entry(window: VerseListsWindow, index: int) -> None:
    # Blank lines separate the list name and each entry.
    sections = window.verse_list.toPlainText().split("\n\n")
    cursor = window.verse_list.textCursor()
    cursor.setPosition(sum(len(section) + 2 for section in sections[: index + 1]))
    window.verse_list.setTextCursor(cursor)


def test_window_shows_print_layout_and_navigates(qapp, tmp_path):
    store = VerseListStore(tmp_path)
    store.create("Study")
    start = _position("Romans", 3, 23)
    ranges = (VerseRange(start, start + 2), VerseRange(0, 20))
    store.add("Study", ranges)
    window, settings = _window(store)
    activated: list[int] = []
    window.verseActivated.connect(activated.append)

    assert window.current_list_combo.currentText() == "Study"
    assert window.verse_list.isReadOnly()
    assert window.verse_list.toPlainText() == render_list("Study", ranges, _verse_text)

    window.go_to_button.click()

    assert activated == [start]
    assert settings.settings["current_verse_list"] == "Study"
    window.close()
    assert settings.saved_geometry is not None
    assert settings.saved_geometry[0] == "verse_lists_window"


def test_enter_and_double_click_activate_selected_entry(qapp, tmp_path):
    window, ranges, activated = _two_entry_window(tmp_path)
    window.show()
    qapp.processEvents()

    _select_entry(window, 1)
    QTest.keyClick(window.verse_list, Qt.Key.Key_Return)
    assert activated == [ranges[1].start]

    _select_entry(window, 0)
    qapp.processEvents()
    position = window.verse_list.cursorRect().center()
    QTest.mouseDClick(window.verse_list.viewport(), Qt.MouseButton.LeftButton, pos=position)
    assert activated[-1] == ranges[0].start
    window.close()


def test_heading_has_no_selection_and_blank_separator_belongs_to_prior_entry(qapp, tmp_path):
    window, ranges, activated = _two_entry_window(tmp_path)

    cursor = window.verse_list.textCursor()
    cursor.setPosition(0)
    window.verse_list.setTextCursor(cursor)
    assert not window.go_to_button.isEnabled()

    blank_line = window.verse_list.toPlainText().index("KJV\n\n") + len("KJV\n")
    cursor.setPosition(blank_line)
    window.verse_list.setTextCursor(cursor)
    window.go_to_button.click()
    assert activated == [ranges[0].start]
    window.close()


def test_refresh_without_text_changes_preserves_cursor_and_scroll(qapp, tmp_path):
    store = VerseListStore(tmp_path)
    store.create("Study")
    ranges = tuple(VerseRange(position, position) for position in range(60))
    store.add("Study", ranges)
    window, _settings = _window(store)
    activated: list[int] = []
    window.verseActivated.connect(activated.append)
    window.show()
    qapp.processEvents()
    _select_entry(window, len(ranges) - 1)
    window.verse_list.ensureCursorVisible()
    qapp.processEvents()
    cursor_position = window.verse_list.textCursor().position()
    scroll_position = window.verse_list.verticalScrollBar().value()

    window.refresh()

    assert window.verse_list.textCursor().position() == cursor_position
    assert window.verse_list.verticalScrollBar().value() == scroll_position
    window.go_to_button.click()
    assert activated == [ranges[-1].start]
    window.close()


def test_selected_entry_renders_with_light_and_dark_highlights(qapp, tmp_path):
    store = VerseListStore(tmp_path)
    store.create("Study")
    store.add("Study", (VerseRange(_position("Romans", 3, 23), _position("Romans", 3, 23)),))
    window, _settings = _window(store)
    window.resize(600, 440)
    window.show()
    qapp.processEvents()

    window.apply_theme(False)
    light = window.verse_list.grab().toImage().copy()
    window.apply_theme(True)
    qapp.processEvents()
    dark = window.verse_list.grab().toImage().copy()

    assert any(
        light.pixelColor(x, y) != dark.pixelColor(x, y)
        for y in range(light.height())
        for x in range(light.width())
    )
    window.close()


def test_window_reorders_sorts_removes_and_clears_with_confirmation(qapp, tmp_path, monkeypatch):
    store = VerseListStore(tmp_path)
    store.create("Outline")
    ranges = (
        VerseRange(_position("Romans", 5, 8), _position("Romans", 5, 8)),
        VerseRange(_position("Romans", 3, 23), _position("Romans", 3, 23)),
        VerseRange(_position("John", 3, 16), _position("John", 3, 16)),
    )
    store.add("Outline", ranges)
    window, _settings = _window(store)

    _select_entry(window, 0)
    window.move_down_button.click()
    assert store.load("Outline").ranges == (ranges[1], ranges[0], ranges[2])
    window.sort_button.click()
    assert store.load("Outline").ranges == tuple(sorted(ranges, key=lambda item: item.start))
    _select_entry(window, 1)
    window.remove_button.click()
    assert len(store.load("Outline").ranges) == 2

    monkeypatch.setattr(
        QMessageBox,
        "question",
        lambda *_args, **_kwargs: QMessageBox.StandardButton.Yes,
    )
    window.clear_button.click()
    assert store.load("Outline").ranges == ()
    window.close()


def test_saving_references_creates_first_list_and_deduplicates(qapp, tmp_path):
    store = VerseListStore(tmp_path)
    window, _settings = _window(store)
    assert not window.save_references_button.isEnabled()
    window.reference_edit.setPlainText("Rom 3:23-25, 28; 5:8\nRom 3:23-25")

    assert window.save_references_button.isEnabled()
    window.save_references_button.click()

    verse_list = store.load("My Verses")
    assert verse_list.ranges == (
        VerseRange(_position("Romans", 3, 23), _position("Romans", 3, 25)),
        VerseRange(_position("Romans", 3, 28), _position("Romans", 3, 28)),
        VerseRange(_position("Romans", 5, 8), _position("Romans", 5, 8)),
    )
    assert window.reference_edit.toPlainText() == "Romans 3:23-25\nRomans 3:28\nRomans 5:8"
    assert not window.save_references_button.isEnabled()
    assert window.current_list_combo.currentText() == "My Verses"
    window.close()


def test_new_unrecognised_reference_blocks_save_and_is_selected(qapp, tmp_path, monkeypatch):
    store = VerseListStore(tmp_path)
    store.create("Study")
    original = VerseRange(_position("Romans", 3, 23), _position("Romans", 3, 23))
    store.add("Study", (original,))
    window, _settings = _window(store)
    text = "Romans 3:24\nnot a reference"
    window.reference_edit.setPlainText(text)

    window.save_references_button.click()

    assert store.load("Study").ranges == (original,)
    assert window.reference_edit.textCursor().selectedText() == "not a reference"
    assert "not a reference" in window.message_label.text()
    assert window.save_references_button.isEnabled()
    monkeypatch.setattr(
        QMessageBox,
        "question",
        lambda *_args, **_kwargs: QMessageBox.StandardButton.Discard,
    )
    window.close()


def test_editing_references_reorders_removes_and_keeps_existing_unread_lines(qapp, tmp_path):
    store = VerseListStore(tmp_path)
    store.create("Study")
    existing = VerseRange(_position("Romans", 3, 23), _position("Romans", 3, 23))
    store.save(VerseList("Study", (existing,), ("hand-edited line",)))
    window, _settings = _window(store)
    window.reference_edit.setPlainText("hand-edited line\nJohn 3:16\nRomans 3:25\nJohn 3:16")

    window.save_references_button.click()

    saved = store.load("Study")
    assert saved.ranges == (
        VerseRange(_position("John", 3, 16), _position("John", 3, 16)),
        VerseRange(_position("Romans", 3, 25), _position("Romans", 3, 25)),
    )
    assert saved.unread_lines == ("hand-edited line",)
    window.close()


def test_external_verse_addition_is_merged_into_unsaved_reference_edits(qapp, tmp_path):
    store = VerseListStore(tmp_path)
    store.create("Study")
    original = VerseRange(_position("Romans", 3, 23), _position("Romans", 3, 23))
    external = VerseRange(_position("John", 3, 16), _position("John", 3, 16))
    store.add("Study", (original,))
    window, _settings = _window(store)
    window.reference_edit.setPlainText("Romans 3:24")

    store.add("Study", (external,))
    window.refresh("Study")

    assert window.reference_edit.toPlainText() == "Romans 3:24\nJohn 3:16"
    window.save_references_button.click()
    assert store.load("Study").ranges == (
        VerseRange(_position("Romans", 3, 24), _position("Romans", 3, 24)),
        external,
    )
    window.close()


def test_unsaved_reference_prompt_supports_save_discard_and_cancel(qapp, tmp_path, monkeypatch):
    store = VerseListStore(tmp_path)
    store.create("Study")
    original = VerseRange(_position("John", 3, 16), _position("John", 3, 16))
    store.add("Study", (original,))
    window, _settings = _window(store)
    answers = iter(
        (
            QMessageBox.StandardButton.Save,
            QMessageBox.StandardButton.Discard,
            QMessageBox.StandardButton.Cancel,
        )
    )
    monkeypatch.setattr(QMessageBox, "question", lambda *_args, **_kwargs: next(answers))

    saved = VerseRange(_position("John", 3, 17), _position("John", 3, 17))
    window.reference_edit.setPlainText("John 3:17")
    window.copy_button.click()
    assert store.load("Study").ranges == (saved,)
    assert "John 3:17 KJV" in QApplication.clipboard().text()

    window.reference_edit.setPlainText("Romans 3:24")
    window.copy_button.click()
    assert store.load("Study").ranges == (saved,)
    assert window.reference_edit.toPlainText() == "John 3:17"

    QApplication.clipboard().setText("clipboard unchanged")
    window.reference_edit.setPlainText("Romans 3:24")
    window.copy_button.click()
    assert QApplication.clipboard().text() == "clipboard unchanged"
    assert window.reference_edit.toPlainText() == "Romans 3:24"
    monkeypatch.setattr(
        QMessageBox,
        "question",
        lambda *_args, **_kwargs: QMessageBox.StandardButton.Discard,
    )
    window.close()


def test_cancelled_window_close_keeps_unsaved_references(qapp, tmp_path, monkeypatch):
    store = VerseListStore(tmp_path)
    store.create("Study")
    window, _settings = _window(store)
    window.show()
    window.reference_edit.setPlainText("John 3:16")
    monkeypatch.setattr(
        QMessageBox,
        "question",
        lambda *_args, **_kwargs: QMessageBox.StandardButton.Cancel,
    )

    assert not window.close()
    assert window.isVisible()
    assert window.reference_edit.toPlainText() == "John 3:16"

    monkeypatch.setattr(
        QMessageBox,
        "question",
        lambda *_args, **_kwargs: QMessageBox.StandardButton.Discard,
    )
    assert window.close()


def test_window_creates_renames_and_confirms_list_deletion(qapp, tmp_path, monkeypatch):
    store = VerseListStore(tmp_path)
    window, _settings = _window(store)
    names = iter(("Sunday", "Sunday Notes"))
    monkeypatch.setattr(QInputDialog, "getText", lambda *_args, **_kwargs: (next(names), True))
    window.new_button.click()
    assert store.names() == ["Sunday"]
    window.rename_button.click()
    assert store.names() == ["Sunday Notes"]

    confirmations: list[str] = []

    def confirm(
        _parent: Any,
        _title: str,
        message: str,
        *_args: Any,
        **_kwargs: Any,
    ) -> QMessageBox.StandardButton:
        confirmations.append(message)
        return QMessageBox.StandardButton.Yes

    monkeypatch.setattr(QMessageBox, "question", confirm)
    window.delete_list_button.click()

    assert store.names() == []
    assert confirmations and "Sunday Notes" in confirmations[0]
    assert window.current_list_combo.count() == 1
    window.close()


def test_window_refreshes_external_changes_and_falls_back_from_deleted_current_list(qapp, tmp_path):
    store = VerseListStore(tmp_path)
    store.create("First")
    store.create("Second")
    settings = _MemorySettingsService()
    settings.settings["current_verse_list"] = "Second"
    window, _settings = _window(store, settings)
    assert window.current_list_combo.currentText() == "Second"

    second_verse = VerseRange(_position("Jude", 1, 5), _position("Jude", 1, 5))
    store.add("Second", (second_verse,))
    window.refresh()
    assert "Jude 5 KJV" in window.verse_list.toPlainText()

    store.delete("Second")
    window.refresh()
    assert window.current_list_combo.currentText() == "First"
    assert settings.settings["current_verse_list"] == "First"
    window.apply_theme(True)
    window.close()


def test_copy_and_print_render_list_name_references_and_all_verse_text(qapp, tmp_path, monkeypatch):
    store = VerseListStore(tmp_path)
    store.create("Study")
    start = _position("John", 3, 16)
    ranges = (VerseRange(start, start + 1),)
    store.add("Study", ranges)
    window, _settings = _window(store)
    expected = (
        f"Study\n\n16 {_verse_text(start)}\n17 {_verse_text(start + 1)}\n"
        "John 3:16-17 KJV"
    )
    printed_text: list[str] = []
    monkeypatch.setattr(window, "_verse_text", lambda position: f"{_verse_text(position)}\n")
    window.refresh()

    window.copy_button.click()
    def fake_print(editor: Any, **_kwargs: Any) -> bool:
        printed_text.append(editor.toPlainText())
        return True

    monkeypatch.setattr(PrintingService, "print_plain_text", fake_print)
    window.print_button.click()

    assert QApplication.clipboard().text() == expected
    assert printed_text == [expected]
    assert window.verse_list.toPlainText() == expected
    window.close()


def test_save_as_and_open_file_round_trip_references_and_unread_lines(qapp, tmp_path, monkeypatch):
    store = VerseListStore(tmp_path / "lists")
    store.create("Grace")
    verse_range = VerseRange(_position("Romans", 3, 23), _position("Romans", 3, 25))
    store.save(VerseList("Grace", (verse_range,), ("hand-edited line",)))
    window, _settings = _window(store)
    selected_file = tmp_path / "saved.txt"
    saved_file = tmp_path / "saved.refs"
    monkeypatch.setattr(QFileDialog, "getSaveFileName", lambda *_args, **_kwargs: (str(selected_file), ""))

    window.save_as_button.click()

    assert saved_file.read_text(encoding="utf-8").splitlines() == [
        "hand-edited line",
        "Romans 3:23-25",
    ]
    assert not selected_file.exists()

    imported_file = tmp_path / "Imported.txt"
    imported_file.write_text("Jude 5-7\nunreadable reference\n", encoding="utf-8")
    monkeypatch.setattr(
        QFileDialog,
        "getOpenFileName",
        lambda *_args, **_kwargs: (str(imported_file), ""),
    )
    window.open_file_button.click()

    imported = store.load("Imported")
    assert imported.ranges == (VerseRange(_position("Jude", 1, 5), _position("Jude", 1, 7)),)
    assert imported.unread_lines == ("unreadable reference",)
    assert window.current_list_combo.currentText() == "Imported"
    assert window.unread_label.text() == "Unread lines: 1"
    assert "1 unread" in window.message_label.text()
    window.close()
