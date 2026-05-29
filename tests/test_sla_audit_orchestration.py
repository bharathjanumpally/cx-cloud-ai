from cx_cloud_ai.audit import AuditLogger
from cx_cloud_ai.orchestration import WorkloadOrchestrator
from cx_cloud_ai.sla import SLAMonitor


def test_sla_monitor_detects_breach() -> None:
    monitor = SLAMonitor()
    monitor.define_sla(metric="response_latency_ms", threshold=300, percentile="p99")

    breach = monitor.check("response_latency_ms", 420)

    assert breach.breached is True
    assert monitor.snapshot("response_latency_ms")["p99"] == 420.0


def test_audit_logger_hashes_customer_and_redacts_metadata() -> None:
    logger = AuditLogger()

    event = logger.log_event(
        event_type="AI_SUMMARY_GENERATED",
        customer_id="customer-123",
        agent_id="agent-123",
        decision="summary_created",
        metadata={"text": "Email me at customer@example.com"},
    )

    assert event.customer_id.startswith("sha256:")
    assert event.metadata["text"] == "Email me at [REDACTED_EMAIL]"


def test_workload_orchestrator_assigns_least_utilized_worker() -> None:
    orchestrator = WorkloadOrchestrator()
    orchestrator.register_worker("worker-1", capacity=1)
    orchestrator.register_worker("worker-2", capacity=10)

    first = orchestrator.assign_task({"task_type": "conversation_summary"})
    second = orchestrator.assign_task({"task_type": "conversation_summary"})

    assert first["assigned"] is True
    assert second["worker_id"] == "worker-2"
