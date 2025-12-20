FROM python:3.9-slim

# --------------------
# Environment
# --------------------
ENV PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    DISABLE_MODEL_SOURCE_CHECK=True

WORKDIR /app

# --------------------
# System Dependencies
# --------------------
RUN apt-get update && apt-get install -y \
    libgl1 \
    libglib2.0-0 \
    libsm6 \
    libxext6 \
    ffmpeg \
    build-essential \
    curl \
    && rm -rf /var/lib/apt/lists/*

# --------------------
# Python Dependencies
# --------------------
COPY requirements.txt .
RUN pip install --upgrade pip setuptools wheel && \
    pip install -r requirements.txt

# --------------------
# Pre-download PaddleOCR models (IMPORTANT)
# --------------------
RUN python - <<EOF
from paddleocr import PaddleOCR
PaddleOCR(use_angle_cls=True, lang='en')
print("PaddleOCR models downloaded")
EOF

# --------------------
# App Code
# --------------------
COPY . .

EXPOSE 8000

# --------------------
# Run Server
# --------------------
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
