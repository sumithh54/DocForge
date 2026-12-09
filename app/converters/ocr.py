"""OCR converter — produces a searchable PDF from a scanned PDF.

Uses ocrmypdf (which wraps Tesseract) to embed a hidden, selectable text
layer underneath the original page images.
"""
import logging
import os
import shutil
import subprocess
from pathlib import Path
from typing import Any, Dict, List

from app.converters.base import BaseConverter, ConversionError

logger = logging.getLogger(__name__)

DEFAULT_LANGUAGE = "eng"
OCR_TIMEOUT_SECONDS = 600

# Speed presets — control DPI, deskew, rotate, and parallelism
SPEED_PRESETS = {
    "fast": {
        "image_dpi": 200,
        "deskew": False,
        "rotate_pages": False,
        "optimize": 0,
    },
    "quality": {
        "image_dpi": 300,
        "deskew": True,
        "rotate_pages": True,
        "optimize": 0,
    },
}


def _check_ocrmypdf() -> None:
    """Verify that the ocrmypdf Python package is importable."""
    try:
        import ocrmypdf  # noqa: F401
    except ImportError:
        raise ConversionError(
            "ocrmypdf is not installed. Install it with: pip install ocrmypdf"
        )


def _check_tesseract() -> None:
    """Verify that the tesseract binary is available on PATH."""
    if shutil.which("tesseract") is None:
        raise ConversionError(
            "Tesseract OCR engine is not installed or not on PATH. "
            "On Debian/Ubuntu: apt-get install -y tesseract-ocr. "
            "On macOS: brew install tesseract."
        )


def _get_available_languages() -> List[str]:
    """Return the list of installed Tesseract language packs."""
    try:
        result = subprocess.run(
            ["tesseract", "--list-langs"],
            capture_output=True,
            text=True,
            timeout=10,
        )
        # Tesseract writes the language list to stdout (newer versions)
        # or stderr (older versions).  Combine both to be safe.
        output = (result.stdout or "") + (result.stderr or "")
        langs: List[str] = []
        for line in output.strip().splitlines():
            line = line.strip()
            if not line:
                continue
            if line.lower().startswith("list of available"):
                continue
            langs.append(line)
        return langs
    except (subprocess.TimeoutExpired, FileNotFoundError, OSError):
        return []


def _validate_language(language: str) -> None:
    """Ensure every requested language pack is installed."""
    requested = [lang.strip() for lang in language.split("+") if lang.strip()]
    if not requested:
        raise ConversionError(
            f"Invalid language specification '{language}'. "
            "Use values like 'eng', 'hin', or 'eng+hin'."
        )

    available = set(_get_available_languages())
    missing = [lang for lang in requested if lang not in available]
    if missing:
        avail_str = ", ".join(sorted(available)) if available else "none"
        raise ConversionError(
            f"Tesseract language pack(s) not installed: {', '.join(missing)}. "
            f"Available: {avail_str}. "
            "Install the missing pack(s), e.g.: "
            f"apt-get install -y {' '.join(f'tesseract-ocr-{m}' for m in missing)}"
        )


class OCRConverter(BaseConverter):
    tool_name = "ocr"

    def validate_options(self, options: Dict[str, Any]) -> None:
        """Validate OCR options before processing."""
        language = options.get("language", DEFAULT_LANGUAGE)
        if not isinstance(language, str) or not language.strip():
            raise ConversionError("Language must be a non-empty string")

        speed = options.get("speed", "fast")
        if speed not in SPEED_PRESETS:
            raise ConversionError(
                f"Invalid speed preset '{speed}'. Use 'fast' or 'quality'."
            )

    def process(
        self,
        input_paths: List[Path],
        output_path: Path,
        options: Dict[str, Any],
    ) -> Path:
        if len(input_paths) != 1:
            raise ConversionError("Exactly 1 PDF file is required for OCR")

        # ── Dependency checks ──────────────────────────────────────────────
        _check_ocrmypdf()
        _check_tesseract()

        import ocrmypdf

        input_path = input_paths[0]
        language = options.get("language", DEFAULT_LANGUAGE)
        _validate_language(language)

        # ── Option resolution ──────────────────────────────────────────────
        force_ocr = bool(options.get("force_ocr", False))
        skip_text = bool(options.get("skip_text", True))
        speed = options.get("speed", "fast")
        preset = SPEED_PRESETS[speed]

        # force_ocr takes precedence: it overrides skip_text so that every
        # page is re-OCR'd even if a text layer already exists.
        if force_ocr:
            skip_text = False

        logger.info(
            f"Starting OCR: input={input_path.name}, language={language}, "
            f"speed={speed}, skip_text={skip_text}, force_ocr={force_ocr}"
        )

        # ── Run ocrmypdf ───────────────────────────────────────────────────
        try:
            ocrmypdf.ocr(
                str(input_path),
                str(output_path),
                language=language,
                skip_text=skip_text,
                force_ocr=force_ocr,
                deskew=preset["deskew"],
                rotate_pages=preset["rotate_pages"],
                image_dpi=preset["image_dpi"],
                optimize=preset["optimize"],
                jobs=os.cpu_count(),
                output_type="pdf",
                title=f"OCR: {input_path.name}",
            )
        except ocrmypdf.EncryptedPdfError as e:
            raise ConversionError(
                f"Cannot OCR an encrypted PDF: {str(e)}. "
                "Decrypt or unlock the PDF first."
            )
        except ocrmypdf.MissingDependencyError as e:
            raise ConversionError(
                f"Missing OCR dependency: {str(e)}"
            )
        except ocrmypdf.ExitCodeException as e:
            # Catch-all for ocrmypdf-specific errors (replaces OcrMyPdfError)
            raise ConversionError(f"OCR processing failed: {str(e)}")
        except subprocess.TimeoutExpired:
            raise ConversionError(
                f"OCR timed out after {OCR_TIMEOUT_SECONDS} seconds"
            )
        except Exception as e:
            raise ConversionError(f"OCR processing failed: {str(e)}")

        if not output_path.exists():
            raise ConversionError("ocrmypdf did not produce an output file")

        original_size = input_path.stat().st_size
        output_size = output_path.stat().st_size
        logger.info(
            f"OCR complete: {original_size} -> {output_size} bytes "
            f"(language={language}, speed={speed}, skip_text={skip_text}, force_ocr={force_ocr})"
        )
        return output_path
