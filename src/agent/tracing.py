import time
import json
from dataclasses import dataclass, field, asdict
from typing import Any

@dataclass
class ToolTrace:
    tool_name: str
    arguments: dict
    output: Any
    duration_seconds: float

@dataclass
class ExecutionTrace:
    question: str
    start_time: str
    end_time: str = ""
    total_duration_seconds: float = 0.0
    model_used: str = ""
    tool_calls: list[ToolTrace] = field(default_factory=list)
    final_answer: str = ""
    estimated_input_tokens: int = 0
    estimated_output_tokens: int = 0
    estimated_cost_usd: float = 0.0

    def to_dict(self) -> dict:
        return asdict(self)

    def to_json(self, indent: int = 2) -> str:
        return json.dumps(self.to_dict(), indent=indent, default=str)
