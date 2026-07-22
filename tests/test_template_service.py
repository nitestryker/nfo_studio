"""Core template system: loading, validation, rendering."""
import pytest
from src.services.template_service import TemplateService, fill


@pytest.fixture
def svc():
    return TemplateService()


def test_all_builtins_load(svc):
    assert len(svc.templates) >= 10
    assert not svc.errors


def test_builtins_are_cp437_and_80col(svc):
    for t in svc.all():
        text = svc.render_sample(t)
        assert max((len(l) for l in text.split("\n")), default=0) <= t.width
        text.encode("cp437")  # must not raise


def test_truncating_formatter_clips():
    # value longer than the field width is clipped, keeping alignment
    out = fill("[{name:<10}]", {"name": "X" * 50})
    assert out == "[" + "X" * 10 + "]"


def test_missing_field_becomes_empty():
    assert fill("a{missing}b", {}) == "ab"


def test_render_with_no_data_doesnt_crash(svc):
    t = svc.get("boxed_classic")
    svc.render(t, {})


def test_render_oversized_data_keeps_width(svc):
    t = svc.get("boxed_classic")
    text = svc.render(t, {"group": "Z" * 500, "release_name": "Y" * 500})
    assert max(len(l) for l in text.split("\n")) <= t.width


def test_optional_section_toggle(svc):
    t = svc.get("boxed_classic")
    data = {"greets": "FLT - RZR - ACD"}
    with_greets = svc.render(t, data, disabled_sections=set())
    without = svc.render(t, data, disabled_sections={"greets"})
    assert len(without) < len(with_greets)


def test_broken_templates_dont_break_loader(tmp_path):
    d = tmp_path / "tpl"
    d.mkdir()
    (d / "broken.json").write_text("{ not json", encoding="utf-8")
    (d / "nosections.json").write_text('{"id":"x","name":"X"}',
                                       encoding="utf-8")
    svc = TemplateService(extra_dirs=[d])
    assert len(svc.errors) >= 2
    assert len(svc.templates) >= 10  # builtins still load
