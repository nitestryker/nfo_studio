"""Core export suite: every output format."""
import pytest
from src.services.export_service import (
    EXPORT_FORMATS, ExportService, ExportError,
)


@pytest.fixture
def ex():
    return ExportService()


def test_six_formats_registered():
    assert len(EXPORT_FORMATS) == 6


def test_nfo_export_cp437(ex, tmp_path, sample_nfo):
    ex.export_nfo(sample_nfo, tmp_path / "a.nfo")
    raw = (tmp_path / "a.nfo").read_bytes()
    raw.decode("cp437")  # must not raise
    assert b"\r\n" in raw


def test_txt_export_utf8(ex, tmp_path, sample_nfo):
    ex.export_txt(sample_nfo, tmp_path / "a.txt")
    assert (tmp_path / "a.txt").read_text(encoding="utf-8")[:2] == sample_nfo[:2]


def test_diz_within_bounds(ex, sample_nfo):
    diz = ex.make_diz(sample_nfo)
    lines = diz.split("\n")
    assert len(lines) <= 10
    assert all(len(l) <= 45 for l in lines)
    diz.encode("cp437")


def test_diz_from_trivial_input(ex):
    assert ex.make_diz("") == "" or isinstance(ex.make_diz(""), str)
    assert isinstance(ex.make_diz("one line only"), str)


def test_png_export(ex, tmp_path, sample_nfo):
    from PIL import Image
    ex.export_png(sample_nfo, tmp_path / "a.png", theme="AMBER",
                  scanlines=True)
    img = Image.open(tmp_path / "a.png")
    assert img.size[0] > 100 and img.size[1] > 100


def test_png_theme_changes_bg(ex, tmp_path, sample_nfo):
    from PIL import Image
    ex.export_png(sample_nfo, tmp_path / "d.png", theme="DARK")
    ex.export_png(sample_nfo, tmp_path / "b.png", theme="BLUE")
    dark = Image.open(tmp_path / "d.png").convert("RGB").getpixel((3, 3))
    blue = Image.open(tmp_path / "b.png").convert("RGB").getpixel((3, 3))
    assert dark != blue


def test_pdf_export(ex, tmp_path, sample_nfo):
    ex.export_pdf(sample_nfo, tmp_path / "a.pdf")
    assert (tmp_path / "a.pdf").read_bytes()[:5] == b"%PDF-"


def test_pdf_paginates(ex, tmp_path):
    long_text = "\n".join(f"line {i}" for i in range(200))
    ex.export_pdf(long_text, tmp_path / "long.pdf")
    assert (tmp_path / "long.pdf").read_bytes().count(b"/Page") >= 3


def test_ans_export(ex, tmp_path, sample_nfo):
    ex.export_ans(sample_nfo, tmp_path / "a.ans", theme="GREEN")
    data = (tmp_path / "a.ans").read_bytes()
    assert b"\x1b[" in data
    data.decode("cp437")


def test_unsafe_char_raises_export_error(ex, tmp_path):
    with pytest.raises(ExportError):
        ex.export_nfo("emoji \U0001F600", tmp_path / "bad.nfo")


def test_empty_exports_dont_crash(ex, tmp_path):
    ex.export_nfo("", tmp_path / "e.nfo")
    ex.export_png("", tmp_path / "e.png")
    ex.export_pdf("", tmp_path / "e.pdf")
