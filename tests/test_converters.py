"""Unit tests for PDF converters."""
import io
import zipfile
from pathlib import Path
from unittest.mock import patch, MagicMock

import pytest
from pypdf import PdfReader, PdfWriter

from app.converters.base import BaseConverter, ConversionError
from app.converters.merge import MergeConverter
from app.converters.split import SplitConverter, parse_page_ranges
from app.converters.compress import CompressConverter
from app.converters.rotate import RotateConverter, VALID_ANGLES
from app.converters.security import ProtectConverter
from app.converters.ocr import OCRConverter, _validate_language, _get_available_languages, SPEED_PRESETS


# ─── Helpers ──────────────────────────────────────────────────────────────────

def make_pdf(num_pages=2, page_size=(200, 200)):
    """Create a PDF file in memory and return its bytes."""
    writer = PdfWriter()
    for _ in range(num_pages):
        writer.add_blank_page(width=page_size[0], height=page_size[1])
    buf = io.BytesIO()
    writer.write(buf)
    return buf.getvalue()


def write_pdf(path: Path, num_pages=2):
    """Write a PDF file to disk."""
    path.write_bytes(make_pdf(num_pages=num_pages))
    return path


# ─── Merge Converter ──────────────────────────────────────────────────────────

class TestMergeConverter:
    def test_merge_two_pdfs(self, tmp_path):
        p1 = write_pdf(tmp_path / "a.pdf", num_pages=1)
        p2 = write_pdf(tmp_path / "b.pdf", num_pages=2)
        out = tmp_path / "merged.pdf"

        result = MergeConverter().process([p1, p2], out, {})
        reader = PdfReader(str(result))
        assert len(reader.pages) == 3

    def test_merge_requires_two_files(self, tmp_path):
        p1 = write_pdf(tmp_path / "a.pdf", num_pages=1)
        out = tmp_path / "merged.pdf"
        with pytest.raises(ConversionError, match="At least 2"):
            MergeConverter().process([p1], out, {})

    def test_merge_empty_pdfs_succeeds(self, tmp_path):
        """Merging a 0-page PDF with a 1-page PDF should produce a 1-page result."""
        # Create empty PDF (0 pages)
        writer = PdfWriter()
        buf = io.BytesIO()
        writer.write(buf)
        p1 = tmp_path / "empty.pdf"
        p1.write_bytes(buf.getvalue())
        p2 = write_pdf(tmp_path / "b.pdf", num_pages=1)
        out = tmp_path / "merged.pdf"
        result = MergeConverter().process([p1, p2], out, {})
        reader = PdfReader(str(result))
        assert len(reader.pages) == 1


# ─── Split Converter ──────────────────────────────────────────────────────────

class TestSplitConverter:
    def test_split_by_ranges(self, tmp_path):
        p = write_pdf(tmp_path / "doc.pdf", num_pages=5)
        out = tmp_path / "split.pdf"
        result = SplitConverter().process([p], out, {"mode": "ranges", "ranges": "1-3"})
        reader = PdfReader(str(result))
        assert len(reader.pages) == 3

    def test_split_individual(self, tmp_path):
        p = write_pdf(tmp_path / "doc.pdf", num_pages=3)
        out = tmp_path / "individual.zip"
        result = SplitConverter().process([p], out, {"mode": "individual"})
        with zipfile.ZipFile(result, "r") as zf:
            assert len(zf.namelist()) == 3

    def test_split_invalid_mode(self, tmp_path):
        p = write_pdf(tmp_path / "doc.pdf", num_pages=3)
        out = tmp_path / "out.pdf"
        with pytest.raises(ConversionError, match="Unknown split mode"):
            SplitConverter().process([p], out, {"mode": "bogus"})


class TestParsePageRanges:
    def test_single_page(self):
        assert parse_page_ranges("5", 10) == [5]

    def test_range(self):
        assert parse_page_ranges("1-3", 10) == [1, 2, 3]

    def test_mixed_ranges(self):
        assert parse_page_ranges("1-3, 5, 8-10", 10) == [1, 2, 3, 5, 8, 9, 10]

    def test_empty_string_raises(self):
        with pytest.raises(ConversionError, match="cannot be empty"):
            parse_page_ranges("", 10)

    def test_out_of_bounds_raises(self):
        with pytest.raises(ConversionError, match="out of bounds"):
            parse_page_ranges("1-20", 10)

    def test_invalid_format_raises(self):
        with pytest.raises(ConversionError, match="Invalid page number"):
            parse_page_ranges("abc", 10)


# ─── Compress Converter ───────────────────────────────────────────────────────

