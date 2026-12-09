import logging
import os
import shutil
import subprocess
import time
from pathlib import Path
from typing import Any, Dict, List

from app.converters.base import BaseConverter, ConversionError

logger = logging.getLogger(__name__)

SUPPORTED_OFFICE_EXTENSIONS = {".doc", ".docx", ".xls", ".xlsx", ".ppt", ".pptx"}


class WordToPdfConverter(BaseConverter):
    tool_name = "word-to-pdf"

    def process(
        self,
        input_paths: List[Path],
        output_path: Path,
        options: Dict[str, Any],
    ) -> Path:
        if len(input_paths) != 1:
            raise ConversionError("Exactly 1 office file is required")

        input_path = input_paths[0]
        ext = input_path.suffix.lower()
        if ext not in SUPPORTED_OFFICE_EXTENSIONS:
            raise ConversionError(
                f"Unsupported file type '{ext}'. "
                f"Supported: {', '.join(SUPPORTED_OFFICE_EXTENSIONS)}"
            )

        output_dir = output_path.parent / "office_temp"
        output_dir.mkdir(exist_ok=True)

        expected_pdf = output_dir / (input_path.stem + ".pdf")
        if expected_pdf.exists():
            expected_pdf.unlink()

        cmd = [
            "soffice",
            "--headless",
            "--norestore",
            "--nolockcheck",
            "--convert-to",
            "pdf",
            "--outdir",
            str(output_dir),
            str(input_path),
        ]

        env = os.environ.copy()
        env["HOME"] = str(output_dir)

        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=300,
                env=env,
            )
            if result.returncode != 0:
                logger.warning(f"LibreOffice stderr: {result.stderr}")
        except subprocess.TimeoutExpired:
            raise ConversionError("LibreOffice conversion timed out after 300 seconds")
        except FileNotFoundError:
            raise ConversionError("LibreOffice (soffice) is not installed")

        if not expected_pdf.exists():
            # Poll for the output file instead of a blind sleep — LibreOffice
            # sometimes takes a moment to flush the file to disk after exit.
            import time as _time
            for _ in range(25):
                _time.sleep(0.2)
                if expected_pdf.exists():
                    break
            if not expected_pdf.exists():
                pdf_files = list(output_dir.glob("*.pdf"))
                if pdf_files:
                    shutil.move(str(pdf_files[0]), str(output_path))
                else:
                    raise ConversionError(
                        f"LibreOffice did not produce an output file. "
                        f"stdout: {result.stdout}, stderr: {result.stderr}"
                    )
        else:
            shutil.move(str(expected_pdf), str(output_path))

        if output_dir.exists():
            shutil.rmtree(output_dir, ignore_errors=True)

        logger.info(f"Word to PDF complete: {input_path.name} -> {output_path}")
        return output_path


class PdfToWordConverter(BaseConverter):
    tool_name = "pdf-to-word"

    def process(
        self,
        input_paths: List[Path],
        output_path: Path,
        options: Dict[str, Any],
    ) -> Path:
        if len(input_paths) != 1:
            raise ConversionError("Exactly 1 PDF file is required")

        input_path = input_paths[0]

        try:
            from pdf2docx import Converter
        except ImportError:
            raise ConversionError("pdf2docx is not installed")

        try:
            cv = Converter(str(input_path))
            cv.convert(str(output_path), start=0, end=None)
            cv.close()
        except Exception as e:
            raise ConversionError(f"PDF to Word conversion failed: {str(e)}")

        if not output_path.exists():
            raise ConversionError("pdf2docx did not produce an output file")

        logger.info(f"PDF to Word complete: {input_path.name} -> {output_path}")
        return output_path
