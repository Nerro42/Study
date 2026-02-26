from dataclasses import dataclass
from typing import Any, Dict


@dataclass
class MetricsStats:
    success_metrics: Dict[str, list[float]] = None
    error_metrics: Dict[str, list[tuple[float, str]]] = None

    def __post_init__(self):
        if self.success_metrics is None:
            self.success_metrics = {}
        if self.error_metrics is None:
            self.error_metrics = {}

    def record_success(self, name: str, duration: float):
        if name not in self.success_metrics:
            self.success_metrics[name] = []
        self.success_metrics[name].append(duration)

    def record_error(self, name: str, duration: float, exc_type: str):
        if name not in self.error_metrics:
            self.error_metrics[name] = []
        self.error_metrics[name].append((duration, exc_type))

    def snapshot(self) -> Dict[str, Any]:
        return {"success": self.success_metrics, "errors": self.error_metrics}
