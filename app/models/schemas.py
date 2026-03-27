from __future__ import annotations

from typing import Any, Optional
from pydantic import BaseModel, EmailStr


# ── Auth ──────────────────────────────────────────────────────────────────────

class AuthRequest(BaseModel):
    email: EmailStr
    password: str


class LoginResponse(BaseModel):
    access_token: str
    token_type: str
    user_id: str


class SignupResponse(BaseModel):
    message: str
    user_id: str


# ── Detection ─────────────────────────────────────────────────────────────────

class BoundingBox(BaseModel):
    x1: float
    y1: float
    x2: float
    y2: float


class Detection(BaseModel):
    class_id: int
    class_name: str
    confidence: float
    box: BoundingBox
    description: dict[str, Any]


class DetectResponse(BaseModel):
    detections: list[Detection]


class DetectionRecord(BaseModel):
    id: str
    user_id: str
    class_name: str
    confidence: float
    box: dict[str, float]
    description: dict[str, Any]
    image_filename: Optional[str]
    detected_at: str


class DetectionHistoryResponse(BaseModel):
    detections: list[dict[str, Any]]
