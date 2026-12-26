# Abib
# Copyright (C) 2003–2026 <Contributors>
# SPDX-License-Identifier: GPL-3.0-or-later

# -*- coding: utf-8 -*-


import re
from collections.abc import Callable, Iterable
from dataclasses import dataclass

from abib.core import shared as sh
from abib.core.scripture import normalize_book_input
from abib.domain.scripture_refs import calculate_book_line
from abib.services.verse_copy import format_reference_range


@dataclass(frozen=True)
class VerseRange:
    start: int
    end: int


@dataclass(frozen=True)
class ParsedReferences:
    ranges: tuple[VerseRange, ...]
    unrecognised: tuple[str, ...]


_COORDINATE = re.compile(r"(?P<number>\d+)(?:\s*[:.]\s*(?P<subnumber>\d+))?")
_REFERENCE = re.compile(
    r"(?P<start>\d+)(?:\s*[:.]\s*(?P<start_verse>\d+))?"
    r"(?:\s*[-–]\s*(?P<end>.+))?"
)


def _book_prefix(reference: str) -> tuple[int, str] | None:
    candidates: list[tuple[int, int, str]] = []
    for index, character in enumerate(reference):
        if not character.isdigit():
            continue
        book_text = reference[:index].strip()
        if not book_text:
            continue
        book = sh.bibledict.get(normalize_book_input(book_text))
        if book is not None:
            candidates.append((len(book_text), book, reference[index:].strip()))
    if not candidates:
        return None
    _, book, coordinate_text = max(candidates, key=lambda candidate: candidate[0])
    return book, coordinate_text


def _parse_coordinate(text: str) -> tuple[int, int | None] | None:
    match = _COORDINATE.fullmatch(text.strip())
    if match is None:
        return None
    return int(match.group("number")), (
        int(match.group("subnumber")) if match.group("subnumber") is not None else None
    )


def _is_one_chapter_book(book: int) -> bool:
    return book - 1 in sh.onechapterbooks


def _chapter_bounds(book: int, chapter: int) -> tuple[int, int]:
    start = calculate_book_line(book, chapter, 1, 0)
    end = start
    while end + 1 < len(sh.Info):
        next_info = sh.Info[end + 1]
        if int(next_info[0]) != book - 1 or int(next_info[1]) != chapter - 1:
            break
        end += 1
    return start, end


def _position(book: int, chapter: int, verse: int | None) -> int:
    if verse is None:
        return _chapter_bounds(book, chapter)[0]
    return calculate_book_line(book, chapter, verse, 0)


def _last_position(book: int, chapter: int, verse: int | None) -> int:
    if verse is None:
        return _chapter_bounds(book, chapter)[1]
    return calculate_book_line(book, chapter, verse, 0)


def _parse_piece(
    piece: str,
    current_book: int | None,
    current_chapter: int | None,
) -> tuple[VerseRange, int, int] | None:
    explicit_book = _book_prefix(piece)
    if explicit_book is None:
        if current_book is None or current_chapter is None:
            return None
        book = current_book
        reference = piece.strip()
        has_explicit_book = False
    else:
        book, reference = explicit_book
        has_explicit_book = True

    match = _REFERENCE.fullmatch(reference)
    if match is None:
        return None

    start_number = int(match.group("start"))
    start_verse_text = match.group("start_verse")
    if start_verse_text is not None:
        start_chapter = start_number
        start_verse: int | None = int(start_verse_text)
        start_is_chapter = False
    elif has_explicit_book and not _is_one_chapter_book(book):
        start_chapter = start_number
        start_verse = None
        start_is_chapter = True
    elif has_explicit_book:
        start_chapter = 1
        start_verse = start_number
        start_is_chapter = False
    else:
        if current_chapter is None:
            return None
        start_chapter = current_chapter
        start_verse = start_number
        start_is_chapter = False

    start_position = _position(book, start_chapter, start_verse)
    end_text = match.group("end")
    if end_text is None:
        end_position = _last_position(book, start_chapter, start_verse)
        end_book = book
        end_chapter = start_chapter
    else:
        end_book_prefix = _book_prefix(end_text)
        if end_book_prefix is None:
            end_book = book
            end_coordinate_text = end_text.strip()
            end_has_explicit_book = False
        else:
            end_book, end_coordinate_text = end_book_prefix
            end_has_explicit_book = True
        end_coordinate = _parse_coordinate(end_coordinate_text)
        if end_coordinate is None:
            return None
        end_number, end_verse_number = end_coordinate

        if end_verse_number is not None:
            end_chapter = end_number
            end_verse = end_verse_number
        elif (start_is_chapter and end_book == book) or (
            end_has_explicit_book and end_book != book and not _is_one_chapter_book(end_book)
        ):
            end_chapter = end_number
            end_verse = None
        elif _is_one_chapter_book(end_book):
            end_chapter = 1
            end_verse = end_number
        else:
            end_chapter = start_chapter
            end_verse = end_number
        end_position = _last_position(end_book, end_chapter, end_verse)

    if start_position > end_position:
        return None
    return VerseRange(start_position, end_position), end_book, end_chapter


def parse_references(text: str) -> ParsedReferences:
    ranges: list[VerseRange] = []
    unrecognised: list[str] = []
    current_book: int | None = None
    current_chapter: int | None = None

    for piece in re.split(r"[;,\r\n]+", text.lstrip("\ufeff")):
        piece = piece.strip()
        if not piece:
            continue
        try:
            parsed = _parse_piece(piece, current_book, current_chapter)
        except (IndexError, KeyError, TypeError, ValueError):
            parsed = None
        if parsed is None:
            unrecognised.append(piece)
            continue
        verse_range, current_book, current_chapter = parsed
        ranges.append(verse_range)

    return ParsedReferences(tuple(ranges), tuple(unrecognised))


def format_references(ranges: Iterable[VerseRange]) -> str:
    return "\n".join(
        format_reference_range(verse_range.start, verse_range.end, sh.Info, sh.onechapterbooks)
        for verse_range in ranges
    )


def render_range(verse_range: VerseRange, verse_text: Callable[[int], str]) -> str:
    lines = [
        f"{int(sh.Info[position][2]) + 1} {verse_text(position).strip()}"
        for position in range(verse_range.start, verse_range.end + 1)
    ]
    reference = format_reference_range(
        verse_range.start,
        verse_range.end,
        sh.Info,
        sh.onechapterbooks,
    )
    lines.append(f"{reference} KJV")
    return "\n".join(lines)


def render_list(
    name: str,
    ranges: Iterable[VerseRange],
    verse_text: Callable[[int], str],
) -> str:
    return "\n\n".join([name, *(render_range(verse_range, verse_text) for verse_range in ranges)])
