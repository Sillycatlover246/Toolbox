from dataclasses import dataclass
from typing import List


@dataclass(frozen=True)
class ToolLink:
    key: str           # stable identifier for favorites
    name: str
    description: str
    endpoint: str      # Flask endpoint name


def get_tools() -> List[ToolLink]:
    return [
        ToolLink(
            key="converter",
            name="Unit Converter",
            description="Convert common units (grams/oz, kg/lb, ml/fl oz, cm/in).",
            endpoint="tools.converter",
        ),
        ToolLink(
            key="calculator",
            name="Calculator",
            description="Basic arithmetic and percentage calculations.",
            endpoint="tools.calculator",
        ),
    ]


def tool_by_key(key: str) -> ToolLink | None:
    for t in get_tools():
        if t.key == key:
            return t
    return None
