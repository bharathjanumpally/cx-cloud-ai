from cx_cloud_ai.agent_state import AgentStateManager


def test_find_available_agents_by_skill_and_channel() -> None:
    manager = AgentStateManager()
    manager.update_agent(
        "agent-1",
        state="AVAILABLE",
        skills=["billing"],
        active_channels=["voice"],
    )
    manager.update_agent(
        "agent-2",
        state="BUSY",
        skills=["billing"],
        active_channels=["voice"],
    )

    agents = manager.find_available_agents(skill="billing", channel="voice")

    assert [agent.agent_id for agent in agents] == ["agent-1"]


def test_assign_work_marks_agent_busy_at_capacity() -> None:
    manager = AgentStateManager()
    manager.update_agent("agent-1", state="AVAILABLE", capacity=1)

    agent = manager.assign_work("agent-1")

    assert agent.current_load == 1
    assert agent.state == "BUSY"
