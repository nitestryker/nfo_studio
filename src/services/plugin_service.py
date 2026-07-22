"""
plugin_service.py

Plugin discovery for NFO Studio.

A plugin is a folder under plugins/ containing a plugin.json manifest:

    plugins/
      my-pack/
        plugin.json
        templates/*.json      (optional — extra templates)
        fonts/*.flf           (optional — extra pyfiglet fonts)
        borders.json          (optional — extra border styles)
        dividers.json         (optional — extra divider patterns)

plugin.json:
    {
      "name": "My Scene Pack",
      "version": "1.0",
      "author": "someone",
      "description": "A pack of extra templates and borders"
    }

The service scans the folder, validates each plugin, and reports what
each one provides. Templates are surfaced to TemplateService via
template_dirs(); borders/dividers/fonts are merged into ascii_toolbox
at load time.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

from src.app.constants import PLUGIN_DIR

MANIFEST = "plugin.json"


@dataclass
class Plugin:
    """A discovered plugin."""

    path: Path
    name: str
    version: str = "1.0"
    author: str = "unknown"
    description: str = ""
    enabled: bool = True

    # what it provides (counts filled during scan)
    template_count: int = 0
    font_count: int = 0
    border_count: int = 0
    divider_count: int = 0
    error: str = ""

    @property
    def folder_name(self) -> str:
        return self.path.name

    @property
    def provides(self) -> list[str]:
        out = []
        if self.template_count:
            out.append(f"{self.template_count} template"
                       f"{'s' if self.template_count != 1 else ''}")
        if self.border_count:
            out.append(f"{self.border_count} border"
                       f"{'s' if self.border_count != 1 else ''}")
        if self.divider_count:
            out.append(f"{self.divider_count} divider"
                       f"{'s' if self.divider_count != 1 else ''}")
        if self.font_count:
            out.append(f"{self.font_count} font"
                       f"{'s' if self.font_count != 1 else ''}")
        return out


class PluginService:
    """Discovers and loads plugins from the plugins/ directory."""

    def __init__(self, settings=None) -> None:
        self.settings = settings
        self.plugins: list[Plugin] = []
        self.scan()

    ###########################################################################
    # Discovery
    ###########################################################################

    def scan(self) -> None:
        """(Re)discover plugins."""
        self.plugins.clear()

        if not PLUGIN_DIR.exists():
            return

        disabled = set(self.settings.get("disabled_plugins", [])) \
            if self.settings else set()

        for folder in sorted(PLUGIN_DIR.iterdir()):
            if not folder.is_dir():
                continue
            manifest = folder / MANIFEST
            if not manifest.exists():
                continue

            plugin = self._load_plugin(folder, manifest)
            plugin.enabled = plugin.folder_name not in disabled
            self.plugins.append(plugin)

    def _load_plugin(self, folder: Path, manifest: Path) -> Plugin:
        try:
            data = json.loads(manifest.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            return Plugin(path=folder, name=folder.name,
                          error=f"bad manifest: {exc}")

        plugin = Plugin(
            path=folder,
            name=data.get("name", folder.name),
            version=str(data.get("version", "1.0")),
            author=data.get("author", "unknown"),
            description=data.get("description", ""),
        )

        # count what it provides
        tdir = folder / "templates"
        if tdir.is_dir():
            plugin.template_count = len(list(tdir.glob("*.json")))

        fdir = folder / "fonts"
        if fdir.is_dir():
            plugin.font_count = len(list(fdir.glob("*.flf")))

        borders = folder / "borders.json"
        if borders.exists():
            try:
                plugin.border_count = len(
                    json.loads(borders.read_text(encoding="utf-8")))
            except (OSError, json.JSONDecodeError):
                pass

        dividers = folder / "dividers.json"
        if dividers.exists():
            try:
                plugin.divider_count = len(
                    json.loads(dividers.read_text(encoding="utf-8")))
            except (OSError, json.JSONDecodeError):
                pass

        return plugin

    ###########################################################################
    # Aggregated contributions (used by other services)
    ###########################################################################

    def enabled_plugins(self) -> list[Plugin]:
        return [p for p in self.plugins if p.enabled and not p.error]

    def template_dirs(self) -> list[Path]:
        """Template folders from enabled plugins."""
        dirs = []
        for plugin in self.enabled_plugins():
            tdir = plugin.path / "templates"
            if tdir.is_dir():
                dirs.append(tdir)
        return dirs

    def font_dirs(self) -> list[Path]:
        dirs = []
        for plugin in self.enabled_plugins():
            fdir = plugin.path / "fonts"
            if fdir.is_dir():
                dirs.append(fdir)
        return dirs

    def extra_borders(self) -> dict[str, tuple]:
        """Merged border styles from enabled plugins."""
        merged: dict[str, tuple] = {}
        for plugin in self.enabled_plugins():
            path = plugin.path / "borders.json"
            if not path.exists():
                continue
            try:
                data = json.loads(path.read_text(encoding="utf-8"))
                for name, chars in data.items():
                    if isinstance(chars, list) and len(chars) == 8:
                        merged[name] = tuple(chars)
            except (OSError, json.JSONDecodeError):
                continue
        return merged

    def extra_dividers(self) -> dict[str, str]:
        merged: dict[str, str] = {}
        for plugin in self.enabled_plugins():
            path = plugin.path / "dividers.json"
            if not path.exists():
                continue
            try:
                data = json.loads(path.read_text(encoding="utf-8"))
                for name, unit in data.items():
                    if isinstance(unit, str) and unit:
                        merged[name] = unit
            except (OSError, json.JSONDecodeError):
                continue
        return merged

    ###########################################################################
    # Enable / disable
    ###########################################################################

    def set_enabled(self, folder_name: str, enabled: bool) -> None:
        if self.settings is None:
            return

        disabled = set(self.settings.get("disabled_plugins", []))
        if enabled:
            disabled.discard(folder_name)
        else:
            disabled.add(folder_name)

        self.settings.set("disabled_plugins", sorted(disabled))
        self.settings.save()

        for plugin in self.plugins:
            if plugin.folder_name == folder_name:
                plugin.enabled = enabled

    def apply_to_toolbox(self) -> None:
        """Merge plugin borders/dividers into the ascii_toolbox tables."""
        from src.services import ascii_toolbox as toolbox

        # start from the built-ins each time so disabling a plugin
        # actually removes its contributions
        if not hasattr(toolbox, "_BUILTIN_BORDERS"):
            toolbox._BUILTIN_BORDERS = dict(toolbox.BORDER_STYLES)
            toolbox._BUILTIN_DIVIDERS = dict(toolbox.DIVIDERS)

        toolbox.BORDER_STYLES.clear()
        toolbox.BORDER_STYLES.update(toolbox._BUILTIN_BORDERS)
        toolbox.BORDER_STYLES.update(self.extra_borders())

        toolbox.DIVIDERS.clear()
        toolbox.DIVIDERS.update(toolbox._BUILTIN_DIVIDERS)
        toolbox.DIVIDERS.update(self.extra_dividers())
