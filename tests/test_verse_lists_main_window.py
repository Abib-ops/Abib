# Abib
# Copyright (C) 2003–2026 <Contributors>
# SPDX-License-Identifier: GPL-3.0-or-later

# -*- coding: utf-8 -*-


from types import SimpleNamespace
from typing import Any, cast

# noinspection PyPackageRequirements
from PySide6.QtCore import QEvent, QPoint, Qt

# noinspection PyPackageRequirements
from PySide6.QtGui import QAction, QCloseEvent, QKeyEvent, QTextCursor

# noinspection PyPackageRequirements
from PySide6.QtWidgets import QPlainTextEdit

from abib import Abib as AbibModule
from abib.core import shared as sh
from abib.core.scripture import normalize_book_input
from abib.domain.scripture_refs import calculate_book_line
from abib.services.verse_list_text import VerseRange
from abib.services.verse_lists import VerseListStore


class _MemorySettingsService:
    def __init__(self) -> None:
        self.settings: dict[str, Any] = {"current_verse_list": ""}

    def save(self, data: dict[str, Any]) -> None:
        self.settings = data


def _main_stub(text: str = "") -> SimpleNamespace:
    editor = QPlainTextEdit()
    editor.setPlainText(text)
    messages: list[str] = []
    return SimpleNamespace(
        textEditor=editor,
        statusBar=SimpleNamespace(showMessage=messages.append),
        messages=messages,
        settings_service=_MemorySettingsService(),
        get_line_number=lambda: 0,
        verse_list_store=None,
        verse_lists_window=None,
    )


def test_add_current_verse_creates_default_list_and_reports_duplicate(qapp, tmp_path, monkeypatch):
    monkeypatch.setattr(sh, "user_settings_dir", tmp_path)
    lines = ("CHAPTER 3\n", "16 For God so loved\n")
    verse_position = calculate_book_line(sh.bibledict[normalize_book_input("John")], 3, 16, 0)
    monkeypatch.setattr(AbibModule, "KJV", lines)
    monkeypatch.setattr(AbibModule, "Amap_rev", {1: verse_position})
    window = _main_stub("".join(lines))
    cursor = window.textEditor.textCursor()
    cursor.setPosition(len(lines[0]) + 3)
    window.textEditor.setTextCursor(cursor)

    AbibModule.MainWindow.add_current_verse_to_list(cast(AbibModule.MainWindow, cast(object, window)))

    store = VerseListStore(tmp_path / "Verse Lists")
    expected = VerseRange(verse_position, verse_position)
    assert store.load("My Verses").ranges == (expected,)
    assert window.messages[-1] == "Added John 3:16 to My Verses."

    AbibModule.MainWindow.add_current_verse_to_list(cast(AbibModule.MainWindow, cast(object, window)))
    assert window.messages[-1] == "John 3:16 is already in My Verses."


def test_add_selection_as_one_range_and_share_selection_walk(qapp, tmp_path, monkeypatch):
    monkeypatch.setattr(sh, "user_settings_dir", tmp_path)
    lines = ("CHAPTER 3\n", "16 For God so loved\n", "17 that he gave\n")
    verse_position = calculate_book_line(sh.bibledict[normalize_book_input("John")], 3, 16, 0)
    monkeypatch.setattr(AbibModule, "KJV", lines)
    monkeypatch.setattr(AbibModule, "Amap_rev", {1: verse_position, 2: verse_position + 1})
    window = _main_stub("".join(lines))
    cursor = window.textEditor.textCursor()
    cursor.setPosition(0)
    cursor.setPosition(len(window.textEditor.toPlainText()), QTextCursor.MoveMode.KeepAnchor)
    window.textEditor.setTextCursor(cursor)

    selected = AbibModule.MainWindow._selected_verse_text(
        cast(AbibModule.MainWindow, cast(object, window))
    )
    assert selected == [(verse_position, "For God so loved"), (verse_position + 1, "that he gave")]

    AbibModule.MainWindow.add_current_verse_to_list(cast(AbibModule.MainWindow, cast(object, window)))

    assert VerseListStore(tmp_path / "Verse Lists").load("My Verses").ranges == (
        VerseRange(verse_position, verse_position + 1),
    )
    assert window.messages[-1] == "Added John 3:16-17 to My Verses."


def test_a_key_adds_current_verse(qapp):
    called: list[str] = []
    window = SimpleNamespace(add_current_verse_to_list=lambda: called.append("added"))
    event = QKeyEvent(QEvent.Type.KeyPress, Qt.Key.Key_A, Qt.KeyboardModifier.NoModifier)

    AbibModule.MainWindow.keyPressEvent(cast(AbibModule.MainWindow, cast(object, window)), event)

    assert called == ["added"]


def test_right_click_context_menu_keeps_standard_actions_and_adds_clicked_verse(qapp, monkeypatch):
    window = _main_stub()
    clicked_positions: list[int | None] = []
    window._verse_position_at_cursor = lambda _cursor: 23
    window.add_current_verse_to_list = clicked_positions.append

    class _TestMenu:
        def __init__(self) -> None:
            self._actions = [QAction("Copy"), QAction("Select All")]

        def addSeparator(self) -> None:
            self._actions.append(QAction(""))

        def addAction(self, text: str) -> QAction:
            action = QAction(text)
            self._actions.append(action)
            return action

        def actions(self) -> list[QAction]:
            return self._actions

        @staticmethod
        def exec(*_args: Any, **_kwargs: Any) -> None:
            return None

    menu = _TestMenu()
    monkeypatch.setattr(QPlainTextEdit, "createStandardContextMenu", lambda _editor: menu)

    AbibModule.MainWindow._show_bible_context_menu(
        cast(AbibModule.MainWindow, cast(object, window)), QPoint(0, 0)
    )

    action_texts = [action.text() for action in menu.actions()]
    assert "Copy" in action_texts
    assert "Select All" in action_texts
    add_action = next(action for action in menu.actions() if action.text() == "Add to Verse List")
    add_action.trigger()
    assert clicked_positions == [23]
    assert add_action.isEnabled()


def test_main_window_close_stops_when_verse_list_window_cancels(qapp):
    verse_lists_window = SimpleNamespace(close=lambda: False)
    window = SimpleNamespace(verse_lists_window=verse_lists_window)
    event = QCloseEvent()

    AbibModule.MainWindow.closeEvent(cast(AbibModule.MainWindow, cast(object, window)), event)

    assert not event.isAccepted()
