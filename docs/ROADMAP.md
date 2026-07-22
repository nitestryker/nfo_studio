# NFO Studio — Feature Roadmap

> Phased implementation plan. Each phase is self-contained, builds on the
> previous one, and ends with the app in a fully working state.
> Work one phase at a time; don't start the next until the "Done when"
> criteria pass.

**Current state (v1.0):** COMPLETE. All 8 phases shipped. Stabilized with
a global error handler, hardened error handling, a committed 45-test
pytest suite, full docs, and a working single-file PyInstaller build.

---

## Phase 1 — Core Editor & File I/O  `v0.3`

**Goal:** Turn the Editor page into a real, usable NFO text editor.
Everything else depends on this.

- [x] `NFODocument` model (`src/models/document.py`) — content, file path,
      dirty flag, encoding
- [x] File service (`src/services/file_service.py`) — open / save / save-as
      with proper **CP437 ↔ UTF-8** encoding handling (this is the heart of
      authentic .NFO output; get it right here, everything downstream uses it)
- [x] Wire up title bar menu + actions: New, Open, Save, Save As, Exit
      (with unsaved-changes prompt)
- [x] Undo / Redo (tk Text has built-in undo — wire to menu + Ctrl+Z/Y)
- [x] Cut / Copy / Paste menu actions
- [x] Copy entire output to clipboard
- [x] Recent files list (persisted) — shown on Home page, File menu
- [x] Settings persistence (`config/settings.json` actually load/save)
- [x] Status bar becomes live: filename, dirty indicator `●`, cursor
      position Ln/Col, real canvas size instead of hardcoded `80×25`
- [x] Keyboard shortcuts: Ctrl+N/O/S/Shift+S, Ctrl+Z/Y/X/C/V

**Done when:** you can open a real scene NFO from the wild, edit it, save
it, reopen it byte-identical; recent files survive an app restart.

---

## Phase 2 — Template System & Composer  `v0.4`

**Goal:** Generate NFOs from templates via a form — the core product idea.

- [x] JSON template format spec (layout, field slots, section markers,
      metadata: name/author/style)
- [x] Template service — discover + load from `templates/` folder
- [x] Port the existing 10 layout templates into JSON
      (ACiD, FairLight, Razor1911, Minimal, Cyberpunk, Boxed, Retro DOS, MP3-scene…)
- [x] Templates page: browse gallery with mini previews, search/filter,
      favorites, recently used
- [x] Composer page: form fields (release name/version, group, author,
      website, description, notes, install instructions, greets, credits,
      contact/BBS, changelog, MEMBERS, RECRUITMENT) → pick template →
      generate → opens result in Editor
- [x] Enable/disable individual sections in the Composer

**Done when:** fill the form, pick any template, hit Generate, and get a
correctly formatted NFO in the Editor ready to save.

---

## Phase 3 — Banner Generator & ASCII Toolbox  `v0.5`

**Goal:** Light up the TOOLS section of the sidebar.

- [x] Banner Generator page — pyfiglet fonts, live preview, controls for
      alignment / width / letter spacing / caps, random banner button,
      "Insert into Editor" + copy
- [x] CP437 Character Map page — full grid, click to insert at cursor,
      recently used row
- [x] Border Builder page — border style library (single/double/mixed/
      block-shade), build a box at chosen width, insert
- [x] Divider/separator library (`░▒▓`, `─═`, mixed patterns)
- [x] ASCII Art page — paste/import art, re-align, pad to width, insert

**Done when:** a full NFO can be decorated end-to-end without ever leaving
the app or hand-typing box characters.

---

## Phase 4 — Builder Mode  `v0.6`

**Goal:** The block-by-block alternative to the Composer.

- [x] Section block model (banner block, info block, greets block, custom
      text block, divider block…)
- [x] Builder page: add / remove / reorder sections (drag or up-down
      buttons), per-section editing, live assembled preview
- [x] Save/load builder projects (`.nfoproj` JSON) — this is what "Open
      Project" and Recent Projects on Home actually open
- [x] Send assembled output to Editor for final tweaks

**Done when:** you can assemble an NFO from blocks, save the project,
reopen it later, and keep editing.

---

## Phase 5 — Preview Upgrades  `v0.7`

**Goal:** The authentic DOS viewing experience.

- [x] Preview theme switcher: Dark (current), DOS Blue, Green Monochrome,
      Amber CRT
- [x] Optional CRT scanline effect overlay
- [x] Zoom controls + 80-column guide line
- [x] Preview theme choice persisted in settings

**Done when:** preview matches how the NFO would look in a classic DOS
viewer, in all four themes.

---

## Phase 6 — Export Suite  `v0.8`

**Goal:** Get NFOs out of the app in every useful format.

- [x] Export as `.nfo` (CP437) and `.txt` (UTF-8) — formalized from Phase 1
- [x] Export to PNG image (Pillow) — rendered with preview theme, optional
      scanlines
- [x] Export to PDF (reportlab)
- [x] FILE_ID.DIZ companion generator (auto-condensed from the NFO)
- [x] Export dialog with format options
- [x] Stretch: ANSI `.ANS` export

**Done when:** one NFO can go out as .nfo, .txt, .png, .pdf, and a matching
FILE_ID.DIZ.

---

## Phase 7 — Plugins, Polish & Fun  `v0.9`

**Goal:** Extensibility and the personality features.

- [x] Plugin discovery — drop-in folders in `plugins/` (templates, fonts,
      border packs), Plugins page listing what's loaded
- [x] Settings page (theme, default template, autosave interval, export
      defaults)
- [x] Autosave + crash recovery
- [x] Random retro quotes / BBS taglines generator
- [x] Template randomizer
- [x] Built-in NFO gallery with classic examples
- [x] Cracktro HTML page generator (starfield, bouncing logo, sine scroller)

**Done when:** dropping a template folder into `plugins/` makes it appear
in the Templates page without code changes.

---

## Phase 8