# SnapURL

### Lightweight URL shortener with click tracking

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-web-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

> Paste a long URL → get a short code → track clicks. Local SQLite, clean web UI, and a small JSON API.

Built by **[dksaranya](https://github.com/dksaranya)**.

---

## Features

- Create short links from the browser
- Optional custom codes (e.g. `/docs`)
- SQLite persistence + click counter
- Redirect route `GET /{code}`
- REST helpers: `POST /api/shorten`, `GET /api/links`

---

## Quick start

```powershell
git clone https://github.com/dksaranya/SnapURL.git
cd SnapURL
.\start.bat
```

Or manually:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload --host 127.0.0.1 --port 8080
```

Open **http://127.0.0.1:8080**

---

## API example

```bash
curl -X POST http://127.0.0.1:8080/api/shorten ^
  -H "Content-Type: application/json" ^
  -d "{\"url\":\"https://example.com/docs\",\"custom_code\":\"docs\"}"
```

---

## Stack

| Layer | Tech |
|-------|------|
| Backend | FastAPI, Pydantic |
| Templates | Jinja2 |
| Storage | SQLite |
| Frontend | HTML + CSS |

---

## Project layout

```
SnapURL/
├── app/
│   ├── main.py
│   ├── static/style.css
│   └── templates/index.html
├── requirements.txt
├── start.bat
└── README.md
```

---

## License

MIT © [dksaranya](https://github.com/dksaranya)

**SnapURL** — short links without the SaaS.
