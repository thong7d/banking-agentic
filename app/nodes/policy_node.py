from app.core.schemas import PolicyResult
from app.data.policies import POLICIES, DEFAULT_POLICY


async def run(intent: str) -> PolicyResult:
    """
    Node 3: Policy Lookup
    Performs a direct dictionary lookup using the detected intent.
    Returns the matched policy text, or a default fallback if no match is found.
    """
    policy_text = POLICIES.get(intent)
    if policy_text:
        return PolicyResult(policy_text=policy_text, matched=True)
    return PolicyResult(policy_text=DEFAULT_POLICY, matched=False)
