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

# Shell form so ${PORT} is expanded at runtime. Render (and most PaaS) inject a
# PORT env var the app must bind to; locally it falls back to 8000.
CMD uvicorn app:app --host 0.0.0.0 --port ${PORT:-8000}
