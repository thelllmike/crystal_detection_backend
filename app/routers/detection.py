from __future__ import annotations

import io
import logging
import math
from typing import Any

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from PIL import Image

from app import ml
from app.core.security import get_current_user
from app.crud.detections import get_detections_by_user, save_detections
from app.models.schemas import BoundingBox, Detection, DetectResponse, DetectionHistoryResponse

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/detections", tags=["Detection"])


def _get_crystal_info(name: str) -> dict[str, Any]:
    if name not in ml.df.index:
        return {}
    return {
        k: (None if isinstance(v, float) and math.isnan(v) else v)
        for k, v in ml.df.loc[name].to_dict().items()
    }


@router.post(
    "/detect",
    response_model=DetectResponse,
    summary="Detect crystals in an uploaded image",
)
async def detect(
    file: UploadFile = File(..., description="JPEG or PNG image"),
    user=Depends(get_current_user),
):
    if file.content_type not in ("image/jpeg", "image/png"):
        raise HTTPException(400, detail="Only JPEG and PNG images are supported.")

    raw = await file.read()
    try:
        img = Image.open(io.BytesIO(raw)).convert("RGB")
    except Exception:
        raise HTTPException(400, detail="Could not open the uploaded image.")

    results = ml.model.predict(source=img, conf=0.25, save=False)
    if not results:
        return DetectResponse(detections=[])

    r = results[0]
    names = ml.model.names
    detections: list[Detection] = [
        Detection(
            class_id=int(cls),
            class_name=names[int(cls)],
            confidence=round(float(score), 4),
            box=BoundingBox(x1=box[0], y1=box[1], x2=box[2], y2=box[3]),
            description=_get_crystal_info(names[int(cls)]),
        )
        for box, score, cls in zip(
            r.boxes.xyxy.tolist(), r.boxes.conf.tolist(), r.boxes.cls.tolist()
        )
    ]

    if detections:
        save_detections(user.id, detections, file.filename)
        logger.info("Saved %d detection(s) for user %s.", len(detections), user.id)

    return DetectResponse(detections=detections)


@router.get(
    "/my-detections",
    response_model=DetectionHistoryResponse,
    summary="Get all past detections for the logged-in user",
)
async def my_detections(user=Depends(get_current_user)):
    return DetectionHistoryResponse(detections=get_detections_by_user(user.id))
