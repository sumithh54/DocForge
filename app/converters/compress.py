import logging
import subprocess
from pathlib import Path
from typing import Any, Dict, List

from app.converters.base import BaseConverter, ConversionError

logger = logging.getLogger(__name__)

COMPRESS_PRESETS = {
    "low": "/screen",
    "recommended": "/ebook",
    "extreme": "/printer",
}


class CompressConverter(BaseConverter):
    tool_name = "compress"

    def process(
        self,
        input_paths: List[Path],
        output_path: Path,
        options: Dict[str, Any],
    ) -> Path:
        if len(input_paths) != 1:
            raise ConversionError("Exactly 1 PDF file is required for compression")

        input_path = input_paths[0]
        preset = options.get("preset", "recommended")
        quality = COMPRESS_PRESETS.get(preset)
        if quality is None:
            raise ConversionError(
                f"Invalid compression preset '{preset}'. "
                f"Use one of: {', '.join(COMPRESS_PRESETS.keys())}"
            )

        cmd = [
            "gs",
            "-sDEVICE=pdfwrite",
            "-dCompatibilityLevel=1.4",
            f"-dPDFSETTINGS={quality}",
            "-dNOPAUSE",
            "-dQUIET",
            "-dBATCH",
            f"-sOutputFile={output_path}",
            str(input_path),
        ]

        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=300,
            )
            if result.returncode != 0:
                raise ConversionError(
                    f"Ghostscript failed: {result.stderr.strip() or result.stdout.strip()}"
                )
        except subprocess.TimeoutExpired:
            raise ConversionError("Compression timed out after 300 seconds")
        except FileNotFoundError:
            raise ConversionError("Ghostscript (gs) is not installed")

        if not output_path.exists():
            raise ConversionError("Ghostscript did not produce an output file")

        original_size = input_path.stat().st_size
        compressed_size = output_path.stat().st_size
        logger.info(
            f"Compression complete: {original_size} -> {compressed_size} bytes "
            f"({preset} preset)"
        )
        return output_path
