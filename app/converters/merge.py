import logging
from pathlib import Path
from typing import Any, Dict, List

from pypdf import PdfReader, PdfWriter

from app.converters.base import BaseConverter, ConversionError

logger = logging.getLogger(__name__)


class MergeConverter(BaseConverter):
    tool_name = "merge"

    def process(
        self,
        input_paths: List[Path],
        output_path: Path,
        options: Dict[str, Any],
    ) -> Path:
        if len(input_paths) < 2:
            raise ConversionError("At least 2 PDF files are required for merging")

        writer = PdfWriter()
        for idx, input_path in enumerate(input_paths):
            try:
                reader = PdfReader(str(input_path))
                for page in reader.pages:
                    writer.add_page(page)
                logger.info(f"Merged {input_path.name} ({len(reader.pages)} pages)")
            except Exception as e:
                raise ConversionError(
                    f"Failed to read PDF '{input_path.name}': {str(e)}"
                )

        if len(writer.pages) == 0:
            raise ConversionError("No pages found in any of the input PDFs")

        with open(output_path, "wb") as f:
            writer.write(f)

        logger.info(
            f"Merge complete: {len(writer.pages)} total pages -> {output_path}"
        )
        return output_path
