"""The Report is the artifact CI keeps: a JSON you can diff run-over-run."""
from __future__ import annotations

from pathlib import Path
from typing import List

from pydantic import BaseModel


class CaseResult(BaseModel):
    id: str
    passed: bool
    score: float = 0.0


class Report(BaseModel):
    suite: str
    threshold: float
    n: int
    passed: int
    pass_rate: float
    results: List[CaseResult]

    def meets_threshold(self) -> bool:
        return self.pass_rate >= self.threshold

    def to_markdown(self) -> str:
        status = "✅ PASS" if self.meets_threshold() else "❌ FAIL"
        lines = [
            f"## Eval report — {self.suite}  {status}",
            "",
            f"- Pass-rate: **{self.pass_rate:.0%}**  ({self.passed}/{self.n})",
            f"- Threshold: {self.threshold:.0%}",
            "",
            "| Case | Passed | Score |",
            "|---|---|---|",
        ]
        for r in self.results:
            lines.append(f"| {r.id} | {'✅' if r.passed else '❌'} | {r.score:.2f} |")
        return "\n".join(lines)

    def save(self, path) -> None:
        Path(path).write_text(self.model_dump_json(indent=2), encoding="utf-8")

    @classmethod
    def load(cls, path) -> "Report":
        return cls.model_validate_json(Path(path).read_text(encoding="utf-8"))
