from cx_cloud_ai.ai import ConversationSummarizer, IntentClassifier


def test_intent_classifier_detects_billing_issue() -> None:
    assert IntentClassifier().classify("I was charged twice") == "billing_issue"


def test_summarizer_returns_actionable_fields() -> None:
    summary = ConversationSummarizer().summarize(
        [
            "Customer: I was charged twice.",
            "Agent: I can help check that.",
            "Customer: This is urgent.",
        ]
    )

    assert summary.intent == "billing_issue"
    assert summary.sentiment == "negative"
    assert summary.action_items
    assert summary.escalation_risk == "medium"
