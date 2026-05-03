"""Estructuras de datos para los resultados de validación."""
from dataclasses import dataclass, field
from typing import Optional
from datetime import datetime


@dataclass
class CheckResult:
    table: str
    column: Optional[str]
    check_type: str
    description: str
    passed: bool
    detail: str
    value: object = None
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())

    def label(self) -> str:
        return f"{self.table}.{self.column}" if self.column else self.table


@dataclass
class Report:
    results: list
    started_at: str
    finished_at: str

    @property
    def passed(self) -> bool:
        return all(r.passed for r in self.results)

    def summary(self) -> str:
        ok = sum(1 for r in self.results if r.passed)
        return f"{ok}/{len(self.results)} checks OK | {len(self.results) - ok} fallidos"

    def failed_checks(self) -> list:
        return [r for r in self.results if not r.passed]