class TestCompressConverter:
    def test_invalid_preset_raises(self, tmp_path):
        p = write_pdf(tmp_path / "doc.pdf", num_pages=1)
        out = tmp_path / "compressed.pdf"
        with pytest.raises(ConversionError, match="Invalid compression preset"):
            CompressConverter().process([p], out, {"preset": "bogus"})

    def test_ghostscript_not_installed(self, tmp_path):
        """If gs is not available, should raise a clear error."""
        p = write_pdf(tmp_path / "doc.pdf", num_pages=1)
        out = tmp_path / "compressed.pdf"
        with patch("subprocess.run", side_effect=FileNotFoundError):
            with pytest.raises(ConversionError, match="not installed"):
                CompressConverter().process([p], out, {"preset": "recommended"})


# ─── Rotate Converter ─────────────────────────────────────────────────────────

class TestRotateConverter:
    def test_rotate_90(self, tmp_path):
        p = write_pdf(tmp_path / "doc.pdf", num_pages=2)
        out = tmp_path / "rotated.pdf"
        result = RotateConverter().process([p], out, {"angle": 90})
        reader = PdfReader(str(result))
        assert len(reader.pages) == 2

    def test_rotate_180(self, tmp_path):
        p = write_pdf(tmp_path / "doc.pdf", num_pages=1)
        out = tmp_path / "rotated.pdf"
        result = RotateConverter().process([p], out, {"angle": 180})
        assert result.exists()

    def test_rotate_270(self, tmp_path):
        p = write_pdf(tmp_path / "doc.pdf", num_pages=1)
        out = tmp_path / "rotated.pdf"
        result = RotateConverter().process([p], out, {"angle": 270})
        assert result.exists()

    def test_invalid_angle_raises(self, tmp_path):
        p = write_pdf(tmp_path / "doc.pdf", num_pages=1)
        out = tmp_path / "rotated.pdf"
        with pytest.raises(ConversionError, match="Invalid rotation angle"):
            RotateConverter().process([p], out, {"angle": 45})

    def test_validate_options_invalid_angle(self):
        with pytest.raises(ConversionError, match="Invalid rotation angle"):
            RotateConverter().validate_options({"angle": 45})

    def test_validate_options_valid_angle(self):
        """Valid angles should not raise."""
        for angle in VALID_ANGLES:
            RotateConverter().validate_options({"angle": angle})

    def test_validate_options_string_angle(self):
        """Frontend sends angle as a string from HTML selects — should still work."""
        for angle in (90, 180, 270):
            RotateConverter().validate_options({"angle": str(angle)})

    def test_rotate_with_string_angle(self, tmp_path):
        """Frontend sends angle as a string — process should still work."""
        p = write_pdf(tmp_path / "doc.pdf", num_pages=1)
        out = tmp_path / "rotated.pdf"
        result = RotateConverter().process([p], out, {"angle": "90"})
        assert result.exists()

    def test_rotate_requires_one_file(self, tmp_path):
        p1 = write_pdf(tmp_path / "a.pdf", num_pages=1)
        p2 = write_pdf(tmp_path / "b.pdf", num_pages=1)
        out = tmp_path / "rotated.pdf"
        with pytest.raises(ConversionError, match="Exactly 1 PDF"):
            RotateConverter().process([p1, p2], out, {"angle": 90})


# ─── Security Converter ───────────────────────────────────────────────────────

class TestProtectConverter:
    def test_protect_requires_password(self, tmp_path):
        p = write_pdf(tmp_path / "doc.pdf", num_pages=1)
        out = tmp_path / "protected.pdf"
        with pytest.raises(ConversionError, match="password is required"):
            ProtectConverter().process([p], out, {"mode": "protect", "password": ""})

    def test_protect_with_password(self, tmp_path):
        p = write_pdf(tmp_path / "doc.pdf", num_pages=1)
        out = tmp_path / "protected.pdf"
        result = ProtectConverter().process([p], out, {"mode": "protect", "password": "secret"})
        assert result.exists()
        assert result.stat().st_size > 0

    def test_unlock_wrong_password(self, tmp_path):
        p = write_pdf(tmp_path / "doc.pdf", num_pages=1)
        protected = tmp_path / "protected.pdf"
        ProtectConverter().process([p], protected, {"mode": "protect", "password": "secret"})

        out = tmp_path / "unlocked.pdf"
        with pytest.raises(ConversionError, match="Incorrect password"):
            ProtectConverter().process([protected], out, {"mode": "unlock", "password": "wrong"})

    def test_unlock_with_correct_password(self, tmp_path):
        p = write_pdf(tmp_path / "doc.pdf", num_pages=1)
        protected = tmp_path / "protected.pdf"
        ProtectConverter().process([p], protected, {"mode": "protect", "password": "secret"})

        out = tmp_path / "unlocked.pdf"
        result = ProtectConverter().process([protected], out, {"mode": "unlock", "password": "secret"})
        assert result.exists()

    def test_protect_invalid_mode(self, tmp_path):
        p = write_pdf(tmp_path / "doc.pdf", num_pages=1)
        out = tmp_path / "out.pdf"
        with pytest.raises(ConversionError, match="Unknown protect mode"):
            ProtectConverter().process([p], out, {"mode": "bogus", "password": "x"})


