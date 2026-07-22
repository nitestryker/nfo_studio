# Changelog

All notable changes to NFO Studio, newest first.

## v1.0.0 - Stabilization

- Global exception handler: unexpected errors are logged and shown in a
  friendly dialog instead of crashing the app.
- Hardened error handling across file I/O, templates, export, projects,
  and plugins - malformed input produces clean messages, never a crash.
- Adversarial bug sweep across all services (empty files, binary
  garbage, broken templates, oversized data, malformed plugins).
- Committed pytest suite (45 tests) covering the core services.
- Full README, this changelog, and a PyInstaller build spec for a
  single-file Windows .exe.
- Removed dead scaffolding (old menu_bar/toolbar/app modules).

## v0.9.0 - Plugins, Polish & Fun

- Plugin system: drop-in `plugins/` folders add templates, borders,
  dividers, and fonts with no code changes. Plugins page with
  enable/disable and rescan.
- Settings page: default template, default export theme, autosave.
- Autosave + crash recovery.
- Fun & Extras: BBS taglines, release randomizer, NFO gallery, and a
  standalone animated cracktro HTML generator.

## v0.8.0 - Export Suite

- Export to `.nfo` (CP437), `.txt`, themed `.png` (optional scanlines),
  paginated `.pdf`, auto-condensed `FILE_ID.DIZ`, and `.ans`.
- Format-picker export dialog (Ctrl+E).

## v0.7.0 - Preview Upgrades

- Canvas-based DOS preview: Dark, DOS Blue, Green phosphor, Amber CRT.
- CRT scanline overlay, 80-column guide, zoom - all persisted.

## v0.6.0 - Builder Mode

- Six block types assembled with live preview.
- `.nfoproj` projects: save, reopen from Home's Recent Projects, keep
  editing. Recent Projects / Recent Files split on Home.

## v0.5.0 - Banner Generator & ASCII Toolbox

- Banner Generator (27 figlet fonts), CP437 Character Map, Border
  Builder + divider library, ASCII Art workbench.

## v0.4.0 - Template System & Composer

- JSON template format with 10 built-in templates.
- Templates gallery (search/favorites) and Composer with live preview.

## v0.3.0 - Core Editor & File I/O

- NFO editor with byte-identical CP437 round trips, recent files, live
  status bar, unsaved-changes prompts, keyboard shortcuts.
- v0.3.1: fixed blank editor / preview packing, window sizing on small
  displays.

## v0.2.0 - UI redesign

- Borderless window with custom title bar and integrated menus.
- "Scene" theme, flat sidebar navigation, reorganized pages.
