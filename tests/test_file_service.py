"""Core file I/O: encoding detection + byte-identical round trips."""
import pytest
from src.services.file_service import FileService, FileServiceError


@pytest.fixture
def fs():
    return FileService()


def test_cp437_crlf_roundtrip(fs, tmp_path, sample_nfo):
    raw = (sample_nfo.replace("\n", "\r\n")).encode("cp437")
    src = tmp_path / "a.nfo"
    src.write_bytes(raw)

    doc = fs.open(src)
    assert doc.encoding == "cp437"
    assert doc.line_ending == "\r\n"

    out = tmp_path / "a_out.nfo"
    fs.save(doc, out)
    assert out.read_bytes() == raw  # byte-identical


def test_lf_preserved(fs, tmp_path, sample_nfo):
    raw = sample_nfo.encode("cp437")  # LF
    src = tmp_path / "lf.nfo"
    src.write_bytes(raw)
    doc = fs.open(src)
    assert doc.line_ending == "\n"
    out = tmp_path / "lf_out.nfo"
    fs.save(doc, out)
    assert out.read_bytes() == raw


def test_utf8_multibyte_detected(fs, tmp_path):
    raw = "star \u2605 dash \u2014\n".encode("utf-8")
    src = tmp_path / "u.txt"
    src.write_bytes(raw)
    doc = fs.open(src)
    assert doc.encoding == "utf-8"
    out = tmp_path / "u_out.txt"
    fs.save(doc, out)
    assert out.read_bytes() == raw


def test_utf8_bom_detected(fs, tmp_path):
    raw = b"\xef\xbb\xbf" + "bom\r\n".encode("utf-8")
    src = tmp_path / "b.txt"
    src.write_bytes(raw)
    doc = fs.open(src)
    assert doc.encoding == "utf-8-sig"


def test_cp437_unsafe_char_refused(fs, tmp_path, sample_nfo):
    src = tmp_path / "c.nfo"
    src.write_bytes(sample_nfo.encode("cp437"))
    doc = fs.open(src)
    doc.update_content(doc.content + "\n\U0001F600")  # emoji
    with pytest.raises(FileServiceError):
        fs.save(doc, tmp_path / "bad.nfo")


def test_open_missing_raises(fs, tmp_path):
    with pytest.raises(FileServiceError):
        fs.open(tmp_path / "does_not_exist.nfo")


def test_empty_and_binary_dont_crash(fs, tmp_path):
    (tmp_path / "e.nfo").write_bytes(b"")
    fs.open(tmp_path / "e.nfo")
    (tmp_path / "g.nfo").write_bytes(bytes(range(256)))
    fs.open(tmp_path / "g.nfo")  # cp437 decodes any byte
