"""Lab G: the AI employee as an API with human approval over HTTP and real documents.

Run: uvicorn m7_deploy.api:api --port 8080   (OpenAPI docs at /docs)
Auth here is a shared API key; the depth labs replace it with SSO + role-based approval.
"""
from __future__ import annotations

import os
import pathlib

from fastapi import Depends, FastAPI, Header, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel

from m5_team.team_graph import OUT, decide, run_once

API_KEY = os.getenv("API_KEY", "dev-key")
api = FastAPI(title="AI Employee: Account Analyst", version="1.0.0")


def auth(x_api_key: str = Header(default="")):
    if x_api_key != API_KEY:
        raise HTTPException(status_code=401, detail="missing or wrong X-API-Key")


class Brief(BaseModel):
    brief: str
    client: str = "default"


class Decision(BaseModel):
    decision: str = "approve"   # approve | reject
    feedback: str = ""


def _view(st: dict) -> dict:
    status = "blocked" if st.get("blocked") else "published" if st.get("out_md") else "awaiting_approval"
    return {"thread_id": st["thread_id"], "status": status, "blocked": st.get("blocked"),
            "draft": st.get("draft"), "review": st.get("review"), "issues": st.get("issues", []),
            "trace_id": st.get("trace_id"),
            "files": [f"/files/{pathlib.Path(p).name}" for p in (st.get("out_md"), st.get("out_docx")) if p]}


@api.get("/health")
def health():
    return {"ok": True}


@api.post("/reports", dependencies=[Depends(auth)])
def create(b: Brief):
    return _view(run_once(b.brief, client=b.client))


@api.post("/reports/{tid}/decision", dependencies=[Depends(auth)])
def decision(tid: str, d: Decision):
    if d.decision not in {"approve", "reject"}:
        raise HTTPException(400, "decision must be approve or reject")
    return _view(decide(tid, d.decision, d.feedback))


@api.get("/files/{name}", dependencies=[Depends(auth)])
def files(name: str):
    p = (OUT / name).resolve()
    if OUT.resolve() not in p.parents or not p.exists():
        raise HTTPException(404, "not found")
    return FileResponse(p)
