# fastapi_yolo

A FastAPI service that uses a YOLO11 model to detect crystals in uploaded images and returns descriptive metadata from a pickle.

## Setup

```bash
cd fastapi_yolo

# 1. Create & activate your venv
python3 -m venv venv
source venv/bin/activate

# 2. Install deps
pip install -r requirements.txt

# 3. Place your files:
#    - model/my_model.pt
#    - data/crystal_descriptions.pkl