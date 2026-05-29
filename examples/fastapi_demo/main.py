from __future__ import annotations

import time
from typing import Dict

from fastapi import FastAPI
from pydantic import BaseModel

from cx_cloud_ai.agent_state import AgentStateManager
from cx_cloud_ai.ai import ConversationSummarizer, IntentClassifier
from cx_cloud_ai.audit import AuditLogger
from cx_cloud_ai.models import CustomerRequest
from cx_cloud_ai.routing import SmartRouter
from cx_cloud_ai.sla import SLAMonitor

app = FastAPI(title="AI-Powered Multi-Channel Customer Service Orchestrator")

router = SmartRouter()
router.add_rule(
    channel="chat",
    intent="billing_issue",
    customer_tier="premium",
    route_to="premium_billing_queue",
)
router.add_rule(channel="chat", intent="account_access", route_to="account_support_queue")
router.add_rule(channel="voice", priority="high", route_to="priority_voice_queue")

agents = AgentStateManager()
agents.update_agent(
    "agent-123",
    state="AVAILABLE",
    skills=["billing_issue", "refund_request"],
    active_channels=["chat", "voice"],
    capacity=2,
)
agents.update_agent(
    "agent-456",
    state="AVAILABLE",
    skills=["account_access", "general_support"],
    active_channels=["chat", "email"],
)

classifier = IntentClassifier()
summarizer = ConversationSummarizer()
sla = SLAMonitor()
sla.define_sla(metric="routing_latency_ms", threshold=300, percentile="p99")
audit = AuditLogger()


class OrchestrationRequest(BaseModel):
    channel: str
    customer_id: str
    message: str
    customer_tier: str = "standard"
    priority: str = "normal"


@app.post("/orchestrate")
def orchestrate(payload: OrchestrationRequest) -> Dict[str, object]:
    started = time.perf_counter()
    request_data = payload.model_dump() if hasattr(payload, "model_dump") else payload.dict()
    request = CustomerRequest(**request_data)
    intent = classifier.classify(request.message)
    sentiment = "negative" if "urgent" in request.message.lower() else "neutral"
    routing_payload = {
        **request.to_routing_payload(),
        "intent": intent,
        "sentiment": sentiment,
    }

    decision = router.route(routing_payload)
    available = agents.find_available_agents(skill=intent, channel=request.channel)
    selected_agent = available[0] if available else None
    if selected_agent:
        agents.assign_work(selected_agent.agent_id)

    summary = summarizer.summarize([
        f"Customer: {request.message}",
        "System: Request routed for agent assistance.",
    ])

    latency_ms = (time.perf_counter() - started) * 1000
    breach = sla.check("routing_latency_ms", latency_ms)
    audit_event = audit.log_event(
        event_type="CUSTOMER_REQUEST_ORCHESTRATED",
        customer_id=request.customer_id,
        agent_id=selected_agent.agent_id if selected_agent else None,
        decision=decision.queue,
        metadata={
            "intent": intent,
            "latency_ms": round(latency_ms, 2),
            "message": request.message,
        },
    )

    return {
        "intent": intent,
        "route": decision.queue,
        "agent_id": selected_agent.agent_id if selected_agent else None,
        "summary": summary.__dict__,
        "sla": breach.__dict__,
        "audit_event": audit_event.__dict__,
    }
