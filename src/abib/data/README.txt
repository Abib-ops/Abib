Abib
Copyright (C) 2003–2026 <Contributors>
SPDX-License-Identifier: GPL-3.0-or-later

-*- coding: utf-8 -*-

************
ABIB README:
************

Abib is on GitHub, https://github.com/Abib-ops/Abib/releases

Abib v417.59

- New feature: Verse Lists. You can now collect verses into named lists while
  reading. Press A, choose Study → Add to Verse List, or right-click a verse in
  the Bible text to add it to the current list. A text selection is added as
  one range. The first addition creates a list named "My Verses".
- The Verse Lists window (Study → Verse Lists or Ctrl+Shift+L) creates,
  renames, deletes and switches lists. Verses keep the order you give them, or
  can be sorted into Bible order, and opening one is recorded in Back/Forward
  history. References such as "Rom 3:23-25, 28; 5:8", "John 3:36-4:2" or
  "Psalm 23" can also be typed in.
- Verse lists can be copied or printed with their verse text, and their
  references can be edited in the Verse Lists window. Save As and Open File use
  `.refs` files; older `.txt` lists are migrated automatically. Each list is
  kept in the "Verse Lists" folder in your user settings folder, so resetting
  general settings does not remove it. Help has a new Verse Lists section.
- Maintenance: Removed unused type-checking suppressions and added explicit
  annotations across the UI, services and tools. The expanded mypy and Pyright
  checks now pass; related clean-ups cover the text reader, settings and Find
  dialogs, navigation, highlighter, printing imports and search results. The
  startup import and Windows platform check were also simplified.
- Tools: Added types to Bible parsing state. The Bible comparison tool now
  skips verses encountered before a book and chapter are identified.
- Tests: Added coverage for verse lists, including reading back a reference to
  every verse in the Bible. Corrected callback and test stand-in types.
- Python: The development environment, and so the bundled Windows build, now
  uses Python 3.15.3 (previously 3.15.2).
- Dependencies: The lockfile refreshes idna 3.22, mypy 2.5.0, roman
  5.3.post0, Ruff 0.17.8 and urllib3 2.8.1.
- Package, lockfile, help text and Windows installer version information was
  updated to v417.59.

This release adds named verse lists for collecting, arranging, printing and
sharing verses. It also improves type checking across the application and
supporting tools, and moves to Python 3.15.3.

Abib v417.58

- Maintenance: Type-checking clean-ups across the application. Redundant
  checks that could never fail were removed from the main window, navigation,
  results window manager, Gill commentary window, text reader and Find dialog.
  Optional timers and Qt widget state are now handled with explicit types;
  application behaviour is unchanged.
- Fix: The Bookmarks window now handles having no current item, including when
  it first opens with an empty list.
- Tools: Simplified Matthew Henry index validation and clarified the optional
  fontTools imports used by the italic-font builder.
- Tests: Removed redundant inspection suppressions.
- Packaging: Quoted the winget package versions and corrected the 417.54
  ProductCode to match the installer's uninstall key.
- Repository: Added .mailmap entries so commits show the corrected author name.
- Dependencies: The lockfile refreshes PySide6 Essentials and shiboken6 6.12.1,
  certifi, charset-normalizer, coverage, idna, librt, packaging and Ruff.
- Package, lockfile, help text and Windows installer version information was
  updated to v417.58.

This is a maintenance release with no new user-facing features. It improves
type-checking and handling of empty bookmark lists, updates supporting tools
and winget metadata, and refreshes dependencies.

Abib v417.57

- Fix: Concordance window restoration. When the window is minimised and then
  restored, it is now brought back to the front.
- Fix: Search history highlighting. Using Back or Forward to revisit a Raw or
  Whole-word search result now highlights the correct match.
- Fix: Other Works reader dark theme. The Find dialog now follows the dark
  theme, and its checkbox labels are white in dark mode.
- Maintenance: Stricter type checking and linting. mypy now checks Abib.py
  with additional strict checks, and Ruff includes extra rules. Related type
  clean-ups cover bookmarks, the Matthew Henry index, Strong's, line
  highlighting and the Windows 10 check; whitespace in tools was also tidied.
- CI: Workflows now use ubuntu-26.04 and Node 24-compatible releases of
  setup-uv, upload-artifact and github-script.
- Tests: Added coverage for Concordance window restoration, search history
  highlighting and the Other Works Find dialog in dark mode.
- Package, lockfile, help text and Windows installer version information was
  updated to v417.57.

This release fixes Concordance window restoration, search history
highlighting and the Other Works Find dialog in dark mode. It also tightens
type checking and linting and updates the CI workflows.

Abib v417.56

- Fix: Strong's occurrence highlighting. When a result from Strong's "Find
  all occurrences" was clicked, the main window reused the highlighting from
  the last text search, so it could mark the wrong word or place. This showed
  when the KJV translates a Strong's number with different English words, for
  example H5521 (סֻכָּה) as "tabernacles", "booths" or "pavilion". Clicking a
  result now highlights exactly the word or words marked in the Occurrences
  list, including in verses that contain italic words. Ordinary search
  results are highlighted as before.
- Tests: New tests cover finding the tagged words in a verse, converting
  their positions for verses with italic letters and verse numbers, finding a
  result by its verse, and highlighting after clicking both Strong's and
  ordinary search results.
- Package, lockfile, help text and Windows installer version information was
  updated to v417.56.

This release makes the main window highlight the same words as the Strong's
Occurrences list when a result is clicked.

Abib v417.55

- New feature: Matthew Henry button. The main window now has a "Matthew
  Henry" button beside the Other Works controls. It opens Matthew Henry's
  Concise Commentary at the passage covering the current verse, the same as
  Study → Matthew Henry on This Verse or Ctrl+Shift+M.
- The Strong's Lookup button has moved to the bottom-right corner of the
  main window, beside Search Work. Its shortcut is still Ctrl+Shift+S.
- Linux: Matching italics. The KJB italic words use Unicode mathematical
  italic letters, which Cascadia Mono does not include, so on Linux they could
  be drawn in a mix of whatever fonts were installed and the italic 'h' looked
  out of place. Abib now ships Noto Sans Math (SIL Open Font Licence) for the
  italic letters, and a tiny "Abib Italic h" font so that the italic 'h'
  matches the other italic letters. The Bible text and search are unchanged.
  This applies on screen and when printing; Windows rendering is unchanged.
- Bible text: In the title of Psalm 18 ("in the day that"), one italic 'h'
  used a different character from every other italic 'h'. It now uses the
  same one as the rest of the text.
- Help and documentation: HELP.txt describes the Matthew Henry button and
  the new place of the Strong's Lookup button. The Linux section of README.md
  explains the bundled fonts and recommends installing the system fallback
  fonts with "sudo pacman -S noto-fonts ttf-dejavu" on Arch Linux.
- Tests: New tests cover the main window button positions, clicks and
  shortcuts, the Linux font fallback, the bundled italic 'h' font, and the
  corrected Psalm 18 italic 'h'.
- Package, lockfile, help text and Windows installer version information was
  updated to v417.55.

This release adds a Matthew Henry button to the main window, moves the
Strong's Lookup button to the bottom-right corner, makes the KJB italics
display consistently on Linux, and corrects one italic letter in Psalm 18.

Abib v417.54

- Maintenance: Matthew Henry index consistency. The MHCC indexing tool now
  uses the same book-title, chapter-heading and verse-section parsing as
  Abib's built-in Matthew Henry index, so the two can no longer drift apart
  in how they read MHCC.txt. There is no change to how Matthew Henry on This
  Verse behaves.
- Maintenance: Stricter type checking. mypy now also checks the test suite
  and the bodies of unannotated functions. The Gill commentary window is now
  given a proper file path, and the main window declares its commentary
  lookup up front.
- Tests: Test helpers were tidied, with a shared navigation recorder and
  typed stand-ins for the main window in place of loose ad-hoc objects. A
  missing licence header was added to one test file.
- Minor code and wording tidy-ups in the Other Works References window, the
  platform helpers and the content manifest tool.
- Package, lockfile, help text and Windows installer version information was
  updated to v417.54.

This is a maintenance release with no new user-facing features. It makes
the Matthew Henry indexing more consistent, enforces stricter type checking
across the code and tests, and tidies the test suite.

Abib v417.53

- New feature: Copy Verse with Reference. The Edit menu can copy the current
  verse, selected verses or selected part of a verse as quoted text with its
  scripture reference. Press Ctrl+Shift+C; Gill commentary now uses
  Ctrl+Shift+G.
- New feature: Matthew Henry on This Verse. The Study menu can now open
  Matthew Henry's Concise Commentary (MHCC) at the passage covering the verse
  currently selected in the Bible. Abib builds and caches its structural index
  from the local MHCC.txt file, so no additional index file is needed.
- Other Works Reference Search now includes available Gill and Matthew Henry
  commentary for the searched verse. Selecting Gill opens its commentary
  window; selecting Matthew Henry opens the matching passage in the Other
  Works reader.
- New feature: Study This Verse. Press Ctrl+Alt+S to open Other Works Scripture
  reference search for the current verse, with Gill, Matthew Henry, and enabled
  Other Works results together. The existing Strong's lookup shortcut remains
  Ctrl+Shift+S.
- New feature: Bookmarks and verse notes. Save a note for the current verse
  with Study → Bookmark This Verse… or Ctrl+D, then find and revisit saved
  verses in Study → Bookmarks and Notes or with Ctrl+Shift+B. Bookmarks are
  stored separately in the user's settings folder.
- New feature: Search History. The Find window remembers up to 20 distinct
  recent searches. Click its history arrow or press Down in the Find box to
  reuse a term; search history is stored in settings.json and can be cleared
  from the history menu.
- New feature: Cross References. Study → Cross References (Ctrl+Shift+X)
  lists verses related to the current verse, strongest first, from the
  OpenBible.info cross-reference data (about 340,000 references, based mainly
  on the Treasury of Scripture Knowledge, CC BY). Click a reference to open
  it in the main window. A "Minimum votes" filter hides weaker references.
  The data is an optional download: tick "Cross References (OpenBible.info)"
  in Study → Update Other Works.

This release adds verse bookmarks and notes, recent search history,
cross-references, one-step study results for the current verse, verse-based
access to Matthew Henry's Concise Commentary, combined commentary search
results, and copying Bible text with its reference.

Abib v417.52

- Bug fix: The Find button works after using the Concordance. If you clicked a
  reference in the Concordance before the Find window had ever been opened,
  pressing Find (or F3) did nothing and raised an error instead of opening the
  Find window. The Find window now opens normally. The fault was introduced by
  the v417.51 Concordance highlight fix and could occur on any platform; it
  was reported on Arch Linux.

