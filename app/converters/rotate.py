import logging
from pathlib import Path
from typing import Any, Dict, List

from pypdf import PdfReader, PdfWriter

from app.converters.base import BaseConverter, ConversionError

logger = logging.getLogger(__name__)

VALID_ANGLES = {90, 180, 270}


class RotateConverter(BaseConverter):
    tool_name = "rotate"

    def validate_options(self, options: Dict[str, Any]) -> None:
        angle = options.get("angle", 90)
        try:
            angle = int(angle)
        except (ValueError, TypeError):
            raise ConversionError(
                f"Invalid rotation angle '{angle}'. Use one of: {', '.join(str(a) for a in sorted(VALID_ANGLES))}"
            )
        if angle not in VALID_ANGLES:
            raise ConversionError(
                f"Invalid rotation angle '{angle}'. Use one of: {', '.join(str(a) for a in sorted(VALID_ANGLES))}"
            )

    def process(
        self,
        input_paths: List[Path],
        output_path: Path,
        options: Dict[str, Any],
    ) -> Path:
        if len(input_paths) != 1:
            raise ConversionError("Exactly 1 PDF file is required for rotation")

        input_path = input_paths[0]
        angle = int(options.get("angle", 90))
        if angle not in VALID_ANGLES:
            raise ConversionError(
                f"Invalid rotation angle '{angle}'. Use one of: {', '.join(str(a) for a in sorted(VALID_ANGLES))}"
            )

        try:
            reader = PdfReader(str(input_path))
        except Exception as e:
            raise ConversionError(f"Failed to read PDF: {str(e)}")

        if len(reader.pages) == 0:
            raise ConversionError("The input PDF has no pages")

        writer = PdfWriter()
        for i, page in enumerate(reader.pages):
            page.rotate(angle)
            writer.add_page(page)
            logger.info(f"Rotated page {i + 1} by {angle} degrees")

        with open(output_path, "wb") as f:
            writer.write(f)

        logger.info(
            f"Rotation complete: {len(writer.pages)} pages rotated {angle}° -> {output_path}"
        )
        return output_path
