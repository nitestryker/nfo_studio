```
    ▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄
    █                                                          █
    █          N F O   S T U D I O   ·   v 1 . 0               █
    █      retro scene .NFO creation suite                     █
    █                                                          █
    ▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀
```

# NFO Studio

A modern desktop app for creating authentic **.NFO files** in the
classic BBS / warez / demo-scene style — box-drawing art, CP437
encoding, ANSI flair, and all. Built with Python + ttkbootstrap.

NFO Studio keeps a 90s-2000s scene aesthetic while giving you a clean,
organized workspace: a real text editor, a template-driven composer, a
block-by-block builder, an ASCII toolbox, DOS-style previews, and a
full export suite.

---

## Features

**Editor** - a proper NFO editor with byte-identical CP437 file
handling, so files you open and save stay authentic to the last byte.
Undo/redo, live status bar (cursor position, canvas size, encoding),
recent files, and full keyboard shortcuts.

**Composer** - fill in a form (release name, group, greets, install
notes...), pick from 10 built-in templates, and generate a finished NFO
with a live preview that updates as you type.

**Builder** - assemble an NFO block by block (banners, info tables,
boxes, dividers, free text, spacers). Reorder, toggle, and edit blocks;
save your work as a `.nfoproj` project you can reopen and keep editing.

**ASCII Toolbox** -
- *Banner Generator*: 27 figlet fonts with alignment, spacing, caps
- *CP437 Character Map*: every printable CP437 glyph, click to insert
- *Border Builder*: 12 border styles + an 18-pattern divider library
- *ASCII Art workbench*: import, align, pad, and CP437-check art

**DOS Preview** - four authentic themes (Dark, DOS Blue, Green
phosphor, Amber CRT), optional CRT scanlines, an 80-column guide, and
zoom.

**Export** - `.nfo` (CP437), `.txt`, themed `.png`, paginated `.pdf`,
an auto-condensed `FILE_ID.DIZ`, and `.ans`.

**Fun & Extras** - random BBS taglines, a release randomizer, a gallery
of classic examples, and a **cracktro generator** that produces a
standalone animated HTML page (starfield, bouncing logo, sine
scroller).

**Plugins** - drop a folder into `plugins/` to add templates, border
styles, dividers, or fonts. No code changes needed.

---

## Quick start

Requires **Python 3.10+**.

```bash
pip install -r requirements.txt
python main.py
```

That's it. On first launch you'll land on the Home page - click
**Composer** to fill in a release and generate your first NFO, or
**Builder** to assemble one block by block.

### Making your first NFO

1. Open **Composer** from the sidebar.
2. Pick a template and fill in the fields - watch the live preview.
3. Click **Generate** to send it to the Editor.
4. Tweak anything by hand, then **File > Save** (Ctrl+S) as a `.nfo`.
5. Want an image or a FILE_ID.DIZ? **File > Export** (Ctrl+E).

---

## Building a standalone Windows .exe

NFO Studio ships a PyInstaller spec so you can build a single-file
executable that runs without Python installed:

```bash
pip install pyinstaller
pyinstaller nfo_studio.spec
```

The result appears in `dist/NFOStudio.exe`. It bundles the templates,
the demo plugin, and all dependencies. Double-click to run.

---

## Plugins

Drop a folder into `plugins/` with a `plugin.json` manifest to extend
the app. A plugin can add templates (`templates/*.json`), border styles
(`borders.json`), dividers (`dividers.json`), and figlet fonts
(`fonts/*.flf`). See `plugins/README.md` and the included `demo-pack/`
for a working example, then hit **Rescan** on the Plugins page.

---

## Development

Run the test suite (core services - no GUI needed):

```bash
pip install pytest
pytest
```

Project layout:

```
main.py               entry point
src/
  app/                bootstrap, settings, theme, constants
  gui/                window chrome, dialogs, status bar
  pages/              one module per page (editor, composer, ...)
  services/           file I/O, templates, export, plugins, ...
  models/             document, template, block data models
  widgets/            editor + preview widgets
templates/            10 built-in JSON templates
plugins/              drop-in plugins (ships a demo-pack)
tests/                pytest suite for the core services
```

---

## License

Provided as-is for personal and scene use. Have fun, keep it
underground, keep it beautiful.
