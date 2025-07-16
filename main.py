from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.responses import JSONResponse
from ultralytics import YOLO
from PIL import Image
import pandas as pd
import io, math

app = FastAPI(
    title="YOLO11 Crystal Detection API",
    description="Upload an image to detect crystals and get their descriptions",
    version="1.0"
)

# 1) Load your YOLO model
MODEL_PATH = "model/my_model.pt"
model = YOLO(MODEL_PATH)

# 2) Load crystal descriptions
DF_PATH = "data/crystal_descriptions.pkl"
df = pd.read_pickle(DF_PATH)

def get_crystal_info(name: str) -> dict:
    """Return a cleaned dict for the crystal name, or empty if missing."""
    if name not in df.index:
        return {}
    raw = df.loc[name].to_dict()
    clean = {}
    for k, v in raw.items():
        # replace NaN with None for JSON compliance
        if isinstance(v, float) and math.isnan(v):
            clean[k] = None
        else:
            clean[k] = v
    return clean

@app.post("/detect")
async def detect(file: UploadFile = File(...)):
    # only JPEG/PNG
    if file.content_type not in ("image/jpeg", "image/png"):
        raise HTTPException(400, detail="Unsupported file type.")
    data = await file.read()
    try:
        img = Image.open(io.BytesIO(data)).convert("RGB")
    except:
        raise HTTPException(400, detail="Invalid image.")

    # Run YOLO inference
    results = model.predict(source=img, conf=0.25, save=False)
    if not results:
        return {"detections": []}

    r       = results[0]
    boxes   = r.boxes.xyxy.tolist()
    scores  = r.boxes.conf.tolist()
    cls_ids = r.boxes.cls.tolist()
    names   = model.names

    detections = []
    for box, score, cls in zip(boxes, scores, cls_ids):
        cname = names[int(cls)]
        info  = get_crystal_info(cname)
        detections.append({
            "class_id":   int(cls),
            "class_name": cname,
            "confidence": float(score),
            "box": {
                "x1": float(box[0]),
                "y1": float(box[1]),
                "x2": float(box[2]),
                "y2": float(box[3])
            },
            "description": info  # all the fields from your pickle
        })

    return {"detections": detections}