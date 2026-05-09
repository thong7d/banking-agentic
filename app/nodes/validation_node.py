from app.core.schemas import DraftResult, ValidationResult

MIN_RESPONSE_LENGTH = 20

HIGH_PRIORITY_EMPATHY_KEYWORDS = {
    "sincerely", "apologize", "sorry", "immediately", "urgently",
    "priority", "escalate", "understand", "concern"
}


def _extract_policy_keywords(policy_text: str) -> list[str]:
    """Extracts meaningful words (>4 chars) from the policy to check for overlap."""
    stopwords = {"that", "your", "will", "with", "have", "this", "from", "they", "been", "also"}
    words = [w.strip(".,;:\"'()").lower() for w in policy_text.split()]
    return [w for w in words if len(w) > 4 and w not in stopwords]


async def run(draft: DraftResult, policy_text: str, priority: str) -> ValidationResult:
    """
    Node 5: Response Validation
    Applies four rule-based checks on the drafted response:
    1. Length check  -- response must be at least 20 characters
    2. Policy consistency -- draft should contain at least one keyword from the policy
    3. Priority-tone alignment -- high-priority responses must convey empathy/urgency
    4. Completeness -- flags if missing_info is non-empty
    """
    issues: list[str] = []

    # Check 1: Minimum length
    if len(draft.draft_response.strip()) < MIN_RESPONSE_LENGTH:
        issues.append("Response is too short (under 20 characters).")

    # Check 2: Policy consistency
    policy_keywords = _extract_policy_keywords(policy_text)
    draft_lower = draft.draft_response.lower()
    overlap = [kw for kw in policy_keywords if kw in draft_lower]
    if not overlap:
        issues.append("Response does not appear to reference any policy-specific terms.")

    # Check 3: Priority-tone alignment for high-priority cases
    if priority == "high":
        has_empathy = any(kw in draft_lower for kw in HIGH_PRIORITY_EMPATHY_KEYWORDS)
        if not has_empathy:
            issues.append("High-priority response lacks empathetic or urgent tone.")

    # Check 4: Missing information flag
    if draft.missing_info:
        issues.append(
            f"Response may be incomplete: missing information identified "
            f"({', '.join(draft.missing_info)})."
        )

    is_valid = len(issues) == 0
    return ValidationResult(is_valid=is_valid, issues=issues)
