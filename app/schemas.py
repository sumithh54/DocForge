from typing import Any, Dict, List, Optional

from fastapi import Form
from pydantic import Field


class TaskOptions(Dict[str, Any]):
    pass


class TaskRequest:
    pass


def parse_options(options_str: Optional[str] = Form(None)) -> Dict[str, Any]:
    import json

    if options_str:
        try:
            return json.loads(options_str)
        except (json.JSONDecodeError, TypeError):
            return {}
    return {}