This release fixes the Find button failing to open the Find window after a
Concordance reference had been clicked.

Abib v417.51

- Bug fix: Concordance search highlight positioning. Clicking a reference in
  the Concordance now highlights the exact word or phrase at its true location
  in the verse within the main window, rather than defaulting to the start of
  the line.
- Cross-platform: One source tree for Windows 10/11, Arch Linux and macOS. The
  Linux fixes that lived in a separate Arch copy are merged in. On Linux, Abib
  now defaults QT_QPA_PLATFORM to "xcb;wayland" when you have not set it, so
  window positions are restored under Wayland, and it silences harmless Wayland
  text-input warnings. Linux and macOS run from source; the Windows installer
  remains the only packaged build.
- Window positions: The Concordance, Gill commentary, Other Works References
  and Other Works Text Search windows now remember their position and size.
  Damaged window values in settings.json fall back to the defaults instead of
  causing an error.
- Scripture popups: Popups now belong to the window they were opened from and
  are sized for the monitor that window is on.
- Updates on Linux and macOS: "Check for updates" now works on every platform.
  On Linux and macOS it reports a newer version and offers to open the download
  page in your browser; nothing is downloaded or installed. Windows still
  downloads and runs the installer as before.
- Maintenance: Code-quality and dependency update, with no new user-facing
  features. Type annotations and Qt handling were cleaned up in the search,
  reader, printing, and update code, along with related test code.
- Platform and printing safeguards. The Windows application ID is now set
  only on Windows. Printing checks the editor's font and text before using
  them, and sets the document page size from the printer's page dimensions.
- Scripture-reference handling. A defensive fallback retains the original book
  text when a clicked reference has no mapped book ID.
- Development dependencies updated. The lockfile refreshes coverage, Ruff,
  and mypy-extensions. Package and Windows installer version information was
  updated to v417.51.

This release makes Abib a single cross-platform codebase for Windows, Arch
Linux and macOS and remembers the position of the study windows. It also
fixes Concordance navigation highlighting, tidies the code and
tests, refreshes development dependencies, and adds defensive handling for
printing and references.

Abib v417.50

- Bug fix: The main window remembers its position on Linux. On Linux (X11) the
  main window did not return to where it was left after a restart, because the
  saved position drifted by the window-manager frame decorations. Abib now
  stores and restores a frame-aware window geometry so the window reopens in
  its exact previous location, while the earlier plain coordinates remain as a
  safe fallback.
- Bug fix: Scripture popups appear in the right place first time. On Linux and
  macOS the pop-up scripture boxes could appear in the wrong position on the
  very first hover and only correct themselves after one had been shown. The
  popup now positions itself using its final height, so it lands in the correct
  place from the first display.
- Bug fix: Dark-mode main-window buttons match. On Linux (and macOS) the
  pushbuttons in the lower part of the main window were a different height with
  misaligned text in dark mode compared with light mode. The button border and
  padding are now applied consistently in both themes on every platform, so all
  the lower buttons share the same height and text alignment.

This release fixes three platform-specific display issues: the Linux main-window
position is now restored reliably across restarts, scripture popups appear in
the correct place on the first hover on Linux and macOS, and the dark-mode
main-window buttons now match their light-mode height and alignment. Built with
Python 3.15.2 and PySide6 6.12.0 (64-bit).

Abib v417.49

- New feature: Optional automatic update checks. Abib can now check GitHub for
  a newer release shortly after the main window opens and prompt you to download
  and install it when one is available. The startup check is quiet when you are
  already up to date, so it does not interrupt normal use.
- Settings option. A new "Check for updates on startup" tick box in Settings
  lets you turn the automatic check on or off. It is enabled by default, while
  the existing "Check for updates now" button remains available for a manual
  check at any time.

This release adds an optional startup update prompt, controlled from Settings,
so users can be notified when a newer Abib version is available without seeing
unnecessary "up-to-date" messages. Built with Python 3.15.2 and PySide6 6.12.0
(64-bit).

Abib v417.48

- Maintenance: Project-governance and continuous-integration release with no
  change to features or on-screen behaviour. It adds a security policy and a
  pull-request helper workflow to the repository.
- Security policy. A "SECURITY.md" was added to the repository root. It lists
  the supported versions (only the latest release receives security fixes),
  directs reporters to GitHub's private "Report a vulnerability" flow instead
  of public issues, sets out what to expect after a report, and scopes the
  policy to the Abib application while pointing bundled third-party materials
  and dependencies upstream.
- Pull-request workflow. A new "my-workflow.yml" GitHub Actions workflow runs
  on pull requests and posts a short summary comment (title, author, changed
  files, additions/deletions) using a least-privilege token (read contents,
  write pull requests). It runs independently of the existing "ci.yml" lint,
  type-check, and test pipeline, which is unchanged.

This is a maintenance release that adds a repository security policy and a
pull-request summary workflow, with no change to features. Built with Python
3.15.0 and PySide6 6.12.0 (64-bit).

Abib v417.47

- Maintenance: Continuous-integration release with no change to features or
  on-screen behaviour. It keeps the automated build pipeline healthy as GitHub
  retires older runner components.
- Continuous-integration actions updated. The GitHub Actions used by the
  pipeline were bumped to their current major versions that run on Node.js 24
  (checkout, the uv installer, and the coverage-artifact upload), clearing the
  "Node.js 20 is deprecated" deprecation warnings and future-proofing the
  workflow before the Node 20 runtime is removed. The inputs and behaviour of
  every job (lint, type check, and the Linux/Windows/macOS test matrix) are
  unchanged.

This is a maintenance release that refreshes the continuous-integration action
versions to the Node.js 24 runtime, with no change to features. Built with
Python 3.15.0 and PySide6 6.12.0 (64-bit).

Abib v417.46 (not released separately; combined into v417.47)

- Maintenance: Code-quality, continuous-integration, and test-stability
  release with no change to features or on-screen behaviour. It rolls up the
  v417.44 and v417.45 maintenance work, neither of which was released on its
  own, and adds the fixes needed to make the automated checks pass reliably on
  every platform.
