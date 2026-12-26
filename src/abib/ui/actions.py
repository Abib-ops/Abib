# Abib
# Copyright (C) 2003–2026 <Contributors>
# SPDX-License-Identifier: GPL-3.0-or-later

# -*- coding: utf-8 -*-


from dataclasses import dataclass
from typing import Any

# noinspection PyPackageRequirements
from PySide6.QtCore import QSize

# noinspection PyPackageRequirements
from PySide6.QtGui import QAction, QIcon, QKeySequence, QShortcut

# noinspection PyPackageRequirements
from PySide6.QtWidgets import QToolBar

from abib.core import shared as sh


@dataclass
class ActionsBundle:
    file_toolbar: QToolBar | None
    edit_toolbar: QToolBar | None
    actions: list[QAction]


@dataclass
class ShortcutsBundle:
    shortcuts: list[QShortcut]


def setup_shortcuts(window: Any) -> ShortcutsBundle:
    """Create keyboard shortcuts and attach them to the given window.

    Returns a bundle to keep references alive for the lifetime of the window.
    """
    shortcuts: list[QShortcut] = []

    # Ctrl++
    sc_inc1 = QShortcut(QKeySequence("Ctrl++"), window)
    sc_inc1.activated.connect(window.increase_font_size)
    shortcuts.append(sc_inc1)

    # Ctrl+= (many keyboards)
    sc_inc2 = QShortcut(QKeySequence("Ctrl+="), window)
    sc_inc2.activated.connect(window.increase_font_size)
    shortcuts.append(sc_inc2)

    # Ctrl+-
    sc_dec = QShortcut(QKeySequence("Ctrl+-"), window)
    sc_dec.activated.connect(window.decrease_font_size)
    shortcuts.append(sc_dec)

    return ShortcutsBundle(shortcuts=shortcuts)


