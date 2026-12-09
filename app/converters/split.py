import logging
import re
import zipfile
from pathlib import Path
from typing import Any, Dict, List

from pypdf import PdfReader, PdfWriter

from app.converters.base import BaseConverter, ConversionError

logger = logging.getLogger(__name__)


def parse_page_ranges(ranges_str: str, total_pages: int) -> List[int]:
    if not ranges_str or not ranges_str.strip():
        raise ConversionError("Page ranges string cannot be empty")

    page_nums: List[int] = []
    parts = ranges_str.split(",")
    for part in parts:
        part = part.strip()
        if not part:
            continue
        if "-" in part:
            match = re.match(r"^(\d+)-(\d+)$", part)
            if not match:
                raise ConversionError(
                    f"Invalid page range format: '{part}'. Use formats like '1-3' or '5'"
                )
            start, end = int(match.group(1)), int(match.group(2))
            if start < 1 or end > total_pages or start > end:
                raise ConversionError(
                    f"Page range '{part}' is out of bounds (1-{total_pages})"
                )
            page_nums.extend(range(start, end + 1))
        else:
            try:
                page_num = int(part)
            except ValueError:
                raise ConversionError(f"Invalid page number: '{part}'")
            if page_num < 1 or page_num > total_pages:
                raise ConversionError(
                    f"Page number {page_num} is out of bounds (1-{total_pages})"
                )
            page_nums.append(page_num)

    if not page_nums:
        raise ConversionError("No valid page numbers found in ranges")

    return page_nums


class SplitConverter(BaseConverter):
    tool_name = "split"

    def process(
        self,
        input_paths: List[Path],
        output_path: Path,
        options: Dict[str, Any],
    ) -> Path:
        if len(input_paths) != 1:
            raise ConversionError("Exactly 1 PDF file is required for splitting")

        input_path = input_paths[0]
        mode = options.get("mode", "ranges")
        ranges_str = options.get("ranges", "")

        try:
            reader = PdfReader(str(input_path))
        except Exception as e:
            raise ConversionError(f"Failed to read PDF: {str(e)}")

        total_pages = len(reader.pages)
        if total_pages == 0:
            raise ConversionError("The input PDF has no pages")

        if mode == "individual":
            return self._split_individual(reader, output_path)
        elif mode == "ranges":
            return self._split_ranges(reader, output_path, ranges_str, total_pages)
        else:
            raise ConversionError(f"Unknown split mode: '{mode}'")

    def _split_ranges(
        self,
        reader: PdfReader,
        output_path: Path,
        ranges_str: str,
        total_pages: int,
    ) -> Path:
        page_nums = parse_page_ranges(ranges_str, total_pages)
        logger.info(f"Splitting pages: {page_nums}")

        writer = PdfWriter()
        for page_num in page_nums:
            writer.add_page(reader.pages[page_num - 1])

        with open(output_path, "wb") as f:
            writer.write(f)

        logger.info(f"Split complete: {len(page_nums)} pages -> {output_path}")
        return output_path

    def _split_individual(
        self, reader: PdfReader, output_path: Path
    ) -> Path:
        total_pages = len(reader.pages)
        temp_dir = output_path.parent / "split_pages"
        temp_dir.mkdir(exist_ok=True)

        page_files: List[Path] = []
        for i, page in enumerate(reader.pages):
            writer = PdfWriter()
            writer.add_page(page)
            page_path = temp_dir / f"page_{i + 1}.pdf"
            with open(page_path, "wb") as f:
                writer.write(f)
            page_files.append(page_path)
            logger.info(f"Extracted page {i + 1} -> {page_path}")

        with zipfile.ZipFile(output_path, "w", zipfile.ZIP_DEFLATED) as zf:
            for pf in page_files:
                zf.write(pf, pf.name)

        logger.info(f"Individual split complete: {total_pages} pages -> {output_path}")
        return output_path
