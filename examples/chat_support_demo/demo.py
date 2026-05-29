from cx_cloud_ai.ai import IntentClassifier
from cx_cloud_ai.routing import SmartRouter


router = SmartRouter()
router.add_rule(channel="chat", intent="refund_request", route_to="refund_support_queue")

message = "Can I get a refund for my last order?"
intent = IntentClassifier().classify(message)
decision = router.route({"channel": "chat", "intent": intent})

print({"intent": intent, "route": decision.queue})
