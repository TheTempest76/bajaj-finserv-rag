# If you can, move to 3.10/3.11 for better wheels and fewer headaches
FROM python:3.10-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

# System deps: only add what you actually need
# PyMuPDF wheels usually don't require system build tools.
# Uncomment only if you hit a missing shared lib at runtime.
# RUN apt-get update && apt-get install -y --no-install-recommends \
#     libgl1 \
#     && rm -rf /var/lib/apt/lists/*

# Install Python deps first for better layer caching
COPY requirements.txt .
RUN pip install --upgrade pip && pip install -r requirements.txt

# Add the app
COPY . .

# Render will hit whatever you listen on; expose is just docs
EXPOSE 8000

# IMPORTANT: bind to $PORT for Render, fallback to 8000 locally
CMD ["sh", "-c", "uvicorn main:app --host 0.0.0.0 --port ${PORT:-8000}"]