- Continuous integration made green. The type-checking job now analyses the
  Windows-only code paths as Windows (fixing spurious "module has no
  attribute" errors for winsound, subprocess, and ctypes symbols on Linux).
  The Linux test job now installs the Qt system libraries (libEGL and
  friends) that the Ubuntu runners no longer ship by default, so the test
  suite can load PySide6 head-less again.
- Reliable test teardown. The shared test QApplication is now shut down
  deterministically while the interpreter is still alive, preventing the
  PySide6/Qt segfault at process exit that had been failing the Windows and
  macOS test jobs despite all tests passing.
- Platform-robust test. An Other Works text-search test that depended on
  operating-system newline translation was made deterministic, so it reports
  the same normalised offset on Windows, macOS, and Linux.
- Documentation. The changelog clarifies that v417.44 and v417.45 were never
  released separately but are folded into this release.

This is a maintenance release that stabilises the continuous-integration
pipeline (platform-correct type checking, Qt libraries on the Linux runner,
deterministic Qt teardown, and a platform-robust test) and incorporates the
unreleased v417.44 and v417.45 maintenance work, with no change to features.
Built with Python 3.15.0 and PySide6 6.12.0 (64-bit).

Abib v417.45 (not released separately; combined into v417.46) → ...combined into v417.47

- Maintenance: Code-quality and housekeeping release with no change to
  features or on-screen behaviour, continuing the main-window modularisation
  begun in v417.44 and tidying a few lint/CI issues.
- Encapsulated controller state. The download progress dialog, previously
  reached across classes as a protected attribute of the main window, now
  lives entirely inside the content-download/sync controller that creates and
  uses it, removing cross-class access to protected members.
- Public controller interface. The main window's delegating slots for
  download progress, download completion, and refreshing the search-results
  panel were made public to match the other public delegators, so the
  controllers no longer reach into protected members.
- Reduced duplication in navigation. The repeated preamble shared by the
  "goto line/book/chapter/verse" actions (reload, record history, clear the
  forward stack, reset display attributes) was extracted into a single helper,
  removing a duplicated block without changing navigation behaviour.
- Lint and continuous integration. The unused "#!/usr/bin/env" shebang lines
  were removed from the application entry point and the developer tools so the
  Linux "ruff" lint job no longer reports EXE001 (shebang present but file not
  executable); the files are always launched through the interpreter.
- Documentation. The in-app changelog wording was tidied, including clarifying
  that v417.41 was never released on its own but folded into v417.42.

This is a maintenance release that encapsulates the download-dialog state in
its controller, makes the controller-facing main-window methods public, removes
a duplicated navigation preamble, and clears the Linux lint EXE001 warnings,
with no change to features. Built with Python 3.15.0 and PySide6 6.12.0
(64-bit).

Abib v417.44 (not released separately; combined into v417.46) → ...combined into v417.47

- Maintenance: Code-quality, structure, and cross-platform release with no
  change to features or on-screen behaviour. The work focuses on making Abib
  easier to maintain and contribute to.
- Continuous integration. A GitHub Actions workflow now runs on every push,
  linting the code with "ruff", type-checking it with "mypy", and running the
  full "pytest" test suite head-less on Linux, Windows, and macOS, so
  regressions are caught automatically.
- Type checking and coverage. Static type checking ("mypy") and test-coverage
  reporting ("pytest-cov") were introduced for the modular core, domain,
  services, and utils packages, and several latent type issues uncovered in
  those packages were fixed.
- Internal refactor of the main window. The large "MainWindow" class was
  broken up one concern at a time into focused controllers for content
  download/sync, verse navigation, and search, with new unit tests for each.
  "MainWindow" is now a thinner coordinator; the menus, shortcuts, and
  behaviour are unchanged.
- Dependency and version hygiene. The duplicated development-dependency lists
  were consolidated into a single source of truth with aligned version pins,
  and the declared minimum Python version was corrected from an arbitrary
  "3.15" down to the honest floor the code actually requires, "3.14".
- Cross-platform handling. The scattered operating-system checks were
  centralised behind a small, tested "abib.utils.platform" helper
  (is_windows / is_macos / is_linux / is_windows_10), and the test suite now
  also runs on macOS in CI.
- Documentation. A new "CONTRIBUTING.md" describes the development setup, the
  ruff/mypy/pytest checks, and the build/packaging flow; the long developer
  and Linux notes were moved out of the main source header into "README.md"
  and "CONTRIBUTING.md", and small Help-text wording was polished.

This is a maintenance release that adds a continuous-integration safety net
(ruff, mypy, pytest across Linux, Windows, and macOS), begins modularising
the main window into tested controllers, tidies the dependency and Python
version declarations, centralises cross-platform checks, and improves the
contributor documentation, with no change to features. Built with Python
3.15.0 and PySide6 6.12.0 (64-bit).

Abib v417.43

- Security: Dependency update to address a critical-severity vulnerability
  flagged by GitHub's Dependabot. The "certifi" certificate bundle was
  upgraded from 2026.7.22 to 2026.10.23; all other dependencies were
  refreshed to their latest compatible versions at the same time. This is a
  supporting dependency and brings no change to Abib's features or
  behaviour.

This is a security maintenance release that updates the bundled "certifi"
certificates to close a critical-severity advisory, with no change to
features. Built with Python 3.15.0 and PySide6 6.12.0 (64-bit).

Abib v417.42

- New feature: more powerful Other Works text search. The Study section's
  "Other Works Text Search" was previously a plain, always case-insensitive
  search. It now offers two tick boxes, "Whole words only" and "Case
  sensitive", so you can, for example, find "mercy" on its own without also
  matching "mercyful" or "commercy", or match exact capitalisation such as
  "Mercy" but not "mercy". The options can be combined, take effect
  immediately when toggled, and the existing behaviour (a case-insensitive
  match of any occurrence, including hyphenated line breaks) is unchanged when
  neither box is ticked.

This release makes the Other Works text search more precise by adding
whole-word and case-sensitive matching options. It also incorporates the
v417.41 maintenance changes below, which were never released on their own but
folded into this release. Built with Python 3.15.0 and PySide6 6.12.0
(64-bit).

Abib v417.41 (not released separately; combined into v417.42)

- Maintenance: Code-quality and housekeeping release with no change to
  features or behaviour. Missing licence headers were added to the source
  files and tools that lacked them, so every module now carries the same
  "Abib / Copyright (C) 2003-2026 / SPDX-License-Identifier:
  GPL-3.0-or-later" banner. The licence header in the main entry point was
  also reordered so the SPDX identifier and encoding line sit alongside the
  copyright notice.
- Tidier imports. The PySide6 import lines throughout the application now
  carry "# noinspection PyPackageRequirements" annotations, silencing a
  large batch of spurious IDE warnings about the Qt packages without
  touching any runtime code.
- Documentation polish. A number of small grammar and punctuation
  corrections were made to the in-app Help text and to code comments and
  docstrings (serial commas, subject-verb agreement, and clearer phrasing),
  with no change to the described behaviour.
- Dependency refresh. The test-only "pluggy" dependency was updated to
  1.7.0; this has no effect on the shipped application.

This is a maintenance release that adds consistent licence headers across
the codebase, quiets spurious IDE import warnings, and polishes the Help
text and comments, with no change to features. Built with Python 3.15.0 and
PySide6 6.12.0 (64-bit).

Abib v417.40

Printing improved, but only from the main window.
Selected text there will print. Be careful not to print the whole Bible.
If you want to print from other windows, copy and paste to a word processor.

Abib v417.39

- Smaller installer. The user-interface toolkit was switched from the full
  PySide6 package to PySide6-Essentials, dropping the large PySide6-Addons
  and bundled QtWebEngine/Chromium components that Abib never used. The
  unused "pywin32" package was also removed (Abib only performs plain
  platform string checks and never imports it). Together these noticeably
  reduce the download and installed size with no change to features.
- Leaner build configuration. The packaging specification now explicitly
  excludes the Qt modules Abib does not use (WebEngine, QML/Quick, Charts,
  3D, SQL, Network, OpenGL, PDF, Svg, and others) and strips the Qt
  translation catalogues and unused plugin categories from the bundle, so
  only the components the application actually needs are shipped.
- "Open Work" button improvement. The "Open Work" button (and its Ctrl+L
  shortcut) now opens whatever title is shown in the "Other Works" selector,
  even on the first run and after a change of downloaded books. Previously it
  did nothing when no last-read work was remembered or when the remembered
  title was no longer present.

This release focuses on reducing the size of the installer by shipping only
the Qt components Abib actually uses, and makes the "Open Work" button open
the currently displayed work reliably on first run. Built with Python 3.15.0
and PySide6 6.12.0 (64-bit).



Abib v417.38

- New feature: On-demand "Other Works" library. The optional library of
  additional texts (the Puritan, Reformed, and reference works) is no
  longer bundled inside the installer. Only "The Pilgrim's Progress" now
  ships with Abib as an always-available seed book, so the application
  still works fully offline on first run. Every other title is downloaded
  on demand from a separate GitHub content repository
  (Abib-ops/Abib-OtherWorks) into your personal Abib folder
  (on Windows, %APPDATA%\Abib\Other Works). This keeps the installer
  smaller and lets the catalogue of works grow without needing a new
  release of the application.
- Choose your own books. A new "Update Other Works..." item on the Study
  menu opens a dialog listing every available title with a tick box, so
  you can select exactly which books you want and download only those.
  Your choice is remembered, and a background check on startup keeps the
  books you have chosen up to date. Downloads are efficient: a manifest
  with per-file checksums means only new or changed books are fetched,
  and each file is verified after download before it is put in place.
- Download progress. The on-demand download now shows a green progress
  bar reporting "X of Y books", counting the books themselves and
  excluding the hidden companion index files, so the number matches what
  you actually selected. After a download the Other Works list refreshes
  in place without restarting the application and without popping the
  reader window open.
- Simplified Other Works handling. The old per-book "show/hide" list in
  the Settings menu has been removed, since which books are present is now
  governed entirely by what you choose to download. Every downloaded work
  (and the bundled Pilgrim's Progress) is always listed in the reader and
  is searchable.
- UI tidy-ups: In the Help menu, "Settings" now opens the Settings dialog
  directly, instead of going through an intermediate "Open Settings..."
  item. The redundant Light/Dark theme selector was removed from the
  Settings dialog; the theme is still toggled from the main window's
  Light/Dark button as before.

This release moves the optional "Other Works" library out of the
installer and delivers it on demand: only Pilgrim's Progress is bundled,
and additional books are chosen and downloaded individually from a
separate content repository into your personal Abib folder, with a
progress bar and automatic updates. Built with Python 3.15.0 and
PySide6 6.12.0 (64-bit).

Abib v417.37

- Maintenance: Routine upkeep with no change to features or behaviour.
  The application version was bumped to 417.37 and the build date
  updated. The Python runtime was upgraded to 3.15.0, and the project's
  minimum required Python was raised to 3.15. The user-interface toolkit
  PySide6 (with its shiboken6, addons, and essentials components) was
  upgraded from 6.11.2 to 6.12.0, which also brought in the pyside6-pdf
  and pyside6-webengine 6.12.0.140 components. Other bundled dependencies
  were refreshed too - charset-normalizer to 3.5.2,
  pyinstaller-hooks-contrib to 2026.8, and iniconfig to 2.3.1. TOML
  configuration is now read with the standard-library "tomllib" module,
  so the third party "tomli" dependency is no longer required.
- Code modernisation: Took advantage of the newer Python baseline to
  tidy the codebase, with no change to behaviour. The obfuscated
  single-element "islice" indexing idiom was replaced with direct list
  indexing on the navigation and search hot paths; quoted forward-
  reference annotations were dropped now that annotations evaluate
  lazily; the window event handlers and a helper were given precise
  types (QCloseEvent, QMoveEvent, QResizeEvent) in place of loose "Any";
  the operating-system detection was converted to a match/case block; and
  a shared "WordSet" type alias was introduced to replace the repeated
  "dict[str, set]" search annotations across several modules. The now
  redundant "from __future__ import annotations" import was removed from
  every module across the source, tests, and tools, since annotations
  evaluate lazily by default on this baseline. Several unnecessary
  "cast(Any, ...)" wrappers were trimmed now that the PySide6 6.12 type
  stubs make them redundant (the remaining casts cover genuine dynamic or
  platform-specific cases), and a helper's parameter type was tightened.
  The two developer helper scripts in the tools folder were modernised to
  use pathlib in place of os.path.

This release is a small maintenance update that upgrades the runtime to
Python 3.15, refreshes bundled dependencies, and modernises the codebase,
with no change to features or behaviour. Built with Python 3.15.0 and
PySide6 6.12.0 (64-bit).

Abib v417.36

- UI polish: The start of the text in the main-window combo boxes (the
  Book, Chapter, and Verse selectors and the Other Works list) now lines
  up vertically with the label text of the main-window buttons. Matching
  left padding was applied to the combo boxes and buttons, and the combo
  boxes use a read-only inner line edit with matching text margins so
  their text begins at the same horizontal position as the buttons.
- Dark mode polish: The coloured main-window buttons and combo boxes
  (the green Book/Chapter/Verse and OK/Back/Forward controls, the orange
  Find controls, the yellow Book/Chapter steppers, and the pink Other
  Works controls) now recolour correctly for the active theme. In dark
  mode they drop their pale light-mode backgrounds so they match the
  surrounding dark controls, and instead show their identifying colour as
  brighter, easy-to-read text; light mode keeps the familiar coloured
  backgrounds. The recolouring is reapplied automatically whenever you
  toggle between light and dark themes.

This release is a small user-interface polish update that vertically
aligns the start of the combo-box text with the button text and improves
the dark-mode colouring of the main-window buttons and combo boxes, with
no change to features or behaviour. Built with Python 3.14.7 and PySide6
6.11.2 (64-bit).

Abib v417.35

- New feature: Strong's / original-language lookup. A new "Strong's
  Lookup" button (also Ctrl+Shift+S) opens a dedicated window that shows
  the original Hebrew and Greek words behind the King James text. The
  tagged words of the current verse are listed as clickable links labelled
  with their Strong's numbers; clicking a word (or typing a code such as
  H0430 or G3056) shows its dictionary entry - the original-script lemma,
  transliteration, pronunciation, short and long definitions, and how many
  times the number occurs in the Bible. The window follows the verse you
  move to in the Bible window and supports Ctrl++/Ctrl+- font zoom, with
  its position, size, and font size remembered between runs.
- The lookup builds on the earlier StrongsService/strongs.sqlite work: a
  "Find all occurrences" button lists every verse containing a given
  Strong's number in the normal Search Results window, where each row is a
  clickable verse (with the tagged word highlighted) that jumps the Bible
  window to it, exactly like an ordinary text search.
- Attribution: the Strong's-tagged KJV text is from Bolls Life
  (bolls.life); the Strong's Hebrew and Greek dictionaries are from
  OpenScriptures (HebrewLexicon and StrongsGreekDictionary), licensed
  CC BY-SA 4.0. See HELP.txt for details.
- Maintenance: Upgraded bundled dependencies - idna to 3.20, PyInstaller
  to 6.22.3, and urllib3 to 2.8.0.

This release adds a Strong's / original-language lookup window for
exploring the Hebrew and Greek behind the KJV, including per-word
dictionary entries and a "find all occurrences" search by Strong's number.
Built with Python 3.14.7 and PySide6 6.11.2 (64-bit).

Abib v417.34

- Maintenance: Internal code clean-up with no change to behaviour. The
  monolithic main-window class was broken up into focused collaborators -
  the search engine now lives in its own service, and theming and the
  Search Results / Other Works window handling were moved into dedicated
  controllers - making the code smaller and easier to maintain.
- Maintenance: The search engine no longer reaches back into global state;
  its runtime data now flows through an explicit context object, and the
  live-window handle is passed in rather than read from a module global.
- Maintenance: Removed silent exception swallowing in favour of proper
  logging, deleted dead code and leftover debug remnants, promoted internal
  helpers to clean public names, and applied consistent PEP 8 naming and
  named constants in place of magic numbers.

This release is a maintenance update focused on code quality and
maintainability, with no change to features or behaviour. Built with
Python 3.14.7 and PySide6 6.11.2 (64-bit).

Abib v417.33

- Bug fix: Scripture references in the "Other Works" library that use the
  older roman-numeral style (for example, "Rom. xii. 17") are now detected
  even when the chapter and verse are split across a line break. Previously
  the reference parser refused to cross a line break between the chapter
  and the verse, so these older typeset references were silently ignored
  and never became clickable. The parser now allows a single line break at
  that point, while still refusing to join text across a blank line so
  unrelated numbers in the following paragraph are not swallowed.
- Maintenance: The reference parser version was bumped, and the precomputed
  "Other Works" reference companion files were regenerated so the newly
  detected roman-style references appear throughout the library.

This release fixes detection of older roman-numeral scripture references
that are split across a line break in the "Other Works" library. Built with
Python 3.14.7 and PySide6 6.11.2 (64-bit).

Abib v417.32

- New feature: Other Works references. A new "Other Works References"
  entry on the "Study" menu opens a window that finds every place in
  your enabled "Other Works" library that cites a given Bible reference.
  Enter a book, chapter and verse, and the window searches across all
  enabled works (using their precomputed reference companions) and lists
  the matching occurrences grouped by verse. Clicking an occurrence opens
  the relevant work and jumps straight to the cited passage, selecting the
  exact character range of the reference in the reader.
- The reference index respects the same "show work" selection used
  elsewhere, and it rebuilds automatically when you enable or disable
  works in Settings so the results always match your current library.
- New feature: Other Works text search. A companion "Other Works Text
  Search" entry on the "Study" menu opens a window that searches the plain
  text of your enabled "Other Works" library for a word or phrase. The
  search is case-insensitive and matches literal text (single words or
  multi-word phrases), listing each occurrence with a concise snippet of
  the surrounding text. Clicking an occurrence opens the relevant work and
  jumps straight to the matched text, selecting its exact character range
  in the reader. Like the reference browser, it honours the current "show
  work" selection so disabled works are skipped.
- Tests: Added coverage for the Other Works reference index (building,
  reference-key handling, occurrence extraction), the reference window
  (searching, grouping, empty state, and occurrence payloads), the reader's
  jump-to-reference-offset behaviour, and the main-window integration that
  opens a work and navigates to the cited range. Also added coverage for
  the Other Works text-search service (case-insensitive and phrase
  matching, disabled-work exclusion, offsets and snippets) and its window.

This release adds an "Other Works References" browser and an "Other Works
Text Search" window for finding and jumping to Bible references and to
literal text across the enabled Other Works library. Built with Python
3.14.7 and PySide6 6.11.2 (64-bit).

Please note: this entry is presented as is, in a fairly raw state.
Apologies for the rough nature of it; it is offered here for now and will
hopefully be tidied up and refined in a later release.

Abib v417.31

- New feature: a Bible concordance, accessed from a new "Study" menu whose
  "Concordance" entry opens a dedicated window that indexes every word of
  the KJV text. The left pane lists each word alphabetically with its
  total number of occurrences (common stop words such as "the", "and" and
  "of" are omitted to keep the list useful), and the right pane shows every
  reference and verse for the selected word. A filter box at the top narrows
  the word list as you type; typing two or more words instead performs an
  on-demand whole-word phrase search across the whole Bible. Clicking a
  reference jumps the main window straight to that verse, pushing the
  current location onto the Back history so you can return with Back (F5).
- Tests: Added coverage for the concordance service (word and phrase
  indexing, stop-word handling, reference formatting), the concordance
  window (filtering, entry selection, and reference activation), and the
  main-window integration that navigates to a clicked reference.

This release adds a Bible concordance for browsing and searching every
word and phrase in the KJV text. Built with Python 3.14.7 and PySide6
6.11.2 (64-bit).

Abib v417.30

- Bug fix: Search (Find) in the "Other Works" reader now finds phrases that
  wrap across a line break. Because QPlainTextEdit.find cannot match past a
  line boundary, a phrase such as "as many lives as a cat" was missed
  whenever a line break fell between two of its words. Find now runs its own
  search: it strips CR/LF from the search term and joins the term's words
  with a whitespace pattern (\s+), so any spaces, tabs, or line breaks
  between them match, then selects the result in the reader. Case-sensitive
  and whole-word options still apply, and Find still wraps around the
  document in both directions.
- Maintenance: Type-checker clean-ups with no change to behaviour. Find-flag
  handling in the reader's search dialog is now correctly typed, and the
  raw-search helpers copy their generator into a local variable before
  advancing it so the static analyser can narrow its type.
- Maintenance: Build tooling refresh. pyinstaller-hooks-contrib upgraded
  from 2026.6 to 2026.7.

This release fixes cross-line searching in the "Other Works" reader and
refreshes build tooling. Built with Python 3.14.7 and PySide6 6.11.2
(64-bit).

Abib v417.29

- Runtime: Python upgraded from 3.14.6 to 3.14.7 (64-bit).
- Maintenance: Dependency and build-tooling refresh. PySide6 (and its
  shiboken6, pyside6-essentials, and pyside6-addons components) upgraded from
  6.11.1 to 6.11.2, charset-normalizer from 3.5.0 to 3.5.1, idna from 3.18 to
  3.19, pygments from 2.20.0 to 2.21.0, and pyinstaller from 6.22.0 to 6.22.2.
  Dependencies refreshed via uv sync --all-extras --upgrade.
- No user-facing behaviour changes; all existing tests continue to pass.

This is a maintenance release that upgrades the Python runtime and refreshes
dependencies and build tooling. Built with Python 3.14.7 and PySide6 6.11.2
(64-bit).

Abib v417.28

- UI: In Dark mode the coloured toolbar controls keep their light
  backgrounds, so their text is now pinned to dark (#000000) to stay
  readable (previously it could render light-on-light and become hard to
  see). This applies to the Book/Chapter/Verse drop-downs, the F2
  verse-entry box, and it's OK button, the Find/Find Next buttons, the
  dual-purpose Back/Forward buttons, the Book/Chapter navigation buttons,
  and the "Other Works" controls (the works drop-down, Last Work, and
  Search Work).

This release fixes Dark-mode readability of the coloured toolbar controls.
Built with Python 3.14.6 and PySide6 6.11.1 (64-bit).

Abib v417.27

- UI: The main-window controls are now colour-coded into visual groups to
  make the toolbar easier to scan. The Book, Chapter, and Verse drop-downs,
  the F2 verse-entry box, and it's OK button share a pale green shade; the
  Find and Find Next buttons are light-orange; the Back and Forward buttons
  use a slightly darker green to signal their dual-purpose nature; the
  Book-, Book+, Chapter- and Chapter+ navigation buttons are light yellow;
  and the bottom-line "Other Works" controls (the works drop-down, Last Work
  and Search Work) are light pink.
- Bug fix: The "Other Works" reader Search (Find) function silently did
  nothing when a search was run. _ReaderFindDialog.build_flags() now returns
  a typed QTextDocument.FindFlag(0) base (ORing in the enum members) instead
  of a plain integer 0. Newer PySide6 builds reject a plain int for
  QPlainTextEdit.find(text, options) and raise a TypeError that was being
  swallowed, so no match was ever selected.
- Added regression tests covering the typed find-flag return value, Find
  Next selection and advancement, and case-sensitive searching in the
  reader.

This release adds UI colour grouping and a Search bug fix. Built with
Python 3.14.6 and PySide6 6.11.1 (64-bit).

Abib v417.26

- Bug fix: The remembered Search Results window width (the
  "search_results_width" setting in settings.json) is no longer overwritten
  with the window's small ~120px default width. The previous "_positioning"
  guard (v417.25) was timing-dependent: Qt could deliver the transient
  resize event after the guard had already been reset, and the width was
  also saved on application close even when the Search Results window had
  never been opened during the session.
- resizeEvent() now persists the width only for genuine, user-driven
  (spontaneous) resize events; the non-spontaneous resize events produced by
  programmatic show()/setGeometry calls are ignored, so Qt's transient
  natural size can no longer leak into the setting.
- save_width() now refuses to persist the width when the window is not
  visible, so closing the application without ever opening the Search
  Results window can no longer overwrite the saved preference.
- Added unit tests covering the new save_width guards (skipped when hidden,
  skipped while positioning, and persisted when visible).

This is a bug-fix release. Built with Python 3.14.6 and PySide6 6.11.1
(64-bit).

Abib v417.25

- Bug fix: The remembered Search Results window width (the
  "search_results_width" setting in settings.json) is no longer overwritten
  with the window's transient ~100px natural size. Previously, when the
  Search Results window was shown and positioned programmatically, Qt briefly
  laid the widget out at its small default size and fired a resize event,
  which saved that tiny width over the user's chosen preference.
- Introduced a "_positioning" guard flag on SearchResultsWindow. While the
  window is being shown and positioned programmatically, save_width() and
  resizeEvent() now skip persisting the width, so only genuine, user-driven
  resizes are saved. The flag is set around the show()/positioning sequence in
  Abib.update_search_results_panel() and always reset afterwards.
- Dependencies: charset-normalizer upgraded from 3.4.9 to 3.5.0, pyinstaller
  upgraded from 6.21.0 to 6.22.0, and setuptools upgraded from 83.0.0 to
  84.0.0. Dependencies refreshed via uv sync --all-extras --upgrade.

This is a bug-fix release that also refreshes build tooling and dependencies.
Built with Python 3.14.6 and PySide6 6.11.1 (64-bit).

Abib v417.24

- Maintenance: Project-wide code-quality clean-up. Resolved a large batch of
  Ruff lint findings across the application, tools, and tests without changing
  any user-facing behaviour. This included narrowing broad "except Exception"
  handlers to the specific errors that can actually occur (BLE001),
  collapsing nested "if" statements into single combined conditions (SIM102),
  returning boolean conditions directly (SIM103), removing redundant
  ".keys()" calls when iterating dictionaries (SIM118), dropping unnecessary
  inner "list()" calls inside "sorted()" (C414), preferring "TypeError" for
  invalid-type guards (TRY004), using "!=" instead of a negated "==" (SIM201),
  prefixing unused unpacked variables with an underscore (RUF059), replacing
  the builtin "exit()" with "sys.exit()" (PLR1722), passing a timezone to
  "datetime.now()" (DTZ005), and other minor tidy-ups.
- Added a Ruff per-file ignore for the intentionally CamelCase main module
  "src/abib/Abib.py" (N999), since renaming it would break the application's
  imports and packaging.
- Dependencies: certifi upgraded from 2026.6.17 to 2026.7.22 and packaging
  upgraded from 26.2 to 26.3.

No user-facing feature changes in this release; this is a maintenance
release focused on code quality and dependency currency. Built with
Python 3.14.6 and PySide6 6.11.1 (64-bit).

Abib v417.23

- Feature: The Find/Search Results panel is now a separate window that docks
  to the right-hand side of the main window instead of being embedded inside
  it. The window follows the main window when it is moved or resized.
- The main window's width is now capped while the Search Results window is
  visible so that the results window always fits on screen; a maximised or
  fullscreen main window is automatically reduced to make room. The cap is
  released again when the results window is hidden.
- The remembered Search Results width (search_results_width) is now used to
  size the separate window and is still saved on resize and on application
  close.

Abib v417.22

- Feature: The Find/Search Results panel width is now persistent. When you
  drag the dockable Search Results panel wider to read full verses, that
  width is remembered and reapplied the next time the panel is shown and on
  the next session.
- The width is stored in settings.json under the new "search_results_width"
  key (default 400 pixels), with validation to reject non-positive or
  excessively large values (clamped to a sane 1–10000 range).
- Added get_search_results_width / update_search_results_width accessors to
  SettingsService, and a matching default in core/config.py.
- SearchResultsDock now saves its width on resize and on application close;
  the main window restores the saved width via resizeDocks each time the
  panel is shown.
- Added 4 unit tests covering the new width accessors (default value,
  update, invalid-value rejection, and invalid-stored fallback). Full test
  suite passes.

No dependency changes in this release. Built with Python 3.14.6 and
PySide6 6.11.1 (64-bit).

Abib v417.21

charset-normalizer upgraded from 3.4.7 to 3.4.9.
setuptools upgraded from 82.0.1 to 83.0.0.
typing-extensions upgraded from 4.15.0 to 4.16.0.
Dependencies refreshed via uv sync --all-extras --upgrade.

No user-facing feature changes in this release; this is a maintenance
release to keep Abib current with the latest build tooling and
dependencies. Built with Python 3.14.6 and PySide6 6.11.1 (64-bit).

Abib v417.20

- Bugfix: Fixed Raw and Whole-words search highlighting that started at the
  wrong character when a verse was reached by clicking it in the Search
  Results panel (or via history navigation). For example, searching Raw for
  "cedars of Lebanon" and then clicking the Isaiah 2:13 result highlighted
  the wrong characters.
- Root cause: single-highlight search modes store match positions as
  search-text indices, which must be converted to display-text offsets. This
  conversion previously ran only on the Find path, so the results-click /
  history path reused stale offsets left over from the previously highlighted
  match (the first hit follows several Unicode-italic characters, producing a
  non-zero offset). The display-text highlight offsets are now recomputed for
  the clicked verse, mirroring the Find path.
- Added a regression test (test_raw_result_click_recomputes_highlight_offsets)
  covering this case. All 67 tests pass.

No dependency changes in this release. Built with Python 3.14.6 and
PySide6 6.11.1 (64-bit).

Abib v417.19

certifi upgraded from 2026.5.20 to 2026.6.17.
pytest upgraded from 9.1.0 to 9.1.1.
Dependencies refreshed via uv sync --all-extras --upgrade.

No user-facing feature changes in this release; this is a maintenance
release to keep Abib current with the latest build tooling and
dependencies. Built with Python 3.14.6 and PySide6 6.11.1 (64-bit).

Abib v417.18

pyinstaller upgraded from 6.20.0 to 6.21.0.
pytest upgraded from 9.0.3 to 9.1.0.
Dependencies refreshed via uv sync --all-extras --upgrade.

No user-facing feature changes in this release; this is a maintenance
release to keep Abib current with the latest build tooling and
dependencies. Built with Python 3.14.6 and PySide6 6.11.1 (64-bit).

Abib v417.17

Python upgraded from 3.14.5 to 3.14.6 (64-bit).
pyinstaller-hooks-contrib upgraded from 2026.5 to 2026.6.
Dependencies refreshed via uv sync --all-extras --upgrade.

Internal improvements to the automated test suite:
- Fixed a crash (access violation) that could occur when running the full
  test suite, caused by tests replacing the real Qt modules with mocks.
- Tests now run against real PySide6 in headless (offscreen) mode, making
  the suite more reliable. All 66 tests pass on Python 3.14.6.

No user-facing feature changes in this release; this is a maintenance
release to keep Abib current with the latest Python and dependencies.

Abib v417.16

pywin32 upgraded from 311 to 312.
idna from 3.16 to 3.18.

Some changes to the way that "Find" works with "Any of the words", so that
some common words may be ignored. Please be aware that complex searches
with many words may require a waiting period before the results are shown.

This version may still contain bugs that I am not aware of, but I believe it
to be better than the previous version. More work will continue by His grace.

Abib v417.15
Search Results panel introduced.

Abib v417.14
- Version has corrected 'Find' bugs and made minor improvements.

Abib v417.13
- The positioning of the Settings window was changed.

Abib v417.12
- Bugfix: The ValueError caused by using list lookups in a tuple of tuples
  was fixed by changing all `sh.Info.index([...])` calls to use tuples
  instead of lists. The fix was verified by running all tests successfully
  and manual inspection. Navigation functions no longer trigger the error.

- The status bar issue showing "Occurrence 0/0 of ..." during direct
  scripture lookups was fixed. Navigation history was improved to restore
  search-related status correctly. Verification included a reproduction
  script and passing all unit tests.

Abib v417.11
- Optimized application startup performance by replacing sequential file
  I/O with bulk reading methods.
- Drastically improved search speed and efficiency by using in-memory text
  buffers and pre-compiled regex patterns.
- Introduced a reverse-lookup dictionary for O(1) verse-to-line mapping,
  eliminating UI lag during navigation.
- Fixed a UI bug where search occurrence details in the status bar were
  being cleared prematurely.
- Enhanced text processing utilities, including a significantly faster
  punctuation counter and optimised string squeezing.
- Resolved a library shadowing conflict by renaming the internal roman
  utility to roman_utils.py.
- Improved UI responsiveness by moving window geometry persistence to the
  application close event.
- Streamlined settings management to use cached values instead of
  repetitive disk reads.
- Refactored core data structures to use more efficient sets and tuple
  comprehensions.

Abib v417.10
Used "uvx ruff check . --fix" to identify and fix linter errors.
Fixed another bug in the scripture reference parser.

Abib v417.09
Disabled highlighting for three documentation files by adding them to an
ignore list. That is the HELP.txt, README.txt, and COPYING files.

Verified code changes and file deletions successfully.

Adjusted bible_data.json to match that of KJV_PCE.txt so that the text is
consistent with the KJV_PCE text that appears in the main Bible window.

The bible_data.json text is what appears in the popup windows when the mouse
hovers over highlighted scripture references.

Abib v417.08
The Help, Readme, and Licence file now open in a new window.

Abib v417.07
Address issue of icon files not being found in the installer.

Abib v417.06
Removed more unnecessary files from the installer.

Abib v417.05
Removed unneeded files from the installer.

Abib v417.04
Tidy up of the GitHub repository.

Abib v417.03

Summary of Changes (Session 2026-05-15)

Today's session focused on a major architectural refactoring of the Abib
codebase to improve maintainability, type safety, and build reliability.
The primary goal was to decompose the massive Abib.py file and reorganise
the project into a modern, modular Python package.

1. Architectural Refactoring & Modularisation
•
UI Decomposition: Extracted large components from Abib.py into a new ui/
package. This included creating gill_window.py for commentary, highlighter.py
for syntax highlighting, and settings_dialog.py for configuration management.
•
Business Logic Extraction: Moved core algorithms and text processing from
Abib.py and fcs.py into dedicated domain/ and services/ packages. Key
additions include bible_search_service.py and scripture_refs.py.
•
Utility Consolidation: Created a centralised utils/ package (submodules for
text, files, roman, and ui) to house shared helper functions, reducing
duplication across the project.
•
Entry Point Refactoring: Updated app.py and Abib.py to support the new
modular structure, using deferred imports where necessary to prevent
circular dependencies.

2. Code Quality & Maintenance
•
Type Hinting Sweep: Added comprehensive PEP 484 type hints across the
entire codebase (fcs.py, shared.py, Abib.py, etc.) to improve IDE support
and catch potential bugs.
•
Naming Standardisation: Renamed several cryptically named functions
(e.g. sme, findf3_ww_1) to descriptive, PEP 8-compliant names
(e.g. display_devotional, find_whole_word_single).
•
Linter Fixes: Resolved many linter warnings related to unused imports and
potential NoneType attribute access, particularly in window closure logic.

3. Build & Dependency Management
•
uv Integration: Fully transitioned dependency management and development
workflows to uv. Updated pyproject.toml to explicitly define package data
and recursive asset inclusion.
•
Path Resolution Fixes: Enhanced file utility functions to automatically
resolve paths relative to the application's base directory, fixing
FileNotFoundError issues when running from different working directories.
•
Deployment Updates: Overhauled 'Abib.spec' (PyInstaller) and
64Bit_for_Abib.iss (Inno Setup) to reflect the new directory structure,
ensuring that assets like Bible texts, images, and fonts are correctly
bundled in the installer.

4. Documentation & Legal
•
README Modernization: Updated README.md with the new project structure,
uv usage instructions, and experimental Linux support notes.
•
Copyright Updates: Updated copyright strings to "2003–2026 The Abib
Contributors" in README.md and src/abib/data/README.txt.

5. Verification
•
Maintained a passing test suite throughout the refactor. All 39 tests
(UI, scripture references, and reading plans) are passing.
•
Verified that the application correctly locates its data files in both
development and "frozen" (compiled) modes.

Abib v416.11
Upgraded to python 3.14.5.

abib v416.11
├── pyside6 v6.11.1
│   ├── pyside6-addons v6.11.1
│   │   ├── pyside6-essentials v6.11.1
│   │   │   └── shiboken6 v6.11.1
│   │   └── shiboken6 v6.11.1
│   ├── pyside6-essentials v6.11.1 (*)
│   └── shiboken6 v6.11.1
├── pywin32 v311
├── pywin32-ctypes v0.2.3
├── requests v2.34.2
│   ├── certifi v2026.4.22
│   ├── charset-normalizer v3.4.7
│   ├── idna v3.15
│   └── urllib3 v2.7.0
├── roman v5.2
├── pyinstaller v6.20.0 (extra: dev)
│   ├── altgraph v0.17.5
│   ├── packaging v26.2
│   ├── pefile v2024.8.26
│   ├── pyinstaller-hooks-contrib v2026.5
│   │   ├── packaging v26.2
│   │   └── setuptools v82.0.1
│   ├── pywin32-ctypes v0.2.3
│   └── setuptools v82.0.1
└── pytest v9.0.3 (extra: dev)
    ├── colorama v0.4.6
    ├── iniconfig v2.3.0
    ├── packaging v26.2
    ├── pluggy v1.6.0
    └── pygments v2.20.0
(*) Package tree already displayed

Abib v416.10
Help file changes.

Abib v416.09
Fix for the "Check for updates now" button.

Abib v416.08
Change to the message sent if there is no update available.

Abib v416.07
Security vulerability discovered in the urllib3 package.
urllib3 updated to 2.7.0.

Changed the text of the Commentary button to "Gill's Commentary"

Abib v416.06
New build process using uv.

Abib v416.05
Updated pyproject.toml to include Windows-specific dependencies (pywin32, pywin32-ctypes).
Removed pyttsx3 dependency as it is unused in the project.
Successfully removed requirements.txt after migrating all dependencies to pyproject.toml.

Abib v416.03
Some minor adjustments made to the code.

Abib v416.02
Since version 415.30, Abib has undergone significant modernisation and stabilisation.
The most notable changes include a major structural refactoring, the transition to a
service-oriented architecture for settings management, and the resolution of several
critical UI-related bugs.

Implemented missing methods in SettingsService to fix AttributeErrors.
Added unit tests and updated SecondaryWindow to use these methods.
Devotional and Commentary windows now open correctly.

Abib v416.01
The project was refactored to a modular structure with core logic and services separated
into dedicated modules. A new pyproject.toml replaced requirements.txt for dependency management.
All tests passed successfully, confirming correct functionality after refactoring.
This was not working correctly as published on GitHub.

Abib v415.30
Key Details of the Upgrades:

Wheel & PyInstaller: Both received significant updates on April 22, 2026.
These are critical for the project's build and packaging process.

Security & Connectivity: certifi and idna were updated to their latest April 2026 releases,
ensuring up-to-date SSL certificates and domain name handling.

Standards: packaging was bumped to version 26.2 to maintain compatibility
with the latest Python packaging standards.

Abib v415.29
Fixed "Wheel Event" error.

Abib v415.28
Minor maintenance update.
packaging updated to 26.1 (26.0)
python updated to 3.14.4 (3.14.3)
requirements.txt updated.

Abib v415.27
Summary
•
Updated pytest from 9.0.2 to 9.0.3.
Changes
•
Modified requirements.txt to bump pytest version to 9.0.3.
Verification
•
Ran pip install pytest==9.0.3 which succeeded.
•
Verified version with pytest --version (output: pytest 9.0.3).

Abib v415.26
Bumped charset-normalizer to 3.4.7
and
pyinstaller-hooks-contrib to 2026.4
requirements.txt updated.

Abib v415.25
Bumped pygments from 2.19.2 to 2.20.0,
and requests from 2.33.0 to 2.33.1.
requirements.txt updated.

Abib v415.24
Fixed Menu Titles Visibility in Dark Mode.

Abib v415.23
Minor bugfix in requirements.txt.
pypiwin32==223; platform_system == "Windows"

Abib v415.22
Minor correction to SME devotional.
Bumped requests from 2.32.5 to 2.33.0.
requirements.txt updated.
altgraph==0.17.5
certifi==2026.2.25
charset-normalizer==3.4.6
colorama==0.4.6
comtypes==1.4.16
idna==3.11
iniconfig==2.3.0
packaging==26.0
pefile==2024.8.26
pluggy==1.6.0
Pygments==2.19.2
pyinstaller==6.19.0
pyinstaller-hooks-contrib==2026.3
pypiwin32==223
PySide6==6.11.0
PySide6_Addons==6.11.0
PySide6_Essentials==6.11.0
pytest==9.0.2
pyttsx3==2.99
requests==2.33.0
roman==5.2
setuptools==82.0.1
shiboken6==6.11.0
urllib3==2.6.3
wheel==0.46.3
# Windows-only dependencies
pywin32; sys_platform == 'win32'
pywin32-ctypes==0.2.3; sys_platform == 'win32'

Abib v415.21
Changed "Screenshot.jpg" to something new.
Added a File menu shortcut to GitHub Releases.


Abib v415.20
This version should update programmatically with the new updater.py code in v415.19.
Python is now 3.14.3, and some requirements.txt files were changed.

Update with a click of the "Check for updates now" button in Settings.

Abib v415.19
Manual Installation of v415.19: You must manually install v415.19
(the version containing the new updater.py code). If you try to update
from v415.18 to v415.19 using the built-in update tool, you will still
be executing the old update logic (from v415.18), which is what was failing.

I know this is a pain, but it is the only way to fix the problem.

So, please use "Add or remove programs" to uninstall v415.18, or your actual
earlier version, then download and install v415.19 manually.

Later versions of Abib will include the new updater.py code which should
fix the problem.

HOWEVER, if you are using the built-in update tool, you will still be
executing the old update logic (from v415.18 and earlier versions), and it
will fail. So, once you have manually uninstalled v415.18 or earlier and
downloaded and installed v415.19 (or later) manually, the next new version
will hopefully update programmatically with the new updater.py code in v415.19+.

IMPORTANT: If you find that the Abib.exe file is still running after you
manually uninstall v415.18 or earlier, you will need to start Task Manager
and kill the Abib.exe process manually.

The check for updates on start-up has been removed - to update, click the
"Check for updates now" button in Settings.

Abib v415.18
Security update, done right.

Abib v415.17
Security update.

Abib v415.16
Another dependabot security issue, this time with 'wheel', now at 0.46.3.

Abib v415.15
Security update.
urllib3 updated to 2.6.3

Abib v415.14
A bug was observed during the now completed, proofreading of
"Nave's Topical Bible".

Confirmed the bug: `_CONTINUATION_RE` in `scripture.py` greedily matches
the leading digit of a numbered book (like "3" in "3Jo") as a verse
continuation from a preceding reference, especially when that preceding
reference is a one-chapter book. This causes "2Jo 1:9; 3Jo 1:11" to be
parsed as "2Jo 1:9" and "2Jo 1:3", while failing to recognise "3Jo 1:11"
because the "3" was consumed.

This issue with incorrect reference identification after one-chapter books
was fixed by refactoring the lookahead check in the scripture reference
parser. A robust heuristic was implemented to correctly detect new numbered
book starts. The fix was verified with comprehensive tests and did not break
standard chapter transitions.

An automated scrolling feature for scripture reference popups was implemented
to prevent popups from obscuring hovered multi-line references.

A new setting was implemented to allow users to choose between unified or
independent font sizes for all windows. The setting includes a checkbox in
the Settings dialog and synchronises font sizes across windows when enabled.
The feature was tested and includes reset functionality to default settings.

Abib v415.13
Some optimisations were made to the code.
Performed a significant refactoring of the main application file, `Abib.py`.
Changes to the Bible reference popup window were made.

Abib v415.12 and 12a
Removed the Calvin Commentary and all 45 calcom files.
Added John Gill's Exposition of the Entire Bible.
The auto-follow option in settings is not recommended. It is not in the last versions.

Abib v415.11
README.md updated.
The font size of the reader window text can now be adjusted Ctrl++ and Ctrl+- to zoom in and out.

Abib v415.10
Ran precompute_refs.py to update "Naves" and checked as far as 'JEWELS'.
Fixed some linter errors in updater.py and Abib.py.
fcs.get_default_settings of settings.json was modified.

Abib v415.09
"Naves" checked and edited to remove some problems, but incomplete.
Update check on startup made optional, "Check for updates now" button was added.

Abib v415.08
Minor bugfix.

Abib v415.07
Some changes were made to improve the startup time.

Abib v415.06
Readme.md updated.
Remove mistakenly committed empty key files.

Abib v415.05
gpg signature added.

Abib v415.04
•
Fixed a problem with the Bible referencing system.

Abib v415.03
•
The requirements.txt file was updated as follows:
altgraph==0.17.5
certifi==2025.11.12
charset-normalizer==3.4.4
colorama==0.4.6
comtypes==1.4.13; sys_platform == 'win32'
idna==3.11
iniconfig==2.3.0
packaging==25.0
pefile==2024.8.26
pluggy==1.6.0
Pygments==2.19.2
pyinstaller==6.17.0
pyinstaller-hooks-contrib==2025.10
PySide6==6.10.1; python_version < '3.14'
PySide6_Addons==6.10.1; python_version < '3.14'
PySide6_Essentials==6.10.1; python_version < '3.14'
pytest==9.0.2
pyttsx3==2.99
requests==2.32.5
roman==5.2
setuptools==80.9.0
shiboken6==6.10.1; python_version < '3.14'
urllib3==2.6.1
wheel==0.45.1

# Windows-only dependencies
pywin32>=308 ; sys_platform == 'win32'    # 308+ has wheels for CPython 3.13
pywin32-ctypes==0.2.3 ; sys_platform == 'win32'
----------------------------------------------------------------------------------------
The CI is failing because Linux cannot install pywin32==311.
Removed the unconditional Windows-only lines and kept only the ; sys_platform == 'win32'
variants (and dropped pypiwin32).
----------------------------------------------------------------------------------------

Abib v415.02
•
pytest                    9.0.2
urllib3                   2.6.1
requirements.txt updated

Abib v415.01
•
Updated to the following versions of the required packages:
because of a Dependabot alert from GitHub: for urllib3 version 2.5.0.

Package                   Version
------------------------- ---------
Python                    3.13.11
altgraph                  0.17.5
certifi                   2025.11.12
charset-normalizer        3.4.4
colorama                  0.4.6
comtypes                  1.4.13
idna                      3.11
iniconfig                 2.3.0
packaging                 25.0
pefile                    2024.8.26
pip                       25.3
pipdeptree                2.30.0
pluggy                    1.6.0
Pygments                  2.19.2
pyinstaller               6.17.0
pyinstaller-hooks-contrib 2025.10
pypiwin32                 223
PySide6                   6.10.1
PySide6_Addons            6.10.1
PySide6_Essentials        6.10.1
pytest                    9.0.1
pyttsx3                   2.99
pywin32                   311
pywin32-ctypes            0.2.3
requests                  2.32.5
roman                     5.2
setuptools                80.9.0
shiboken6                 6.10.1
urllib3                   2.6.0
wheel                     0.45.1

Some changes to the requirements.txt file were made to accommodate the new
versions of the packages.
Changes to the stylesheet to improve the appearance of pushbuttons, comboboxes,
and textboxes.

Extensive editing of the "Other Works texts was carried out to remove
"Verse not found" errors. Sorry, but no Errata sheet was made.

Abib v414.31
•
New tool: tools\find_unknown_bible_abbrevs.py added to the distribution to
scan texts for legacy or uncommon Bible reference styles.
•
Reference clean-up: Ran the tool across the “Other Works” corpus to surface
outdated/variant abbreviations and reference patterns.
•
Dictionary updates: Mapped the discovered forms into the bibledict
dictionary to standardise recognition.
•
Results: Noticeably cleaner references in “Other Works” and far fewer
unidentified/ambiguous abbreviations during lookup and parsing.

Abib v414.30
What’s new in this update
•
Smarter reference recognition: You can now type book names with ordinals
in more natural ways, and Abib will still find them.
◦
Arabic ordinals with suffixes: 1st John 3:16, 2nd Timothy 1:7, 3rd Jn 1:4
◦
Written-out ordinals: First Peter 2:9, Second Corinthians 5:17, Third John 1:2
◦
Hyphenated forms: 1-John 4:8, 2-Kings 2:11, 3-Jn 1:4
•
More abbreviations recognised: Common shortcuts (e.g., gn, lv, nm, dt, 1kgs,
2kgs, pss, prv, qoh, dn, jl, hk, rm, gl, cl, 1tm, 2tm, 1pt, 2pt, pm, rv)
now work across the app.
•
Fewer ambiguous shortcuts: jud now points to Jude (as many users expect),
while Judges remains available as jdg/judg.
•
Extremely short or confusing tokens that could cause wrong matches were reduced.
•
NT-era aliases for OT books were implemented

Bugfix for "Find" book limits not working as they should.

Abib v414.29
Bugfix for "2the" giving 1 Thessalonians in error.
The Commentary button now goes near to the relevant place in the 45 books,
not perfect but better than before.
Jamieson, Fausset, Brown Commentary added.
The Doctrine of the Saints' Perseverance Explained - John Owen added.

Abib v414.28
Added Bíbélì Mímọ́.pdf to the PDF Resources.

Abib v414.27
Added new books to the reader window and to the PDF Resources.
Torrey's New Topical Textbook
Easton's Bible Dictionary

Abib v414.26
Reorganisation of push buttons.

Abib v414.25
Progress bar for slowly loading texts.
Introduce companion files to enable faster loading of texts.
Messing about with problems with restoring the scrolled position all day.

Abib v414.24
Upgrade test.

Abib v414.23
Upgrade test.

Abib v414.22
Urgent bugfix of upgrade error.

Abib v414.21
Bug fix for text search.
Bug fix for the uninstallation process.

Abib v414.20
Search facility added for the "Other Works" text window.
(But it did not work).

Abib v414.19
Another bugfix attempt for Windows 10 dark-mode push-buttons.

Abib v414.18
Attempted bugfix for Windows 10 dark-mode push-buttons.

Abib v414.17
Did something can't remember what

Abib v414.16
README (on GitHub) has links for downloading the individual PDF files.

Abib v414.15
Finished work on "Works of Jonathan Edwards Vol II.txt"
"Last" push-button reduced in size.
Improved the detection of references in the reader texts.

Select the texts you want on your Reader window combo box list,
in the new Help --> Settings > Tick the ones you want.

Moved PDF files to the release section of GitHub.

Abib v414.14
PDF folder included properly.
Work done on Works of Jonathan Edwards Vol II.txt
Added The Works of Thomas Brook to the "pdf" folder.

Abib v414.13
Improved the detection of references that span two lines.
Completed work on Institutes - John Calvin. Also, Arminianism.
Added a new button to the reader window combobox 'Last' to return to the last
viewed file.


Abib v414.12
Many changes, added new books to the reader window.
Work on books and texts ensuring highlighting of the scripture references.

Abib v414.11
Each reader file/book has its own stored screen position and size, plus the scroll position.
So, the settings.json file is now much larger.
The scripture references in the reader window when clicked appear in the main Bible window.
Hover response time slightly improved.

Abib v414.10
Many improvements made to the code.

The way that the "last_read_positions" values are updated and looked up before and
after loading a new text was not robust (In settings.json).
The problem was fixed now works; the last-read positions are now stored in a dictionary
keyed by the book name.
The "Reset to defaults" button now resets all settings to canonical defaults immediately.
The in-memory settings object identity is preserved to update all open components without
recreation. Tooltip text was updated to clarify immediate reset effects and restart
requirements for some settings.

Fixes an issue where a saved per-file reading position contained a typo. The reader now
recognises and migrates the legacy key and correctly restores the saved position. Also,
slightly increases the robustness of the restore timing for huge files.

Abib v414.09
Intermediate version.

Abib v414.08
Fixed the problem with "last_read_position", code now defaults to "0" if not found.
The current code uses "last_read_positions" per file and defaults to 0 when no entry exists.
Safe to ignore or remove the old single-value key from the "settings.json" file.

Found and removed a few spurious '|' characters in the bible_data.json file.
This was showing up in the reader window while hovering over certain references.
Lots of work was done on the book texts, making references work better.

Abib v414.07
Changed README.md to be more concise and less technical.
Improved Dark mode functionality.
Changed the "Calvin" button's name to "Commentaries".
Changed the "The Pilgrim's Progress" combo box to default to the last item viewed.
Fixed the splashscreen bug.
Removed some unnecessary files.

Abib v414.06
Bugfix

Abib v414.05
Uses the spare button for Calvin Commentaries Access.

Abib v414.04
Added 'Commentary on Galatians' and 'Small Catechism' by Martin Luther.
Conceived an addition of a number of PDF format books that I have downloaded.
These will not be part of the standard distribution but will only be on the USB key,
because of the size of the files.

Abib v414.03
Added Charles Hodge's 'Systematic Theology Vol I-III'.

Abib v414.02
Modified the convert_roman_to_integer function to fix a CodeQL issue.
Refactored the code to remove duplicate code.
Modularised the code. Many new modules. Linted the code.

Abib v414.01
New books included.

Abib v413.06
The display font size can no longer be zoomed up and down by holding down
Ctrl and using the mouse wheel. From now on, use Ctrl+- and Ctrl++.
Adjustments made to prevent windows being located outside the screen area over a restart.

Abib v413.05
Same as v413.04 but now really gpg signed.
Which it turned out to be, and is now 'Verified' on GitHub.

Abib v413.04
Same as v413.03 but correctly gpg signed.

Abib v413.03
Release version, bugs fixed, Main Devotional and Pilgrim's Progress windows now preserve their position and size.
The font size is adjustable and persists for the Main and Devotional windows.
Package - - - - - - - - - Version
------------------------- ---------
python                    3.13.9
pip                       25.2
altgraph                  0.17.4
certifi                   2025.10.5
charset-normalizer        3.4.4
idna                      3.11
packaging                 25.0
pefile                    2023.2.7
pip                       25.2
pygame                    2.6.1
pyinstaller               6.16.0
pyinstaller-hooks-contrib 2025.9
PySide6                   6.10.0
PySide6_Addons            6.10.0
PySide6_Essentials        6.10.0
pywin32-ctypes            0.2.3
requests                  2.32.5
roman                     5.1
setuptools                80.9.0  <81  # Pin to avoid pygame warning
shiboken6                 6.10.0
urllib3                   2.5.0

Abib v413.02
Changes made to fix settings.json.

Abib v413.01
Changes to the Devotional, Main, and Pilgrim's Progress windows made by the user should now persist.
But it did not work.

Abib 412.9
Corrected error messages occurring when no internet connection is available at startup.
So, in this case, the update-available check is ignored.

Abib 412.8
Minor refactoring.

Abib v412.7
Upgraded various packages associated with requirements.txt.
These are needed for the pyinstaller build process.
GitHub gave a warning about a security vulnerability:
"setuptools has a path traversal vulnerability in PackageIndex.download that leads to Arbitrary File Write".
This is now fixed.

Abib v412.6
Adjustment to the position of the scripture popup windows to suit 
smaller screens in the Pilgrim's Progress window.

Abib v412.5
Bugfix, fixed non-responsive hovered over references in hypertext used in The Pilgrim's Progress.

Abib v412.4
Pilgrim's Progress improved with highlighted scripture references,
when hovered over with the mouse, the scripture pops up next to the 
text. The Pilgrim's Progress window remembers the user's last position.

Abib v412.3
Refactored PySide6 imports.
The Pilgrim's Progress by John Bunyan window included.
The issue has been addressed that when an invalid 'chapter.verse' input
(specified as a decimal) is entered, the system no longer defaults to
Genesis 1:1. Instead, it now remains on the current line.

Abib v412.2
New module fcs.py created to reduce the size of Abib.py.
Module shared.py created to prevent circular references.

Abib v412.1
Further test to ensure stability.

Abib v411.4
Same as v411.3 for testing purposes.

Abib v411.3
Possibly working upgrade, checks on start-up.

Abib v411.2
Rudimentary command history on passage entry text box introduced.

Abib v411.1
First "Check for updates" version

Abib v410.3
Bug fixed regarding installation.
About.txt changed for cross-platform compatibility.

The current implementation requires that you either provide no arguments or exactly three arguments, in the
following order: font-size, width, and height. By default, these values are set to "14 480 810" respectively.
Consequently, if you only wish to modify the font size, you must supply all three parameters, e.g. "11 480 810"
or "12 480 810." This approach ensures that a wide range of window sizes can be accommodated to suit different screens.

The place to put the arguments:
Right-click on the Windows Abib icon;
click on Properties;
in the Target text box you will see "C:\Program Files\Abib\Abib.exe".
It is after this that you can put your three arguments e.g.
"C:\Program Files\Abib\Abib.exe" 12 400 600

Apply Changes:
- Click Apply and OK to save the changes.

Abib v410.2
Bug fixed concerning incorrect behaviour when entering integer values for verses, that is just the verse number is
entered, and you should go to that verse in the chapter you are in. This was broken because of the addition of the
possibility of using negative numbers, which are interpreted as going back that number of verses, e.g. if you are at
verse 20, and you enter -5, you will go to verse 15.

Abib v410.1
Commentary removed because not ready yet.
First version on GitHub.

Abib409
Two extra arguments allowed for window width and window height.
Possibly two more for window origin, which could be calculated depending on screen size.
Re-write of the F2 display reference section, because the code was hard to understand,
now it is easier to follow and more intuitive to use.
Introduced a sound for errors using the pygame library.
Allowed use of roman numerals in text input references.
Bound single integer entries to apply to the same chapter only.
Changed the ABOUT.txt window to have THE HOLY BIBLE title page.
Much, much more debugging and testing, e.g. miv.ii resolves to Micah 4:2 not 1004.2

Abib408
Devotional, Commentary, and a blank button are added.
The Commentary button is for future use.
Buttons rearranged to accommodate new ones.
Spurgeon's Morning and Evening Readings added.
Some improvements to the F2 reference entry section
(allows "--Eph. 5.12... ").

Abib407
Text highlighting colour bug fixed.
'OK' button for Display verse text entry is added.

Abib406
Minor background improvements.
Slightly improved startup time.

Abib405
Settings feature implemented.
Dark mode option introduced.
Splash screen made optional.
Find dialog text entry box retains focus now.
F2 Display text entry box retains focus now.
Linux and Windows versions have identical code.

Abib404
F2 passage entry invalid text before and after valid entry is now ignored.

Abib403
Splash screen added.
Ensured focus is in the F2 display verse text entry box.

Abib402
Some refactoring and bugfixes.

Abib401
Removed acoustic guitar intro.
Removed all error sounds.
Error messages remain in the status bar a little longer.
Adjustment to Copyright, README, and HELP windows size.

Abib400
Much refactoring of the code.
Possible improvement to the startup time.
Changes to the error sounds.
Short acoustic guitar intro. (To be removed).

Abib399
There is no 399.

Abib398
Corrected many bugs concerning search keys with words that are not in the text.
Rationalised some of the book abbreviations.
Assured centering of the Abib window on startup.
Also, of some of the other windows except.

Abib397
Changes to About, Help, Readme, and Copyright windows.

Abib396
Python 3.13.1 updated version
No real changes

Abib395
Changes to the 'About' window.
Corrected problems with 'Any of the words' search.

Abib394
Is a test version of 393 to check that the installation is correct.

Abib393
Blank lines placed at the end of Revelation to prevent a glitch.

Abib392 (Numbering changed to conform with the Python standards).
Built with Python3.13.0 and PySide6.
Extensively refactored.  Nothing major to the logic.
Except:
Bugfix correcting Back and especially Forward not working properly.

Another bug fixed regarding the following verses; Joshua 15:1,Job 7:1,
Psalm 70:1, Psalm 92:1, Hosea 8:1, and Romans 8:1.
These are all first verses of chapters that start with italicised first
words and were displayed incorrectly when viewed using Back and Forward.

Some changes to the Find process workings and to the highlighting of
the search key.

Abib3.9.1b
Built with Python11.1 and Pyside6 to make the operation faster.
Some changes to the Help Menu.

Abib3.8.5b
Found and corrected a bug preventing, whole word, searches containing
the single letter words "A", "I" and "O".
Fixed the bug preventing a "Whole word" search for words containing a
hyphen, e.g. Beth-lehem.  Will now work with or without the hyphen.
However, Raw searches still require the hyphen.
Some adjustments were made to improve search highlighting.

Abib3.8.4b
Change of sound for 'Not found'
Bug removed around AE and Æ in searches.

Program altered to allow the first or only command line argument,
which will be interpreted as the default font size for the Bible.

This is how to use it (The default font size is 14):

    1) Right-click on the Abib desktop shortcut icon and click on
       Properties.

    2) In the Target text box, leave what is there unchanged, except
       after it put a space then the default font size that you want.
       Like this:

        "C:\Program Files\Abib\Abib.exe" 11 width height

       Here width and height can be adjusted from default values.

    3) Click on Apply, then Continue for Administrative permission, and
       then OK.

    4) If you have another shortcut in the taskbar, you will need to
       unpin it and drag another one there, or Abib will not start up
       with the new default font size.

