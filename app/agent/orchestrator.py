import datetime
import logging
import traceback

from app.core.schemas import (
    CustomerRequest,
    AgentResponse,
    WorkflowTrace,
    IntentResult,
    PriorityResult,
    PolicyResult,
    DraftResult,
    ValidationResult,
    RoutingResult
)
from app.nodes import (
    intent_node,
    priority_node,
    policy_node,
    draft_node,
    validation_node,
    router_node
)

logger = logging.getLogger(__name__)

def _get_timestamp() -> str:
    return datetime.datetime.now(datetime.timezone.utc).isoformat()

async def run(request: CustomerRequest) -> AgentResponse:
    trace = WorkflowTrace()
    trace.timestamps["start"] = _get_timestamp()

    # 1. Intent Node
    try:
        trace.intent = await intent_node.run(request.message)
    except Exception as e:
        logger.error(f"Intent node failed: {e}\n{traceback.format_exc()}")
        trace.intent = IntentResult(intent="unknown")
    trace.timestamps["intent"] = _get_timestamp()

    # 2. Priority Node
    try:
        trace.priority = await priority_node.run(trace.intent.intent, request.message)
    except Exception as e:
        logger.error(f"Priority node failed: {e}\n{traceback.format_exc()}")
        trace.priority = PriorityResult(level="medium", reason="Error in priority node, defaulting to medium.")
    trace.timestamps["priority"] = _get_timestamp()

    # 3. Policy Node
    try:
        trace.policy = await policy_node.run(trace.intent.intent)
    except Exception as e:
        logger.error(f"Policy node failed: {e}\n{traceback.format_exc()}")
        trace.policy = PolicyResult(policy_text="Error retrieving policy.", matched=False)
    trace.timestamps["policy"] = _get_timestamp()

    # 4. Draft Node
    try:
        trace.draft = await draft_node.run(
            request.message,
            trace.intent.intent,
            trace.priority.level,
            trace.policy.policy_text
        )
    except Exception as e:
        logger.error(f"Draft node failed: {e}\n{traceback.format_exc()}")
        trace.draft = DraftResult(
            draft_response="We apologize, but we are currently experiencing technical difficulties.",
            missing_info=[],
            suggested_action="Try again later"
        )
    trace.timestamps["draft"] = _get_timestamp()

    # 5. Validation Node
    try:
        trace.validation = await validation_node.run(
            trace.draft,
            trace.policy.policy_text,
            trace.priority.level
        )
    except Exception as e:
        logger.error(f"Validation node failed: {e}\n{traceback.format_exc()}")
        trace.validation = ValidationResult(is_valid=False, issues=["Error during validation."])
    trace.timestamps["validation"] = _get_timestamp()

    # 6. Router Node
    try:
        trace.routing = await router_node.run(
            trace.priority.level,
            trace.validation,
            trace.draft.missing_info
        )
    except Exception as e:
        logger.error(f"Router node failed: {e}\n{traceback.format_exc()}")
        trace.routing = RoutingResult(action="escalate", reason="Error during routing.")
    trace.timestamps["router"] = _get_timestamp()

    # Determine final response
    if trace.routing.action == "reply":
        final_response = trace.draft.draft_response
    elif trace.routing.action == "request_info":
        info_list = ", ".join(trace.draft.missing_info)
        final_response = f"{trace.draft.draft_response}\n\nPlease provide the following additional information: {info_list}"
    else:  # escalate
        final_response = "We have escalated your case to a human agent who will be in touch shortly."

    trace.final_response = final_response
    trace.timestamps["end"] = _get_timestamp()

    return AgentResponse(
        final_response=final_response,
        action=trace.routing.action,
        trace=trace
    )
