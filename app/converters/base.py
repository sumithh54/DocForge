from pathlib import Path
from typing import Any, Dict, List


class ConversionError(Exception):
    pass


class BaseConverter:
    tool_name: str = ""

    def process(
        self,
        input_paths: List[Path],
        output_path: Path,
        options: Dict[str, Any],
    ) -> Path:
        raise NotImplementedError

    def validate_options(self, options: Dict[str, Any]) -> None:
        pass