Abib3.8.3b
Changed the default font to a smaller size, can be adjusted with Ctrl &
mouse wheel.
Fixed the bug affecting highlighting after 'Find' and using passage
dropdown boxes.

Abib3.8.2b
Rearranged push-buttons, some changes to the Book abbreviations to
agree with the abibsoft.com website.  The website is still under
development.

Abib3.8.1b
Adjustments made to ensure Abib takes up less screen real estate.

Abib3.7.4b
Bugfix affecting verses that start with italics, not showing, e.g. Romans 8:1.

Abib3.7.3b
Minor mods - change of name of organisation - from ARK to Abibsoft.

Abib3.7.2b
New method of entering the passage reference provided whilst retaining
the older text entry box.  Highlighting bug removed.

Abib3.7.1b
Some changes made towards a target of getting Digital Signing.
Startup time improved.
The Size of the overall package decreased.

Abib Beta 3.6
Some bugs removed and minor improvements made to regex searching.

Abib Beta 3.5
More reworking of the code and more improvements made to the
highlighting of the 'All' and 'Any' word searches.  These are now
highlighted from the first to the last search keyword in the verse.

The Find Options dialog window has been redesigned.  It is now more
intuitive and easier to understand.

Abib Beta 3.4: Some bad bugs removed, code reworked in the Find
section, some improvements made to the highlighting of the 'All' and
'Any' word searches, but more work is necessary to reach the desired
output.

