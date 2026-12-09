import logging
from pathlib import Path
from typing import Any, Dict, List

import pikepdf

from app.converters.base import BaseConverter, ConversionError

logger = logging.getLogger(__name__)


class ProtectConverter(BaseConverter):
    tool_name = "protect"

    def process(
        self,
        input_paths: List[Path],
        output_path: Path,
        options: Dict[str, Any],
    ) -> Path:
        if len(input_paths) != 1:
            raise ConversionError("Exactly 1 PDF file is required")

        input_path = input_paths[0]
        mode = options.get("mode", "protect")
        password = options.get("password", "")

        if not password:
            raise ConversionError("A password is required")

        if mode == "protect":
            return self._protect(input_path, output_path, password)
        elif mode == "unlock":
            return self._unlock(input_path, output_path, password)
        else:
            raise ConversionError(
                f"Unknown protect mode '{mode}'. Use 'protect' or 'unlock'"
            )

    def _protect(self, input_path: Path, output_path: Path, password: str) -> Path:
        try:
            pdf = pikepdf.open(str(input_path))
        except pikepdf.PasswordError:
            try:
                pdf = pikepdf.open(str(input_path), password=password)
            except Exception:
                raise ConversionError("Failed to open PDF file")
        except Exception as e:
            raise ConversionError(f"Failed to open PDF: {str(e)}")

        try:
            pdf.save(
                str(output_path),
                encryption=pikepdf.Encryption(
                    owner=password,
                    user=password,
                    R=6,
                ),
            )
        except Exception as e:
            raise ConversionError(f"Failed to encrypt PDF: {str(e)}")
        finally:
            pdf.close()

        logger.info(f"PDF protected with password -> {output_path}")
        return output_path

    def _unlock(self, input_path: Path, output_path: Path, password: str) -> Path:
        try:
            pdf = pikepdf.open(str(input_path), password=password)
        except pikepdf.PasswordError:
            raise ConversionError("Incorrect password for the encrypted PDF")
        except Exception as e:
            raise ConversionError(f"Failed to open encrypted PDF: {str(e)}")

        try:
            pdf.save(str(output_path))
        except Exception as e:
            raise ConversionError(f"Failed to remove encryption: {str(e)}")
        finally:
            pdf.close()

        logger.info(f"PDF password removed -> {output_path}")
        return output_path
