# Plugins

Drop a folder here to extend NFO Studio — no code changes needed.

Each plugin folder needs a `plugin.json` manifest:

    {
      "name": "My Scene Pack",
      "version": "1.0",
      "author": "you",
      "description": "What this pack adds"
    }

Optional contents:
- `templates/*.json`  — extra Composer templates
- `borders.json`      — extra border styles  {"Name": [tl,top,tr,left,right,bl,bottom,br]}
- `dividers.json`     — extra divider patterns {"Name": "repeating-unit"}
- `fonts/*.flf`       — extra figlet fonts for the Banner Generator

Then open the Plugins page and hit Rescan. See `demo-pack/` for a
working example.