# ─── Base Converter ───────────────────────────────────────────────────────────

class TestBaseConverter:
    def test_process_not_implemented(self):
        with pytest.raises(NotImplementedError):
            BaseConverter().process([], Path("/tmp/out.pdf"), {})

    def test_validate_options_default_passes(self):
        """Default validate_options should not raise."""
        BaseConverter().validate_options({})


# ─── OCR Converter ────────────────────────────────────────────────────────────

class TestOCRConverter:
    def test_ocr_requires_one_file(self, tmp_path):
        """OCR should require exactly 1 PDF file."""
        p1 = write_pdf(tmp_path / "a.pdf", num_pages=1)
        p2 = write_pdf(tmp_path / "b.pdf", num_pages=1)
        out = tmp_path / "ocr.pdf"
        with pytest.raises(ConversionError, match="Exactly 1 PDF"):
            OCRConverter().process([p1, p2], out, {})

    def test_ocr_requires_at_least_one_file(self, tmp_path):
        """OCR should reject zero files."""
        out = tmp_path / "ocr.pdf"
        with pytest.raises(ConversionError, match="Exactly 1 PDF"):
            OCRConverter().process([], out, {})

    def test_validate_options_empty_language_raises(self):
        """Empty language should raise a clear error."""
        with pytest.raises(ConversionError, match="non-empty string"):
            OCRConverter().validate_options({"language": ""})

    def test_validate_options_none_language_raises(self):
        """None language should raise a clear error."""
        with pytest.raises(ConversionError, match="non-empty string"):
            OCRConverter().validate_options({"language": None})

    def test_validate_options_valid_language_passes(self):
        """A valid language string should not raise during option validation."""
        OCRConverter().validate_options({"language": "eng"})

    def test_validate_options_default_speed_passes(self):
        """Default speed (omitted) should not raise."""
        OCRConverter().validate_options({"language": "eng"})

    def test_validate_options_fast_speed_passes(self):
        """'fast' speed preset should be valid."""
        OCRConverter().validate_options({"language": "eng", "speed": "fast"})

    def test_validate_options_quality_speed_passes(self):
        """'quality' speed preset should be valid."""
        OCRConverter().validate_options({"language": "eng", "speed": "quality"})

    def test_validate_options_invalid_speed_raises(self):
        """An invalid speed preset should raise a clear error."""
        with pytest.raises(ConversionError, match="Invalid speed preset"):
            OCRConverter().validate_options({"language": "eng", "speed": "turbo"})

    def test_speed_presets_have_required_keys(self):
        """Each speed preset should have dpi, deskew, rotate, and optimize keys."""
        for preset_name, preset in SPEED_PRESETS.items():
            assert "image_dpi" in preset
            assert "deskew" in preset
            assert "rotate_pages" in preset
            assert "optimize" in preset

    def test_fast_preset_faster_than_quality(self):
        """Fast preset should use lower DPI and disable deskew/rotate."""
        assert SPEED_PRESETS["fast"]["image_dpi"] < SPEED_PRESETS["quality"]["image_dpi"]
        assert SPEED_PRESETS["fast"]["deskew"] is False
        assert SPEED_PRESETS["fast"]["rotate_pages"] is False

    def test_validate_language_invalid_format(self):
        """Language with empty components should raise."""
        with pytest.raises(ConversionError, match="Invalid language specification"):
            _validate_language("+")

    def test_get_available_languages_returns_list(self):
        """Should return a list (possibly empty if tesseract not installed)."""
        langs = _get_available_languages()
        assert isinstance(langs, list)


# ─── Images to PDF Converter ──────────────────────────────────────────────────

class TestImagesToPdfConverter:
    def test_jpg_to_pdf_empty_margin(self, tmp_path):
        """Empty string margin (from frontend number input) should not crash."""
        from app.converters.images import ImagesToPdfConverter
        from PIL import Image

        img = Image.new("RGB", (100, 100), color="red")
        img_path = tmp_path / "test.jpg"
        img.save(str(img_path), format="JPEG")

        out = tmp_path / "output.pdf"
        result = ImagesToPdfConverter().process([img_path], out, {"orientation": "portrait", "margin": ""})
        assert result.exists()
        assert result.stat().st_size > 0

    def test_jpg_to_pdf_with_margin(self, tmp_path):
        """Margin as string should work."""
        from app.converters.images import ImagesToPdfConverter
        from PIL import Image

        img = Image.new("RGB", (100, 100), color="red")
        img_path = tmp_path / "test.jpg"
        img.save(str(img_path), format="JPEG")

        out = tmp_path / "output.pdf"
        result = ImagesToPdfConverter().process([img_path], out, {"orientation": "portrait", "margin": "10"})
        assert result.exists()
