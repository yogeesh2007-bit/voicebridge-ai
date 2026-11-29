from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field
from enum import Enum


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
    detail: Optional[str] = None


class ToolContract(BaseModel):
    name: str
    arguments: Dict[str, Any] = Field(default_factory=dict)
    required_capability: str
    risk_level: RiskLevel
    requires_confirmation: bool = False
    verification: List[str] = Field(default_factory=list)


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
    authorized_workspace: Optional[str] = None
    recent_tasks: List[str] = Field(default_factory=list)


class TranscribeRequest(BaseModel):
    session_id: str
    audio_base64: Optional[str] = None
    text: Optional[str] = None  # text fallback
    language_hint: Optional[LanguageCode] = None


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
    entities: Dict[str, Any] = Field(default_factory=dict)
    needs_clarification: bool = False
    clarification_question: Optional[str] = None


class TaskCreate(BaseModel):
    session_id: str
    intent: str
    entities: Dict[str, Any] = Field(default_factory=dict)
    outcome_text: Optional[str] = None


class TaskState(BaseModel):
    task_id: str
    session_id: str
    workflow: str
    status: str  # created/clarifying/awaiting_confirmation/running/completed/failed/cancelled
    entities: Dict[str, Any] = Field(default_factory=dict)
    steps: List[VapStep] = Field(default_factory=list)
    artifacts: List[str] = Field(default_factory=list)
    receipt: Optional[Dict[str, Any]] = None
    error: Optional[str] = None


class ConfirmRequest(BaseModel):
    task_id: str
    approved: bool
    current_arguments: Dict[str, Any] = Field(default_factory=dict)


class CancelRequest(BaseModel):
    task_id: str


class PreferenceUpdate(BaseModel):
    preferred_input_language: Optional[LanguageCode] = None
    preferred_reply_language: Optional[LanguageCode] = None
    assistance_level: Optional[str] = None
    simple_mode: Optional[bool] = None
    speaking_speed: Optional[float] = None


class ArtifactMeta(BaseModel):
    artifact_id: str
    filename: str
    mime_type: str
    size_bytes: int
    task_id: Optional[str] = None
