# Abib
# Copyright (C) 2003–2026 <Contributors>
# SPDX-License-Identifier: GPL-3.0-or-later

# -*- coding: utf-8 -*-

# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.

# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.

# You should have received a copy of the GNU General Public License
# along with this program.  If not, see <https://www.gnu.org/licenses/>.


"""Abib Bible Reader (אביב) — application entry point.

A compact PySide6 Bible reader. This module hosts ``MainWindow`` and wires the
widgets to the controllers/services extracted into the ``abib`` sub-packages.

Developer and cross-platform notes (running on Linux/macOS, the dev setup, and
the build/packaging flow) now live in ``README.md`` and ``CONTRIBUTING.md``
rather than in this header.

Third-party materials and attributions:
- Pure Cambridge Edition of the KJV — see source and terms at bibleprotector.com
- Spurgeon resources — see spurgeon.org and Eternal Life Ministries for terms

RELEASE DATE: 26/12/2026
"""

import logging
import re
import sqlite3
import sys
import time
import webbrowser
from collections.abc import Callable, Iterator, Sequence
from pathlib import Path
from typing import Any

# noinspection PyPackageRequirements
from PySide6.QtCore import QByteArray, QEvent, QObject, QPoint, QPointF, QRect, Qt

# noinspection PyPackageRequirements
from PySide6.QtGui import (
    QCloseEvent,
    QColor,
    QFont,
    QKeyEvent,
    QKeySequence,
    QMouseEvent,
    QMoveEvent,
    QResizeEvent,
    QShortcut,
    QTextCharFormat,
    QTextCursor,
)

# noinspection PyPackageRequirements
from PySide6.QtWidgets import (
    QApplication,
    QComboBox,
    QFileDialog,
    QGridLayout,
    QInputDialog,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPlainTextEdit,
    QPushButton,
    QSizePolicy,
    QStatusBar,
    QVBoxLayout,
    QWidget,
)

from abib.core import fcs
from abib.core import shared as sh
from abib.core.history import History
from abib.core.navigation import NavigationCore
from abib.services import search_service
from abib.services.settings import SettingsService
from abib.ui.ui_helpers import NoZoomPlainTextEdit

history = History()
back = history.back
forward = history.forward

# Module logger. Swallowed exceptions are logged here (usually at DEBUG level)
# instead of being silently discarded, so genuine failures can be surfaced.
logger = logging.getLogger(__name__)

# Global window 'handle' placeholder; set by app.run() at startup.
# NOTE: MainWindow's own methods use ``self`` directly; this global remains only
# for the module-level helpers below (``get_next_occurrence``/``reset_attributes``),
# the ``@staticmethod`` shortcut handlers (``commentary_key``/``calculate_position``),
# and external windows (gill_window.py, highlighter.py).
w: Any | None = None
# Global splash screen reference (kept alive until the user disables it in settings)
splash: Any | None = None

# Number of lines to search backward/forward when mapping a clicked editor line
# to its verse index (see eventFilter's click handling).
VERSE_LINE_SEARCH_RADIUS: int = 12


## Step 5: Reduce import and initialisation cost
# Defer heavy/optional imports to first use instead of module import time.
# - windows.* (secondary/about windows)
# - find_dialog.FindDialog
# - settings_dialog.SettingsDialog
# - ui.themes.ThemeManager/ThemeState
# - ui.actions (setup_shortcuts, setup_menus_and_toolbars)
# - text_window.ExternalTextDocumentWindow
# - domain.scripture_refs (resolve_reference, calculate_book_line)

# ---- Module-level placeholders (populated at runtime by app.run) ----
# These keep static analysis quiet and preserve runtime assignment from app.py
KJV: tuple[str, ...] | list[str] = ()
Amap: list[Any] = []
Amap_rev: dict[int, int] = {}
Ps119: list[int] = []
P119: list[Any] = []
book_bounds: list[int] = []
starts_with_italics: list[int] = []
KJB_PCE_LASTLINE: int = 0
EOTNOC: str = ""
sme_data: dict[str, dict[str, str]] = {}
date_file: tuple[str, str, int] | None = None
# Search data tables (Rnew/Rlow/Rstp/Rlsp and the stripped/set dictionaries) are
# no longer stored here: they are loaded into a SearchData context and registered
# with the search engine via search_service.set_search_data() (see app.run).
# Screen metrics
width: int = 0
height: int = 0
half_width: float = 0.0
half_height: float = 0.0
# Colours
linehighlightcolor: QColor | None = None
linetextcolor: QColor | None = None

CURRENT_VERSION = sh.CURRENT_VERSION

if sys.platform == "win32":
    try:
        from ctypes import windll

        myappid = f"Abib Bible Reader.{CURRENT_VERSION}"
        windll.shell32.SetCurrentProcessExplicitAppUserModelID(myappid)
    except (AttributeError, OSError) as e:
        # AttributeError: Windows API unavailable; OSError: Windows API failure
        print(f"Error setting APP ID: {e}")


def get_next_occurrence() -> int:
    """Delegate to the search engine, operating on the global window handle."""

    assert w is not None
    return search_service.get_next_occurrence(w)


def find_whole_word_any(x1: int, x2: int, _set: sh.WordSet, r_list: Sequence[str], win: MainWindow) -> None:
    """Match any word."""

    search_service.find_whole_word_any(x1, x2, _set, r_list, win)


def line_highlight_format() -> QTextCharFormat:
    """Return the character format used to highlight the current Bible line."""

    fmt = QTextCharFormat()
    if linehighlightcolor is not None:
        fmt.setBackground(QColor(linehighlightcolor))
    if linetextcolor is not None:
        fmt.setForeground(QColor(linetextcolor))
    return fmt


def make_offset(ln: int) -> int:
    """Enable highlighting of first verses while showing the titles above."""

    n: str = KJV[ln][0]
    m: str
    spacesfound: int = 0
    # Determine the start of Psalms dynamically (avoid magic number 13940)
    try:
        psalms_book_idx: int = sh.bibledict['psalms'] - 1  # 0-based book index
        psalms_start_verse_idx: int = book_bounds[psalms_book_idx]
    except (KeyError, IndexError, TypeError):
        psalms_start_verse_idx = 13940  # Fallback if data not yet loaded
    try:
        lx: int = int(Amap[psalms_start_verse_idx]) - 1
    except (IndexError, TypeError, ValueError):
        # Fallbacks if Amap not ready; use known Psalms start or zero
        try:
            lx = int(Amap[13940]) - 1
        except (IndexError, TypeError, ValueError):
            lx = 0
    ec: int = 2
    if n.isalpha() or ln in P119:
        if ln in P119:
            ec = 1
        while spacesfound < 2:
            if spacesfound == ec:
                break
            ln -= 1
            n = KJV[ln][0]
            m = KJV[ln][1]
            if n == ' ':
                spacesfound += 1
            elif n == 'P' and m == 'S' and ln != lx:
                ec = 1

    return ln


def reset_attributes() -> None:
    """Instance attribute resetting routine."""

    assert w is not None
    # 1. Create a local reference with a type hint to satisfy the linter
    win: Any = w

    # 2. Use the local reference 'win' for all attribute access and assignments

    # win.gent = None
    win.y = 0
    win.hiLita.lineinc = 0
    win.hiLita.keyinc = 0
    win.occurring = 0
    win.occurrence = 0
    win.key = ' '
    win.keym = ''
    win.message = ''
    if win.dlg is not None:
        win.dlg.checks = [1, 0, 5]  # Is this really necessary?
    win.occurs = []
    win.occur = []


