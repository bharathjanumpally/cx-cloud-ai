from cx_cloud_ai.agent_state import AgentStateManager
from cx_cloud_ai.ai import ConversationSummarizer, IntentClassifier
from cx_cloud_ai.audit import AuditLogger
from cx_cloud_ai.routing import SmartRouter
from cx_cloud_ai.sla import SLAMonitor


def main() -> None:
    classifier = IntentClassifier()
    router = SmartRouter()
    router.add_rule(
        channel="voice",
        intent="billing_issue",
        priority="high",
        route_to="billing_specialist_queue",
    )

    agents = AgentStateManager()
    agents.update_agent(
        "agent-123",
        state="AVAILABLE",
        skills=["billing_issue"],
        active_channels=["voice"],
    )

    message = "I was charged twice and this is urgent."
    intent = classifier.classify(message)
    decision = router.route(
        {
            "channel": "voice",
            "customer_tier": "premium",
            "intent": intent,
            "sentiment": "negative",
            "priority": "high",
        }
    )
    available_agents = agents.find_available_agents(skill=intent, channel="voice")

    summary = ConversationSummarizer().summarize(
        [
            f"Customer: {message}",
            "Agent: I can help check that.",
        ]
    )

    monitor = SLAMonitor()
    monitor.define_sla(metric="response_latency_ms", threshold=300, percentile="p99")
    breach = monitor.check("response_latency_ms", 142)

    audit = AuditLogger()
    audit.log_event(
        event_type="AI_SUMMARY_GENERATED",
        customer_id="customer-123",
        agent_id=available_agents[0].agent_id if available_agents else None,
        decision=decision.queue,
        metadata={"summary": summary.short_summary, "sla_breached": breach.breached},
    )

    print(
        {
            "route": decision.queue,
            "agent": available_agents[0].agent_id if available_agents else None,
            "summary": summary.short_summary,
            "audit_events": len(audit.events),
        }
    )


if __name__ == "__main__":
    main()