def setup_menus_and_toolbars(window: Any) -> ActionsBundle:
    """Create menus, toolbars, and actions on the provided main window.

    Mirrors the previous inline setup in Abib.MainWindow.init_ui, wiring the same
    icons, labels, status tips, and signal handlers.
    """
    # Get the menu bar; QMainWindow.menuBar() ensures one exists
    mb = window.menuBar()

    # File toolbar/menu
    file_toolbar = QToolBar("File")
    file_toolbar.setIconSize(QSize(14, 14))
    window.addToolBar(file_toolbar)
    file_menu = mb.addMenu("&File")

    # GitHub Releases
    github_icon_path = sh.images_dir / 'github.png'
    github_action = QAction(QIcon(str(github_icon_path)), "GitHub Releases", window)
    github_action.setStatusTip("Open GitHub releases page")
    github_action.triggered.connect(window.open_github_releases)
    file_menu.addAction(github_action)
    file_menu.addSeparator()

    # Open file
    icon1_path = sh.images_dir / 'blue-folder-open-document.png'
    open_file_action = QAction(QIcon(str(icon1_path)), "Open file...", window)
    open_file_action.setStatusTip("Open file")
    open_file_action.triggered.connect(window.file_open)
    file_menu.addAction(open_file_action)
    file_toolbar.addAction(open_file_action)

    # Print
    icon2_path = sh.images_dir / 'printer.png'
    print_action = QAction(QIcon(str(icon2_path)), "Print...", window)
    print_action.setStatusTip("Print the document, or the current selection")
    print_action.triggered.connect(window.file_print)
    file_menu.addAction(print_action)
    file_toolbar.addAction(print_action)

    # Exit
    icon3_path = sh.images_dir / 'exit.png'
    exit_action = QAction(QIcon(str(icon3_path)), "Exit", window)
    exit_action.setStatusTip("Exit the program")
    exit_action.triggered.connect(window.close)
    file_menu.addAction(exit_action)

    # Edit toolbar/menu
    edit_toolbar = QToolBar("Edit")
    # Use a fixed, small icon size consistent with the File toolbar
    edit_toolbar.setIconSize(QSize(14, 14))
    window.addToolBar(edit_toolbar)
    edit_menu = window.menuBar().addMenu("&Edit")

    # Copy
    icon4_path = sh.images_dir / 'document-copy.png'
    copy_action = QAction(QIcon(str(icon4_path)), "Copy", window)
    copy_action.setStatusTip("Copy selected text")
    copy_action.triggered.connect(window.textEditor.copy)
    edit_toolbar.addAction(copy_action)
    edit_menu.addAction(copy_action)

    copy_verse_action = QAction("Copy Verse with Reference", window)
    copy_verse_action.setStatusTip("Copy the current verse or selection with its scripture reference (Ctrl+Shift+C)")
    copy_verse_action.triggered.connect(window.copy_verse_with_reference)
    edit_menu.addAction(copy_verse_action)

    # Select All
    icon5_path = sh.images_dir / 'selection-input.png'
    select_action = QAction(QIcon(str(icon5_path)), "Select all", window)
    select_action.setStatusTip("Select all text")
    select_action.triggered.connect(window.textEditor.selectAll)
    edit_menu.addAction(select_action)

    study_menu = window.menuBar().addMenu("&Study")

    concordance_action = QAction("Concordance", window)
    concordance_action.setStatusTip("Open Bible concordance")
    concordance_action.triggered.connect(window.open_concordance)
    study_menu.addAction(concordance_action)

    other_works_references_action = QAction("Other Works References      ", window)
    other_works_references_action.setStatusTip("Find enabled Other Works by Bible reference")
    other_works_references_action.triggered.connect(window.open_other_works_references)
    study_menu.addAction(other_works_references_action)

    study_action = QAction("Study This Verse", window)
    study_action.setShortcut(QKeySequence("Ctrl+Alt+S"))
    study_action.setStatusTip("Show commentaries and Other Works references for the current verse")
    study_action.triggered.connect(window.study_current_verse)
    study_menu.addAction(study_action)

    other_works_text_search_action = QAction("Other Works Text Search      ", window)
    other_works_text_search_action.setStatusTip("Search text in enabled Other Works")
    other_works_text_search_action.triggered.connect(window.open_other_works_text_search)
    study_menu.addAction(other_works_text_search_action)

    cross_references_action = QAction("Cross References", window)
    cross_references_action.setShortcut(QKeySequence("Ctrl+Shift+X"))
    cross_references_action.setStatusTip("Show OpenBible.info cross-references for the current verse")
    cross_references_action.triggered.connect(window.open_cross_references)
    study_menu.addAction(cross_references_action)

    mhcc_action = QAction("Matthew Henry on This Verse      ", window)
    mhcc_action.setStatusTip("Open Matthew Henry's Concise Commentary at the current verse (Ctrl+Shift+M)")
    mhcc_action.triggered.connect(window.open_mhcc_for_current_verse)
    study_menu.addAction(mhcc_action)

    bookmark_action = QAction("Bookmark This Verse…", window)
    bookmark_action.setShortcut(QKeySequence("Ctrl+D"))
    bookmark_action.setStatusTip("Add or edit a note for the current Bible verse")
    bookmark_action.triggered.connect(window.bookmark_current_verse)
    study_menu.addAction(bookmark_action)

    add_verse_list_action = QAction("Add to Verse List", window)
    add_verse_list_action.setStatusTip("Add the current verse or selection to the current verse list")
    add_verse_list_action.triggered.connect(lambda _checked=False: window.add_current_verse_to_list())
    study_menu.addAction(add_verse_list_action)

    verse_lists_action = QAction("Verse Lists", window)
    verse_lists_action.setShortcut(QKeySequence("Ctrl+Shift+L"))
    verse_lists_action.setStatusTip("Open and manage named verse lists")
    verse_lists_action.triggered.connect(window.open_verse_lists)
    study_menu.addAction(verse_lists_action)

    bookmarks_action = QAction("Bookmarks and Notes", window)
    bookmarks_action.setShortcut(QKeySequence("Ctrl+Shift+B"))
    bookmarks_action.setStatusTip("Open saved Bible verse bookmarks and notes")
    bookmarks_action.triggered.connect(window.open_bookmarks)
    study_menu.addAction(bookmarks_action)

    study_menu.addSeparator()
    update_other_works_action = QAction("Update Other Works…", window)
    update_other_works_action.setStatusTip("Download new or updated Other Works from the content repository")
    update_other_works_action.triggered.connect(window.update_other_works)
    study_menu.addAction(update_other_works_action)

    # Help menu items
    help_menu = window.menuBar().addMenu("&Help")

    icon6_path = sh.images_dir / 'license.png'
    copyright_action = QAction(QIcon(str(icon6_path)), "LICENSE", window)
    copyright_action.setStatusTip("License")
    copyright_action.triggered.connect(window.copyright)
    help_menu.addAction(copyright_action)

    help_menu.addSeparator()
    icon7_path = sh.images_dir / 'question.png'
    help_action = QAction(QIcon(str(icon7_path)), "Abib Help", window)
    help_action.setStatusTip("Help file")
    help_action.triggered.connect(window.helper)
    help_menu.addAction(help_action)

    help_menu.addSeparator()
    icon8_path = sh.images_dir / 'details.png'
    readme_action = QAction(QIcon(str(icon8_path)), "Readme", window)
    readme_action.setStatusTip("Readme file")
    readme_action.triggered.connect(window.readme)
    help_menu.addAction(readme_action)

    help_menu.addSeparator()
    icon9_path = sh.images_dir / 'about.png'
    about_action = QAction(QIcon(str(icon9_path)), "About", window)
    about_action.setStatusTip("About Abib")
    about_action.triggered.connect(window.show_about_dialog)
    help_menu.addAction(about_action)

    help_menu.addSeparator()
    icon10_path = sh.images_dir / 'settings.png'
    # Settings now opens the Settings dialog directly (no intermediate submenu).
    settings_action = QAction(QIcon(str(icon10_path)), "Settings", window)
    settings_action.setStatusTip("Open Settings dialog")
    settings_action.triggered.connect(window.open_settings_dialog)
    help_menu.addAction(settings_action)

    # Note: Gill auto-follow setting has been moved to the main Settings dialog.
    # Note: the per-book "Other Works" visibility list has been removed - the user
    # now chooses which optional works to download via "Update Other Works…".

    actions = [
        github_action, open_file_action, print_action, exit_action,
        copy_action, copy_verse_action, select_action,
        concordance_action, other_works_references_action, study_action,
        other_works_text_search_action, cross_references_action, mhcc_action,
        bookmark_action, add_verse_list_action, verse_lists_action, bookmarks_action,
        update_other_works_action,
        copyright_action, help_action, readme_action, about_action, settings_action,
    ]

    return ActionsBundle(
        file_toolbar=file_toolbar,
        edit_toolbar=edit_toolbar,
        actions=actions,
    )
