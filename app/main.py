from fastapi import FastAPI, Form, HTTPException, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel, HttpUrl
import secrets
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "snapurl.db"

app = FastAPI(title="SnapURL", description="Lightweight URL shortener")
app.mount("/static", StaticFiles(directory=str(BASE_DIR / "app" / "static")), name="static")
templates = Jinja2Templates(directory=str(BASE_DIR / "app" / "templates"))


@contextmanager
def db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db() -> None:
    with db() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS links (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                code TEXT UNIQUE NOT NULL,
                url TEXT NOT NULL,
                clicks INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL
            )
            """
        )


@app.on_event("startup")
def on_startup() -> None:
    init_db()


class ShortenBody(BaseModel):
    url: HttpUrl
    custom_code: str | None = None


def make_code(length: int = 7) -> str:
    alphabet = "abcdefghijkmnopqrstuvwxyzABCDEFGHJKLMNPQRSTUVWXYZ23456789"
    return "".join(secrets.choice(alphabet) for _ in range(length))


@app.get("/", response_class=HTMLResponse)
def home(request: Request):
    with db() as conn:
        rows = conn.execute(
            "SELECT code, url, clicks, created_at FROM links ORDER BY id DESC LIMIT 12"
        ).fetchall()
    return templates.TemplateResponse(
        "index.html",
        {"request": request, "links": rows, "error": None, "created": None},
    )


@app.post("/shorten", response_class=HTMLResponse)
def shorten_form(
    request: Request,
    url: str = Form(...),
    custom_code: str = Form(""),
):
    error = None
    created = None
    code = (custom_code or "").strip() or make_code()

    if not url.startswith(("http://", "https://")):
        error = "URL must start with http:// or https://"
    elif not code.isalnum() or len(code) < 3 or len(code) > 24:
        error = "Custom code must be 3–24 letters/numbers"
    else:
        try:
            with db() as conn:
                conn.execute(
                    "INSERT INTO links (code, url, clicks, created_at) VALUES (?, ?, 0, ?)",
                    (code, url, datetime.now(timezone.utc).isoformat()),
                )
            created = {"code": code, "url": url}
        except sqlite3.IntegrityError:
            error = "That short code is already taken"

    with db() as conn:
        rows = conn.execute(
            "SELECT code, url, clicks, created_at FROM links ORDER BY id DESC LIMIT 12"
        ).fetchall()

    return templates.TemplateResponse(
        "index.html",
        {"request": request, "links": rows, "error": error, "created": created},
    )


@app.post("/api/shorten")
def shorten_api(body: ShortenBody):
    code = (body.custom_code or "").strip() or make_code()
    if not code.isalnum() or len(code) < 3 or len(code) > 24:
        raise HTTPException(400, "custom_code must be 3–24 alphanumeric characters")
    try:
        with db() as conn:
            conn.execute(
                "INSERT INTO links (code, url, clicks, created_at) VALUES (?, ?, 0, ?)",
                (code, str(body.url), datetime.now(timezone.utc).isoformat()),
            )
    except sqlite3.IntegrityError:
        raise HTTPException(409, "code already exists")
    return {"code": code, "short_path": f"/{code}", "url": str(body.url)}


@app.get("/api/links")
def list_links():
    with db() as conn:
        rows = conn.execute(
            "SELECT code, url, clicks, created_at FROM links ORDER BY id DESC"
        ).fetchall()
    return [dict(r) for r in rows]


@app.get("/{code}")
def redirect(code: str):
    with db() as conn:
        row = conn.execute("SELECT url FROM links WHERE code = ?", (code,)).fetchone()
        if not row:
            raise HTTPException(404, "Short link not found")
        conn.execute("UPDATE links SET clicks = clicks + 1 WHERE code = ?", (code,))
    return RedirectResponse(row["url"], status_code=302)
