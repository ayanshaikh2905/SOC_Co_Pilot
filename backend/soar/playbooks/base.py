"""
soar/playbooks/base.py
-----------------------
Base playbook class and step model.
All playbooks inherit from BasePlaybook.

Architecture:
  - PlaybookStep  : A single automated action (block_ip, disable_user, etc.)
  - BasePlaybook  : Abstract base with run() method
  - PlaybookResult: Execution summary returned to the API
"""

import logging
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Optional

logger = logging.getLogger(__name__)


class StepStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    SUCCESS = "success"
    FAILED = "failed"
    SKIPPED = "skipped"


@dataclass
class PlaybookStep:
    """Represents a single step in a SOAR playbook."""
    name: str
    action: str                  # e.g. "block_ip", "disable_user"
    params: dict = field(default_factory=dict)
    status: StepStatus = StepStatus.PENDING
    result: Optional[str] = None
    started_at: Optional[str] = None
    completed_at: Optional[str] = None

    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "action": self.action,
            "params": self.params,
            "status": self.status.value,
            "result": self.result,
            "started_at": self.started_at,
            "completed_at": self.completed_at,
        }


@dataclass
class PlaybookResult:
    """Final result of a playbook execution."""
    playbook_name: str
    incident_id: int
    status: str = "pending"    # "pending" | "completed" | "partial" | "failed"
    steps: list[PlaybookStep] = field(default_factory=list)
    started_at: str = field(default_factory=lambda: datetime.now().isoformat())
    completed_at: Optional[str] = None
    summary: str = ""

    def to_dict(self) -> dict:
        return {
            "playbook_name": self.playbook_name,
            "incident_id": self.incident_id,
            "status": self.status,
            "steps": [s.to_dict() for s in self.steps],
            "started_at": self.started_at,
            "completed_at": self.completed_at,
            "summary": self.summary,
        }


class BasePlaybook(ABC):
    """Abstract base for all SOAR playbooks."""

    name: str = "base"
    description: str = ""
    applicable_scenarios: list[str] = []

    def __init__(self, incident_id: int, context: dict):
        self.incident_id = incident_id
        self.context = context   # Contains IP, user, device, flags, etc.
        self.result = PlaybookResult(
            playbook_name=self.name,
            incident_id=incident_id,
        )

    @abstractmethod
    def build_steps(self) -> list[PlaybookStep]:
        """Return the ordered list of steps for this playbook."""
        ...

    def run(self) -> PlaybookResult:
        """Execute all playbook steps in order."""
        steps = self.build_steps()
        self.result.steps = steps
        success_count = 0

        logger.info(f"[SOAR] Running playbook '{self.name}' for incident {self.incident_id}")

        for step in steps:
            step.status = StepStatus.RUNNING
            step.started_at = datetime.now().isoformat()
            try:
                from soar.actions.executor import execute_action
                outcome = execute_action(step.action, step.params, self.context)
                step.result = outcome
                step.status = StepStatus.SUCCESS
                success_count += 1
                logger.info(f"  ✓ [{step.action}] {outcome}")
            except Exception as e:
                step.result = f"ERROR: {e}"
                step.status = StepStatus.FAILED
                logger.warning(f"  ✗ [{step.action}] failed: {e}")
            finally:
                step.completed_at = datetime.now().isoformat()

        total = len(steps)
        if success_count == total:
            self.result.status = "completed"
        elif success_count > 0:
            self.result.status = "partial"
        else:
            self.result.status = "failed"

        self.result.completed_at = datetime.now().isoformat()
        self.result.summary = (
            f"Playbook '{self.name}' completed: "
            f"{success_count}/{total} steps successful."
        )
        logger.info(f"[SOAR] {self.result.summary}")
        return self.result