------------------
Cascadia Mono font
------------------
Please ensure that the Cascadia Mono font is installed on your device.
This will provide for the designed output to occur. (You can do this
before or after you install Abib.)

You will find it here in the 'C:\Program Files\Abib\font' folder.
It is called CascadiaMono and is a Truetype font which works with
Microsoft Windows.

How to install the Cascadia Mono font.
--------------------------------------

For Windows 10: Type 'fonts' into the search box.

Click on Font settings.

Under Add fonts, there is a Drag and Drop to install box.

In 'File Explorer' navigate to 'C:\Program Files\Abib\font' and
there you will see the file CascadiaMono.ttf. Drag the CascadiaMono
file, from inside the font folder, into the box, and it will install
automatically.

If the font is installed already, you will do no harm, you will be
warned with a message and can cancel.

For Windows 11: Do nothing, the CascadiaMono font is built in.

For arch-based Linux distros.
-----------------------------
Do:

$ sudo pacman -S ttf-cascadia-code

For other distributions, you can find the Cascadia Code font as a
standard '.ttf' at:

https://github.com/microsoft/cascadia-code/releases

The file above can be installed on almost every modern operating
system, including Ubuntu. For the latter, double-click on the .ttf
file to open the font manager/preview tool. Hit ‘install’ to install it
on your system.  Thanks to Hal.

