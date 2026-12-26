# Abib
# Copyright (C) 2003–2026 <Contributors>
# SPDX-License-Identifier: GPL-3.0-or-later

# -*- coding: utf-8 -*-


from collections import Counter
from collections.abc import Callable
from pathlib import Path

# noinspection PyPackageRequirements
from PySide6.QtCore import QEvent, Qt, Signal

# noinspection PyPackageRequirements
from PySide6.QtGui import (
    QCloseEvent,
    QColor,
    QKeyEvent,
    QMouseEvent,
    QMoveEvent,
    QResizeEvent,
    QTextCharFormat,
    QTextCursor,
)

# noinspection PyPackageRequirements
from PySide6.QtWidgets import (
    QApplication,
    QComboBox,
    QFileDialog,
    QHBoxLayout,
    QInputDialog,
    QLabel,
    QMessageBox,
    QPlainTextEdit,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from abib.services.printing import PrintingService
from abib.services.settings import SettingsService
from abib.services.verse_list_text import (
    VerseRange,
    format_references,
    render_list,
    render_range,
)
from abib.services.verse_lists import VerseList, VerseListStore

GEOMETRY_KEY = "verse_lists_window"
CURRENT_LIST_KEY = "current_verse_list"


class _VerseListView(QPlainTextEdit):
    entryActivated = Signal()

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setReadOnly(True)
        self.setLineWrapMode(QPlainTextEdit.LineWrapMode.WidgetWidth)

    def mouseDoubleClickEvent(self, event: QMouseEvent) -> None:
        super().mouseDoubleClickEvent(event)
        self.entryActivated.emit()

    def keyPressEvent(self, event: QKeyEvent) -> None:
        if event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
            self.entryActivated.emit()
            event.accept()
            return
        super().keyPressEvent(event)


class VerseListsWindow(QWidget):
    """View and manage named lists of Bible verse ranges."""

    verseActivated = Signal(int)

    def __init__(
        self,
        store: VerseListStore,
        verse_text: Callable[[int], str],
        parent: QWidget | None = None,
        settings_service: SettingsService | None = None,
    ) -> None:
        super().__init__(parent, Qt.WindowType.Window)
        self.setWindowTitle("Verse Lists")
        self._store = store
        self._verse_text = verse_text
        self._settings_service = settings_service if settings_service is not None else SettingsService()
        self._current_name = ""
        self._ranges: tuple[VerseRange, ...] = ()
        self._known_ranges: tuple[VerseRange, ...] = ()
        self._current_unread_lines: tuple[str, ...] = ()
        self._saved_reference_text = ""
        self._entry_lines: tuple[tuple[int, int], ...] = ()
        self._entry_spans: tuple[tuple[int, int], ...] = ()
        self._is_dark = False

        try:
            x, y, width, height = self._settings_service.get_window_geometry(GEOMETRY_KEY)
            self.setGeometry(x, y, width, height)
        except (RuntimeError, TypeError, ValueError, AttributeError):
            self.resize(760, 560)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(6, 6, 6, 6)

        list_controls = QHBoxLayout()
        self.current_list_combo = QComboBox(self)
        self.current_list_combo.currentTextChanged.connect(self._on_list_changed)
        list_controls.addWidget(self.current_list_combo, 1)
        self.new_button = QPushButton("New", self)
        self.new_button.clicked.connect(self._new_list)
        list_controls.addWidget(self.new_button)
        self.rename_button = QPushButton("Rename", self)
        self.rename_button.clicked.connect(self._rename_list)
        list_controls.addWidget(self.rename_button)
        self.delete_list_button = QPushButton("Delete List", self)
        self.delete_list_button.clicked.connect(self._delete_list)
        list_controls.addWidget(self.delete_list_button)
        layout.addLayout(list_controls)

        self.unread_label = QLabel(self)
        layout.addWidget(self.unread_label)

        self.verse_list = _VerseListView(self)
        self.verse_list.cursorPositionChanged.connect(self._selection_changed)
        self.verse_list.entryActivated.connect(self._activate_selected)
        layout.addWidget(self.verse_list, 1)

        verse_controls = QHBoxLayout()
        self.go_to_button = QPushButton("Go to", self)
        self.go_to_button.clicked.connect(self._go_to_selected)
        verse_controls.addWidget(self.go_to_button)
        self.move_up_button = QPushButton("Move Up", self)
        self.move_up_button.clicked.connect(self._move_up)
        verse_controls.addWidget(self.move_up_button)
        self.move_down_button = QPushButton("Move Down", self)
        self.move_down_button.clicked.connect(self._move_down)
        verse_controls.addWidget(self.move_down_button)
        self.sort_button = QPushButton("Sort", self)
        self.sort_button.clicked.connect(self._sort)
        verse_controls.addWidget(self.sort_button)
        self.remove_button = QPushButton("Remove", self)
        self.remove_button.clicked.connect(self._remove_selected)
        verse_controls.addWidget(self.remove_button)
        self.clear_button = QPushButton("Clear", self)
        self.clear_button.clicked.connect(self._clear_list)
        verse_controls.addWidget(self.clear_button)
        layout.addLayout(verse_controls)

        file_controls = QHBoxLayout()
        self.copy_button = QPushButton("Copy", self)
        self.copy_button.clicked.connect(self._copy_list)
        file_controls.addWidget(self.copy_button)
        self.print_button = QPushButton("Print", self)
        self.print_button.clicked.connect(self._print_list)
        file_controls.addWidget(self.print_button)
        self.save_as_button = QPushButton("Save As…", self)
        self.save_as_button.clicked.connect(self._save_as)
        file_controls.addWidget(self.save_as_button)
        self.open_file_button = QPushButton("Open File…", self)
        self.open_file_button.clicked.connect(self._open_file)
        file_controls.addWidget(self.open_file_button)
        layout.addLayout(file_controls)

        layout.addWidget(QLabel("Edit references (one or more lines):", self))
        self.reference_edit = QPlainTextEdit(self)
        self.reference_edit.setPlaceholderText("For example: Rom 3:23-25, 28; 5:8")
        self.reference_edit.textChanged.connect(self._reference_text_changed)
        layout.addWidget(self.reference_edit)
        input_controls = QHBoxLayout()
        self.message_label = QLabel(self)
        self.message_label.setWordWrap(True)
        input_controls.addWidget(self.message_label, 1)
        self.save_references_button = QPushButton("Save References", self)
        self.save_references_button.clicked.connect(self._save_references)
        input_controls.addWidget(self.save_references_button)
        layout.addLayout(input_controls)

        self.refresh()

    def refresh(self, name: str | None = None) -> None:
        """Reload list names and the current list from disk."""
        previous_name = self._current_name
        previous_range = self._selected_range()
        try:
            names = self._store.names()
        except OSError as error:
            self._show_error("Could not read verse lists", error)
            names = []

        preferred_name = name or self._current_name or self._saved_current_name()
        selected_name = preferred_name if preferred_name in names else (names[0] if names else "")
        selected_range = previous_range if selected_name == previous_name else None

        self.current_list_combo.blockSignals(True)
        self.current_list_combo.clear()
        if names:
            self.current_list_combo.addItems(names)
            self.current_list_combo.setCurrentText(selected_name)
        else:
            self.current_list_combo.addItem("No verse lists")
        self.current_list_combo.setEnabled(bool(names))
        self.current_list_combo.blockSignals(False)

        self._current_name = selected_name
        if selected_name:
            self._persist_current_name(selected_name)
            self._reload_current_list(selected_range)
        else:
            self._persist_current_name("")
            self._ranges = ()
            self._show_references(None)
            self._refresh_view()
        has_list = bool(selected_name)
        self.rename_button.setEnabled(has_list)
        self.delete_list_button.setEnabled(has_list)
        self.clear_button.setEnabled(has_list)
        self.sort_button.setEnabled(has_list)
        self.copy_button.setEnabled(has_list)
        self.print_button.setEnabled(has_list)
        self.save_as_button.setEnabled(has_list)
        self._update_save_references_button()

    def _saved_current_name(self) -> str:
        try:
            value = self._settings_service.settings.get(CURRENT_LIST_KEY, "")
        except (AttributeError, RuntimeError, TypeError, ValueError):
            return ""
        return value if isinstance(value, str) else ""

    def _persist_current_name(self, name: str) -> None:
        try:
            settings = dict(self._settings_service.settings)
            settings[CURRENT_LIST_KEY] = name
            self._settings_service.save(settings)
        except (AttributeError, OSError, RuntimeError, TypeError, ValueError):
            pass

    def _on_list_changed(self, name: str) -> None:
        if name == "No verse lists" or name not in self._store.names():
            return
        if name == self._current_name:
            return
        previous_name = self._current_name
        if not self._resolve_unsaved_references():
            self.current_list_combo.blockSignals(True)
            self.current_list_combo.setCurrentText(previous_name or "No verse lists")
            self.current_list_combo.blockSignals(False)
            return
        self._current_name = name
        self._persist_current_name(name)
        self._reload_current_list()

    def _references_dirty(self) -> bool:
        return self.reference_edit.toPlainText() != self._saved_reference_text

    def _reference_text_changed(self) -> None:
        self._update_save_references_button()

    def _update_save_references_button(self) -> None:
        if hasattr(self, "save_references_button"):
            self.save_references_button.setEnabled(self._references_dirty())

    def _show_references(self, verse_list: VerseList | None) -> None:
        previous_ranges = self._known_ranges
        ranges = verse_list.ranges if verse_list is not None else ()
        self._known_ranges = ranges
        self._current_unread_lines = verse_list.unread_lines if verse_list is not None else ()
        self.unread_label.setText(f"Unread lines: {len(self._current_unread_lines)}")

        if not self._references_dirty():
            text = self._store.reference_text(verse_list) if verse_list is not None else ""
            self._saved_reference_text = text
            if self.reference_edit.toPlainText() != text:
                self.reference_edit.setPlainText(text)
            self._update_save_references_button()
            return

        added_elsewhere = [verse_range for verse_range in ranges if verse_range not in previous_ranges]
        if added_elsewhere:
            typed_ranges = set(self._store.parse_text(self._current_name, self.reference_edit.toPlainText()).ranges)
            new_ranges = tuple(verse_range for verse_range in added_elsewhere if verse_range not in typed_ranges)
            if new_ranges:
                text = self.reference_edit.toPlainText()
                if text and not text.endswith("\n"):
                    text += "\n"
                text += format_references(new_ranges)
                self.reference_edit.setPlainText(text)
        self._update_save_references_button()

    def _reload_current_list(self, selected_range: VerseRange | None = None) -> VerseList | None:
        if not self._current_name:
            self._ranges = ()
            self._show_references(None)
            self._refresh_view(selected_range)
            return None
        try:
            verse_list = self._store.load(self._current_name)
        except (OSError, ValueError) as error:
            self._show_error("Could not load verse list", error)
            self._ranges = ()
            self._show_references(None)
            self._refresh_view(selected_range)
            return None
        self._current_name = verse_list.name
        self._ranges = verse_list.ranges
        self._show_references(verse_list)
        self._refresh_view(selected_range)
        return verse_list

    def _refresh_view(self, selected_range: VerseRange | None = None) -> None:
        text = render_list(self._current_name, self._ranges, self._verse_text) if self._current_name else ""
        entry_lines: list[tuple[int, int]] = []
        entry_spans: list[tuple[int, int]] = []
        line_start = 2 if self._current_name else 0
        char_start = len(self._current_name) + 2 if self._current_name else 0
        for index, verse_range in enumerate(self._ranges):
            block = render_range(verse_range, self._verse_text)
            line_end = line_start + block.count("\n")
            selection_end_line = line_end + 1 if index + 1 < len(self._ranges) else line_end
            entry_lines.append((line_start, selection_end_line))
            entry_spans.append((char_start, char_start + len(block)))
            line_start = line_end + 2
            char_start += len(block) + 2

        self._entry_lines = tuple(entry_lines)
        self._entry_spans = tuple(entry_spans)
        if self.verse_list.toPlainText() == text:
            self._selection_changed()
            return

        self.verse_list.setPlainText(text)
        selected_index = self._index_for_range(selected_range)
        if selected_index is None and self._ranges:
            selected_index = 0
        cursor = self.verse_list.textCursor()
        cursor.setPosition(self._entry_spans[selected_index][0] if selected_index is not None else 0)
        self.verse_list.setTextCursor(cursor)
        self._selection_changed()

    def _selected_index(self) -> int | None:
        line = self.verse_list.textCursor().blockNumber()
        return next(
            (index for index, (first, last) in enumerate(self._entry_lines) if first <= line <= last),
            None,
        )

    def _index_for_range(self, verse_range: VerseRange | None) -> int | None:
        if verse_range is None:
            return None
        try:
            return self._ranges.index(verse_range)
        except ValueError:
            return None

    def _selected_range(self) -> VerseRange | None:
        index = self._selected_index()
        if index is None or index < 0 or index >= len(self._ranges):
            return None
        return self._ranges[index]

    def _selection_changed(self) -> None:
        index = self._selected_index()
        has_selection = self._current_name != "" and index is not None
        self.go_to_button.setEnabled(has_selection)
        self.remove_button.setEnabled(has_selection)
        self.move_up_button.setEnabled(has_selection and index is not None and index > 0)
        self.move_down_button.setEnabled(
            has_selection and index is not None and index < len(self._ranges) - 1
        )
        self._highlight_selected_entry(index)

    def _highlight_selected_entry(self, index: int | None) -> None:
        selections: list[QTextEdit.ExtraSelection] = []
        if index is not None and 0 <= index < len(self._entry_spans):
            start, end = self._entry_spans[index]
            cursor = QTextCursor(self.verse_list.document())
            cursor.setPosition(start)
            cursor.setPosition(end, QTextCursor.MoveMode.KeepAnchor)
            selection = QTextEdit.ExtraSelection()
            selection.cursor = cursor
            text_format = QTextCharFormat()
            text_format.setBackground(
                QColor(105, 150, 255, 65) if self._is_dark else QColor(55, 125, 235, 55)
            )
            selection.format = text_format
            selections.append(selection)
        self.verse_list.setExtraSelections(selections)

    def _activate_selected(self) -> None:
        self._go_to_selected()

    def _go_to_selected(self) -> None:
        verse_range = self._selected_range()
        if verse_range is not None and self._resolve_unsaved_references() and verse_range in self._ranges:
            self.verseActivated.emit(verse_range.start)

    def _new_list(self) -> None:
        if not self._resolve_unsaved_references():
            return
        name, accepted = QInputDialog.getText(self, "New Verse List", "List name:", text="My Verses")
        if not accepted:
            return
        try:
            self._store.create(name)
        except (OSError, ValueError) as error:
            self._show_error("Could not create verse list", error)
            return
        self.refresh(name)

    def _rename_list(self) -> None:
        if not self._current_name:
            return
        if not self._resolve_unsaved_references():
            return
        self._reload_current_list()
        name, accepted = QInputDialog.getText(
            self,
            "Rename Verse List",
            "List name:",
            text=self._current_name,
        )
        if not accepted:
            return
        try:
            self._store.rename(self._current_name, name)
        except (OSError, ValueError) as error:
            self._show_error("Could not rename verse list", error)
            return
        self.refresh(name)

    def _delete_list(self) -> None:
        if not self._current_name:
            return
        if not self._resolve_unsaved_references():
            return
        answer = QMessageBox.question(
            self,
            "Delete Verse List",
            f'Delete the verse list "{self._current_name}"? This cannot be undone.',
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if answer != QMessageBox.StandardButton.Yes:
            return
        try:
            self._store.delete(self._current_name)
        except (OSError, ValueError) as error:
            self._show_error("Could not delete verse list", error)
            return
        self.refresh()

    def _save_ranges(self, verse_list: VerseList, ranges: tuple[VerseRange, ...], selected: VerseRange | None) -> None:
        updated = VerseList(verse_list.name, ranges, verse_list.unread_lines)
        try:
            self._store.save(updated)
        except (OSError, ValueError) as error:
            self._show_error("Could not update verse list", error)
            self.refresh(verse_list.name)
            return
        self._reload_current_list(selected)

    def _reload_selected_entry(self) -> tuple[VerseList, int] | None:
        """Return the up-to-date list and the selected entry's index in it, once any edits are resolved."""
        selected = self._selected_range()
        if selected is None or not self._resolve_unsaved_references():
            return None
        verse_list = self._reload_current_list(selected)
        if verse_list is None or selected not in verse_list.ranges:
            return None
        return verse_list, verse_list.ranges.index(selected)

    def _move(self, offset: int) -> None:
        entry = self._reload_selected_entry()
        if entry is None:
            return
        verse_list, index = entry
        target = index + offset
        if target < 0 or target >= len(verse_list.ranges):
            return
        ranges = list(verse_list.ranges)
        ranges[index], ranges[target] = ranges[target], ranges[index]
        self._save_ranges(verse_list, tuple(ranges), verse_list.ranges[index])

    def _move_up(self) -> None:
        self._move(-1)

    def _move_down(self) -> None:
        self._move(1)

    def _sort(self) -> None:
        selected = self._selected_range()
        if not self._resolve_unsaved_references():
            return
        verse_list = self._reload_current_list(selected)
        if verse_list is None:
            return
        ranges = tuple(sorted(verse_list.ranges, key=lambda verse_range: (verse_range.start, verse_range.end)))
        if ranges != verse_list.ranges:
            self._save_ranges(verse_list, ranges, selected)

    def _remove_selected(self) -> None:
        entry = self._reload_selected_entry()
        if entry is None:
            return
        verse_list, index = entry
        ranges = verse_list.ranges[:index] + verse_list.ranges[index + 1 :]
        next_selected = ranges[min(index, len(ranges) - 1)] if ranges else None
        self._save_ranges(verse_list, ranges, next_selected)

    def _clear_list(self) -> None:
        if not self._current_name:
            return
        if not self._resolve_unsaved_references():
            return
        answer = QMessageBox.question(
            self,
            "Clear Verse List",
            f'Clear all verses from "{self._current_name}"?',
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if answer != QMessageBox.StandardButton.Yes:
            return
        verse_list = self._reload_current_list()
        if verse_list is None:
            return
        self._save_ranges(verse_list, (), None)

    def _select_reference_text(self, text: str, reference: str) -> None:
        start = text.find(reference)
        if start < 0:
            return
        cursor = self.reference_edit.textCursor()
        cursor.setPosition(start)
        cursor.setPosition(start + len(reference), QTextCursor.MoveMode.KeepAnchor)
        self.reference_edit.setTextCursor(cursor)
        self.reference_edit.setFocus()

    def _save_references(self) -> bool:
        text = self.reference_edit.toPlainText()
        name = self._current_name or "My Verses"
        parsed = self._store.parse_text(name, text)
        existing_unread = Counter(self._current_unread_lines)
        new_unread: list[str] = []
        for line in parsed.unread_lines:
            if existing_unread[line]:
                existing_unread[line] -= 1
            else:
                new_unread.append(line)
        if new_unread:
            self.message_label.setText(f"Could not recognise: {', '.join(new_unread)}")
            self._select_reference_text(text, new_unread[0])
            return False

        if not self._current_name:
            try:
                self._store.create("My Verses")
            except (OSError, ValueError) as error:
                self._show_error("Could not create the first verse list", error)
                return False
            self.refresh("My Verses")

        unique_ranges: list[VerseRange] = []
        seen: set[VerseRange] = set()
        for verse_range in parsed.ranges:
            if verse_range not in seen:
                seen.add(verse_range)
                unique_ranges.append(verse_range)
        selected_range = self._selected_range()
        verse_list = VerseList(self._current_name, tuple(unique_ranges), parsed.unread_lines)
        try:
            self._store.save(verse_list)
        except (OSError, ValueError) as error:
            self._show_error("Could not save references", error)
            return False
        self._saved_reference_text = self._store.reference_text(verse_list)
        self.reference_edit.setPlainText(self._saved_reference_text)
        self._update_save_references_button()
        self._reload_current_list(selected_range)
        self.message_label.setText(f"Saved references to {self._current_name}.")
        return True

    def _resolve_unsaved_references(self) -> bool:
        if not self._references_dirty():
            return True
        answer = QMessageBox.question(
            self,
            "Unsaved References",
            "Save changes to the references before continuing?",
            QMessageBox.StandardButton.Save
            | QMessageBox.StandardButton.Discard
            | QMessageBox.StandardButton.Cancel,
            QMessageBox.StandardButton.Save,
        )
        if answer == QMessageBox.StandardButton.Save:
            return self._save_references()
        if answer != QMessageBox.StandardButton.Discard:
            return False
        selected_range = self._selected_range()
        self._saved_reference_text = self.reference_edit.toPlainText()
        self._reload_current_list(selected_range)
        return True

    def _render_current_list(self) -> str | None:
        verse_list = self._reload_current_list()
        if verse_list is None:
            self.message_label.setText("Create or open a verse list first.")
            return None
        return render_list(verse_list.name, verse_list.ranges, self._verse_text)

    def _copy_list(self) -> None:
        if not self._resolve_unsaved_references():
            return
        text = self._render_current_list()
        if text is None:
            return
        QApplication.clipboard().setText(text)
        self.message_label.setText(f"Copied {self._current_name} to the clipboard.")

    def _print_list(self) -> None:
        if not self._resolve_unsaved_references():
            return
        text = self._render_current_list()
        if text is None:
            return
        print_editor = QPlainTextEdit(self)
        print_editor.setPlainText(text)
        printed = PrintingService.print_plain_text(print_editor, parent=self)
        print_editor.deleteLater()
        if printed:
            self.message_label.setText(f"Sent {self._current_name} to the printer.")

    def _save_as(self) -> None:
        if not self._current_name:
            return
        if not self._resolve_unsaved_references():
            return
        path, _selected_filter = QFileDialog.getSaveFileName(
            self,
            "Save Verse List",
            f"{self._current_name}.refs",
            "Reference files (*.refs);;All files (*)",
        )
        if not path:
            return
        export_path = Path(path).with_suffix(".refs")
        try:
            self._store.export_file(self._current_name, export_path)
        except (OSError, UnicodeError, ValueError) as error:
            self._show_error("Could not save verse list", error)
            return
        self.message_label.setText(f"Saved {self._current_name} to {export_path}.")

    def _open_file(self) -> None:
        if not self._resolve_unsaved_references():
            return
        path, _selected_filter = QFileDialog.getOpenFileName(
            self,
            "Open Verse List",
            "",
            "Reference and legacy files (*.refs *.txt);;All files (*)",
        )
        if not path:
            return
        try:
            verse_list = self._store.import_file(Path(path))
        except (OSError, UnicodeError, ValueError) as error:
            self._show_error("Could not open verse list", error)
            return
        self.refresh(verse_list.name)
        unread_count = len(verse_list.unread_lines)
        if unread_count:
            self.message_label.setText(
                f"Opened {verse_list.name}; {unread_count} unread line(s) were kept."
            )
        else:
            self.message_label.setText(f"Opened {verse_list.name}.")

    def _show_error(self, title: str, error: Exception) -> None:
        QMessageBox.warning(self, title, str(error))

    def apply_theme(self, is_dark: bool) -> None:
        """Use the active application palette for this standard Qt window."""
        self._is_dark = bool(is_dark)
        self._selection_changed()
        self.update()

    def _persist_geometry(self) -> None:
        try:
            geometry = self.geometry()
            self._settings_service.save_window_geometry(
                GEOMETRY_KEY,
                int(geometry.x()),
                int(geometry.y()),
                int(geometry.width()),
                int(geometry.height()),
            )
        except (AttributeError, RuntimeError, TypeError, ValueError):
            pass

    def event(self, event: QEvent) -> bool:
        if event.type() == QEvent.Type.WindowActivate and hasattr(self, "current_list_combo"):
            self.refresh()
        return super().event(event)

    def moveEvent(self, event: QMoveEvent) -> None:
        self._persist_geometry()
        super().moveEvent(event)

    def resizeEvent(self, event: QResizeEvent) -> None:
        self._persist_geometry()
        super().resizeEvent(event)

    def closeEvent(self, event: QCloseEvent) -> None:
        if not self._resolve_unsaved_references():
            event.ignore()
            return
        self._persist_geometry()
        super().closeEvent(event)
