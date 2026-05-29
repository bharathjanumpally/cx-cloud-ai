from __future__ import annotations

from dataclasses import dataclass, field
from typing import List


@dataclass
class Agent:
    agent_id: str
    state: str
    skills: List[str] = field(default_factory=list)
    active_channels: List[str] = field(default_factory=list)
    capacity: int = 1
    current_load: int = 0

    @property
    def can_accept_work(self) -> bool:
        return self.current_load < self.capacity
