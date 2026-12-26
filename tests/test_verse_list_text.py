# Abib
# Copyright (C) 2003–2026 <Contributors>
# SPDX-License-Identifier: GPL-3.0-or-later

# -*- coding: utf-8 -*-


from abib.core import shared as sh
from abib.core.scripture import normalize_book_input
from abib.domain.scripture_refs import calculate_book_line
from abib.services.verse_copy import format_reference_range
from abib.services.verse_list_text import (
    VerseRange,
    format_references,
    parse_references,
    render_list,
    render_range,
)


def _position(book: str, chapter: int, verse: int) -> int:
    return calculate_book_line(sh.bibledict[normalize_book_input(book)], chapter, verse, 0)


def test_parse_references_with_carried_context_and_range_forms():
    parsed = parse_references(
        "Rom 3:23-25, 28; 5:8\n"
        "John 3:36-4:2\n"
        "Jude 5-7\n"
        "Psalm 23\n"
        "Genesis 50:26-Exodus 1:2\n"
        "Song of Solomon 1:2-4"
    )

    expected = (
        VerseRange(_position("Romans", 3, 23), _position("Romans", 3, 25)),
        VerseRange(_position("Romans", 3, 28), _position("Romans", 3, 28)),
        VerseRange(_position("Romans", 5, 8), _position("Romans", 5, 8)),
        VerseRange(_position("John", 3, 36), _position("John", 4, 2)),
        VerseRange(_position("Jude", 1, 5), _position("Jude", 1, 7)),
        VerseRange(_position("Psalms", 23, 1), _position("Psalms", 23, 6)),
        VerseRange(_position("Genesis", 50, 26), _position("Exodus", 1, 2)),
        VerseRange(
            _position("Song of Solomon", 1, 2),
            _position("Song of Solomon", 1, 4),
        ),
    )

    assert parsed.ranges == expected
    assert parsed.unrecognised == ()


def test_format_references_and_render_list_include_all_verse_text():
    ranges = (
        VerseRange(_position("John", 3, 16), _position("John", 3, 17)),
        VerseRange(_position("John", 3, 36), _position("John", 4, 1)),
        VerseRange(_position("Jude", 1, 5), _position("Jude", 1, 5)),
    )
    texts = {
        ranges[0].start: "For God so loved the world\n",
        ranges[0].start + 1: "That he gave his only begotten Son\n",
        ranges[1].start: "He that believeth on the Son hath everlasting life\n",
        ranges[1].end: "He that believeth not the Son shall not see life\n",
        ranges[2].start: "Keep yourselves in the love of God\n",
    }

    assert format_references(ranges) == "John 3:16-17\nJohn 3:36-4:1\nJude 5"
    assert render_range(ranges[0], texts.__getitem__) == (
        "16 For God so loved the world\n"
        "17 That he gave his only begotten Son\n"
        "John 3:16-17 KJV"
    )
    assert render_list("Study", ranges, texts.__getitem__) == (
        "Study\n\n"
        "16 For God so loved the world\n"
        "17 That he gave his only begotten Son\n"
        "John 3:16-17 KJV\n\n"
        "36 He that believeth on the Son hath everlasting life\n"
        "1 He that believeth not the Son shall not see life\n"
        "John 3:36-4:1 KJV\n\n"
        "5 Keep yourselves in the love of God\n"
        "Jude 5 KJV"
    )


def test_parse_references_returns_invalid_pieces_without_losing_valid_ones():
    parsed = parse_references("John 3:16, John 99:1; nonsense; John 3:17-16")

    assert parsed.ranges == (
        VerseRange(_position("John", 3, 16), _position("John", 3, 16)),
    )
    assert parsed.unrecognised == ("John 99:1", "nonsense", "John 3:17-16")


def test_every_single_verse_reference_reads_back_to_its_position():
    references = (
        format_reference_range(position, position, sh.Info, sh.onechapterbooks)
        for position in range(sh.LAST_VERSE_IN_BIBLE + 1)
    )

    parsed = parse_references("\n".join(references))

    assert len(parsed.ranges) == sh.LAST_VERSE_IN_BIBLE + 1
    assert parsed.unrecognised == ()
    assert parsed.ranges == tuple(
        VerseRange(position, position)
        for position in range(sh.LAST_VERSE_IN_BIBLE + 1)
    )


def test_format_references_uses_one_reference_per_line():
    references = format_references(
        (
            VerseRange(_position("Romans", 3, 23), _position("Romans", 3, 25)),
            VerseRange(_position("Jude", 1, 5), _position("Jude", 1, 7)),
        )
    )

    assert references.splitlines() == ["Romans 3:23-25", "Jude 5-7"]
