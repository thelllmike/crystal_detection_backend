import logging
from contextlib import asynccontextmanager

import pandas as pd
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from ultralytics import YOLO

from app import ml
from app.routers import auth, detection

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    ml.model = YOLO("model/my_model.pt")
    logger.info("YOLO model loaded.")

    ml.df = pd.read_pickle("data/crystal_descriptions.pkl")
    logger.info("Crystal descriptions loaded: %d entries.", len(ml.df))

    yield

    logger.info("Application shutdown.")


app = FastAPI(
    title="Crystal Detection API",
    description="Detect crystals in images and retrieve descriptions.",
    version="1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # restrict to your frontend domain in production
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(detection.router)


@app.get("/health", tags=["System"], summary="Health check")
async def health():
    return {"status": "ok"}
