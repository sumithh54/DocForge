import logging
import zipfile
from pathlib import Path
from typing import Any, Dict, List

import pymupdf as fitz
from PIL import Image

from app.converters.base import BaseConverter, ConversionError

logger = logging.getLogger(__name__)

DPI_OPTIONS = {150: 150, 300: 300}


class PdfToJpgConverter(BaseConverter):
    tool_name = "pdf-to-jpg"

    def process(
        self,
        input_paths: List[Path],
        output_path: Path,
        options: Dict[str, Any],
    ) -> Path:
        if len(input_paths) != 1:
            raise ConversionError("Exactly 1 PDF file is required")

        input_path = input_paths[0]
        dpi = int(options.get("dpi", 150))
        if dpi not in DPI_OPTIONS:
            raise ConversionError(f"Invalid DPI '{dpi}'. Use 150 or 300")

        try:
            doc = fitz.open(str(input_path))
        except Exception as e:
            raise ConversionError(f"Failed to open PDF: {str(e)}")

        if doc.page_count == 0:
            raise ConversionError("The input PDF has no pages")

        temp_dir = output_path.parent / "jpg_pages"
        temp_dir.mkdir(exist_ok=True)

        jpg_files: List[Path] = []
        for i, page in enumerate(doc):
            pix = page.get_pixmap(dpi=dpi)
            img_path = temp_dir / f"page_{i + 1}.jpg"
            pix.save(str(img_path))
            jpg_files.append(img_path)
            logger.info(f"Rendered page {i + 1} -> {img_path}")
            pix = None

        doc.close()

        with zipfile.ZipFile(output_path, "w", zipfile.ZIP_DEFLATED) as zf:
            for jf in jpg_files:
                zf.write(jf, jf.name)

        logger.info(f"PDF to JPG complete: {len(jpg_files)} pages -> {output_path}")
        return output_path


class ImagesToPdfConverter(BaseConverter):
    tool_name = "jpg-to-pdf"

    def process(
        self,
        input_paths: List[Path],
        output_path: Path,
        options: Dict[str, Any],
    ) -> Path:
        if len(input_paths) < 1:
            raise ConversionError("At least 1 image file is required")

        orientation = options.get("orientation", "portrait")
        margin = int(options.get("margin") or 0)

        images: List[Image.Image] = []
        for input_path in input_paths:
            try:
                img = Image.open(str(input_path))
                img = img.convert("RGB")
                images.append(img)
                logger.info(f"Loaded image: {input_path.name} ({img.size})")
            except Exception as e:
                raise ConversionError(
                    f"Failed to load image '{input_path.name}': {str(e)}"
                )

        if orientation == "landscape":
            images = [
                img if img.width > img.height else img.transpose(Image.ROTATE_90)
                for img in images
            ]
        elif orientation == "portrait":
            images = [
                img if img.height > img.width else img.transpose(Image.ROTATE_270)
                for img in images
            ]

        if margin > 0:
            images = [self._add_margin(img, margin) for img in images]

        images[0].save(
            str(output_path),
            "PDF",
            resolution=72.0,
            save_all=True,
            append_images=images[1:],
        )

        for img in images:
            img.close()

        logger.info(f"Images to PDF complete: {len(images)} images -> {output_path}")
        return output_path

    def _add_margin(self, img: Image.Image, margin: int) -> Image.Image:
        new_width = img.width + 2 * margin
        new_height = img.height + 2 * margin
        new_img = Image.new("RGB", (new_width, new_height), "white")
        new_img.paste(img, (margin, margin))
        return new_img
