import hashlib
import os
import secrets
from pathlib import Path
from typing import Annotated

from fastapi import Cookie, FastAPI, HTTPException, Response
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import insert, select, update
from sqlalchemy.exc import SQLAlchemyError

from app.db import boards, engine

app = FastAPI()
SessionCookie = Annotated[str | None, Cookie(alias="practice_session")]


class Move(BaseModel):
    model_config = ConfigDict(extra="forbid")
    cell: int = Field(strict=True, ge=0, lt=25)


def digest(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


@app.exception_handler(SQLAlchemyError)
async def unavailable(request, error):
    return JSONResponse({"detail": "Storage unavailable"}, status_code=503)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/ready")
def ready():
    with engine.connect() as conn:
        conn.execute(select(boards).limit(0))
    return {"status": "ready"}


@app.get("/api/board")
def board(response: Response, token: SessionCookie = None):
    response.headers["Cache-Control"] = "no-store"
    with engine.begin() as conn:
        if token:
            row = conn.execute(
                select(boards.c.cell).where(boards.c.session_hash == digest(token))
            ).first()
            if row:
                return {"cell": row.cell}

        token = secrets.token_urlsafe(32)
        conn.execute(insert(boards).values(session_hash=digest(token)))
        response.set_cookie(
            "practice_session", token, httponly=True, samesite="strict",
            secure=os.getenv("COOKIE_SECURE", "false").lower() == "true",
            max_age=30 * 24 * 3600,
        )
        return {"cell": None}


@app.put("/api/move")
def save(move: Move, token: SessionCookie = None):
    if token:
        with engine.begin() as conn:
            result = conn.execute(
                update(boards).where(boards.c.session_hash == digest(token)).values(cell=move.cell)
            )
            if result.rowcount == 1:
                return {"cell": move.cell}
    raise HTTPException(401, "Reload the grid to start a session.")


app.mount("/", StaticFiles(directory=Path(__file__).with_name("static"), html=True))