class MainWindow(QMainWindow):
    """MainWindow class."""

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        """Initialise."""
        settings_service = kwargs.pop("settings_service", None)
        super().__init__(*args, **kwargs)

        # Load saved settings or initialise default ones.

        # Settings service and window geometry
        self.settings_service: SettingsService = settings_service if settings_service is not None else SettingsService()
        x6, y6, width6, height6 = self.settings_service.get_window_geometry("main_window")
        self.setGeometry(x6, y6, width6, height6)
        # Restore the exact, frame-aware window geometry when available. Using
        # QWidget.restoreGeometry() (rather than relying solely on setGeometry
        # with plain x/y/w/h) keeps the window where the user left it across
        # restarts, notably on Linux/X11 where the window-manager frame offset
        # otherwise makes the position drift. Falls back silently to the plain
        # geometry set above when no blob is stored, or it cannot be applied.
        try:
            state_hex = self.settings_service.get_window_state("main_window")
            if state_hex:
                self.restoreGeometry(QByteArray.fromHex(state_hex.encode("ascii")))
        except (RuntimeError, ValueError, TypeError, AttributeError):
            logger.debug("Could not restore main window geometry state", exc_info=True)

        # self.feature = None
        self.text_edit_window: Any = None
        self.text_edit: Any = None
        self.history_index: Any = None
        self.command_history: Any = None
        self.about_window: Any = None
        # Use SettingsService-managed settings dict
        self.settings = self.settings_service.settings
        # self.textEditor: None = None
        self.path1: Any = None
        self.display_verse_input: Any = None
        self.comboBox_1: Any = None
        self.comboBox_2: Any = None
        self.comboBox_3: Any = None
        self.hiLita: Any = None
        # Theme toggle button (replaces the old Quit button in the UI)
        self.buttonTheme: Any = None
        self.buttonf3: Any = None
        self.buttonf4: Any = None
        self.buttonf5: Any = None
        self.buttonf6: Any = None
        self.buttonf7: Any = None
        self.buttonf8: Any = None
        self.buttonf9: Any = None
        self.buttonf10: Any = None
        self.buttonf11: Any = None
        self.buttonf12: Any = None
        self.buttonf13: Any = None
        self.buttonf14: Any = None
        self.buttonf15: Any = None
        self.other_works_combo: QComboBox | None = None
        # Predeclare UI elements that are instantiated in init_ui to satisfy linters
        self.last_work_btn: QPushButton | None = None
        # Search button for Other Works (instantiated in init_ui)
        self.search_work_btn: QPushButton | None = None
        # Keyboard shortcut for reopening the last Other Work (predeclared for linters)
        self.shortcut_last_work: QShortcut | None = None
        # Placeholder for the 4th-column vertical button layout added in init_ui
        self.side_buttons_col: QVBoxLayout | None = None
        self.other_works_map: dict[str, str] = {}
        self.statusBar: Any = None
        self.okButton: Any = None
        self.dlg: Any = None  # No external window yet.
        # self.textEditor: QPlainTextEdit = QPlainTextEdit()
        self.textEditor: Any = NoZoomPlainTextEdit()
        # Predeclare actions bundle to satisfy linters (assigned in init_ui)
        self.actions_bundle: Any = None
        self.search_results_window: Any = None
        self.bookmark_store: Any = None
        self.bookmarks_window: Any = None
        self.verse_list_store: Any = None
        self.verse_lists_window: Any = None
        self.cross_reference_service: Any = None
        self.cross_references_window: Any = None
        self.concordance_service: Any = None
        self.concordance_window: Any = None
        self.other_works_reference_index: Any = None
        self.other_works_commentary_lookup: Any = None
        self.other_works_references_window: Any = None
        self.other_works_text_search_service: Any = None
        self.other_works_text_search_window: Any = None
        # References to the background content-sync thread/worker, kept alive
        # for the duration of a sync so they are not garbage-collected.
        self.content_sync_thread: Any = None
        self.content_sync_worker: Any = None
        # Guard flag to avoid recursive move/resize while repositioning the
        # separate Search Results window relative to the main window.
        self.positioning_search_results: bool = False

        # Theme manager (extract dark mode logic)
        # Initialise 'ThemeManager' based on persisted settings
        from abib.ui.themes import ThemeManager, ThemeState  # local import (deferred)
        is_dark = self.settings.get("theme", "Light") == "Dark"
        self.theme = ThemeManager(ThemeState(is_dark_mode=is_dark))

        # Theming controller (owns palette/refresh logic; MainWindow delegates to it)
        from abib.ui.theme_controller import ThemeController  # local import (deferred)
        self.theme_ctrl = ThemeController(self)

        # Content-sync controller (owns Other Works download/sync logic; MainWindow
        # delegates to it)
        from abib.ui.content_sync_controller import (
            ContentSyncController,  # local import (deferred)
        )
        self.content_sync = ContentSyncController(self)

        # Navigation controller (owns verse navigation / history; MainWindow
        # delegates to it)
        from abib.ui.navigation_controller import (
            NavigationController,  # local import (deferred)
        )
        self.nav_ctrl = NavigationController(self)

        # Search controller (owns the Find dialog lifecycle and find-next
        # orchestration; MainWindow delegates to it)
        from abib.ui.search_controller import (
            SearchController,  # local import (deferred)
        )
        self.search_ctrl = SearchController(self)

        # Search Results window manager (owns the results panel lifecycle/geometry)
        from abib.ui.results_window_manager import (
            SearchResultsWindowManager,  # local import (deferred)
        )
        self.results_manager = SearchResultsWindowManager(self)

        # Initialise the last known Bible position from settings.
        # This is updated at various navigation points.
        self._last_bible_position: int = self.settings_service.get_last_bible_position()
        # Track the last explicitly clicked position in the Bible view (used for context actions)
        self._last_clicked_position: int = 0
        # Track the last general context position used by features like Commentary
        self._last_context_position: int = 0
        # Track whether we've already captured the origin geometry before switching to
        # auxiliary files (HELP/README/COPYING).
        # Initialise here to satisfy linters and avoid defining the instance attribute outside __init__.
        self._aux_origin_saved: bool = False
        # Store the main window geometry before switching to auxiliary files so it can
        # be restored when returning to the Bible view.
        # Initialise to None and avoid defining this attribute outside __init__.
        self._saved_geometry_before_aux: QRect | None = None
        # Flag used to inform Back-handler logic that we've just returned from
        # an auxiliary file (README/HELP/COPYING) to the Bible view; the very
        # next Back press should be ignored to preserve the restored position.
        # Initialise here to avoid defining the attribute outside __init__.
        self._just_restored_from_aux: bool = False

        # Gill commentary window (lazy-created on first use)
        self.gill_win: Any | None = None

        # Strong's / original-language lookup window (lazy-created on first use)
        self.strongs_win: Any | None = None

        # Navigation core
        self.nav = NavigationCore(self)

        # Services (lazy-initialised on first use to improve startup time)
        self._audio: Any = None
        self._printing: Any = None
        self._reading_plans: Any = None

        # Store a reference to the secondary window to manage its lifecycle
        self.secondary_window: Any = None

        # Create keyboard shortcuts via the centralised helper (local import to defer)
        from abib.ui.actions import setup_shortcuts  # local import (deferred)
        self.shortcuts_bundle = setup_shortcuts(self)

        #Qt.QTimer.singleShot(0, lambda: self.display_devotional("PM", -1))  # Adjusted to yesterday evening's reading.

        self.nwin: list[str] = [
            'Genesis', 'Exodus', 'Leviticus', 'Numbers', 'Deuteronomy',
            'Joshua', 'Judges', 'Ruth', 'I Samuel', 'II Samuel', 'I Kings',
            'II Kings', 'I Chronicles', 'II Chronicles', 'Ezra', 'Nehemiah',
            'Esther', 'Job', 'Psalms', 'Proverbs', 'Ecclesiastes',
            'Song of Solomon', 'Isaiah', 'Jeremiah', 'Lamentations',
            'Ezekiel', 'Daniel', 'Hosea', 'Joel', 'Amos', 'Obadiah', 'Jonah',
            'Micah', 'Nahum', 'Habakkuk', 'Zephaniah', 'Haggai', 'Zechariah',
            'Malachi', 'Matthew', 'Mark', 'Luke', 'John', 'Acts', 'Romans',
            'I Corinthians', 'II Corinthians', 'Galatians', 'Ephesians',
            'Philippians', 'Colossians', 'I Thessalonians',
            'II Thessalonians', 'I Timothy', 'II Timothy', 'Titus',
            'Philemon', 'Hebrews', 'James', 'I Peter', 'II Peter', 'I John',
            'II John', 'III John', 'Jude', 'Revelation']

        # Set up for Genesis 1:1
        self.nchapters: list[str] = []
        for _ in range(1, 51):
            self.nchapters.append(str(_))
        self.nverses: list[str] = []
        for _ in range(1, 32):
            self.nverses.append(str(_))

        # noa: int = len(argv)
        self.fontsize: int = 14
        # self.winwidth: int = width6  # Initial width of Abib Bible.
        # self.winheight: int = height6  # Initial height of Abib Bible.
        """
        if noa > 1:
            try:
                self.fontsize = int(argv[1])
                self.winwidth = int(argv[2])
                self.winheight = int(argv[3])
            except ValueError:
                pass
        """

        # Search and runtime state
        self.occurring: int = 0
        self.occurrence: int = 0
        self.occur: list[Any] = []
        self.occurs: list[int] = []
        self.count: list[int] = []
        self.key: str = ' '
        self.keym: str = ''
        self.message: str = ''
        self.store: str = ' '
        self.gent: Iterator[tuple[int, int, int]] | None = None
        self.no_f3_yet: int = 0
        self.yend: int = 0
        self.finding: int = 0
        self.verse: int = 0
        self.PCE_text: str | list[str] = []
        self.otherFileFlag: bool = True
        self.y: int = 0  # type: ignore[assignment]  # Intentional legacy search state shadows QWidget.y().

        self.init_ui()

    @property
    def last_context_position(self) -> int:
        """The last general context position used by features like Commentary."""
        return self._last_context_position

    # --- Lazy services ---
    @property
    def audio(self):
        """Audio service, created on first use."""
        if self._audio is None:
            try:
                from abib.services.audio import AudioService
                self._audio = AudioService()
            except (ImportError, RuntimeError, OSError):
                # Keep this attribute as None on failure and re-raise to surface the issue
                self._audio = None
                raise
        return self._audio

    @property
    def printing(self):
        """Printing service, created on first use."""
        if self._printing is None:
            try:
                from abib.services.printing import PrintingService
                self._printing = PrintingService()
            except (ImportError, RuntimeError):
                self._printing = None
                raise
        return self._printing

    @property
    def reading_plans(self):
        """Spurgeon Morning/Evening reading plans service, created on first use."""
        if self._reading_plans is None:
            try:
                from abib.domain.reading_plans import ReadingPlans
                self._reading_plans = ReadingPlans()
            except (ImportError, FileNotFoundError, KeyError, OSError):
                self._reading_plans = None
                raise
        return self._reading_plans

    def init_ui(self) -> None:
        """Initialise Mainwindow GUI."""
        from abib.ui.highlighter import SyntaxHighlighter  # deferred import

        fixedfont: QFont = QFont("Cascadia Mono", self.fontsize, QFont.Weight.Medium)
        self.textEditor.setFont(fixedfont)
        self.textEditor.setReadOnly(True)
        self.textEditor.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.textEditor.customContextMenuRequested.connect(self._show_bible_context_menu)
        try:
            self.textEditor.viewport().installEventFilter(self)
        except (RuntimeError, AttributeError):
            logger.debug("Could not install event filter on text editor viewport", exc_info=True)

        self._setup_input_fields()
        self._setup_comboboxes()

        self.hiLita = SyntaxHighlighter(self.textEditor.document())

        grid: QGridLayout = QGridLayout()
        grid.setSpacing(2)
        self.setLayout(grid)

        for _col in range(5):
            grid.setColumnStretch(_col, 1)

        grid.addWidget(self.textEditor, 0, 0, 1, 5)
        self.textEditor.setFocusPolicy(Qt.FocusPolicy.StrongFocus)

        self._layout_widgets(grid)
        self._setup_other_works(grid)

        container: QWidget = QWidget()
        container.setLayout(grid)
        self.setCentralWidget(container)
        self._setup_search_results_panel()
        self.display_verse_input.setFocus()

        self.statusBar = QStatusBar()
        self.setStatusBar(self.statusBar)

        # Build menus, toolbars, and actions via the centralised helper
        from abib.ui.actions import setup_menus_and_toolbars  # local import (deferred)
        self.actions_bundle = setup_menus_and_toolbars(self)

        self.secondary_window = None
        self.set_theme(self.settings)

    def _setup_search_results_panel(self) -> None:
        """Delegate to the Search Results window manager."""

        self.results_manager.setup_search_results_panel()

    def _search_results_width(self) -> int:
        """Delegate to the Search Results window manager."""

        return self.results_manager.search_results_width()

    def _release_main_width_limit(self) -> None:
        """Delegate to the Search Results window manager."""

        self.results_manager.release_main_width_limit()

    def _position_search_results_window(self) -> None:
        """Delegate to the Search Results window manager."""

        self.results_manager.position_search_results_window()

    def update_search_results_panel(self) -> None:
        """Delegate to the Search Results window manager."""

        self.results_manager.update_search_results_panel()

    def _sync_search_state_for_result(self, current_position: int) -> None:
        """Make the current search state match a clicked result verse."""
        try:
            verse_index = self.occurs.index(current_position)
        except ValueError:
            return

        self.verse = verse_index
        if self.dlg is not None and self.dlg.checks[0] in (3, 4):
            self.finding = 0
            self.occurrence = verse_index + 1
        else:
            self.finding = 0
            self.occurrence = 0
            for prior_spans in self.occur[:verse_index]:
                self.occurrence += len(prior_spans)
            if verse_index < len(self.occur) and self.occur[verse_index]:
                self.occurrence += 1

        if verse_index < len(self.occur) and self.occur[verse_index]:
            self.occur[verse_index].sort(key=lambda _x: _x[0])
            self.y = self.occur[verse_index][0][0]
            self.yend = self.occur[verse_index][0][1]

    def on_search_result_activated(self, current_position: int) -> None:
        """Jump to the clicked search result."""
        current_line = self.get_line_number()
        if current_line != current_position:
            forward.clear()
            history.back_push(self, current_line)

        dock = getattr(self, "search_results_window", None)
        result = dock.result_for_position(current_position) if dock is not None else None
        tagged_ranges = getattr(result, "tagged_ranges", None)
        if tagged_ranges is not None:
            self.display_verse_from_history(current_position)
            self._apply_tagged_highlights(current_position, tagged_ranges)
            return

        self._sync_search_state_for_result(current_position)
        self.display_verse_from_history(current_position)

    def open_concordance(self) -> None:
        """Open the Bible concordance window, creating it on first use."""
        if self.concordance_service is None:
            from abib.services.concordance_service import ConcordanceService
            self.concordance_service = ConcordanceService(KJV, Amap, sh.Info, self.nwin, sh.onechapterbooks)

        if self.concordance_window is None:
            from abib.ui.concordance_window import ConcordanceWindow
            self.concordance_window = ConcordanceWindow(
                self.concordance_service,
                self,
                settings_service=getattr(self, "settings_service", None),
            )
            self.concordance_window.referenceActivated.connect(self._on_concordance_reference_activated)

        self.concordance_window.bring_to_front()

    def _get_bookmark_store(self):
        from abib.services.bookmarks import BookmarkStore

        store = getattr(self, "bookmark_store", None)
        if store is None:
            store = BookmarkStore(Path(sh.user_settings_dir) / "bookmarks.json")
            self.bookmark_store = store
        return store

    def _get_verse_list_store(self):
        from abib.services.verse_lists import VerseListStore

        store = getattr(self, "verse_list_store", None)
        if store is None:
            store = VerseListStore()
            self.verse_list_store = store
        return store

    def _remember_current_verse_list(self, name: str) -> None:
        settings_service = getattr(self, "settings_service", None)
        if settings_service is None:
            return
        try:
            settings = dict(settings_service.settings)
            settings["current_verse_list"] = name
            settings_service.save(settings)
        except (AttributeError, OSError, RuntimeError, TypeError, ValueError):
            logger.debug("Could not remember current verse list", exc_info=True)

    def add_current_verse_to_list(self, position: int | None = None) -> None:
        """Add the selected Bible verses or current verse to the active list."""
        from abib.services.verse_copy import format_reference_range
        from abib.services.verse_list_text import VerseRange

        cursor = self.textEditor.textCursor()
        if cursor.hasSelection():
            copied = MainWindow._selected_verse_text(self)
            if not copied:
                self.statusBar.showMessage("No Bible verses selected to add.")
                return
            verse_range = VerseRange(copied[0][0], copied[-1][0])
        else:
            current_position = MainWindow._cursor_verse_position(self) if position is None else int(position)
            current_position = max(0, min(current_position, sh.LAST_VERSE_IN_BIBLE))
            verse_range = VerseRange(current_position, current_position)

        try:
            store = MainWindow._get_verse_list_store(self)
            names = store.names()
            if not names:
                store.create("My Verses")
                names = store.names()
            settings_service = getattr(self, "settings_service", None)
            settings = getattr(settings_service, "settings", {})
            saved_name = settings.get("current_verse_list", "") if isinstance(settings, dict) else ""
            current_name = next(
                (name for name in names if isinstance(saved_name, str) and name.casefold() == saved_name.casefold()),
                names[0],
            )
            added = store.add(current_name, (verse_range,))
        except (OSError, TypeError, ValueError) as error:
            logger.exception("Could not add verse range to a verse list")
            QMessageBox.warning(self, "Verse Lists", f"The verse could not be added: {error}")
            return

        MainWindow._remember_current_verse_list(self, current_name)
        verse_lists_window = getattr(self, "verse_lists_window", None)
        if verse_lists_window is not None:
            verse_lists_window.refresh(current_name)
        try:
            reference = format_reference_range(
                verse_range.start, verse_range.end, sh.Info, sh.onechapterbooks
            )
        except (IndexError, TypeError, ValueError):
            reference = f"Verse {verse_range.start + 1}"
        if added:
            self.statusBar.showMessage(f"Added {reference} to {current_name}.")
        else:
            self.statusBar.showMessage(f"{reference} is already in {current_name}.")

    def open_verse_lists(self) -> None:
        """Show the named verse lists window."""
        from abib.ui.search_results import result_verse_text
        from abib.ui.verse_lists_window import VerseListsWindow

        window = getattr(self, "verse_lists_window", None)
        if window is None:
            window = VerseListsWindow(
                MainWindow._get_verse_list_store(self),
                lambda position: result_verse_text(position, KJV, Amap),
                self,
                settings_service=getattr(self, "settings_service", None),
            )
            window.verseActivated.connect(self._on_verse_list_activated)
            self.verse_lists_window = window
        else:
            window.refresh()

        try:
            window.apply_theme(self.theme.state.is_dark_mode)
            self.theme.apply_widget(window)
        except (RuntimeError, AttributeError):
            logger.debug("Could not apply theme to Verse Lists window", exc_info=True)
        window.show()
        window.raise_()
        window.activateWindow()

    def _on_verse_list_activated(self, position: int) -> None:
        """Navigate to a verse-list entry and record it in Back/Forward history."""
        MainWindow._on_bookmark_activated(self, position)

    def bookmark_current_verse(self) -> None:
        """Add or edit a bookmark and note for the verse under the cursor."""
        from abib.services.verse_copy import format_reference_range

        cursor = self.textEditor.textCursor()
        block = cursor.block()
        line_number = int(block.blockNumber())
        position = Amap_rev.get(line_number)
        if (
            position is None
            or not 0 <= line_number < len(KJV)
            or block.text() != str(KJV[line_number]).rstrip("\r\n")
        ):
            position = int(self.get_line_number())
        position = max(0, min(int(position), sh.LAST_VERSE_IN_BIBLE))

        try:
            reference = format_reference_range(position, position, sh.Info, sh.onechapterbooks)
        except (IndexError, TypeError, ValueError):
            reference = f"Verse {position + 1}"

        store = self._get_bookmark_store()
        existing = store.get(position)
        note, accepted = QInputDialog.getMultiLineText(
            self,
            "Bookmark Verse",
            f"Note for {reference}:",
            existing.note if existing is not None else "",
        )
        if not accepted:
            return

        try:
            store.set(position, note)
        except (OSError, TypeError, ValueError):
            logger.exception("Could not save bookmark for %s", reference)
            QMessageBox.warning(self, "Bookmarks", "The bookmark could not be saved.")
            return

        bookmarks_window = getattr(self, "bookmarks_window", None)
        if bookmarks_window is not None:
            bookmarks_window.refresh(position)
        self.statusBar.showMessage(f"Bookmark saved for {reference}.")

    def open_bookmarks(self) -> None:
        """Show the bookmarks and notes window."""
        from abib.ui.bookmarks_window import BookmarksWindow

        if getattr(self, "bookmarks_window", None) is None:
            self.bookmarks_window = BookmarksWindow(
                self._get_bookmark_store(),
                self,
                settings_service=getattr(self, "settings_service", None),
            )
            self.bookmarks_window.bookmarkActivated.connect(self._on_bookmark_activated)
        else:
            self.bookmarks_window.refresh()

        self.bookmarks_window.show()
        self.bookmarks_window.raise_()
        self.bookmarks_window.activateWindow()

    def _on_bookmark_activated(self, position: int) -> None:
        """Navigate to a selected bookmark and add the current verse to history."""
        current_position = self.get_line_number()
        if current_position != position:
            forward.clear()
            history.back_push(self, current_position)
        self.display_verse_from_history(position)

    def _cursor_verse_position(self) -> int:
        """Return the Bible verse under the cursor, falling back to the current line."""
        cursor = self.textEditor.textCursor()
        block = cursor.block()
        line_number = int(block.blockNumber())
        position = Amap_rev.get(line_number)
        if (
            position is None
            or not 0 <= line_number < len(KJV)
            or block.text() != str(KJV[line_number]).rstrip("\r\n")
        ):
            position = int(self.get_line_number())
        return max(0, min(int(position), sh.LAST_VERSE_IN_BIBLE))

    def _verse_position_at_cursor(self, cursor: QTextCursor) -> int:
        """Resolve the verse at an explicit editor cursor, falling back to the caret."""
        block = cursor.block()
        line_number = int(block.blockNumber())
        position = Amap_rev.get(line_number)
        if (
            position is None
            or not 0 <= line_number < len(KJV)
            or block.text() != str(KJV[line_number]).rstrip("\r\n")
        ):
            return MainWindow._cursor_verse_position(self)
        return max(0, min(int(position), sh.LAST_VERSE_IN_BIBLE))

    def _show_bible_context_menu(self, position: QPoint) -> None:
        """Extend Qt's standard Bible editor menu with an add-to-list command."""
        menu = self.textEditor.createStandardContextMenu()
        menu.addSeparator()
        add_action = menu.addAction("Add to Verse List")
        viewport_position = self.textEditor.viewport().mapFrom(self.textEditor, position)
        clicked_cursor = self.textEditor.cursorForPosition(viewport_position)
        clicked_position = self._verse_position_at_cursor(clicked_cursor)
        add_action.triggered.connect(
            lambda _checked=False, clicked=clicked_position: self.add_current_verse_to_list(clicked)
        )
        menu.exec(self.textEditor.mapToGlobal(position))

    def open_cross_references(self) -> None:
        """Show the OpenBible.info cross-references for the current verse."""
        from abib.services.cross_references import CrossReferenceService
        from abib.services.verse_copy import format_reference_range
        from abib.ui.cross_references_window import CrossReferencesWindow
        from abib.ui.search_results import result_verse_text

        service = getattr(self, "cross_reference_service", None)
        if service is None:
            service = CrossReferenceService()
            self.cross_reference_service = service
        if not service.is_available():
            answer = QMessageBox.question(
                self,
                "Cross References",
                "The cross-reference data has not been downloaded yet.\n\n"
                "Tick \"Cross References (OpenBible.info)\" in Update Other Works to "
                "download it.\n\nOpen Update Other Works now?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.Yes,
            )
            if answer == QMessageBox.StandardButton.Yes:
                self.update_other_works()
            return

        try:
            position = MainWindow._cursor_verse_position(self)
        except (AttributeError, IndexError, RuntimeError, TypeError, ValueError):
            logger.debug("Could not determine the current verse for cross-references", exc_info=True)
            self.statusBar.showMessage("Could not determine the current Bible verse.")
            return

        window = getattr(self, "cross_references_window", None)
        if window is None:
            window = CrossReferencesWindow(
                service,
                lambda verse: result_verse_text(verse, KJV, Amap),
                lambda start, end: format_reference_range(start, end, sh.Info, sh.onechapterbooks),
                self,
                settings_service=getattr(self, "settings_service", None),
            )
            window.referenceActivated.connect(self._on_cross_reference_activated)
            self.cross_references_window = window

        window.set_position(position)
        try:
            window.apply_theme(self.theme.state.is_dark_mode)
            self.theme.apply_widget(window)
        except (RuntimeError, AttributeError):
            logger.debug("Could not apply theme to Cross References window", exc_info=True)
        window.show()
        window.raise_()
        window.activateWindow()

    def _on_cross_reference_activated(self, position: int) -> None:
        """Open a chosen cross-reference in the main window, recording history."""
        MainWindow._on_bookmark_activated(self, position)

    def _sync_concordance_state_for_result(self, current_position: int, term: str) -> None:
        """Sync search and highlight state for a concordance occurrence."""
        clean_term = term.strip() if isinstance(term, str) else ""
        if not clean_term:
            return

        try:
            search_data = search_service.get_search_data()
        except RuntimeError:
            return

        matches: list[tuple[int, int]] = []
        if 0 <= current_position < len(search_data.Rlsp):
            text = search_data.Rlsp[current_position]
            if " " in clean_term:
                parts = [re.escape(part) for part in clean_term.lower().split() if part]
                pattern = re.compile(r"\b" + r"\s+".join(parts) + r"\b")
            else:
                pattern = re.compile(fcs.create_pattern(re.escape(clean_term.lower())))
            matches = [(m.start(), m.end()) for m in pattern.finditer(text)]
            if not matches and " " not in clean_term:
                pattern_fallback = re.compile(rf"\b{re.escape(clean_term.lower())}\b")
                matches = [(m.start(), m.end()) for m in pattern_fallback.finditer(text)]

        if not matches:
            return

        self.key = clean_term
        self.keym = clean_term
        self.store = clean_term
        self.occurs = [current_position]
        self.occur = [matches]
        self.verse = 0
        self.finding = 0
        self.occurrence = 1
        self.occurring = len(matches)
        self.y = matches[0][0]  # pyright: ignore[reportIncompatibleMethodOverride]
        self.yend = matches[0][1]

        if self.dlg is None:
            from types import SimpleNamespace
            self.dlg = SimpleNamespace(checks=[3 if len(matches) > 1 else 2, 0, 5])
        else:
            self.dlg.checks[0] = 3 if len(matches) > 1 else 2
            self.dlg.checks[1] = 0
            if len(self.dlg.checks) > 2 and self.dlg.checks[2] == 6:
                self.dlg.checks[2] = 5

    def _on_concordance_reference_activated(self, current_position: int, term: str = "") -> None:
        """Jump to the clicked concordance reference."""
        current_line = self.get_line_number()
        if current_line != current_position:
            forward.clear()
            history.back_push(self, current_line)
        sync_method = getattr(self, "_sync_concordance_state_for_result", None)
        if sync_method is not None:
            sync_method(current_position, term)
        self.display_verse_from_history(current_position)

    def open_other_works_references(self) -> None:
        """Open the Other Works scripture-reference index browser."""
        from abib.services.commentary_lookup import CommentaryLookup
        from abib.services.other_works_reference_index import OtherWorksReferenceIndex
        from abib.ui.other_works_references_window import OtherWorksReferencesWindow

        self.other_works_reference_index = OtherWorksReferenceIndex(self.other_works_map)
        self.other_works_commentary_lookup = CommentaryLookup(
            self.other_works_map,
            Path(sh.str_cwd) / "gill.cmt.sqlite",
        )

        if self.other_works_references_window is None:
            parent = self if isinstance(self, QWidget) else None
            self.other_works_references_window = OtherWorksReferencesWindow(
                self.other_works_reference_index,
                parent,
                settings_service=getattr(self, "settings_service", None),
                commentary=self.other_works_commentary_lookup,
            )
            self.other_works_references_window.occurrenceActivated.connect(self._on_other_work_reference_activated)
            self.other_works_references_window.commentaryActivated.connect(self._on_commentary_reference_activated)
        else:
            self.other_works_references_window._service = self.other_works_reference_index
            self.other_works_references_window._commentary_service = self.other_works_commentary_lookup
            self.other_works_references_window.clear_search()

        self.other_works_references_window.show()
        self.other_works_references_window.raise_()
        self.other_works_references_window.activateWindow()

    def study_current_verse(self) -> None:
        """Show commentaries and Other Works references for the current verse."""
        from abib.core import scripture

        try:
            cursor = self.textEditor.textCursor()
            block = cursor.block()
            line_number = int(block.blockNumber())
            position = Amap_rev.get(line_number)
            if (
                position is None
                or not 0 <= line_number < len(KJV)
                or block.text() != str(KJV[line_number]).rstrip("\r\n")
            ):
                position = int(self.get_line_number())
            position = max(0, min(int(position), sh.LAST_VERSE_IN_BIBLE))
            entry = sh.Info[position]
            book_number, chapter, verse = (int(entry[0]) + 1, int(entry[1]) + 1, int(entry[2]) + 1)
            book_name = scripture.CANONICAL_BOOKS.get(book_number)
        except (AttributeError, IndexError, RuntimeError, TypeError, ValueError):
            logger.debug("Could not determine the current Bible reference", exc_info=True)
            self.statusBar.showMessage("Could not determine the current Bible verse.")
            return

        if book_name is None:
            self.statusBar.showMessage("Could not determine the current Bible verse.")
            return

        reference = f"{book_name} {chapter}:{verse}"
        self.open_other_works_references()
        self.other_works_references_window.set_reference(reference)
        self.statusBar.showMessage(f"Study results for {reference}.")

    def _on_other_work_reference_activated(self, work_path: str, abs_start: int, length: int) -> None:
        """Open an indexed Other Work occurrence and jump to its character range."""
        self.open_text_file_in_window(work_path)
        try:
            reader: Any = getattr(self, "text_edit_window", None)
            if reader is not None:
                if getattr(reader, "_is_loading_file", False):
                    reader._pending_reference_offset = (int(abs_start), int(length))
                    reader._pending_jump_char = int(abs_start)
                reader.jump_to_reference_offset(abs_start, length)
        except (AttributeError, RuntimeError, TypeError, ValueError):
            logger.debug("Failed to jump to Other Works reference offset", exc_info=True)

    def _on_commentary_reference_activated(self, book: int, chapter: int, verse: int) -> None:
        """Open Gill commentary at the selected reference."""
        db_path = Path(sh.str_cwd) / "gill.cmt.sqlite"
        if not db_path.is_file():
            try:
                QMessageBox.warning(self, "Commentary", f"Database not found:\n{db_path}")
            except (RuntimeError, TypeError):
                logger.debug("Could not show commentary database-not-found warning", exc_info=True)
            return
        MainWindow._show_gill_reference(self, db_path, book, chapter, verse)

    def open_mhcc_for_current_verse(self) -> None:
        """Open Matthew Henry's commentary at the passage for the current verse."""
        from abib.core import scripture
        from abib.services.mhcc_index import MhccIndex

        try:
            current_position = int(self.get_line_number())
        except (RuntimeError, AttributeError, TypeError, ValueError):
            try:
                current_position = int(self._last_bible_position)
            except (AttributeError, TypeError, ValueError):
                current_position = 0
        current_position = max(0, min(current_position, sh.LAST_VERSE_IN_BIBLE))

        try:
            entry = sh.Info[current_position]
            book_number, chapter, verse = (int(entry[0]) + 1, int(entry[1]) + 1, int(entry[2]) + 1)
        except (IndexError, TypeError, ValueError):
            try:
                book_number, chapter, verse = self.nav.get_current_bcv()
            except (AttributeError, RuntimeError, TypeError, ValueError):
                logger.debug("Could not determine the current Bible reference for MHCC", exc_info=True)
                QMessageBox.warning(self, "Matthew Henry", "Could not determine the current Bible verse.")
                return

        work_path: str | None = None
        for stem, candidate in getattr(self, "other_works_map", {}).items():
            if stem.casefold() == "mhcc" and Path(candidate).is_file():
                work_path = candidate
                break
        if work_path is None:
            for directory in sh.other_works_dirs():
                candidate_path = directory / "MHCC.txt"
                if candidate_path.is_file():
                    work_path = str(candidate_path)
                    break
        if work_path is None:
            QMessageBox.warning(
                self,
                "Matthew Henry",
                "MHCC.txt is not available. Download it from Study → Update Other Works…",
            )
            return

        try:
            passage = MhccIndex(work_path).lookup(book_number, chapter, verse)
        except (OSError, UnicodeError, ValueError):
            logger.warning("Could not index MHCC text at %s", work_path, exc_info=True)
            QMessageBox.warning(self, "Matthew Henry", "Could not read the MHCC text file.")
            return
        if passage is None:
            book_name = scripture.CANONICAL_BOOKS.get(book_number, str(book_number))
            QMessageBox.warning(
                self,
                "Matthew Henry",
                f"No MHCC passage was found for {book_name} {chapter}:{verse}.",
            )
            return

        self._on_other_work_reference_activated(work_path, passage.start, passage.length)
        book_name = scripture.CANONICAL_BOOKS.get(book_number, str(book_number))
        self.statusBar.showMessage(f"Matthew Henry on {book_name} {chapter}:{verse} — {passage.label}")

    def _selected_verse_text(self) -> list[tuple[int, str]]:
        """Return verse positions and selected text for the current editor range."""
        from abib.services.verse_copy import clean_verse_text

        cursor = self.textEditor.textCursor()
        has_selection = cursor.hasSelection()
        selection_start = int(cursor.selectionStart())
        selection_end = int(cursor.selectionEnd())
        document = self.textEditor.document()
        block = document.findBlock(selection_start) if has_selection else cursor.block()
        copied: list[tuple[int, str]] = []

        while block.isValid():
            block_position = int(block.position())
            if has_selection and block_position >= selection_end:
                break

            line_number = int(block.blockNumber())
            verse_position = Amap_rev.get(line_number)
            if verse_position is not None and 0 <= line_number < len(KJV):
                block_text = block.text()
                if block_text == str(KJV[line_number]).rstrip("\r\n"):
                    if has_selection:
                        start_in_block = max(0, selection_start - block_position)
                        end_in_block = min(len(block_text), selection_end - block_position)
                        selected_text = block_text[start_in_block:end_in_block]
                        strip_verse_number = start_in_block == 0
                    else:
                        selected_text = block_text
                        strip_verse_number = True

                    verse_text = clean_verse_text(
                        selected_text,
                        strip_verse_number=strip_verse_number,
                    )
                    if verse_text:
                        copied.append((int(verse_position), verse_text))

            if not has_selection:
                break
            block = block.next()

        return copied

    def copy_verse_with_reference(self) -> None:
        """Copy the current verse or selected Bible text with its reference."""
        from abib.services.verse_copy import format_citation, format_reference_range

        copied = MainWindow._selected_verse_text(self)
        if not copied:
            self.statusBar.showMessage("No Bible verse text to copy.")
            return

        try:
            reference = format_reference_range(
                copied[0][0], copied[-1][0], sh.Info, sh.onechapterbooks
            )
        except (IndexError, TypeError, ValueError):
            self.statusBar.showMessage("Could not determine the selected Bible reference.")
            return

        citation = format_citation(" ".join(text for _, text in copied), reference)
        QApplication.clipboard().setText(citation)
        self.statusBar.showMessage(f"Copied {reference} to the clipboard.")

    def open_other_works_text_search(self) -> None:
        """Open the Other Works text-search browser."""
        from abib.services.other_works_text_search import OtherWorksTextSearchService
        from abib.ui.other_works_text_search_window import OtherWorksTextSearchWindow

        self.other_works_text_search_service = OtherWorksTextSearchService(self.other_works_map)

        if self.other_works_text_search_window is None:
            parent = self if isinstance(self, QWidget) else None
            self.other_works_text_search_window = OtherWorksTextSearchWindow(
                self.other_works_text_search_service,
                parent,
                settings_service=getattr(self, "settings_service", None),
            )
            self.other_works_text_search_window.occurrenceActivated.connect(self._on_other_work_text_search_activated)
        else:
            self.other_works_text_search_window._service = self.other_works_text_search_service
            self.other_works_text_search_window.clear_search()

        self.other_works_text_search_window.show()
        self.other_works_text_search_window.raise_()
        self.other_works_text_search_window.activateWindow()

    def _on_other_work_text_search_activated(self, work_path: str, abs_start: int, length: int) -> None:
        """Open an Other Works text-search occurrence and jump to its character range."""
        MainWindow._on_other_work_reference_activated(self, work_path, abs_start, length)

    def _setup_input_fields(self) -> None:
        self.display_verse_input = QLineEdit()
        self.display_verse_input.setToolTip("F2, Enter or OK to search for a verse.")
        self.display_verse_input.setStyleSheet("QLineEdit { background-color: #e6f4e6; color: #000000; }")
        self.display_verse_input.setGeometry(QRect(50, 50, 200, 25))
        self.display_verse_input.installEventFilter(self)
        self.command_history = []
        self.history_index = -1

    @staticmethod
    def _align_combo_text(combo: QComboBox, left: int = 4) -> None:
        """Option 2: align the start of a combo's text via its line edit.

        Non-editable combo boxes do not expose a line edit, so we make the
        combo editable-but-read-only to get one, then set its text margins
        so the displayed text starts at the same x-position as button text.
        """
        try:
            combo.setEditable(True)
            line_edit = combo.lineEdit()
            if line_edit is not None:
                line_edit.setReadOnly(True)
                line_edit.setFocusPolicy(Qt.FocusPolicy.NoFocus)
                line_edit.setTextMargins(left, 0, 0, 0)
                # Keep the read-only line edit visually consistent with the combo.
                line_edit.setStyleSheet("QLineEdit { border: none; background: transparent; }")
        except (RuntimeError, AttributeError, TypeError):
            logger.debug("Could not align combo text via line edit", exc_info=True)

    def _setup_comboboxes(self) -> None:
        # Pale green shade to visually group the Book/Chapter/Verse selectors.
        combo_style = "QComboBox { background-color: #e6f4e6; color: #000000; padding-left: 6px; }"

        self.comboBox_1 = QComboBox()
        self.comboBox_1.addItems(self.nwin)
        self.comboBox_1.setCurrentIndex(0)
        self.comboBox_1.setStyleSheet(combo_style)
        self._align_combo_text(self.comboBox_1)
        self.comboBox_1.activated.connect(self.goto_book)

        self.comboBox_2 = QComboBox()
        self.comboBox_2.addItems(self.nchapters)
        self.comboBox_2.setCurrentIndex(0)
        self.comboBox_2.setStyleSheet(combo_style)
        self._align_combo_text(self.comboBox_2)
        self.comboBox_2.activated.connect(self.goto_chapter)

        self.comboBox_3 = QComboBox()
        self.comboBox_3.addItems(self.nverses)
        self.comboBox_3.setCurrentIndex(0)
        self.comboBox_3.setStyleSheet(combo_style)
        self._align_combo_text(self.comboBox_3)
        self.comboBox_3.activated.connect(self.goto_verse)

    def _layout_widgets(self, grid: QGridLayout) -> None:
        # Row 1: Books (cols 0-1), Chapters (col 2), Verses (col 3), Fullscreen (col 4)
        grid.addWidget(self.comboBox_1, 1, 0, 1, 2)
        self.comboBox_1.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        grid.addWidget(self.comboBox_2, 1, 2)
        self.comboBox_2.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        grid.addWidget(self.comboBox_3, 1, 3)
        self.comboBox_3.setFocusPolicy(Qt.FocusPolicy.NoFocus)

        # Row 2: Input (cols 0-1), OK (col 2), Theme (col 3), Devotional (col 4)
        grid.addWidget(self.display_verse_input, 2, 0, 1, 2)
        self.display_verse_input.setFocusPolicy(Qt.FocusPolicy.StrongFocus)

        self.okButton = QPushButton("OK")
        self.okButton.setStyleSheet("QPushButton { text-align: left; padding-left: 6px; background-color: #e6f4e6; color: #000000; }")
        self.okButton.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.okButton.setToolTip("Enter")
        self.display_verse_input.returnPressed.connect(self.goto_line)
        self.okButton.clicked.connect(self.goto_line)
        grid.addWidget(self.okButton, 2, 2)

        self.buttonTheme = QPushButton("Light/Dark")
        self.buttonTheme.setStyleSheet("QPushButton { text-align: left; padding-left: 6px; }")
        self.buttonTheme.clicked.connect(self.toggle_dark_mode)
        self.buttonTheme.setToolTip("Toggle Light/Dark theme")
        self.buttonTheme.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        grid.addWidget(self.buttonTheme, 2, 3)

        # Row 3: Find (col 0), Find Next (col 1), Back (col 2), Forward (col 3), Commentary (col 4)
        self.buttonf3 = QPushButton("Find", self)
        self.buttonf3.setStyleSheet("QPushButton { text-align: left; padding-left: 6px; background-color: #ffe6cc; color: #000000; }")
        self.buttonf3.clicked.connect(self.search_current_word)
        self.buttonf3.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.buttonf3.setToolTip("F3")
        grid.addWidget(self.buttonf3, 3, 0)

        self.buttonf4 = QPushButton("Find Next")
        self.buttonf4.setStyleSheet("QPushButton { text-align: left; padding-left: 6px; background-color: #ffe6cc; color: #000000; }")
        self.buttonf4.clicked.connect(self.repeat_find_forward)
        self.buttonf4.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.buttonf4.setToolTip("F4")
        grid.addWidget(self.buttonf4, 3, 1)

        self.buttonf5 = QPushButton("Back")
        self.buttonf5.setStyleSheet("QPushButton { text-align: left; padding-left: 6px; background-color: #b6d7b0; color: #000000; }")
        self.buttonf5.clicked.connect(self.history_back)
        self.buttonf5.setToolTip("F5")
        self.buttonf5.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        grid.addWidget(self.buttonf5, 3, 2)

        self.buttonf6 = QPushButton("Forward")
        self.buttonf6.setStyleSheet("QPushButton { text-align: left; padding-left: 6px; background-color: #b6d7b0; color: #000000; }")
        self.buttonf6.clicked.connect(self.history_forward)
        self.buttonf6.setToolTip("F6")
        self.buttonf6.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        grid.addWidget(self.buttonf6, 3, 3)

        # Row 4: Book- (col 0), Book+ (col 1), Chapter- (col 2), Chapter+ (col 3), Matthew Henry (col 4)
        self.buttonf7 = QPushButton("Book-")
        self.buttonf7.setStyleSheet("QPushButton { text-align: left; padding-left: 6px; background-color: #ffffcc; color: #000000; }")
        self.buttonf7.clicked.connect(self.earlier_book)
        self.buttonf7.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.buttonf7.setToolTip("F7")
        grid.addWidget(self.buttonf7, 4, 0)

        self.buttonf8 = QPushButton("Book+")
        self.buttonf8.setStyleSheet("QPushButton { text-align: left; padding-left: 6px; background-color: #ffffcc; color: #000000; }")
        self.buttonf8.clicked.connect(self.later_book)
        self.buttonf8.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.buttonf8.setToolTip("F8")
        grid.addWidget(self.buttonf8, 4, 1)

        self.buttonf10 = QPushButton("Chapter-")
        self.buttonf10.setStyleSheet("QPushButton { text-align: left; padding-left: 6px; background-color: #ffffcc; color: #000000; }")
        self.buttonf10.clicked.connect(self.earlier_chapter)
        self.buttonf10.setToolTip("F10")
        self.buttonf10.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        grid.addWidget(self.buttonf10, 4, 2)

        self.buttonf11 = QPushButton("Chapter+")
        self.buttonf11.setStyleSheet("QPushButton { text-align: left; padding-left: 6px; background-color: #ffffcc; color: #000000; }")
        self.buttonf11.clicked.connect(self.later_chapter)
        self.buttonf11.setToolTip("F11")
        self.buttonf11.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        grid.addWidget(self.buttonf11, 4, 3)

        # Specialized Buttons
        self.buttonf9 = QPushButton("Fullscreen")
        self.buttonf9.setStyleSheet("QPushButton { text-align: left; padding-left: 6px; }")
        self.buttonf9.clicked.connect(self.open_commentary_window_shortcut)
        self.buttonf9.setToolTip("F9")
        self.buttonf9.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        grid.addWidget(self.buttonf9, 1, 4)

        self.buttonf12 = QPushButton("Devotional")
        self.buttonf12.setStyleSheet("QPushButton { text-align: left; padding-left: 6px; }")
        self.buttonf12.clicked.connect(self.show_devotional)
        self.buttonf12.setToolTip("F12")
        self.buttonf12.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        grid.addWidget(self.buttonf12, 2, 4)

        self.buttonf13 = QPushButton("Gill's Commentary")
        self.buttonf13.setStyleSheet("QPushButton { text-align: left; padding-left: 6px; }")
        self.buttonf13.clicked.connect(self.open_commentary_window)
        self.buttonf13.setToolTip("Open Gill's Commentaries (Ctrl+Shift+G)")
        self.buttonf13.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        grid.addWidget(self.buttonf13, 3, 4)

        try:
            shortcut_cmt = QShortcut(QKeySequence("Ctrl+Shift+G"), self)
            shortcut_cmt.activated.connect(self.open_commentary_window)
        except (RuntimeError, TypeError, AttributeError):
            logger.debug("Could not create Ctrl+Shift+G commentary shortcut", exc_info=True)

        try:
            shortcut_copy_verse = QShortcut(QKeySequence("Ctrl+Shift+C"), self)
            shortcut_copy_verse.activated.connect(self.copy_verse_with_reference)
        except (RuntimeError, TypeError, AttributeError):
            logger.debug("Could not create Ctrl+Shift+C copy-verse shortcut", exc_info=True)

        try:
            shortcut_mhcc = QShortcut(QKeySequence("Ctrl+Shift+M"), self)
            shortcut_mhcc.activated.connect(self.open_mhcc_for_current_verse)
        except (RuntimeError, TypeError, AttributeError):
            logger.debug("Could not create Ctrl+Shift+M MHCC shortcut", exc_info=True)

        self.buttonf14 = QPushButton("Strong's Lookup")
        self.buttonf14.setStyleSheet("QPushButton { text-align: left; padding-left: 6px; }")
        self.buttonf14.clicked.connect(self.open_strongs_window)
        self.buttonf14.setToolTip("Open Strong's / original-language lookup (Ctrl+Shift+S)")
        self.buttonf14.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        grid.addWidget(self.buttonf14, 5, 4)

        try:
            shortcut_strongs = QShortcut(QKeySequence("Ctrl+Shift+S"), self)
            shortcut_strongs.activated.connect(self.open_strongs_window)
        except (RuntimeError, TypeError, AttributeError):
            logger.debug("Could not create Ctrl+Shift+S Strong's shortcut", exc_info=True)

        self.buttonf15 = QPushButton("Matthew Henry")
        self.buttonf15.setStyleSheet("QPushButton { text-align: left; padding-left: 6px; }")
        self.buttonf15.clicked.connect(self.open_mhcc_for_current_verse)
        self.buttonf15.setToolTip("Open Matthew Henry's Concise Commentary at the current verse (Ctrl+Shift+M)")
        self.buttonf15.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        grid.addWidget(self.buttonf15, 4, 4)

        try:
            self._normalize_control_heights()
        except (RuntimeError, AttributeError, TypeError):
            logger.debug("Could not normalise control heights", exc_info=True)

    def _setup_other_works(self, grid: QGridLayout) -> None:
        other_works_combo = QComboBox()
        other_works_combo.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        other_works_combo.setStyleSheet("QComboBox { background-color: #ffe6ee; color: #000000; padding-left: 6px; }")
        self._align_combo_text(other_works_combo)
        self.other_works_combo = other_works_combo

        last_work_btn = QPushButton("Open Work")
        last_work_btn.setStyleSheet("QPushButton { text-align: left; padding-left: 6px; background-color: #ffe6ee; color: #000000; }")
        last_work_btn.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        last_work_btn.setToolTip("Open the last read book (Ctrl+L)")
        last_work_btn.clicked.connect(self._select_last_other_work)
        self.last_work_btn = last_work_btn

        search_work_btn = QPushButton("Search Work")
        search_work_btn.setStyleSheet("QPushButton { text-align: left; padding-left: 6px; background-color: #ffe6ee; color: #000000; }")
        search_work_btn.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        search_work_btn.setToolTip("Search in the opened Other Works text (Ctrl+F)")
        search_work_btn.clicked.connect(self._open_reader_search)
        search_work_btn.setEnabled(False)
        self.search_work_btn = search_work_btn

        # Row 5: Other Works controls (cols 0-3) and Strong's Lookup (col 4)
        grid.addWidget(other_works_combo, 5, 0, 1, 2)
        grid.addWidget(last_work_btn, 5, 2)
        grid.addWidget(search_work_btn, 5, 3)

        # Set the sizing policy for all controls
        expanding_fixed = QSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        controls = [
            'comboBox_1', 'comboBox_2', 'comboBox_3', 'display_verse_input', 'okButton', 'buttonTheme',
            'buttonf3', 'buttonf4', 'buttonf5', 'buttonf6', 'buttonf7', 'buttonf8', 'buttonf9',
            'buttonf10', 'buttonf11', 'buttonf12', 'buttonf13', 'buttonf14', 'buttonf15', 'other_works_combo', 'last_work_btn', 'search_work_btn'
        ]
        for name in controls:
            wdg = getattr(self, name, None)
            if wdg:
                control: Any = wdg
                control.setSizePolicy(expanding_fixed)

        # Populate by merging the bundled and user Other Works directories.
        # Later directories (the writable per-user dir) win over earlier ones,
        # so a downloaded copy can override the bundled version (keyed on stem).
        mapping: dict[str, str] = {}
        for other_works_dir in sh.other_works_dirs():
            for p in sorted(other_works_dir.glob("*.txt")):
                if p.is_file():
                    mapping[p.stem] = str(p)
        self.other_works_map = mapping
        if self.other_works_map:
            self.refresh_other_works_combo()

            last_work = self.settings.get("last_other_work") if isinstance(self.settings, dict) else None
            if last_work and last_work in self.other_works_map:
                other_works_combo.setCurrentText(str(last_work or ""))
            elif "Pilgrims-Progress" in self.other_works_map:
                other_works_combo.setCurrentText("Pilgrims-Progress")

        other_works_combo.currentTextChanged.connect(self._open_other_work)
        def _on_activated(index: int) -> None:
            if self.other_works_combo:
                self._open_other_work(self.other_works_combo.itemText(index))

        other_works_combo.activated.connect(_on_activated)

        try:
            shortcut_last_work = QShortcut(QKeySequence("Ctrl+L"), self)
            shortcut_last_work.setContext(Qt.ShortcutContext.WindowShortcut)
            shortcut_last_work.activated.connect(self._select_last_other_work)
            self.shortcut_last_work = shortcut_last_work
        except (RuntimeError, AttributeError, TypeError):
            logger.debug("Could not create Ctrl+L last-work shortcut", exc_info=True)

        # self.update_title()
        self.show()

        # Placeholder for the AboutWindow (lazy-loaded)
        self.about_window = None

        self.apply_font_size()  # Set an initial font size from settings

    def refresh_other_works_combo(self) -> None:
        """Repopulate the Other Works combo with every available work.

        The user chooses which optional works to download (via the "Update
        Other Works…" dialog), so every present book - the bundled seed plus
        any downloaded titles - is listed; there is no separate per-book
        visibility toggle any more.
        """
        if not self.other_works_combo:
            return
        self.other_works_combo.blockSignals(True)
        try:
            self.other_works_combo.clear()
            allowed = sorted(self.other_works_map.keys())
            if allowed:
                self.other_works_combo.addItems(allowed)
        finally:
            self.other_works_combo.blockSignals(False)

    def on_content_sync_finished(self, summary: dict[str, Any]) -> None:
        """GUI-thread slot: delegate to the content-sync controller."""
        self.content_sync.on_content_sync_finished(summary)

    def update_other_works(self) -> None:
        """Menu action: delegate to the content-sync controller."""
        self.content_sync.update_other_works()

    def maybe_auto_sync_content(self) -> None:
        """Startup hook: delegate to the content-sync controller."""
        self.content_sync.maybe_auto_sync_content()

    def on_download_progress(self, done: int, total: int) -> None:
        """GUI-thread slot: delegate to the content-sync controller."""
        self.content_sync.on_download_progress(done, total)

    def on_download_finished(self, _summary: dict[str, Any]) -> None:
        """GUI-thread slot: delegate to the content-sync controller."""
        self.content_sync.on_download_finished(_summary)

    def eventFilter(self, source: QObject | None, event: QEvent) -> bool:
        """Custom event filter to handle key events on QLineEdit."""
        if source is None:
            return super().eventFilter(source, event)  # type: ignore[arg-type]
        watched: QObject = source

        if source == self.display_verse_input and event.type() == QEvent.Type.KeyPress and isinstance(event, QKeyEvent):
            if event.key() == Qt.Key.Key_Up:  # Handle Up Arrow
                if self.command_history and self.history_index > 0:
                    self.history_index -= 1
                    self.display_verse_input.setText(self.command_history[self.history_index])
                elif self.command_history and self.history_index == -1:
                    self.history_index = len(self.command_history) - 1
                    self.display_verse_input.setText(self.command_history[self.history_index])
                return True

            elif event.key() == Qt.Key.Key_Down:  # Handle Down Arrow
                if self.command_history and self.history_index < len(self.command_history) - 1:
                    self.history_index += 1
                    self.display_verse_input.setText(self.command_history[self.history_index])
                elif self.history_index == len(self.command_history) - 1:
                    self.history_index += 1
                    self.display_verse_input.clear()  # Clear input when navigating below the last command
                return True

            elif event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter):  # Handle Enter
                current_text = self.display_verse_input.text().strip()
                if current_text:
                    self.command_history.append(current_text)  # Add current text to history
                    self.history_index = -1  # Reset history index
                    self.goto_line()  # Trigger goto_line manually
                    self.display_verse_input.clear()  # Clear the input field after submission
                return True

        # Handle clicks inside the Bible text editor: when the user clicks
        # on any line, update the status bar to reflect the clicked verse.
        # Do not force any special scrolling; keep behaviour simple.
        # Use the module-level QMouseEvent imported at the top of this file.

        if (hasattr(self.textEditor, 'viewport') and
              source == self.textEditor.viewport() and
              event.type() == QEvent.Type.MouseButtonPress):
            # Only process mouse button presses
            try:
                if isinstance(event, QMouseEvent) and event.button() == Qt.MouseButton.LeftButton:
                    # Map click position to document block/line
                    try:
                        pos = event.position() if hasattr(event, 'position') else event.pos()
                    except (RuntimeError, AttributeError):
                        pos = None
                    if pos is None:
                        return super().eventFilter(watched, event)
                    try:
                        # event.position() (PySide6 6.11+) returns QPointF;
                        # cursorForPosition requires QPoint.
                        point = pos.toPoint() if isinstance(pos, QPointF) else pos
                        assert isinstance(point, QPoint)
                        cursor = self.textEditor.cursorForPosition(point)
                        block = cursor.block()
                        line_no = int(block.blockNumber())
                    except (RuntimeError, AttributeError, TypeError, ValueError, AssertionError):
                        return super().eventFilter(watched, event)

                    # Resolve the clicked line to the verse index (current_position)
                    # Prefer the nearest verse start at or before the clicked line.
                    current_position = None
                    try:
                        if line_no in Amap:
                            current_position = Amap_rev[line_no]
                        else:
                            # Search backward first for up to 12 lines, then forward
                            found = False
                            for delta in range(1, VERSE_LINE_SEARCH_RADIUS + 1):
                                ln_back = line_no - delta
                                if ln_back in Amap:
                                    current_position = Amap_rev[ln_back]
                                    found = True
                                    break
                                ln_fwd = line_no + delta
                                if ln_fwd in Amap:
                                    current_position = Amap_rev[ln_fwd]
                                    found = True
                                    break
                            if not found:
                                # Fallback: use existing top-of-screen detection
                                current_position = self.get_line_number()
                    except (RuntimeError, AttributeError, TypeError, ValueError):
                        current_position = self.get_line_number()

                    # Do not force-scroll the view; keep the current scroll position.

                    # Update the status bar to reflect the clicked verse
                    try:
                        if isinstance(current_position, int):
                            self.ref_to_statusbar(current_position)
                            # Persist the last Bible position so any reload restores here
                            try:
                                self._last_bible_position = int(current_position)
                                # Remember the last explicitly clicked position for context-sensitive actions
                                self._last_clicked_position = int(current_position)
                                # Also update the general last-context position used by Commentary
                                self._last_context_position = int(current_position)
                            except (TypeError, ValueError):
                                logger.debug("Could not persist last clicked Bible position", exc_info=True)
                    except (RuntimeError, AttributeError, TypeError, ValueError):
                        logger.debug("Could not update status bar for clicked verse", exc_info=True)

                    # Do not consume the event so that the default text selection behaviour
                    # (click, drag to select, double-click to select a word)
                    # continues to work in the Bible view.
                    return False
            except (RuntimeError, AttributeError, TypeError, ValueError):
                # Fall through to default processing on any unexpected error
                logger.debug("Unexpected error handling editor mouse click", exc_info=True)

        # Pass the event to the parent class
        return super().eventFilter(watched, event)

    def _reposition_search_results_window(self) -> None:
        """Delegate to the Search Results window manager."""

        self.results_manager.reposition_search_results_window()

    def moveEvent(self, event: QMoveEvent) -> None:
        try:
            self._reposition_search_results_window()
        except (RuntimeError, AttributeError, TypeError):
            logger.debug("Could not reposition Search Results window on move", exc_info=True)
        try:
            return super().moveEvent(event)
        except (RuntimeError, AttributeError, TypeError):
            return None

    def resizeEvent(self, event: QResizeEvent) -> None:
        try:
            self._reposition_search_results_window()
        except (RuntimeError, AttributeError, TypeError):
            logger.debug("Could not reposition Search Results window on resize", exc_info=True)
        try:
            return super().resizeEvent(event)
        except (RuntimeError, AttributeError, TypeError):
            return None

    def closeEvent(self, event: QCloseEvent) -> None:
        """Handle window close event - save geometry and close child windows"""
        try:
            verse_lists_window: Any = getattr(self, "verse_lists_window", None)
            if verse_lists_window is not None and verse_lists_window.close() is False:
                event.ignore()
                return
        except (AttributeError, RuntimeError, TypeError, ValueError):
            logger.debug("Could not close Verse Lists window on close", exc_info=True)

        # Save main window geometry and state
        geometry = self.geometry()
        self.settings_service.save_window_geometry(
            "main_window",
            geometry.x(), geometry.y(), geometry.width(), geometry.height()
        )
        # Also persist the frame-aware Qt geometry blob so the window can be
        # restored to its exact previous position on the next launch. This is
        # what fixes the Linux/X11 "window does not stay where it was left"
        # behaviour; the plain coordinates above remain for backward
        # compatibility and as a fallback.
        try:
            state_hex = bytes(self.saveGeometry().toHex().data()).decode("ascii")
            self.settings_service.save_window_state("main_window", state_hex)
        except (RuntimeError, AttributeError, TypeError, ValueError):
            logger.debug("Could not save main window geometry state on close", exc_info=True)

        # Persist last Bible position
        try:
            self.settings_service.update_last_bible_position(int(self._last_bible_position))
        except (AttributeError, TypeError, ValueError):
            logger.debug("Could not persist last Bible position on close", exc_info=True)

        # Persist the Search Results window width and close it
        try:
            dock: Any = getattr(self, "search_results_window", None)
            if dock is not None:
                dock.save_width()
                dock.close()
        except (AttributeError, RuntimeError, TypeError, ValueError):
            logger.debug("Could not save/close Search Results window on close", exc_info=True)

        try:
            concordance: Any = getattr(self, "concordance_window", None)
            if concordance is not None:
                concordance.close()
        except (AttributeError, RuntimeError, TypeError, ValueError):
            logger.debug("Could not close concordance window on close", exc_info=True)

        try:
            references_window: Any = getattr(self, "other_works_references_window", None)
            if references_window is not None:
                references_window.close()
        except (AttributeError, RuntimeError, TypeError, ValueError):
            logger.debug("Could not close Other Works references window on close", exc_info=True)

        try:
            text_search_window: Any = getattr(self, "other_works_text_search_window", None)
            if text_search_window is not None:
                text_search_window.close()
        except (AttributeError, RuntimeError, TypeError, ValueError):
            logger.debug("Could not close Other Works text search window on close", exc_info=True)

        try:
            bookmarks_window: Any = getattr(self, "bookmarks_window", None)
            if bookmarks_window is not None:
                bookmarks_window.close()
        except (AttributeError, RuntimeError, TypeError, ValueError):
            logger.debug("Could not close bookmarks window on close", exc_info=True)

        try:
            cross_references_window: Any = getattr(self, "cross_references_window", None)
            if cross_references_window is not None:
                cross_references_window.close()
        except (AttributeError, RuntimeError, TypeError, ValueError):
            logger.debug("Could not close Cross References window on close", exc_info=True)

        # Explicitly close secondary windows to ensure they trigger their own closeEvent/save logic
        try:
            gill: Any = getattr(self, "gill_win", None)
            if gill is not None:
                gill.close()
        except (RuntimeError, AttributeError):
            logger.debug("Could not close Gill commentary window on close", exc_info=True)

        try:
            strongs: Any = getattr(self, "strongs_win", None)
            if strongs is not None:
                strongs.close()
        except (RuntimeError, AttributeError):
            logger.debug("Could not close Strong's window on close", exc_info=True)

        try:
            reader: Any = getattr(self, "text_edit_window", None)
            if reader is not None:
                reader.close()
        except (RuntimeError, AttributeError):
            logger.debug("Could not close reader window on close", exc_info=True)

        try:
            secondary: Any = getattr(self, "secondary_window", None)
            if secondary is not None:
                secondary.close()
        except (RuntimeError, AttributeError):
            logger.debug("Could not close secondary window on close", exc_info=True)

        try:
            about: Any = getattr(self, "about_window", None)
            if about is not None:
                about.close()
        except (RuntimeError, AttributeError):
            logger.debug("Could not close about window on close", exc_info=True)

        try:
            find_dlg: Any = getattr(self, "dlg", None)
            if find_dlg is not None:
                find_dlg.close()
        except (RuntimeError, AttributeError):
            logger.debug("Could not close find dialog on close", exc_info=True)

        event.accept()

    def increase_font_size(self):
        current_size = self.settings_service.get_bible_font_size()
        new_size = min(current_size + 2, 72)  # Max size of 72
        self.settings_service.update_bible_font_size(new_size)
        self.apply_font_size()

    def decrease_font_size(self):
        current_size = self.settings_service.get_bible_font_size()
        new_size = max(current_size - 2, 8)  # Min size of 8
        self.settings_service.update_bible_font_size(new_size)
        self.apply_font_size()

    def apply_font_size(self):
        self.fontsize = self.settings_service.get_bible_font_size()
        # Create a QFont object and apply it to the QPlainTextEdit
        font = QFont("Cascadia Mono", self.fontsize)
        self.textEditor.setFont(font)

        # Propagate to other windows if the unified font size is enabled
        if bool(self.settings.get("unified_font_size", False)):
            # 1. Reader Window
            reader = getattr(self, "text_edit_window", None)
            if reader:
                try:
                    r: Any = reader
                    # Avoid recursive calls: only apply if different
                    if int(getattr(r, "reader_fontsize", 0)) != self.fontsize:
                        r.apply_font_size(self.fontsize)
                except (AttributeError, RuntimeError, TypeError, ValueError):
                    logger.debug("Could not propagate font size to reader window", exc_info=True)

            # 2. Gill Commentary Window
            gill = getattr(self, "gill_win", None)
            if gill:
                try:
                    g: Any = gill
                    # Check the current font size from the viewer
                    current_gill_font = g.viewer.font()
                    if current_gill_font.pointSize() != self.fontsize:
                        g.apply_font_size(self.fontsize)
                except (AttributeError, RuntimeError, TypeError, ValueError):
                    logger.debug("Could not propagate font size to Gill commentary window", exc_info=True)

            # 3. Secondary (Devotional) Window
            secondary = getattr(self, "secondary_window", None)
            if secondary:
                try:
                    s: Any = secondary
                    if int(getattr(s, "fontsize", 0)) != self.fontsize:
                        s.fontsize = self.fontsize
                        s.update_font()
                except (AttributeError, RuntimeError, TypeError, ValueError):
                    logger.debug("Could not propagate font size to secondary window", exc_info=True)

    def feature(self) -> None:
        """Open the Other Works reader window for the currently selected item."""
        current_stem = None
        combo = getattr(self, "other_works_combo", None)
        if isinstance(combo, QComboBox):
            try:
                current_stem = combo.currentText()
            except RuntimeError:
                # The widget may have been deleted/disposed by Qt
                current_stem = None
        if current_stem and hasattr(self, "other_works_map"):
            self._open_other_work(current_stem)
        else:
            # Fallback: open default Pilgrims Progress if available
            other_works_dir = Path(sh.str_cwd) / "Other Works"
            pp = other_works_dir / "Pilgrims-Progress.txt"
            path = str(pp) if pp.exists() else None
            if path:
                self.open_text_file_in_window(path)

    @staticmethod
    def open_github_releases() -> None:
        """Open the GitHub releases page in the default web browser."""
        webbrowser.open("https://github.com/Abib-ops/Abib/releases")

    def open_text_file_in_window(self, path: str) -> None:
        """Open the ExternalTextDocumentWindow with the given file path
           or update existing, then focus it."""
        # Normalise the incoming path for consistent comparisons
        try:
            req_path = str(Path(path).resolve())
        except (OSError, RuntimeError, ValueError, TypeError):
            req_path = str(path)

        reader = getattr(self, "text_edit_window", None)
        if reader is None:
            # Defer import to reduce startup cost
            from abib.ui.text_window import (
                TextDocumentWindow as ExternalTextDocumentWindow,
            )
            new_reader = ExternalTextDocumentWindow(
                initial_file_path=req_path,
                settings_path=getattr(self, "user_settings_path", None),
                settings_service=self.settings_service
            )
            self.text_edit_window = new_reader
            win: Any = new_reader
            # When the user clicks a scripture reference in the reader, navigate here
            try:
                win.referenceActivated.connect(self._on_reader_reference_activated)
                win._connected_to_main = True
            except (AttributeError, RuntimeError, TypeError):
                logger.debug("Could not connect reader referenceActivated signal", exc_info=True)
            # Apply the current theme to the new window and its editor
            try:
                win.apply_theme(self.theme.state.is_dark_mode)
            except (RuntimeError, AttributeError):
                logger.debug("Could not apply theme to new reader window", exc_info=True)
            # Apply palette to the window; ThemeManager handles internal safety
            self.theme.apply_widget(win)
            win_to_show = win
        else:
            win = reader
            # If the reader is currently loading the same stem/path,
            # then prevent it re-issuing the load.
            try:
                is_loading_file = bool(getattr(win, "_is_loading_file", False))
                current_stem = getattr(win, "current_file_stem", None)
                req_stem = Path(req_path).stem
                if is_loading_file and current_stem and str(current_stem or "") == str(req_stem):
                    # Already loading this work; just bring it to the front and apply the theme
                    try:
                        win.apply_theme(self.theme.state.is_dark_mode)
                    except (RuntimeError, AttributeError):
                        logger.debug("Could not apply theme to loading reader window", exc_info=True)
                    self.theme.apply_widget(win)
                    win.show()
                    win.raise_()
                    win.activateWindow()
                    return
            except (AttributeError, RuntimeError, TypeError, ValueError, OSError):
                logger.debug("Could not fast-path an already-loading reader window", exc_info=True)
            # Guard: if the requested work is already loaded, avoid reloading
            try:
                current_stem = getattr(win, "current_file_stem", None)
            except (AttributeError, RuntimeError, TypeError):
                current_stem = None
            req_stem = Path(req_path).stem
            if current_stem and str(current_stem or "") == str(req_stem):
                # Already showing this work; just refresh the theme/palette and focus
                try:
                    win.apply_theme(self.theme.state.is_dark_mode)
                except (RuntimeError, AttributeError):
                    logger.debug("Could not refresh theme on existing reader window", exc_info=True)
                self.theme.apply_widget(win)
            else:
                win.load_text_file(req_path)
            # Ensure the signal is connected even if the window already existed
            try:
                if not getattr(win, "_connected_to_main", False):
                    win.referenceActivated.connect(self._on_reader_reference_activated)
                    win._connected_to_main = True
            except (AttributeError, RuntimeError, TypeError):
                logger.debug("Could not reconnect reader referenceActivated signal", exc_info=True)
            try:
                win.apply_theme(self.theme.state.is_dark_mode)
            except (RuntimeError, AttributeError):
                logger.debug("Could not apply theme to reused reader window", exc_info=True)
            self.theme.apply_widget(win)
            win_to_show = win
        win_to_show.show()
        win_to_show.raise_()
        win_to_show.activateWindow()
        # Connect visibility signal to toggle the Search button state and enable now
        try:
            if not getattr(win_to_show, "_display_signal_connected", False):
                win_to_show.displayedChanged.connect(self._on_reader_displayed_changed)
                win_to_show._display_signal_connected = True
        except (AttributeError, RuntimeError, TypeError):
            logger.debug("Could not connect reader displayedChanged signal", exc_info=True)
        self.update_other_works_search_button(True)

    def _on_reader_reference_activated(self, ref: str) -> None:
        """Navigate the Bible main window to the clicked reference from the reader window."""
        try:
            # Use existing navigation, which handles all parsing and UI updates
            self.goto_line(ref)
            # Bring the main window to the front so the user sees the context
            try:
                self.show()
                self.raise_()
                self.activateWindow()
            except (RuntimeError, AttributeError):
                logger.debug("Could not raise main window after reader navigation", exc_info=True)
        except (ValueError, TypeError, KeyError, IndexError, RuntimeError):
            # Be resilient: if parsing fails, do not propagate the error
            logger.debug("Could not navigate to reader-activated reference %r", ref, exc_info=True)

    def _on_reader_displayed_changed(self, visible: bool) -> None:
        """Enable/disable the Search button based on reader visibility."""
        self.update_other_works_search_button(bool(visible))

    def update_other_works_search_button(self, enabled: bool | None = None) -> None:
        """Set the Search button enabled state. If enabled is None, inferred from reader visibility."""
        btn = getattr(self, "search_work_btn", None)
        if btn is None:
            return
        try:
            b: Any = btn
            if enabled is None:
                reader = getattr(self, "text_edit_window", None)
                if reader is not None:
                    win: Any = reader
                    state = bool(getattr(win, "isVisible", None) and win.isVisible())
                else:
                    state = False
            else:
                state = bool(enabled)
            b.setEnabled(state)
        except (RuntimeError, AttributeError, TypeError):
            logger.debug("Could not update Other Works search button state", exc_info=True)

    def _open_reader_search(self) -> None:
        """Open or focus the Search dialog for the Other Works reader window."""
        reader = getattr(self, "text_edit_window", None)
        if not reader:
            # No reader open; keep the button disabled just in case
            self.update_other_works_search_button(False)
            return
        try:
            win: Any = reader
            win.show_find_dialog()
            self.update_other_works_search_button(True)
        except (AttributeError, RuntimeError, TypeError):
            logger.debug("Could not open reader search dialog", exc_info=True)

    def _open_other_work(self, stem: str) -> None:
        """Open or update the TextDocumentWindow for the selected Other Works item."""
        if not stem or not hasattr(self, "other_works_map"):
            return
        path = self.other_works_map.get(stem)
        if not path:
            return
        # If the reader already has this work loaded, avoid reloading to prevent loops
        try:
            reader = getattr(self, "text_edit_window", None)
            if reader is not None and getattr(reader, "current_file_stem", None) == stem:
                # Use a local reference with a type hint to satisfy the linter
                win: Any = reader
                # Just bring the window to the front and ensure the theme is applied
                try:
                    win.apply_theme(self.theme.state.is_dark_mode)
                except (RuntimeError, AttributeError):
                    logger.debug("Could not apply theme when reopening current Other Work", exc_info=True)
                self.theme.apply_widget(win)
                win.show()
                win.raise_()
                win.activateWindow()
                # Persist last selected work as usual
                try:
                    if isinstance(self.settings, dict):
                        self.settings["last_other_work"] = stem
                        if getattr(self, "settings_service", None):
                            self.settings_service.save(self.settings)
                except (OSError, TypeError, ValueError, RuntimeError):
                    logger.debug("Could not persist last Other Work selection", exc_info=True)
                return
        except (AttributeError, RuntimeError, TypeError, ValueError, OSError):
            # If any attribute access fails, fall back to the normal open path
            logger.debug("Could not fast-path already-open Other Work; using normal path", exc_info=True)
        # Open/update the reader window
        self.open_text_file_in_window(path)
        # Persist last selected work in settings so the combo defaults next launch
        try:
            if isinstance(self.settings, dict):
                self.settings["last_other_work"] = stem
                # Save via settings service if available
                if getattr(self, "settings_service", None):
                    self.settings_service.save(self.settings)
        except (OSError, TypeError, ValueError, RuntimeError):
            # Be tolerant: failure to persist should not break the opening
            logger.debug("Could not persist last Other Work selection", exc_info=True)

    def _select_last_other_work(self) -> None:
        """Re-select and open the last read Other Works item in the combo box.

        Implements Option A (button) and is also used by Option B (Ctrl+L shortcut).
        """
        try:
            if not hasattr(self, "other_works_map"):
                return
            assert self.other_works_combo is not None

            # Prefer the last read work but fall back to whatever is currently
            # displayed in the combo. This makes the "Open Work" button work on
            # the first run (and after a change of books) when "last_other_work"
            # is unset or points at a title that is no longer present.
            target = self.settings.get("last_other_work") if isinstance(self.settings, dict) else None
            if not target or target not in self.other_works_map:
                target = self.other_works_combo.currentText()
            if not target or target not in self.other_works_map:
                return

            # Find the index in the combo for robustness
            idx = self.other_works_combo.findText(str(target or ""))
            if idx < 0:
                return

            # If it's already selected, Qt won't emit signals; open explicitly
            if self.other_works_combo.currentIndex() == idx:
                self._open_other_work(str(target or ""))
                return

            # Otherwise, switch selection without emitting signals twice, then open explicitly
            try:
                self.other_works_combo.blockSignals(True)
                self.other_works_combo.setCurrentIndex(idx)
            finally:
                try:
                    self.other_works_combo.blockSignals(False)
                except (RuntimeError, AttributeError, TypeError):
                    logger.debug("Could not re-enable Other Works combo signals", exc_info=True)
            # Ensure the reader opens even if a platform doesn't emit currentTextChanged
            self._open_other_work(str(target or ""))
        except (RuntimeError, AttributeError, KeyError, TypeError, ValueError):
            logger.debug("Could not select/open the last Other Work", exc_info=True)

    def show_about_dialog(self):
        """Show the 'About' window when Help -> About is clicked."""

        # Initialize AboutWindow if it hasn't been created
        if self.about_window is None:
            from abib.ui.windows import AboutWindow as ExtAboutWindow  # deferred import
            self.about_window = ExtAboutWindow(f"Abib {CURRENT_VERSION}", settings_service=self.settings_service)
        # Apply the theme palette to the About window (apply_widget is internally safe)
        self.theme.apply_widget(self.about_window)
        self.about_window.show()
        self.about_window.raise_()  # Bring the "About" window to the front
        self.about_window.activateWindow()  # Give the "About" window focus

    def helper(self) -> None:
        """Open the Help section in a separate window."""
        help_path = str(Path(sh.current_directory / 'HELP.txt'))
        self.open_text_file_in_window(help_path)

    def copyright(self) -> None:
        """Open the Licence in a separate window."""
        copying_path = str(Path(sh.current_directory / 'COPYING'))
        self.open_text_file_in_window(copying_path)

    def readme(self) -> None:
        """Open the Readme file in a separate window."""
        readme_path = str(Path(sh.current_directory / 'README.txt'))
        self.open_text_file_in_window(readme_path)

    def reload(self) -> None:
        """Reload KJB_PCE.txt"""

        # 1. Create a local reference with a type hint to satisfy the linter
        win: Any = self

        if win.otherFileFlag:
            win.otherFileFlag = False
            self.file_open(str(Path(sh.current_directory / 'KJB_PCE.txt')))
            # Do NOT re-centre or reset attributes here.
            # When returning from README/COPYING/HELP via Back, preserve window
            # geometry and Bible state so history restoration works correctly.
            try:
                if getattr(self, "_saved_geometry_before_aux", None):
                    assert self._saved_geometry_before_aux is not None
                    self.setGeometry(self._saved_geometry_before_aux)
                    self._saved_geometry_before_aux = None
                # Clear aux origin flag now that we restored the Bible
                if getattr(self, "_aux_origin_saved", False):
                    self._aux_origin_saved = False
            except (RuntimeError, AttributeError, TypeError, ValueError):
                logger.debug("Could not restore geometry when reloading the Bible view", exc_info=True)
            # Signal to Back handler that we just restored the Bible view,
            # so the very next Back press should be ignored to preserve
            # the restored verse position.
            try:
                self._just_restored_from_aux = True
            except (AttributeError, RuntimeError):
                logger.debug("Could not set the just-restored-from-aux flag", exc_info=True)

    # ENTRY POINT FOR F3 FIND.
    # Create a slot for launching the find dialog box.

    def on_find_button_clicked(self) -> None:
        """Launch the Find dialog box (delegates to SearchController)."""
        self.search_ctrl.on_find_button_clicked()

    def show_find_window(self) -> None:
        """Show the Find window (delegates to SearchController)."""
        self.search_ctrl.show_find_window()

    def close_find_window(self) -> None:
        """Close the Find window (delegates to SearchController)."""
        self.search_ctrl.close_find_window()

    def toggle_fullscreen(self) -> None:
        """Fullscreen."""

        if self.windowState() & Qt.WindowState.WindowFullScreen:
            self.showNormal()
        else:
            self.showFullScreen()

    # ENTRY POINT FOR F4 FIND NEXT.
    def find_next(self) -> None:
        """Spaghetti Junction (delegates to SearchController)."""
        self.search_ctrl.find_next()

    def make_key_whole(self, _key: str, _dict: dict[str, Any], _set: sh.WordSet) -> tuple[int, str]:
        """Delegate to the search engine."""

        return search_service.make_key_whole(self, _key, _dict, _set)

    def prepare_key_for_find(self) -> None:
        """Delegate to the search engine."""

        search_service.prepare_key_for_find(self)

    def find_in_range(self, x_start: int, x_end: int) -> None:
        """Find function (delegates to SearchController)."""
        self.search_ctrl.find_in_range(x_start, x_end)

    def iterate_regex(self, r: Sequence[str], x1: int, x2: int) -> None:
        """Delegate to the search engine."""

        search_service.iterate_regex(self, r, x1, x2)

    def find_raw(self, current_position: int, x1: int, x2: int, keylow: str) -> int:
        """Delegate to the search engine."""

        return search_service.find_raw(self, current_position, x1, x2, keylow)

    def assign_values(self) -> Any:
        """Delegate to the search engine."""

        return search_service.assign_values(self)

    def find_whole_word(self, x1: int, x2: int) -> int:
        """Delegate to the search engine."""

        return search_service.find_whole_word(self, x1, x2)

    def find_whole_word_single(self, x1: int, x2: int, _set: sh.WordSet, r_list: Sequence[str]) -> None:
        """Delegate to the search engine."""

        search_service.find_whole_word_single(self, x1, x2, _set, r_list)

    def occurrent(self, x1: int, x2: int) -> int:
        """Delegate to the search engine."""

        return search_service.occurrent(self, x1, x2)

    def find_f4(self) -> None:
        """Repeat find frontend for raw search (delegates to SearchController)."""
        self.search_ctrl.find_f4()

    def find_f4_alt(self) -> None:
        """Repeat find frontend for Whole words (delegates to SearchController)."""
        self.search_ctrl.find_f4_alt()

    def gen(self, key: str, x1: int, x2: int) -> Iterator[tuple[int, int, int]]:
        """Delegate to the search engine."""

        return search_service.gen(self, key, x1, x2)

    def goto_line_find(self, current_position: int) -> None:
        """Find function - prepare for output."""

        try:
            ln = int(Amap[current_position])
        except (IndexError, TypeError, ValueError):
            ln = 0
        self.adjust_highlighting(ln, current_position)
        self.move_to_line(ln)

    def stripped_punctuation_adjust(self, ln: int, current_position: int, start: int, end: int, truth: bool) -> int:
        """Addition for 'Whole words only'.

        This adjustment allows for no punctuation in the stripped search text.
        """

        # 1. Create a local reference with a type hint to satisfy the linter
        win: Any = self

        add: int
        if '¶ ' in KJV[ln] and truth is True:
            win.y += 2
            end = win.y
        search_data = search_service.get_search_data()
        checks = getattr(self.dlg, "checks", [2, 0, 5]) if self.dlg is not None else [2, 0, 5]
        if checks[1] == 0:
            add = fcs.repeat_find(search_data.Rlow[current_position], start, end)
        else:
            add = fcs.repeat_find(search_data.Rnew[current_position], start, end)
        return add

    def stripped_punctuation_adjust_ki(self, current_position: int, start: int, end: int) -> int:
        """Addition for 'Whole words only'.

        This adjustment allows for no punctuation in the stripped search text.
        """

        add: int
        search_data = search_service.get_search_data()
        checks = getattr(self.dlg, "checks", [2, 0, 5]) if self.dlg is not None else [2, 0, 5]
        if checks[1] == 0:
            add = fcs.repeat_find_keyinc(search_data.Rlow[current_position], start, end)
        else:
            add = fcs.repeat_find_keyinc(search_data.Rnew[current_position], start, end)

        return add

    def adjust_highlighting(self, ln: int, _x: int) -> None:
        """Adjust highlighting for longer length Unicode characters."""

        # 1. Create a local reference with a type hint to satisfy the linter
        win: Any = self

        add = 0
        checks = getattr(self.dlg, "checks", [2, 0, 5]) if self.dlg is not None else [2, 0, 5]
        # In multi-word modes (3 and 4) we highlight individual spans; rely on provided win.key and win.y
        if len(checks) > 2 and checks[2] == 6:
            # File/other view mode uses explicit y/yend
            lkey = win.yend - win.y
            win.hiLita.length = lkey
        else:
            lkey = len(win.key)

        if checks[0] != 1:
            start = 0
            assert isinstance(win.y, int)
            end: int = win.y
            add = self.stripped_punctuation_adjust(ln, _x, start, end, True)
        lineinc = add

        ignore = [8217]
        litz = [i for i, c in enumerate(KJV[ln]) if ord(c) > 230 and ord(c) not in ignore]
        j = 0
        for i in litz:
            if i < win.y + add:
                j += 1
        lineinc += j
        er = win.y + lkey
        endof = er + add
        win.hiLita.lineinc = lineinc
        self.keyinc_section(endof, add, ln, _x)

    def keyinc_section(self, endof: int, add: int, ln: int, current_position: int) -> None:
        """keyinc section."""

        # 1. Create a local reference with a type hint to satisfy the linter
        win: Any = self

        num = 0
        ignore = [8217]
        litz = []
        assert isinstance(win.y, int)
        start = win.y + add
        checks = getattr(self.dlg, "checks", [2, 0, 5]) if self.dlg is not None else [2, 0, 5]
        if checks[0] != 1:  # Not Raw
            end = start + len(win.key)  # change win.yend
            num = self.stripped_punctuation_adjust_ki(current_position, start, end)
        lav = len(KJV[ln])
        if not (start > lav or endof > lav):
            litz = [i for i in range(start, endof + num) if i < lav and ord(KJV[ln][i]) > 230 and ord(KJV[ln][i]) not in ignore]
        keyinc = len(litz) + num
        win.hiLita.keyinc = keyinc

    def display_verse(self, current_position: int) -> None:
        """Display Bible text in textEditor."""

        # 1. Create a local reference with a type hint to satisfy the linter
        win: Any = self

        try:
            ln = int(Amap[current_position])
        except (IndexError, TypeError, ValueError):
            ln = 0
        if current_position in starts_with_italics:  # Verses that start with italics.
            win.hiLita.keyinc = 1
        else:
            win.hiLita.keyinc = 0
        self.move_to_line(ln)
        self.display_verse_input.clear()
        if win.message == '':
            self.ref_to_statusbar(current_position)
        # Persist last known Bible position so reload() can restore accurately
        try:
            self._last_bible_position = int(current_position)
            self._last_context_position = int(current_position)
        except (TypeError, ValueError):
            logger.debug("Could not persist last Bible position", exc_info=True)
        self._notify_strongs_position(current_position)

    def _notify_strongs_position(self, current_position: int) -> None:
        """Keep the Strong's window in sync with the main Bible position, if open."""
        strongs: Any = getattr(self, "strongs_win", None)
        if strongs is None:
            return
        try:
            if strongs.isVisible():
                strongs.set_position(int(current_position))
        except (RuntimeError, AttributeError, TypeError, ValueError):
            logger.debug("Could not sync Strong's window position", exc_info=True)

    def move_to_line(self, ln: int) -> None:
        """Display engine."""

        # 1. Create a local reference with a type hint to satisfy the linter
        win: Any = self

        self.textEditor.setLineWrapMode(QPlainTextEdit.LineWrapMode.NoWrap)
        self.on_text_changed(ln)
        ln = make_offset(ln)
        linecursor = QTextCursor(
            self.textEditor.document().findBlockByLineNumber(ln))
        self.textEditor.moveCursor(QTextCursor.MoveOperation.End)
        self.textEditor.setTextCursor(linecursor)
        self.textEditor.setLineWrapMode(QPlainTextEdit.LineWrapMode.WidgetWidth)
        if self.dlg is not None and (self.dlg.checks[0] == 3 or self.dlg.checks[0] == 4):
            win.key = win.store

    def on_text_changed(self, ln: int) -> None:
        """Highlighting."""

        fmt = line_highlight_format()

        win: Any = self

        win.hiLita.clear = True
        win.hiLita.clear_highlight()
        should_highlight = True

        try:
            if self.dlg is not None and (self.dlg.checks[0] == 3 or self.dlg.checks[0] == 4):
                should_highlight = False
                win.store = win.key
                saved_y = win.y
                current_position = Amap_rev[ln]
                if (0 <= win.verse < len(win.occurs) and win.verse < len(win.occur)
                        and win.occurs[win.verse] == current_position):
                    should_highlight = True
                    win.hiLita.clear = False
                    keys: list[Sequence[int]] = sorted(win.occur[win.verse])
                    for i in keys:
                        assert isinstance(i, (list, tuple))
                        win.key = '+' * (i[1] - i[0])
                        win.y = i[0]
                        self.adjust_highlighting(ln, current_position)
                        pos = win.y + win.hiLita.lineinc
                        length = len(win.key) + win.hiLita.keyinc
                        win.hiLita.add_multi_highlight(ln, pos, length)
                win.y = saved_y

            if should_highlight:
                win.hiLita.highlight_line(ln, fmt)
        except ValueError:
            logger.debug("Could not compute multi-highlight for line %r", ln, exc_info=True)

    def _apply_tagged_highlights(
            self, position: int, ranges: tuple[tuple[int, int], ...]) -> None:
        """Apply Strong's tag ranges to the displayed Bible line."""
        from abib.ui.search_results import block_highlight_spans

        try:
            line_number = int(Amap[position])
            line = str(KJV[line_number]).rstrip("\r\n")
        except (IndexError, TypeError, ValueError):
            return

        spans = block_highlight_spans(line, ranges)
        self.hiLita.set_line_highlights(line_number, spans, line_highlight_format())

    def display_verse_from_history(self, current_position: int) -> None:
        """Display Bible text in textEditor after a back or forward pop."""

        # 1. Create a local reference with a type hint to satisfy the linter
        win: Any = self

        try:
            ln = int(Amap[current_position])
        except (IndexError, TypeError, ValueError):
            ln = 0
        if current_position in starts_with_italics:  # Verses that start with italics.
            win.hiLita.keyinc = 1

        if self.dlg is not None and self.dlg.checks[0] in (3, 4):
            try:
                win.verse = win.occurs.index(current_position)
                win.finding = 0
                win.occurrence = win.verse + 1
                if win.occur[win.verse]:
                    win.occur[win.verse].sort(key=lambda _x: _x[0])
                    win.y = win.occur[win.verse][0][0]
                    win.yend = win.occur[win.verse][0][1]
            except (ValueError, IndexError):
                logger.debug("Could not resync search state from history", exc_info=True)
        elif (self.dlg is not None and self.dlg.checks[0] in (1, 2)
              and self.dlg.checks[2] != 6 and current_position in win.occurs):
            # Single-highlight search modes (Raw / Whole words) store match
            # positions as search-text indices. Restore the selected match before
            # recomputing display-text offsets, since history navigation may leave
            # win.y pointing at a different search result.
            try:
                occurrence_index = win.occurs.index(current_position)
                spans = win.occur[occurrence_index]
                if spans:
                    finding = getattr(win, "finding", -1)
                    verse = getattr(win, "verse", None)
                    span_index = (
                        finding
                        if occurrence_index == verse
                        and isinstance(finding, int)
                        and 0 <= finding < len(spans)
                        else 0
                    )
                    win.y, win.yend = spans[span_index]
            except (ValueError, IndexError, AttributeError, TypeError):
                pass
            self.adjust_highlighting(ln, current_position)

        self.textEditor.setLineWrapMode(QPlainTextEdit.LineWrapMode.NoWrap)
        self.on_text_changed(ln)
        ln = make_offset(ln)
        linecursor = QTextCursor(
            self.textEditor.document().findBlockByLineNumber(ln))
        self.textEditor.moveCursor(QTextCursor.MoveOperation.End)
        self.textEditor.setTextCursor(linecursor)
        self.textEditor.setLineWrapMode(QPlainTextEdit.LineWrapMode.WidgetWidth)
        self.ref_to_statusbar(current_position)
        # Persist last known Bible position so reload() can restore accurately
        try:
            self._last_bible_position = int(current_position)
            self._last_context_position = int(current_position)
        except (TypeError, ValueError):
            logger.debug("Could not persist last Bible position", exc_info=True)
        self._notify_strongs_position(current_position)

    def ref_to_statusbar(self, current_position: int) -> None:
        """Display messages in the status bar."""

        # 1. Create a local reference with a type hint to satisfy the linter
        win: Any = self

        message = win.message if win.message else self.nav.get_status_message(current_position)

        self.statusBar.showMessage(message)
        self.statusBar.repaint()

    def open_commentary_window(self) -> None:
        """Open or focus the Gill commentary window centered on the current verse."""
        # Resolve DB path in the application folder
        db_path = Path(sh.str_cwd) / "gill.cmt.sqlite"
        if not db_path.exists():
            try:
                QMessageBox.warning(self, "Commentary", f"Database not found:\n{db_path}")
            except (RuntimeError, TypeError):
                logger.debug("Could not show commentary database-not-found warning", exc_info=True)
            return

        try:
            current_position = int(self.get_line_number())
        except (RuntimeError, AttributeError, TypeError, ValueError):
            try:
                current_position = int(self._last_bible_position)
            except (AttributeError, TypeError, ValueError):
                current_position = 0
        current_position = max(current_position, 0)
        current_position = min(current_position, sh.LAST_VERSE_IN_BIBLE)
        try:
            entry = sh.Info[current_position]
            b = int(entry[0]) + 1
            c = int(entry[1]) + 1
            v = int(entry[2]) + 1
            self._last_bible_position = current_position
            self._last_context_position = current_position
        except (IndexError, TypeError, ValueError):
            b, c, v = self.nav.get_current_bcv()

        MainWindow._show_gill_reference(self, db_path, b, c, v)

    def _show_gill_reference(self, db_path: str | Path, book: int, chapter: int, verse: int) -> None:
        """Show Gill's commentary window at a one-based Bible reference."""
        from abib.ui.gill_window import GillCommentaryWindow  # deferred import

        # Lazily create the window
        if self.gill_win is None:
            try:
                # Create as a true top-level window (no parent) so it can be viewed independently
                # Share the same settings service to avoid cache divergence
                self.gill_win = GillCommentaryWindow(
                    db_path=Path(db_path), parent=None, settings_service=self.settings_service,
                )
            except (RuntimeError, TypeError, sqlite3.Error) as exc:
                try:
                    QMessageBox.critical(self, "Commentary", f"Unable to open commentary window.\n{exc}")
                except (RuntimeError, TypeError):
                    logger.debug("Could not show commentary open-failure dialog", exc_info=True)
                self.gill_win = None
                return

        # Update content and show the window
        try:
            # Use (book, chapter, fromverse) lookups per current DB access strategy
            if isinstance(self.gill_win, GillCommentaryWindow):
                self.gill_win.set_reference(book, chapter, verse)
                # Apply the current theme
                try:
                    self.gill_win.apply_theme(self.theme.state.is_dark_mode)
                    self.theme.apply_widget(self.gill_win)
                except (RuntimeError, AttributeError):
                    logger.debug("Could not apply theme to commentary window", exc_info=True)
        except (AttributeError, TypeError, ValueError):
            logger.debug("Could not set commentary reference", exc_info=True)
        try:
            assert self.gill_win is not None
            self.gill_win.show()
            self.gill_win.raise_()
            self.gill_win.activateWindow()
        except (RuntimeError, AttributeError, TypeError, AssertionError):
            logger.debug("Could not show/raise commentary window", exc_info=True)

    def open_strongs_window(self) -> None:
        """Open or focus the Strong's / original-language lookup window on the current verse."""
        from abib.services.strongs_service import StrongsService  # deferred import
        from abib.ui.strongs_window import StrongsWindow  # deferred import

        # Resolve DB path in the application folder (mirrors gill.cmt.sqlite).
        db_path = Path(sh.str_cwd) / "strongs.sqlite"
        if not db_path.exists():
            try:
                QMessageBox.warning(self, "Strong's Lookup", f"Database not found:\n{db_path}")
            except (RuntimeError, TypeError):
                logger.debug("Could not show Strong's database-not-found warning", exc_info=True)
            return

        try:
            current_position = int(self.get_line_number())
        except (RuntimeError, AttributeError, TypeError, ValueError):
            try:
                current_position = int(self._last_bible_position)
            except (AttributeError, TypeError, ValueError):
                current_position = 0
        current_position = max(current_position, 0)
        current_position = min(current_position, sh.LAST_VERSE_IN_BIBLE)
        try:
            self._last_bible_position = current_position
            self._last_context_position = current_position
        except (AttributeError, TypeError, ValueError):
            logger.debug("Could not persist last Bible position for Strong's window", exc_info=True)

        # Lazily create the window.
        if self.strongs_win is None:
            try:
                service = StrongsService(db_path)
                self.strongs_win = StrongsWindow(
                    service=service, parent=None, settings_service=self.settings_service
                )
            except (RuntimeError, TypeError, sqlite3.Error) as exc:
                try:
                    QMessageBox.critical(self, "Strong's Lookup", f"Unable to open Strong's window.\n{exc}")
                except (RuntimeError, TypeError):
                    logger.debug("Could not show Strong's open-failure dialog", exc_info=True)
                self.strongs_win = None
                return

        # Update content and show the window.
        try:
            if isinstance(self.strongs_win, StrongsWindow):
                self.strongs_win.set_position(current_position)
                # Route "Find all occurrences" into the main Search Results window.
                self.strongs_win.on_find_occurrences = self._show_strongs_occurrences
                try:
                    self.strongs_win.apply_theme(self.theme.state.is_dark_mode)
                    self.theme.apply_widget(self.strongs_win)
                except (RuntimeError, AttributeError):
                    logger.debug("Could not apply theme to Strong's window", exc_info=True)
        except (AttributeError, TypeError, ValueError):
            logger.debug("Could not set Strong's position", exc_info=True)
        try:
            assert self.strongs_win is not None
            self.strongs_win.show()
            self.strongs_win.raise_()
            self.strongs_win.activateWindow()
        except (RuntimeError, AttributeError, TypeError, AssertionError):
            logger.debug("Could not show/raise Strong's window", exc_info=True)

    def _show_strongs_occurrences(self, code: str, verses: list[int]) -> None:
        """Populate the Search Results window with every verse containing *code*.

        This is the callback wired into the Strong's window's "Find all
        occurrences" button (see :meth:`open_strongs_window`).  It reuses the
        normal search-results display so that Strong's-number results look and
        behave exactly like a text search: each row is a clickable verse that
        jumps the main window when activated.
        """
        from abib.ui.search_results import (
            SearchResult,
            find_tagged_word_ranges,
            format_reference,
            render_highlighted,
            result_verse_text,
        )

        dock = self.search_results_window
        if dock is None:
            self._setup_search_results_panel()
            dock = self.search_results_window
        if dock is None:
            return

        # The Strong's service (used to highlight the tagged word(s) per verse).
        service: Any = getattr(self.strongs_win, "_service", None)

        results: list[SearchResult] = []
        for position in verses:
            try:
                verse_text = result_verse_text(position, KJV, Amap)
                reference = format_reference(position, sh.Info, self.nwin, sh.onechapterbooks)
            except (IndexError, TypeError, ValueError):
                continue
            tag_pairs: list[tuple[str, str]] = []
            if service is not None:
                try:
                    tag_pairs = [
                        (tag.surface, tag.strongs)
                        for tag in service.get_tags_for_verse(position)
                    ]
                except (AttributeError, RuntimeError, sqlite3.Error):
                    tag_pairs = []
            # Highlight only the specific word occurrences tagged with *code*,
            # so identically spelled words tagged with a different Strong's
            # number are not spuriously highlighted. Falls back to plain
            # escaped text when no tag data is available.
            tagged_ranges = find_tagged_word_ranges(verse_text, tag_pairs, code)
            html_text = render_highlighted(verse_text, tagged_ranges)
            results.append(SearchResult(
                position,
                reference,
                verse_text,
                html_text,
                tagged_ranges=tuple(tagged_ranges),
            ))

        if not results:
            dock.clear_results()
            dock.hide()
            self._release_main_width_limit()
            self.on_error(f"No occurrences of {code} found...", 2000, True)
            return

        dock.set_results(results, code)
        # Suppress width persistence while the window is shown and positioned
        # programmatically (mirrors update_search_results_panel).
        dock._positioning = True
        try:
            dock.show()
            self._position_search_results_window()
        finally:
            dock._positioning = False
        dock.raise_()

    # Auto-follow toggle removed from MainWindow.

    # ENTRY POINT FOR F2 DISPLAY VERSE.
    def goto_line(self, ref: str = '') -> None:
        """Move the display to the line requested (delegates to NavigationController)."""
        self.nav_ctrl.goto_line(ref)

    def goto_book(self, _index: int) -> None:
        """Combo-box handler: delegate to the navigation controller."""
        self.nav_ctrl.goto_book(_index)

    def goto_chapter(self, _index: int) -> None:
        """Combo-box handler: delegate to the navigation controller."""
        self.nav_ctrl.goto_chapter(_index)

    def goto_verse(self, _index: int) -> None:
        """Combo-box handler: delegate to the navigation controller."""
        self.nav_ctrl.goto_verse(_index)

    def reference_to_line_number(self, reference_text: str, book: int = 0, chapter: int = 0) -> int:
        """Convert reference text to a line number (delegates to NavigationController)."""
        return self.nav_ctrl.reference_to_line_number(reference_text, book, chapter)

    # Helper Methods

    @staticmethod
    def calculate_position(current_line: int, new_verse: int) -> int:
        """Calculate the absolute position of a verse from the current line.
           Only allows valid positions within the same chapter."""

        # 1. Create a local reference with a type hint to satisfy the linter
        assert w is not None
        win: Any = w

        inf = sh.Info[current_line]
        current_chapter: int = inf[1]
        current_verse = inf[2]

        if new_verse >= 0:
            new_line: int = current_line - current_verse + new_verse
        else:
            new_line = current_line + new_verse + 1
            new_verse = current_verse + new_verse + 1

        message = f"Out of bounds. No verse {new_verse + 1} here!"
        try:
            new_chapter: int = sh.Info[new_line][1]
        except IndexError:
            win.on_error(message, 750, True)
            return_value = current_line
        else:
            if new_chapter != current_chapter:
                win.on_error(message, 750, True)
                return_value = current_line
            else:
                return_value = new_line

        return return_value

    @staticmethod
    def is_integer(value: str | int) -> bool:
        """True if the value is an integer."""

        val: str = str(value)
        if val.startswith('-'):
            return val[1:].isdigit()

        return val.isdigit()

    def error_invalid_book(self):
        """Handle book not found."""

        message: str = "Not a book name."
        self.on_error(message, 750, True)

    def error_invalid_verse_or_position(self):
        """Handle invalid chapter/verse errors."""

        message: str = "Invalid chapter or verse."
        self.on_error(message, 750, True)

    def get_line_number(self):
        """Find the line number of the verse at the top of the screen."""

        self.textEditor.moveCursor(QTextCursor.MoveOperation.StartOfLine)
        linenumber: int = self.textEditor.textCursor().blockNumber()
        if linenumber in Amap:
            current_position: int = Amap_rev[linenumber]
        else:
            try:
                first_amap = int(Amap[0])
            except (IndexError, TypeError, ValueError):
                first_amap = 0
            if linenumber < first_amap:
                current_position = 0
            elif linenumber > KJB_PCE_LASTLINE - 118:
                current_position = sh.LAST_VERSE_IN_BIBLE
            else:
                for _ in range(10):
                    if linenumber + _ in Amap:
                        linenumber += _
                        break
                else:
                    return sh.LAST_VERSE_IN_BIBLE
                current_position = Amap_rev[linenumber]

        return current_position

    def mousePressEvent(self, event: QMouseEvent) -> None:
        """Mouse trapping routine."""

        # 1. Create a local reference with a type hint to satisfy the linter
        win: Any = self

        if event.buttons() == Qt.MouseButton.LeftButton:
            current_position: int = self.get_line_number()
            self.ref_to_statusbar(current_position)
        elif event.buttons() == Qt.MouseButton.RightButton:
            pass
        elif event.buttons() == Qt.MouseButton.MiddleButton and win.no_f3_yet == 1:
            self.repeat_find_forward()
        elif event.buttons() == Qt.MouseButton.MiddleButton and win.no_f3_yet == 0:
            current_position = self.get_line_number()
            self.ref_to_statusbar(current_position)

    def keyPressEvent(self, event: QKeyEvent) -> None:
        """Key trapping routine."""

        if event.key() == Qt.Key.Key_A and event.modifiers() == Qt.KeyboardModifier.NoModifier:
            self.add_current_verse_to_list()
            return

        qtcore_keys_dict: dict[Any, Callable[[], object]] = {
            Qt.Key.Key_F2: self.navigate_to_verse,
            Qt.Key.Key_F3: self.search_current_word,
            Qt.Key.Key_F4: self.repeat_find_forward,
            Qt.Key.Key_F5: self.history_back,
            Qt.Key.Key_F6: self.history_forward,
            Qt.Key.Key_F7: self.earlier_book,
            Qt.Key.Key_F8: self.later_book,
            Qt.Key.Key_F9: self.open_commentary_window_shortcut,
            Qt.Key.Key_F10: self.earlier_chapter,
            Qt.Key.Key_F11: self.later_chapter,
            Qt.Key.Key_C: self.commentary_key,
            Qt.Key.Key_Question: self.feature,
            Qt.Key.Key_F12: self.show_devotional,
            Qt.Key.Key_Q: sys.exit}

        if event.key():
            try:
                qtcore_keys_dict[event.key()]()
            except KeyError:
                pass
        else:
            pass

    def navigate_to_verse(self) -> None:
        """F2 key for passage reference entry."""

        self.reload()  # Reload KJB_PCE.txt if another file loaded.
        self.display_verse_input.setFocus()
        self.statusBar.clearMessage()

    def search_current_word(self) -> None:
        """F3 key for find key entry (delegates to SearchController)."""
        self.search_ctrl.search_current_word()

    def repeat_find_forward(self) -> None:
        """Find the next key F4 (delegates to SearchController)."""
        self.search_ctrl.repeat_find_forward()

    def history_back(self) -> None:
        """Back key: delegate to the navigation controller."""
        self.nav_ctrl.history_back()

    def history_forward(self) -> None:
        """Forward key: delegate to the navigation controller."""
        self.nav_ctrl.history_forward()

    def open_commentary_window_shortcut(self) -> None:
        """F9 Fullscreen toggle key."""

        self.toggle_fullscreen()

    def show_devotional(self) -> None:
        """F12 Devotional key."""

        self.display_secondary_window()

    @staticmethod
    def commentary_key() -> None:
        """Commentary key."""
        # Use a local reference with a type hint to satisfy the linter
        win: Any = w
        if win is not None:
            win.open_commentary_window()

    def question(self) -> None:
        """Feature key."""
        self.feature()

    def earlier_book(self) -> None:
        """Move to the earlier book: delegate to the navigation controller."""
        self.nav_ctrl.earlier_book()

    def later_book(self) -> None:
        """Move to the later book: delegate to the navigation controller."""
        self.nav_ctrl.later_book()

    def earlier_chapter(self) -> None:
        """Move to the earlier chapter: delegate to the navigation controller."""
        self.nav_ctrl.earlier_chapter()

    def later_chapter(self) -> None:
        """Move to the later chapter: delegate to the navigation controller."""
        self.nav_ctrl.later_chapter()

    def on_error(self, message: str, millisecond_delay: int, clearbool: bool) -> None:
        """Error message handler."""

        current_position: int = self.get_line_number()
        self.statusBar.showMessage(message)
        self.statusBar.repaint()

        lm: float = millisecond_delay / 1000 + len(message) / 25
        self.beep(current_position, lm)

        if clearbool:
            self.statusBar.clearMessage()
            self.message = ''

    def beep(self, current_position: int, lm: float) -> None:
        """Makes a beep sound and clears the message."""

        # Play error sound via audio service (non-blocking and safe)
        self.audio.play_error()

        self.statusBar.repaint()

        # Delay for 'lm' second.
        time.sleep(lm)

        self.message = ''
        self.ref_to_statusbar(current_position)
        self.statusBar.repaint()

    def dialog_critical(self, exception_text: str) -> None:
        """Error message dialog."""

        dlg: QMessageBox = QMessageBox(self)
        dlg.setText(exception_text)
        dlg.setIcon(QMessageBox.Icon.Critical)
        dlg.show()

    def file_open(self, path1: str) -> None:
        """File opening routine."""

        # 1. Create a local reference with a type hint to satisfy the linter
        win: Any = self

        if path1:
            pass
        else:
            path1, _ = QFileDialog.getOpenFileName(
                self, "Open file", "",
                "Text documents (*.txt);All files (*.*)")
        if path1:
            try:
                text_data: str | None = None
                # Fast path for the main Bible text: use a cached, pre-stripped file if available
                is_bible_file = str(Path(path1).name) == "KJB_PCE.txt"
                if is_bible_file:
                    try:
                        src = Path(path1)
                        cache = src.with_name("KJB_PCE_stripped.txt")
                        # If the cache exists, and up to date, read it; else build and refresh it
                        if cache.is_file() and cache.stat().st_mtime >= src.stat().st_mtime:
                            with cache.open("r", encoding="utf-8", buffering=(1 << 20)) as f_cache:
                                text_data = f_cache.read()
                        else:
                            # Read source with a large buffer, strip copyright, then write cache
                            with src.open("r", encoding="utf-8", buffering=(1 << 20)) as f_src:
                                original = f_src.read()
                            loc = original.find(EOTNOC)
                            if loc == -1:
                                # Keep legacy behaviour (fail loudly) if marker missing
                                print('Failed to find the line ', EOTNOC)
                                print('Cannot continue until this is put right.')
                                sys.exit()
                            start_idx = loc + len(EOTNOC) + 1
                            text_data = original[start_idx:]
                            # Best-effort cache write (do not fail to open if this causes an error)
                            try:
                                with cache.open("w", encoding="utf-8", buffering=(1 << 20)) as f_out:
                                    assert text_data is not None
                                    f_out.write(text_data)
                            except (OSError, PermissionError):
                                logger.debug("Could not write stripped Bible cache", exc_info=True)
                    except (OSError, UnicodeDecodeError, ValueError):
                        # Fall back to generic read if anything goes wrong in the optimised path
                        text_data = None

                if text_data is None:
                    # Generic read path (other files or fallback), use a large buffer
                    with open(path1, encoding="utf-8", buffering=(1 << 20)) as f_open:
                        text_data = f_open.read()

                win.PCE_text = text_data
            except (FileNotFoundError, PermissionError, OSError, UnicodeDecodeError) as e3:
                self.dialog_critical(str(e3))
            else:
                # If we are switching away from the Bible to another file, remember the last Bible position
                try:
                    prev_is_bible = isinstance(getattr(self, "path1", None), str) and str(Path(self.path1).name) == "KJB_PCE.txt"
                except (OSError, TypeError, ValueError):
                    prev_is_bible = False
                if prev_is_bible and str(Path(path1).name) != "KJB_PCE.txt":
                    try:
                        self._last_bible_position = int(self.get_line_number())
                    except (RuntimeError, TypeError, ValueError):
                        # Default to Genesis 1:1 if we cannot determine it
                        self._last_bible_position = 0

                self.path1 = path1
                if path1[-11:] == r'KJB_PCE.txt':
                    # For the Bible file, w.PCE_text is already stripped if loaded via the fast path.
                    # If it wasn't, do a safety strip (covers first-run without cache).
                    assert win.PCE_text is not None
                    if EOTNOC:
                        pos = win.PCE_text.find(EOTNOC)
                        if pos != -1:
                            win.PCE_text = win.PCE_text[pos + len(EOTNOC) + 1:]

                # Speed up large text injection by suspending updates/undo
                try:
                    self.textEditor.setUpdatesEnabled(False)
                    doc_obj: Any = self.textEditor.document()
                    try:
                        if doc_obj is not None:
                            doc_obj.setUndoRedoEnabled(False)
                    except (RuntimeError, AttributeError):
                        logger.debug("Could not disable undo/redo before text load", exc_info=True)
                    assert win.PCE_text is not None
                    self.textEditor.setPlainText(win.PCE_text)
                finally:
                    # Retrieve the document object again in case the first retrieval
                    # failed or was scoped too narrowly.
                    # Using a local, non-None type-hinted object for the final block.
                    doc_final: Any = self.textEditor.document()
                    try:
                        if doc_final is not None:
                            doc_final.setUndoRedoEnabled(True)
                    except (RuntimeError, AttributeError):
                        logger.debug("Could not re-enable undo/redo after text load", exc_info=True)
                    try:
                        self.textEditor.setUpdatesEnabled(True)
                    except (RuntimeError, AttributeError):
                        logger.debug("Could not re-enable editor updates after text load", exc_info=True)
                self.update_title()

                if path1[-11:] == r'KJB_PCE.txt':
                    # We are (re)loading the Bible text in the main window.
                    # Do NOT force a jump to Genesis 1:1.
                    # Restore the last known Bible position if available.
                    win.otherFileFlag = False
                    try:
                        last_pos = int(getattr(self, "_last_bible_position", 0))
                    except (TypeError, ValueError):
                        last_pos = 0
                    # Clamp to valid range
                    last_pos = max(last_pos, 0)
                    last_pos = min(last_pos, sh.LAST_VERSE_IN_BIBLE)
                    self.display_verse(last_pos)
                else:
                    win.otherFileFlag = True
                    # When opening non-Bible files, ensure any prior Bible highlighting is cleared
                    try:
                        if getattr(win, 'hiLita', None):
                            win.hiLita.clear = True
                            win.hiLita.clear_highlight()
                            # Reset clear flag so future highlights (when the Bible is reopened) work normally
                            win.hiLita.clear = False
                    except (AttributeError, RuntimeError):
                        # Highlighting state is non-critical for auxiliary files
                        logger.debug("Could not clear highlighting for auxiliary file", exc_info=True)

    def file_print(self) -> None:
        """File print routine."""
        self.printing.print_plain_text(self.textEditor, parent=self)

    def update_title(self) -> None:
        """Title update routine."""

        if Path(self.path1).stem == 'KJB_PCE':
            self.setWindowTitle("  THE HOLY BIBLE      Authorized King James Version")
        else:
            title: str = f"{Path(self.path1).stem if self.path1 else ''}"
            title = title.replace("Pilgrims-Progress", "The Pilgrim's Progress by John Bunyan.")
            self.setWindowTitle(title)

    def open_settings_dialog(self):
        """Open the settings dialog."""
        # Defer import to reduce startup/import-time cost
        from abib.ui.settings_dialog import SettingsDialog

        dialog = SettingsDialog(self, settings_service=self.settings_service)

        # Ensure the dialog follows the current theme palette
        self.theme.apply_widget(dialog)

        dialog.exec()

    # _update_splash_visibility moved to SettingsDialog.


    def _refresh_theme_across_ui(self) -> None:
        """Delegate to the theming controller."""

        self.theme_ctrl.refresh_theme_across_ui()

    def _normalize_control_heights(self) -> None:
        """Delegate to the theming controller."""

        self.theme_ctrl.normalize_control_heights()

    def set_theme(self, the_settings):
        """Delegate to the theming controller."""

        self.theme_ctrl.set_theme(the_settings)

    def display_secondary_window(self, offset: int = 0) -> None:
        """Creates and displays the secondary window to show SME text.
        Ensures the secondary window is non-blocking."""

        # Get the SME text (from the display_devotional method)
        try:
            sme_text = self.display_devotional(offset)
        except (KeyError, IndexError, ValueError, TypeError) as e4:
            sme_text = f"Error: {e4}"

        if not self.secondary_window or not self.secondary_window.isVisible():
            # Create a new secondary window if it doesn't exist or is closed
            from abib.ui.windows import (
                SecondaryWindow as ExtSecondaryWindow,  # deferred import
            )
            self.secondary_window = ExtSecondaryWindow(
                sme_text,
                navigate_left_cb=lambda: self.display_secondary_window(-12),
                navigate_right_cb=lambda: self.display_secondary_window(12),
                settings_service=self.settings_service
            )
            self.secondary_window.show()
        else:
            # If the window is already open, update its contents.
            self.secondary_window.update_content(sme_text)
            self.secondary_window.raise_()
            self.secondary_window.activateWindow()

        self.update_text_display_theme()

    def display_devotional(self, adjustment: int = 0) -> str:
        """C H Spurgeon's Morning and Evening Readings.

        Delegates to ReadingPlans service and navigates to the referenced scripture.
        """

        try:
            sme_text: str
            sme_text, sme_ref = self.reading_plans.get_devotional_entry(adjustment)
        except (KeyError, TypeError, ValueError) as err:
            # Narrow exception handling to expected data/parsing issues
            return f"Error retrieving SME: {err}"

        if sme_ref:
            try:
                self.goto_line(sme_ref)
            except (ValueError, TypeError, KeyError, IndexError):
                # Navigation failed; still show the devotional text
                logger.debug("Could not navigate to devotional reference %r", sme_ref, exc_info=True)
        return sme_text

    def toggle_dark_mode(self):
        """Delegate to the theming controller."""

        self.theme_ctrl.toggle_dark_mode()

    def update_text_display_theme(self) -> None:
        """Delegate to the theming controller."""

        self.theme_ctrl.update_text_display_theme()
#  ~~~~~~~~~~~~~~~~~~~~~~~~~~~~ End of MainWindow class ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~


if __name__ == '__main__':
    # Bootstrap moved to app.run() for cleaner modularisation (PR10)
    from abib.app import run
    run()
