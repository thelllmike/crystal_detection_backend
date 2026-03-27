"""CRUD operations for the detections table."""
from __future__ import annotations

from typing import Any, Optional

from app.database import supabase_admin as supabase
from app.models.schemas import Detection


def save_detections(
    user_id: str,
    detections: list[Detection],
    image_filename: Optional[str],
) -> None:
    rows = [
        {
            "user_id": user_id,
            "class_name": d.class_name,
            "confidence": d.confidence,
            "box": d.box.model_dump(),
            "description": d.description,
            "image_filename": image_filename,
        }
        for d in detections
    ]
    supabase.table("detections").insert(rows).execute()


def get_detections_by_user(user_id: str) -> list[dict[str, Any]]:
    res = (
        supabase.table("detections")
        .select("*")
        .eq("user_id", user_id)
        .order("detected_at", desc=True)
        .execute()
    )
    return res.data
