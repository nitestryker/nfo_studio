"""Core Builder model: blocks render + projects serialize."""
import json
import pytest
from src.models.block import Block, BLOCK_TYPES
from src.services.project_service import (
    BuilderProject, ProjectService, ProjectError,
)


@pytest.mark.parametrize("block_type", list(BLOCK_TYPES))
def test_every_block_renders_cp437_safe(block_type):
    block = Block.create(block_type)
    block.render().encode("cp437")


@pytest.mark.parametrize("block_type", list(BLOCK_TYPES))
def test_blocks_survive_empty_params(block_type):
    block = Block.create(block_type)
    block.params.clear()
    block.render()  # must not raise


def test_info_block_dotted_rows():
    b = Block.create("info")
    b.params["rows"] = "Release: Test v1.0\nDate: 07/22/2026"
    out = b.render()
    assert "Release" in out and "....." in out
    assert len(out.split("\n")) == 2  # blank rows skipped


def test_disabled_block_renders_empty():
    b = Block.create("text")
    b.params["text"] = "hi"
    b.enabled = False
    assert b.render() == ""


def test_project_reorder_and_remove():
    p = BuilderProject()
    p.add_block(Block.create("banner"))
    p.add_block(Block.create("divider"))
    ids = [b.id for b in p.blocks]
    p.move_block(ids[1], -1)
    assert [b.id for b in p.blocks] == [ids[1], ids[0]]
    p.remove_block(ids[0])
    assert len(p.blocks) == 1


def test_project_json_roundtrip():
    p = BuilderProject(name="My Release")
    p.add_block(Block.create("banner"))
    p.add_block(Block.create("info"))
    restored = BuilderProject.from_dict(json.loads(json.dumps(p.to_dict())))
    assert restored.name == p.name
    assert [b.type for b in restored.blocks] == [b.type for b in p.blocks]


def test_save_load_roundtrip(tmp_path):
    from src.app.settings import Settings
    svc = ProjectService(Settings())
    p = BuilderProject(name="Test")
    p.add_block(Block.create("banner"))
    p.blocks[0].params["text"] = "MYTH"

    path = tmp_path / "proj.nfoproj"
    svc.save(p, path)
    assert path.exists()

    loaded = svc.load(path)
    assert loaded.blocks[0].params["text"] == "MYTH"
    assert not loaded.dirty


def test_bad_project_raises_clean(tmp_path):
    from src.app.settings import Settings
    svc = ProjectService(Settings())
    (tmp_path / "b.nfoproj").write_text("{ not json", encoding="utf-8")
    with pytest.raises(ProjectError):
        svc.load(tmp_path / "b.nfoproj")
    (tmp_path / "w.nfoproj").write_text('{"format":"other"}', encoding="utf-8")
    with pytest.raises(ProjectError):
        svc.load(tmp_path / "w.nfoproj")
