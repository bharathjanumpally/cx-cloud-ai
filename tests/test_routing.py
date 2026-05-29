from cx_cloud_ai.routing import SmartRouter


def test_smart_router_chooses_most_specific_rule() -> None:
    router = SmartRouter()
    router.add_rule(intent="billing_issue", route_to="billing_general")
    router.add_rule(
        channel="voice",
        intent="billing_issue",
        priority="high",
        route_to="billing_voice_priority",
    )

    decision = router.route(
        {"channel": "voice", "intent": "billing_issue", "priority": "high"}
    )

    assert decision.queue == "billing_voice_priority"
    assert decision.metadata["matched_rules"] == 2


def test_smart_router_uses_default_queue() -> None:
    router = SmartRouter(default_queue="general")

    decision = router.route({"channel": "email", "intent": "unknown"})

    assert decision.queue == "general"
    assert decision.rule is None
