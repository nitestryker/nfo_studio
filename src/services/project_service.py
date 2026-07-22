"""
project_service.py

Builder projects: an ordered list of blocks saved as .nfoproj JSON.

File format (version 1):
{
  "format": "nfoproj",
  "version": 1,
  "name": "My Release",
  "blocks": [ {"type": "banner", "enabled": true, "params": {...}}, ... ]
}
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

from src.models.block import Block

PROJECT_EXTENSION = ".nfoproj"
MAX_RECENT_PROJECTS = 10


class ProjectError(Exception):
    """Raised when a project cannot be read or written."""


@dataclass
class BuilderProject:
    """An ordered stack of blocks."""

    name: str = "Untitled Project"
    blocks: list[Block] = field(default_factory=list)
    path: Path | None = None
    dirty: bool = False

    ###########################################################################
    # Identity
    ###########################################################################

    @property
    def display_name(self) -> str:
        return self.path.name if self.path else f"{self.name}{PROJECT_EXTENSION}"

    ###########################################################################
    # Block operations (all mark the project dirty)
    ###########################################################################

    def add_block(self, block: Block, index: int | None = None) -> None:
        if index is None:
            self.blocks.append(block)
        else:
            self.blocks.insert(index, block)
        self.dirty = True

    def remove_block(self, block_id: str) -> None:
        self.blocks = [b for b in self.blocks if b.id != block_id]
        self.dirty = True

    def move_block(self, block_id: str, delta: int) -> None:
        ids = [b.id for b in self.blocks]
        if block_id not in ids:
            return

        i = ids.index(block_id)
        j = i + delta
        if not 0 <= j < len(self.blocks):
            return

        self.blocks[i], self.blocks[j] = self.blocks[j], self.blocks[i]
        self.dirty = True

    def get_block(self, block_id: str) -> Block | None:
        for block in self.blocks:
            if block.id == block_id:
                return block
        return None

    ###########################################################################
    # Assembly
    ###########################################################################

    def render(self) -> str:
        """Assemble all enabled blocks into the final NFO text.

        Blocks are joined with newlines; an empty render (e.g. a
        1-line spacer) contributes exactly one blank line.
        """
        return "\n".join(b.render() for b in self.blocks if b.enabled)

    ###########################################################################
    # Serialization
    ###########################################################################

    def to_dict(self) -> dict:
        return {
            "format": "nfoproj",
            "version": 1,
            "name": self.name,
            "blocks": [b.to_dict() for b in self.blocks],
        }

    @classmethod
    def from_dict(cls, data: dict) -> "BuilderProject":
        if data.get("format") != "nfoproj":
            raise ProjectError("Not an NFO Studio project file.")

        return cls(
            name=data.get("name", "Untitled Project"),
            blocks=[Block.from_dict(b) for b in data.get("blocks", [])],
        )


###############################################################################
# Service
###############################################################################

class ProjectService:
    """Save/load .nfoproj files and track recent projects."""

    def __init__(self, settings) -> None:
        self.settings = settings

    ###########################################################################
    # I/O
    ###########################################################################

    def save(self, project: BuilderProject,
             path: str | Path | None = None) -> None:
        target = Path(path) if path is not None else project.path
        if target is None:
            raise ProjectError("No file path set (use Save As).")

        if target.suffix.lower() != PROJECT_EXTENSION:
            target = target.with_suffix(PROJECT_EXTENSION)

        try:
            target.write_text(
                json.dumps(project.to_dict(), indent=2, ensure_ascii=False),
                encoding="utf-8",
            )
        except OSError as exc:
            raise ProjectError(
                f"Could not write {target.name}: {exc}") from exc

        project.path = target
        project.dirty = False
        self.add_recent(target)

    def load(self, path: str | Path) -> BuilderProject:
        path = Path(path)

        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except OSError as exc:
            raise ProjectError(
                f"Could not read {path.name}: {exc}") from exc
        except json.JSONDecodeError as exc:
            raise ProjectError(
                f"{path.name} is not valid project JSON: {exc}") from exc

        project = BuilderProject.from_dict(data)
        project.path = path
        project.dirty = False
        self.add_recent(path)
        return project

    ###########################################################################
    # Recent projects
    ###########################################################################

    def recent_projects(self) -> list[str]:
        recents = self.settings.get("recent_projects", [])
        return [p for p in recents if Path(p).exists()]

    def add_recent(self, path: Path) -> None:
        entry = str(path.resolve())
        recents = [p for p in self.settings.get("recent_projects", [])
                   if p != entry]
        recents.insert(0, entry)
        self.settings.set("recent_projects", recents[:MAX_RECENT_PROJECTS])
        self.settings.save()
