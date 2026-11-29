from enum import Enum
from typing import Any

from pydantic import BaseModel, Field


class LanguageCode(str, Enum):
    EN = "en"
    HI = "hi"
    TA = "ta"
    TE = "te"
    BN = "bn"
    MR = "mr"
    KN = "kn"


class RiskLevel(str, Enum):
    LOW = "low"
    WORKSPACE_WRITE = "workspace_write"
    BUSINESS_MOD = "business_modification"
    EXTERNAL = "external_action"
    RESTRICTED = "restricted"


class VapStep(BaseModel):
    action: str
    status: str  # pending/verified/failed/skipped
    detail: str | None = None


class ToolContract(BaseModel):
    name: str
    arguments: dict[str, Any] = Field(default_factory=dict)
    required_capability: str
    risk_level: RiskLevel
    requires_confirmation: bool = False
    verification: list[str] = Field(default_factory=list)


class SessionCreate(BaseModel):
    preferred_input_language: LanguageCode = LanguageCode.EN
    preferred_reply_language: LanguageCode = LanguageCode.EN
    assistance_level: str = "beginner"  # beginner/business/advanced
    simple_mode: bool = True


class SessionState(BaseModel):
    session_id: str
    preferred_input_language: LanguageCode = LanguageCode.EN
    preferred_reply_language: LanguageCode = LanguageCode.EN
    assistance_level: str = "beginner"
    simple_mode: bool = True
    authorized_workspace: str | None = None
    recent_tasks: list[str] = Field(default_factory=list)


class TranscribeRequest(BaseModel):
    session_id: str
    audio_base64: str | None = None
    text: str | None = None  # text fallback
    language_hint: LanguageCode | None = None


class TranscribeResponse(BaseModel):
    transcript: str
    language: LanguageCode
    confidence_note: str = "unmeasured"
    provider: str


class IntentRequest(BaseModel):
    session_id: str
    transcript: str
    language: LanguageCode


class IntentResponse(BaseModel):
    intent: str
    entities: dict[str, Any] = Field(default_factory=dict)
    needs_clarification: bool = False
    clarification_question: str | None = None


class TaskCreate(BaseModel):
    session_id: str
    intent: str
    entities: dict[str, Any] = Field(default_factory=dict)
    outcome_text: str | None = None


class TaskState(BaseModel):
    task_id: str
    session_id: str
    workflow: str
    status: str  # created/clarifying/awaiting_confirmation/running/completed/failed/cancelled
    entities: dict[str, Any] = Field(default_factory=dict)
    steps: list[VapStep] = Field(default_factory=list)
    artifacts: list[str] = Field(default_factory=list)
    receipt: dict[str, Any] | None = None
    error: str | None = None


class ConfirmRequest(BaseModel):
    task_id: str
    approved: bool
    current_arguments: dict[str, Any] = Field(default_factory=dict)


class CancelRequest(BaseModel):
    task_id: str


class PreferenceUpdate(BaseModel):
    preferred_input_language: LanguageCode | None = None
    preferred_reply_language: LanguageCode | None = None
    assistance_level: str | None = None
    simple_mode: bool | None = None
    speaking_speed: float | None = None


class ArtifactMeta(BaseModel):
    artifact_id: str
    filename: str
    mime_type: str
    size_bytes: int
    task_id: str | None = None
