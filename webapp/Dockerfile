# MarkItDown Web UI — production container
# Python 3.12 so the optional youtube-transcription extra also works if you add it.
FROM python:3.12-slim

# ffmpeg is needed only for audio-file transcription; harmless to include.
RUN apt-get update \
    && apt-get install -y --no-install-recommends ffmpeg \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Install Python deps first for better layer caching.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# App code.
COPY app.py .
COPY static ./static

EXPOSE 8000

# 0.0.0.0 so the container is reachable; override workers/port via env if needed.
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"]