Installing the Abib Bible App.
------------------------------

If you have Windows, the installer provided will simply install
everything, just double-click on it, and follow the instructions.

For Linux, copy the whole C:\Program Files\Abib folder to a
USB key and then do the following:

Suppose your username is Andrew or rather andrew, your USB key will most
likely be mounted under /media/andrew/a_volume_name. So first, you need
to get this full path. You can store it in a shell variable to make it easy:

ls /media/andrew

The usb mount point is variable. /media is deprecated in many modern OS. 
Run mount to find the mount point.

See or find the right entry in the output and now save it in the source
directory variable (s_dir):

s_dir=/media/andrew/my_usb_drive

Of course, replace my_usb_drive with the right name. Once you have this,
enter this command:

cp -r "$s_dir"/Abib /home/andrew/.Abib

Possibly /home/username/.Abib where 'username' is replaced with your
Linux username.

Now you can run it by navigating to that folder and doing:

$ python Abib.py

You will need to change a few things to make it work on Linux.

God Bless you.

Photo Credit: Abibofgod.com for the splash screen.

Spurgeon's Morning and Evening Readings obtained from www.spurgeon.org.
Reformatted by Eternal Life Ministries.
Additional Bible-based resources are available at www.spurgeongems.org.

# Copyright 2003–2026 The Abib Contributors
#
# This file is part of Abib Bible Reader.
#
# Abib is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# any later version.
#
# Abib is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with Abib.  If not, see <https://www.gnu.org/licenses/>.
#

