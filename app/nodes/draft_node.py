import json
from app.clients.ollama_client import OllamaClient
from app.core.schemas import DraftResult

SYSTEM_PROMPT = (
    "You are a professional banking customer service agent. "
    "Your role is to draft clear, empathetic, and policy-compliant replies to customer inquiries. "
    "Always respond in valid JSON with exactly three keys: "
    "\"draft_response\" (string), \"missing_info\" (list of strings), \"suggested_action\" (string)."
)

USER_PROMPT_TEMPLATE = """\
You are handling the following banking customer inquiry.

Customer Message: "{message}"
Detected Intent: {intent}
Priority Level: {priority}
Relevant Policy: {policy}

Based on the policy above, draft a professional customer service reply. Then:
- List any information that is missing from the customer's message that you would need to fully resolve their issue (as a JSON array of strings).
- Suggest a concrete next action for the customer or agent (as a short string).

Respond ONLY with a valid JSON object in this exact format:
{{
  "draft_response": "<your reply to the customer>",
  "missing_info": ["<item1>", "<item2>"],
  "suggested_action": "<next step>"
}}"""

FALLBACK_TEMPLATES = {
    "high": (
        "We sincerely apologize for the urgent issue you are experiencing. "
        "Your case has been flagged as high priority and our team will contact you immediately. "
        "Please do not take any further action until we reach out."
    ),
    "medium": (
        "Thank you for reaching out. We are looking into your issue and will get back to you as soon as possible. "
        "Our team typically resolves these requests within 1-2 business days."
    ),
    "low": (
        "Thank you for your inquiry. Based on our records, {policy} "
        "Please feel free to contact us if you need further assistance."
    ),
}


def _build_fallback(priority: str, policy_text: str) -> DraftResult:
    """Returns a template-based DraftResult when the LLM is unreachable."""
    template = FALLBACK_TEMPLATES.get(priority, FALLBACK_TEMPLATES["low"])
    response = template.format(policy=policy_text)
    return DraftResult(
        draft_response=response,
        missing_info=[],
        suggested_action="Contact support for further assistance."
    )


def _parse_llm_output(raw: str) -> DraftResult:
    """
    Attempts to parse the JSON returned by the LLM.
    Falls back to treating the entire output as the draft_response if parsing fails.
    """
    try:
        # Strip markdown fences if present
        cleaned = raw.strip()
        if cleaned.startswith("```"):
            cleaned = cleaned.split("```")[1]
            if cleaned.startswith("json"):
                cleaned = cleaned[4:]
        data = json.loads(cleaned.strip())
        return DraftResult(
            draft_response=data.get("draft_response", raw),
            missing_info=data.get("missing_info", []),
            suggested_action=data.get("suggested_action", "No action suggested.")
        )
    except (json.JSONDecodeError, KeyError):
        return DraftResult(
            draft_response=raw,
            missing_info=[],
            suggested_action="Review response manually."
        )


async def run(message: str, intent: str, priority: str, policy_text: str) -> DraftResult:
    """
    Node 4: Draft Response Generation
    Calls the Ollama LLM via OllamaClient with a structured prompt containing
    all available context (message, intent, priority, policy).
    Falls back to a template-based response if the LLM is unreachable.
    """
    client = OllamaClient()
    prompt = USER_PROMPT_TEMPLATE.format(
        message=message,
        intent=intent,
        priority=priority,
        policy=policy_text
    )

    raw_response = await client.generate(prompt=prompt, system=SYSTEM_PROMPT)

    # Detect connection error from OllamaClient's error handling
    if raw_response.startswith("Error connecting to LLM:"):
        return _build_fallback(priority, policy_text)

    return _parse_llm_output(raw_response)
