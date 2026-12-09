from app.converters.base import BaseConverter, ConversionError
from app.converters.merge import MergeConverter
from app.converters.split import SplitConverter
from app.converters.compress import CompressConverter
from app.converters.images import PdfToJpgConverter, ImagesToPdfConverter
from app.converters.office import WordToPdfConverter, PdfToWordConverter
from app.converters.security import ProtectConverter
from app.converters.rotate import RotateConverter
from app.converters.ocr import OCRConverter

CONVERTERS: dict = {
    "merge": MergeConverter(),
    "split": SplitConverter(),
    "compress": CompressConverter(),
    "pdf-to-jpg": PdfToJpgConverter(),
    "jpg-to-pdf": ImagesToPdfConverter(),
    "word-to-pdf": WordToPdfConverter(),
    "pdf-to-word": PdfToWordConverter(),
    "protect": ProtectConverter(),
    "rotate": RotateConverter(),
    "ocr": OCRConverter(),
}


def get_converter(tool_name: str) -> BaseConverter:
    if tool_name not in CONVERTERS:
        raise ConversionError(f"Unknown tool: '{tool_name}'")
    return CONVERTERS[tool_name]
