from app.core.schemas import ValidationResult, RoutingResult

# Issues that are severe enough to trigger escalation rather than just flagging
CRITICAL_ISSUES = {
    "Response is too short (under 20 characters).",
    "Response does not appear to reference any policy-specific terms.",
    "High-priority response lacks empathetic or urgent tone.",
}


async def run(
    priority: str,
    validation: ValidationResult,
    missing_info: list[str]
) -> RoutingResult:
    """
    Node 6: Routing / Escalation Decision
    Applies a decision tree to determine the final action:
      - escalate  : validation failed with critical issues OR high-priority case
      - request_info: validation passed but information is missing from the customer
      - reply     : draft is valid and complete -- send it
    """

    # Branch 1: Critical validation failure -> escalate
    if not validation.is_valid:
        critical_hit = any(issue in CRITICAL_ISSUES for issue in validation.issues)
        if critical_hit:
            return RoutingResult(
                action="escalate",
                reason=f"Validation failed with critical issues: {'; '.join(validation.issues)}"
            )

    # Branch 2: High priority -> always escalate to a human agent
    if priority == "high":
        return RoutingResult(
            action="escalate",
            reason="High-priority case requires immediate human agent intervention."
        )

    # Branch 3: Missing info needed from customer
    if missing_info:
        return RoutingResult(
            action="request_info",
            reason=f"Additional information required from customer: {', '.join(missing_info)}."
        )

    # Branch 4: All clear -- reply directly
    return RoutingResult(
        action="reply",
        reason="Draft is valid and complete. Sending response to customer."
    )
