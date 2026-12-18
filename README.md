# HEIC to JPEG Web App

Private web app that converts HEIC / HEIF photos to JPEG.

## Features

- Drag and drop multiple HEIC / HEIF files
- Browser conversion first with `heic2any` (libheif WASM)
- Server fallback for formats the browser decoder rejects, such as HDR gain-map HEIC
- Real upload progress, speed (MB/s), elapsed time, and ETA for the fallback
- JPEG quality slider (50-100%), original resolution preserved, EXIF orientation applied
- Preview and download each JPG
- Download all converted JPGs as one ZIP file (no multiple-download spam)

## How it works

`index.html` is a single static page (vanilla HTML/CSS/JS, JSZip and heic2any from CDN).
It tries to convert in the browser. If that fails, it uploads the file to
`POST /heic-to-jpeg/api/convert?quality=92`.

`server.py` is a small Python fallback server using Pillow + pillow-heif.
It converts in memory only (`io.BytesIO`): uploaded files are not saved to disk
and requests are not logged. Limit is 60 MB per file.

## Run locally

```bash
pip install pillow pillow-heif
python3 server.py   # listens on 127.0.0.1:8101
```

Then serve `index.html` from any static web server and proxy
`/heic-to-jpeg/api/` to `127.0.0.1:8101`. See `nginx/example.conf`.

Health check: `GET /heic-to-jpeg/api/health` returns `ok`.

## Files

- `index.html` - the web page
- `server.py` - server fallback converter
- `requirements.txt` - Python dependencies
- `nginx/example.conf` - generic nginx example (adjust paths/domain)
