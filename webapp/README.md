# MarkItDown Web UI

A simple, self-hostable web interface for [Microsoft MarkItDown](https://github.com/microsoft/markitdown).
Drag in a file (PDF, Word, Excel, PowerPoint, HTML, images, audio, CSV, JSON, XML, …)
and get clean Markdown back — with live preview, copy-to-clipboard, and download.

![flow](https://img.shields.io/badge/upload-%E2%86%92%20markdown-6366f1)

## Features

- 📎 Drag-and-drop or browse, **multiple files at once**
- 👀 **Live preview** tab + raw **Markdown** tab per file
- 📋 Copy to clipboard / ⬇️ download each result as `.md`
- ⚙️ Toggles: keep image data URIs, enable 3rd-party plugins
- 🔒 Runs **entirely on your own server** — files never leave your machine

---

## Run it locally (Windows, quickest)

You already have the dependencies installed from the parent project. Just:

1. Double-click **`run.bat`**, or run in PowerShell:
   ```powershell
   cd "D:\New folder (3)\markitdown\webapp"
   python -m uvicorn app:app --host 127.0.0.1 --port 8000
   ```
2. Open **http://localhost:8000** in your browser.

## Run it locally (fresh machine)

```bash
cd webapp
pip install -r requirements.txt
uvicorn app:app --host 127.0.0.1 --port 8000
```

> On Python 3.13/3.14 the `youtube-transcription` extra is skipped automatically
> (no compatible wheel). Everything else — PDF/DOCX/XLSX/PPTX/audio/etc. — works.
> Audio transcription additionally needs **ffmpeg** on your PATH.

---

## Deploy with Docker (recommended for "deploy once, use forever")

```bash
cd webapp
docker build -t markitdown-ui .
docker run -d --name markitdown -p 8000:8000 --restart unless-stopped markitdown-ui
```

Open **http://your-server-ip:8000**.

The image is based on Python 3.12, so it includes ffmpeg and supports every
MarkItDown extra including YouTube transcription.

### Deploy to a cloud host

Any platform that runs a Dockerfile or a Python web service works:

| Platform | How |
|---|---|
| **Render / Railway / Fly.io** | Point it at this `webapp/` folder; it auto-detects the Dockerfile. |
| **Azure App Service / AWS App Runner / Google Cloud Run** | Push the image, expose port `8000`. |
| **A VPS** | Use the `docker run` command above (it auto-restarts on reboot). |

**Start command** (if the platform asks for one instead of using Docker):
```
uvicorn app:app --host 0.0.0.0 --port 8000
```

---

## Configuration

| Environment variable | Default | Purpose |
|---|---|---|
| `MARKITDOWN_MAX_UPLOAD_MB` | `100` | Max upload size per file, in MB. |

Change the port with `--port`, and run multiple workers in production with
`--workers 4`.

---

## API (use it from scripts, too)

`POST /api/convert` — `multipart/form-data`

| Field | Type | Notes |
|---|---|---|
| `files` | file(s) | One or more files to convert. |
| `keep_data_uris` | bool | Keep base64 image data URIs in output. |
| `use_plugins` | bool | Enable installed MarkItDown plugins. |

Example:
```bash
curl -F "files=@report.pdf" http://localhost:8000/api/convert
```

Response:
```json
{ "results": [ { "filename": "report.pdf", "ok": true, "markdown": "# ...", "title": null, "error": null } ] }
```

`GET /api/health` → `{ "status": "ok" }`

---

## Security note

This UI has **no authentication**. If you expose it on the public internet, put it
behind a reverse proxy with auth (e.g. Caddy/nginx basic-auth, Cloudflare Access,
or your platform's built-in auth), or keep it bound to `127.0.0.1` / a private network.
