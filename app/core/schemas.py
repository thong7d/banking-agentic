from pydantic import BaseModel
from typing import List, Optional

class CustomerRequest(BaseModel):
    message: str

class IntentResult(BaseModel):
    intent: str

class PriorityResult(BaseModel):
    level: str  # low/medium/high
    reason: str

class PolicyResult(BaseModel):
    policy_text: str
    matched: bool

class DraftResult(BaseModel):
    draft_response: str
    missing_info: List[str]
    suggested_action: str

class ValidationResult(BaseModel):
    is_valid: bool
    issues: List[str]

class RoutingResult(BaseModel):
    action: str  # reply/request_info/escalate
    reason: str

class WorkflowTrace(BaseModel):
    intent: Optional[IntentResult] = None
    priority: Optional[PriorityResult] = None
    policy: Optional[PolicyResult] = None
    draft: Optional[DraftResult] = None
    validation: Optional[ValidationResult] = None
    routing: Optional[RoutingResult] = None
    final_response: Optional[str] = None
    timestamps: dict = {}

class AgentResponse(BaseModel):
    final_response: str
    action: str
    trace: WorkflowTrace
