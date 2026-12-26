# Abib
# Copyright (C) 2003–2026 <Contributors>
# SPDX-License-Identifier: GPL-3.0-or-later

from typing import Any


def get_default_settings() -> dict[str, Any]:
    """Return a fresh copy of Abib's default settings dictionary.
    This centralises defaults so other components (e.g. Settings dialog reset)
    can align with the same values used by SettingsService.
    """
    return {
        "theme": "Light",
        # Default to not showing the splash screen
        # (older machines benefit from faster startup).
        # This is a boolean.
        "show_splash": False,
        "check_for_updates_on_startup": True,
        "search_history": [],
        # Cross References window: hide references with fewer votes than this.
        "crossref_min_votes": 0,
        "unified_font_size": False,
        "devotional_font_size": 12,
        "bible_font_size": 12,
        # Font size for the 'Other Works' reader window
        "reader_font_size": 12,
        # Font size for the Strong's (original-language) lookup window
        "strongs_font_size": 12,
        # Whether scripture popups in the reader should automatically scroll the view
        # if the popup otherwise obscures the reference itself.
        "reader_auto_scroll_popups": True,
        "main_window": {
            "x": 25,
            "y": 41,
            "width": 555,
            "height": 599
        },
        "devotional_window": {
            "x": 160,
            "y": 50,
            "width": 350,
            "height": 599
        },
        "reader_window": {
            "x": 100,
            "y": 100,
            "width": 736,
            "height": 599,
        },
        "about_window": {
            "x": 100,
            "y": 100,
            "width": 480,
            "height": 500
        },
        "find_window": {
            "x": 100,
            "y": 100,
            "width": 640,
            "height": 334
        },
        "settings_window": {
            "x": 100,
            "y": 100,
            "width": 400,
            "height": 500
        },
        "strongs_window": {
            "x": 120,
            "y": 120,
            "width": 480,
            "height": 560
        },
        "reader_find_window": {
            "x": 100,
            "y": 100,
            "width": 500,
            "height": 100
        },
        "gill_commentary_window": {
            "x": 100,
            "y": 100,
            "width": 820,
            "height": 640
        },
        "concordance_window": {
            "x": 100,
            "y": 100,
            "width": 640,
            "height": 500
        },
        "other_works_references_window": {
            "x": 100,
            "y": 100,
            "width": 520,
            "height": 360
        },
        "other_works_text_search_window": {
            "x": 100,
            "y": 100,
            "width": 520,
            "height": 360
        },
        "bookmarks_window": {
            "x": 100,
            "y": 100,
            "width": 520,
            "height": 440
        },
        "verse_lists_window": {
            "x": 100,
            "y": 100,
            "width": 760,
            "height": 560,
        },
        "current_verse_list": "",
        "cross_references_window": {
            "x": 120,
            "y": 120,
            "width": 560,
            "height": 520
        },
        "last_bible_position": 0,
        # Width (in pixels) of the dockable Search Results panel.
        "search_results_width": 400,
        "gill_hover_delay_ms": 120,
        "gill_hide_delay_ms": 160,
        "gill_show_popups": True,
        "_comment": "This is a comment. It will be ignored by the program...",
        "last_other_work": "Pilgrims-Progress",
        # ISO-8601 timestamp of the last successful/attempted Other Works content
        # sync. Used to throttle the automatic startup sync to at most once per day.
        "last_content_sync": "",
        # A list of Other Works file stems the user has chosen to download from the
        # content repository. The startup auto-sync keeps only these titles current
        # (an empty list means nothing optional is downloaded). The user edits this
        # selection via the "Update Other Works…" menu action.
        "subscribed_works": [],
        "last_read_positions": {
            "Pilgrims-Progress": [624, 50, 70, 736, 599],
            "Institutes": [0, 50, 70, 736, 599],
            "Naves Topical Bible": [0, 50, 70, 736, 599],
            # Reserved for future commentary integrations (e.g. John Gill)
            "Catechisms John Owen": [0, 50, 70, 736, 599],
            "Commentary on Galatians Luther": [0, 50, 70, 736, 599],
            "Election A. W. Pink": [0, 50, 70, 1232, 599],
            "Election C. D. Cole": [0, 50, 70, 736, 599],
            "Pneumatologia": [0, 50, 70, 736, 599],
            "Puritan Catechism": [0, 50, 70, 736, 599],
            "Sermons on Proverbs": [0, 50, 70, 736, 599],
            "Small Catechism Luther": [0, 50, 70, 736, 599],
            "Systematic Theology - Vol. I": [0, 50, 70, 736, 599],
            "Systematic Theology - Vol. II": [0, 50, 70, 736, 599],
            "Systematic Theology - Vol. III": [0, 50, 70, 736, 599],
            "The Holy War": [0, 50, 70, 736, 599],
        }
    }
