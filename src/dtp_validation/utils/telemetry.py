"""
Telemetry data structures for Deep Thinking Protocol monitoring.

This module provides data classes and utilities for collecting,
storing, and processing telemetry data from DTP execution.
"""

from dataclasses import dataclass, field
from typing import Dict, List, Any, Optional
from datetime import datetime


@dataclass
class TelemetryData:
    """Telemetry data structure matching SCXML data model."""

    session_id: str = ""
    start_time: str = ""
    current_phase: str = ""
    question_count: int = 0
    verification_checks: int = 0
    inconsistencies: int = 0
    token_budget_used: int = 0
    complexity_scores: Dict[str, Any] = field(default_factory=dict)
    information_gain: List[float] = field(default_factory=list)
    phase_durations: Dict[str, int] = field(default_factory=dict)
    axiom_violations: List[str] = field(default_factory=list)
    quality_metrics: Dict[str, float] = field(default_factory=dict)
    end_time: Optional[str] = None
    total_duration: Optional[int] = None


@dataclass
class ConfigData:
    """Configuration data for DTP execution."""

    question_min: int = 30
    verification_min: int = 10
    complexity_scale_max: int = 5
    centrality_scale_max: int = 3
    max_iterations: int = 3
    quality_threshold: float = 0.85


@dataclass
class ContextData:
    """Context data for DTP execution."""

    user_query: str = ""
    complexity_assessment: int = 0
    activation_trigger: str = ""
    categories: List[Dict[str, Any]] = field(default_factory=list)
    current_category: str = ""
    question_allocation: Dict[str, int] = field(default_factory=dict)
    analysis_results: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ValidationResult:
    """Represents a validation result with pass/fail status and details."""

    pattern_id: str
    rule_context: str
    assertion: str
    passed: bool
    message: str
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())


@dataclass
class TestResult:
    """Represents a test execution result."""

    test_id: str
    test_type: str
    passed: bool
    duration_ms: float
    error_message: Optional[str] = None
    metrics: Dict[str, Any] = field(default_factory=dict)


class TelemetryCollector:
    """Collects and aggregates telemetry data during DTP execution."""

    def __init__(self):
        self.events: List[Dict[str, Any]] = []
        self.metrics: Dict[str, Any] = {}

    def log_event(self, event_type: str, data: Dict[str, Any]) -> None:
        """Log a telemetry event with timestamp."""
        event = {
            "timestamp": datetime.now().isoformat(),
            "type": event_type,
            "data": data,
        }
        self.events.append(event)

    def update_metric(self, metric_name: str, value: Any) -> None:
        """Update a telemetry metric."""
        self.metrics[metric_name] = value

    def get_summary(self) -> Dict[str, Any]:
        """Get a summary of collected telemetry."""
        return {
            "event_count": len(self.events),
            "metrics": self.metrics,
            "collection_period": {
                "start": self.events[0]["timestamp"] if self.events else None,
                "end": self.events[-1]["timestamp"] if self.events else None,
            },
        }
