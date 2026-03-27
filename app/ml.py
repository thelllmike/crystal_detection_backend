"""Holds shared ML model state, populated during app lifespan."""
from typing import Optional

import pandas as pd
from ultralytics import YOLO

model: Optional[YOLO] = None
df: Optional[pd.DataFrame] = None
