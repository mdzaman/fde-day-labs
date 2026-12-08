"""Lab D: the AI employee team as a LangGraph state machine with a human approval interrupt.

guard_in -> research -> analyze -> write -> guard_out -> review -> approve (human) -> publish
                                     ^------------- reject with feedback ------------|
"""
from __future__ import annotations

import pathlib
import shutil
import subprocess
import uuid
from typing import TypedDict

from langgraph.checkpoint.memory import InMemorySaver  # use PostgresSaver in production
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, interrupt

from m4_rag.memory import Memory
from m5_team.agents import analyst, researcher, reviewer, writer
from m6_quality.rails import check_input, check_output, mask_pii

OUT = pathlib.Path(__file__).resolve().parent.parent / "out"


class S(TypedDict, total=False):
    brief: str
    client: str
    findings: str
    sources: list
    analysis: str
    draft: str
    issues: list
    review: str
    review_pass: bool
    feedback: str
    approved: bool
    blocked: str
    trace_id: str
    out_md: str
    out_docx: str


def guard_in(s: S) -> dict:
    ok, reason = check_input(s["brief"])
    return {} if ok else {"blocked": reason}


def research(s: S) -> dict:
    text, sources, trace_id = researcher(s["brief"])
    return {"findings": text, "sources": sources, "trace_id": trace_id}


def analyze(s: S) -> dict:
    return {"analysis": analyst(s["findings"])}


def write(s: S) -> dict:
    return {"draft": writer(s["analysis"], s.get("client", "default"), s.get("feedback", ""))}


def guard_out(s: S) -> dict:
    draft = mask_pii(s["draft"])
    return {"draft": draft, "issues": check_output(draft, s.get("findings", "") + "\n".join(s.get("sources", [])))}


def review(s: S) -> dict:
    ok, verdict = reviewer(s["brief"], s["draft"])
    return {"review": verdict, "review_pass": ok and not s.get("issues")}


def approve(s: S) -> dict:
    decision = interrupt({"draft": s["draft"], "review": s["review"], "issues": s.get("issues", [])})
    if isinstance(decision, dict):
        ok = decision.get("decision") == "approve"
        fb = decision.get("feedback", "")
    else:
        ok, fb = decision == "approve", ""
    if fb:
        Memory().remember(fb, s.get("client", "default"), "human_feedback")  # only humans may write memory
    return {"approved": ok, "feedback": fb}


def publish(s: S, config) -> dict:
    tid = config["configurable"]["thread_id"]
    OUT.mkdir(exist_ok=True)
    md = OUT / f"{tid}.md"
    md.write_text(s["draft"], encoding="utf-8")
    docx = OUT / f"{tid}.docx"
    if shutil.which("pandoc"):
        subprocess.run(["pandoc", str(md), "-o", str(docx)], check=False)
    else:
        try:
            from docx import Document

            d = Document()
            for line in s["draft"].splitlines():
                d.add_paragraph(line)
            d.save(docx)
        except ImportError:
            docx = None
    return {"out_md": str(md), "out_docx": str(docx) if docx and pathlib.Path(docx).exists() else ""}


def build_app(checkpointer=None):
    g = StateGraph(S)
    for name, fn in [("guard_in", guard_in), ("research", research), ("analyze", analyze), ("write", write),
                     ("guard_out", guard_out), ("review", review), ("approve", approve), ("publish", publish)]:
        g.add_node(name, fn)
    g.add_edge(START, "guard_in")
    g.add_conditional_edges("guard_in", lambda s: END if s.get("blocked") else "research", {END: END, "research": "research"})
    g.add_edge("research", "analyze")
    g.add_edge("analyze", "write")
    g.add_edge("write", "guard_out")
    g.add_edge("guard_out", "review")
    g.add_edge("review", "approve")
    g.add_conditional_edges("approve", lambda s: "publish" if s["approved"] else "write", {"publish": "publish", "write": "write"})
    g.add_edge("publish", END)
    return g.compile(checkpointer=checkpointer or InMemorySaver())


APP = build_app()


def run_once(brief: str, thread_id: str | None = None, client: str = "default", app=None) -> dict:
    """Run until the approval interrupt (or a block). Returns the state values plus thread_id."""
    app = app or APP
    tid = thread_id or uuid.uuid4().hex[:12]
    cfg = {"configurable": {"thread_id": tid}}
    app.invoke({"brief": brief, "client": client}, cfg)
    return {**app.get_state(cfg).values, "thread_id": tid}


def decide(thread_id: str, decision: str = "approve", feedback: str = "", app=None) -> dict:
    app = app or APP
    cfg = {"configurable": {"thread_id": thread_id}}
    app.invoke(Command(resume={"decision": decision, "feedback": feedback}), cfg)
    return {**app.get_state(cfg).values, "thread_id": thread_id}


if __name__ == "__main__":
    st = run_once("Q4 health report for ACME")
    print("paused for approval; review:", st["review"])
    st = decide(st["thread_id"], "reject", "Lead with renewal risk")
    print("revised; review:", st["review"])
    st = decide(st["thread_id"], "approve")
    print("published:", st["out_md"], st["out_docx"])