Developer notes: Scripture reference indexing
-------------------------------------------
Abib’s scripture utilities use a 1-based contract for all public inputs and outputs:
- resolve_reference(...) returns (book, chapter, verse) as 1-based integers when available.
- calculate_book_line(book, chapter, verse, ...) expects 1-based integers.
Internally, these are converted to 0-based indices only for lookup into shared.Info, which
stores triples as [book_id, chapter_idx, verse_idx] with 0-based indexing.

Examples
- resolve_reference(["Genesis", "1", "1"]) -> (1, 1, 1)
- calculate_book_line(1, 1, 1, _) -> index of [0, 0, 0] in shared.Info


Using the John Gill Bible Commentary
------------------------------------

Abib includes John Gill’s Exposition of the whole Bible in a separate window.

Open the Gill window
- Click the Commentary button in the main window. The Gill window opens as a
  separate (top‑level) window, so you can move/resize it independently.

What it shows
- The window title displays the current reference (e.g. “Gill Commentary —
  Genesis 1:1”). For one‑chapter books the chapter number is omitted.
- Commentary is rendered as HTML using the same font family as the main reader
  and is left‑aligned.

Zoom
- Ctrl++ (or Ctrl+=) to increase font size; Ctrl+- to decrease. The size is
  saved and restored across runs.

Scripture links and popups
- References inside the commentary are highlighted. Hovering shows a small
  popup with verse text and a canonical line (e.g. “Psalms 33:6 KJV”).
- Clicking a reference navigates the main Bible window to that verse.
- Popups match the look/behaviour of the “Other Works” reader.

Auto‑follow setting
- Help → Settings → “Gill: Auto‑follow main window” lets the Gill window follow
  the current Bible verse automatically. Turn it off to let the Gill window stay
  where it is until you change it.

Missing commentary
- When a verse has no Gill entry, the window displays “No commentary for this verse”.

Where the data lives
- Database file: gill.cmt.sqlite (in the application folder).
- Table: commentary (columns: id, book, chapter, fromverse, toverse, data).
- Lookups are performed by (book, chapter, fromverse), with ranged rows handled
  via fromverse ≤ verse ≤ toverse. No precompute step is required.

Saved settings
- The Gill window position/size and its font size are saved in settings.json
  under “gill_commentary_window” and “gill_commentary_font_size”.
