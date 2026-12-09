# DocForge PDF

A complete, locally runnable iLovePDF-style web application for PDF manipulation. Built with FastAPI, Redis/RQ for async processing, and a clean Tailwind CSS frontend.

## Features

| Tool | Description |
|------|-------------|
| **Merge PDF** | Combine multiple PDFs into one with drag-and-drop reordering |
| **Split PDF** | Split by custom page ranges (`1-3, 5, 8-10`) or extract each page as ZIP |
| **Compress PDF** | Three presets (Low, Recommended, Extreme) using Ghostscript |
| **PDF to JPG** | Render PDF pages at 150 or 300 DPI into a ZIP archive |
| **JPG to PDF** | Combine images into a single PDF with orientation and margin options |
| **Word to PDF** | Convert DOC/DOCX/XLS/XLSX/PPT/PPTX via headless LibreOffice |
| **PDF to Word** | Convert PDF to editable DOCX via pdf2docx |
| **Protect & Unlock PDF** | Add AES-256 password encryption or remove password protection |
| **Rotate PDF** | Rotate all pages by 90°, 180°, or 270° clockwise |

## Quick Start

```bash
# Build and start all services
docker compose up --build

# Or in detached mode
docker compose up --build -d
```

Open your browser to: **http://localhost:8000**

## Architecture

```
docforge/
├── app/
│   ├── main.py          # FastAPI app: API endpoints + static serving
│   ├── config.py        # Configuration constants
│   ├── models.py        # Pydantic models (TaskInfo, TaskStatus, etc.)
│   ├── schemas.py       # Request/response schemas
│   ├── utils.py         # Utilities (file validation, magic bytes, task dirs)
│   ├── worker.py        # RQ worker: processes queued tasks
│   ├── cleanup.py       # Async cleanup sweeper (every 10 min, deletes >1h old)
│   └── converters/
│       ├── __init__.py  # Converter registry
│       ├── base.py      # Base converter interface
│       ├── merge.py     # Merge PDFs
│       ├── split.py     # Split by ranges or individual pages
│       ├── compress.py  # Ghostscript compression
│       ├── images.py    # PDF→JPG (PyMuPDF) and Images→PDF (Pillow)
│       ├── office.py    # Word→PDF (LibreOffice) and PDF→Word (pdf2docx)
│       ├── security.py  # Protect/Unlock with pikepdf AES-256
│       └── rotate.py    # Rotate PDF pages by 90/180/270 degrees
├── static/
│   ├── index.html       # iLovePDF-style UI
│   ├── app.js           # Vanilla JS: routing, drag-drop, polling
│   └── styles.css       # Custom CSS + Tailwind
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── README.md
```

### Services (docker-compose)

| Service | Port | Description |
|---------|------|-------------|
| `redis` | 6379 | Redis for task queue |
| `web` | 8000 | FastAPI web server |
| `worker` | — | RQ worker for async processing |

### API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/health` | Health check with Redis connectivity status |
| `GET` | `/api/tools` | List all available tools |
| `POST` | `/api/tasks/{tool}` | Upload files + options, queue task (returns `202 Accepted`) |
| `GET` | `/api/tasks` | List recent tasks |
| `GET` | `/api/tasks/{task_id}` | Get task status and file sizes |
| `GET` | `/api/tasks/{task_id}/download` | Download result file |
| `GET` | `/api/tasks/{task_id}/info` | Full task details including options |
| `DELETE` | `/api/tasks/{task_id}` | Delete a task and its files |

### Task Status Values

`QUEUED` → `PROCESSING` → `COMPLETED` (or `FAILED`)

### File Safety

- Max file size: 50 MB (configurable via `MAX_FILE_SIZE`)
- Magic byte validation for all uploads
- Temporary files stored in `/tmp/docforge/{task_id}/`
- Automatic cleanup every 10 minutes; folders older than 1 hour are deleted

## Usage Examples

### Merge PDFs

```bash
curl -X POST http://localhost:8000/api/tasks/merge \
  -F "files=@doc1.pdf" \
  -F "files=@doc2.pdf" \
  -F "options={}"
```

### Split with page ranges

```bash
curl -X POST http://localhost:8000/api/tasks/split \
  -F "files=@document.pdf" \
  -F 'options={"mode":"ranges","ranges":"1-3,5,8-10"}'
```

### Compress with Extreme preset

```bash
curl -X POST http://localhost:8000/api/tasks/compress \
  -F "files=@large.pdf" \
  -F 'options={"preset":"extreme"}'
```

### Protect PDF with password

```bash
curl -X POST http://localhost:8000/api/tasks/protect \
  -F "files=@document.pdf" \
  -F 'options={"mode":"protect","password":"secret123"}'
```

### Rotate PDF 90 degrees

```bash
curl -X POST http://localhost:8000/api/tasks/rotate \
  -F "files=@document.pdf" \
  -F 'options={"angle":90}'
```

### Poll for status

```bash
curl http://localhost:8000/api/tasks/{task_id}
```

## System Requirements

- Docker & Docker Compose
- ~2 GB disk space for the image (LibreOffice + Ghostscript are large)

### Scaling Workers

By default, a single RQ worker processes all tasks sequentially. For better throughput when processing multiple files, you can scale the worker:

```bash
# Run 2 workers for parallel processing
docker compose up --build --scale worker=2
```

Each additional worker allows a separate task to be processed concurrently.

## Notes

- All processing happens locally — no files are sent to external servers.
- The cleanup sweeper runs as a background asyncio task in the web service.
- Workers can be scaled horizontally by adding more `worker` replicas.

## Troubleshooting

### Unable to upload files

1. **Ensure Docker services are running**: `docker compose ps` — all three services (`redis`, `web`, `worker`) should be `Up`.
2. **Check Redis connectivity**: Visit `http://localhost:8000/health` — should return `{"status": "healthy"}`.
3. **File type mismatch**: The frontend filters files by extension. Make sure you're uploading a file type supported by the selected tool (shown in the drop zone hint).
4. **CORS errors**: If you're running the frontend separately from the backend, CORS is now enabled by default. If you still see CORS errors, ensure the backend is accessible at the expected URL.
5. **File too large**: Maximum file size is 50 MB (configurable via `MAX_FILE_SIZE`).

### Running without Docker

If you prefer to run locally without Docker:

```bash
# Install dependencies
pip install -r requirements.txt

# Start Redis (required)
redis-server

# Start the web server
uvicorn app.main:app --reload --port 8000

# In a separate terminal, start the worker
python -m app.worker
```

Then open `http://localhost:8000`.
