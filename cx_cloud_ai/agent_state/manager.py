from __future__ import annotations

from enum import Enum
from typing import Dict, Iterable, List, Optional

from cx_cloud_ai.models import Agent


class AgentState(str, Enum):
    AVAILABLE = "AVAILABLE"
    BUSY = "BUSY"
    ON_CALL = "ON_CALL"
    ON_CHAT = "ON_CHAT"
    OFFLINE = "OFFLINE"
    AFTER_CALL_WORK = "AFTER_CALL_WORK"


class AgentStateManager:
    """Tracks agent availability, skills, and load for real-time routing."""

    def __init__(self) -> None:
        self._agents: Dict[str, Agent] = {}

    def update_agent(
        self,
        agent_id: str,
        *,
        state: str,
        skills: Optional[Iterable[str]] = None,
        active_channels: Optional[Iterable[str]] = None,
        capacity: Optional[int] = None,
        current_load: Optional[int] = None,
    ) -> Agent:
        existing = self._agents.get(agent_id)
        agent = existing or Agent(agent_id=agent_id, state=AgentState.OFFLINE.value)
        agent.state = AgentState(state).value
        if skills is not None:
            agent.skills = list(skills)
        if active_channels is not None:
            agent.active_channels = list(active_channels)
        if capacity is not None:
            agent.capacity = capacity
        if current_load is not None:
            agent.current_load = current_load
        self._agents[agent_id] = agent
        return agent

    def get_agent(self, agent_id: str) -> Optional[Agent]:
        return self._agents.get(agent_id)

    def find_available_agents(
        self,
        *,
        skill: Optional[str] = None,
        channel: Optional[str] = None,
    ) -> List[Agent]:
        agents = []
        for agent in self._agents.values():
            if agent.state != AgentState.AVAILABLE.value or not agent.can_accept_work:
                continue
            if skill is not None and skill not in agent.skills:
                continue
            if channel is not None and channel not in agent.active_channels:
                continue
            agents.append(agent)
        return sorted(agents, key=lambda item: (item.current_load, item.agent_id))

    def assign_work(self, agent_id: str, units: int = 1) -> Agent:
        if agent_id not in self._agents:
            raise KeyError(f"Unknown agent: {agent_id}")
        agent = self._agents[agent_id]
        if not agent.can_accept_work:
            raise ValueError(f"Agent {agent_id} is at capacity")
        agent.current_load += units
        if agent.current_load >= agent.capacity:
            agent.state = AgentState.BUSY.value
        return agent
