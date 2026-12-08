"""Lab B: an agent harness from scratch.

The five parts every harness needs, each marked below:
  (1) tool loop  (2) context budget with compaction  (3) external state
  (4) stop conditions  (5) an independent evaluator with fresh context
"""
from __future__ import annotations

import json
import pathlib
from dataclasses import dataclass, field

from fdekit.llm import assistant_message, chat
from fdekit.trace import Tracer
from m2_harness.tools import call_tool

HERE = pathlib.Path(__file__).resolve().parent


@dataclass
class Harness:
    name: str
    system: str
    tools: dict = field(default_factory=dict)
    model: str = "worker"
    max_turns: int = 20
    budget_chars: int = 60_000
    state_dir: pathlib.Path = HERE / "workspace"
    keep_last: int = 6

    def __post_init__(self):
        self.state_dir = pathlib.Path(self.state_dir)
        self.state_dir.mkdir(parents=True, exist_ok=True)
        self.progress = self.state_dir / "PROGRESS.md"
        if not self.progress.exists():                       # (3) external state always exists
            self.progress.write_text("# Progress\n", encoding="utf-8")

    # (2) context engineering: summarise old turns, keep system + recent turns
    def compact(self, msgs: list[dict], tracer: Tracer) -> list[dict]:
        if sum(len(json.dumps(m, ensure_ascii=False)) for m in msgs) < self.budget_chars:
            return msgs
        head, tail = msgs[:1], msgs[-self.keep_last:]
        while tail and tail[0]["role"] == "tool":            # never start on an orphan tool result
            tail = tail[1:]
        middle = json.dumps(msgs[1:len(msgs) - len(tail)], ensure_ascii=False)[:20000]
        summary = chat([{"role": "user", "content": "Summarize decisions, facts, open TODOs:\n" + middle}], self.model)["content"]
        with self.progress.open("a", encoding="utf-8") as f:
            f.write("\n## Compaction\n" + summary + "\n")
        tracer.span("compaction", chars_before=len(middle))
        return head + [{"role": "user", "content": "Summary of earlier work:\n" + summary}] + tail

    def run(self, task: str, trace_id: str | None = None) -> dict:
        tracer = Tracer(self.name, trace_id)
        tracer.span("invoke_agent", task=task[:200])
        msgs = [{"role": "system", "content": self.system},
                {"role": "user", "content": f"Progress so far:\n{self.progress.read_text(encoding='utf-8')}\n\nTask: {task}"}]
        specs = [t["spec"] for t in self.tools.values()]
        for turn in range(self.max_turns):                   # (1) the tool loop
            msgs = self.compact(msgs, tracer)
            resp = chat(msgs, self.model, specs or None)
            tracer.span("chat", turn=turn, model=self.model, tool_calls=len(resp["tool_calls"]))
            msgs.append(assistant_message(resp))
            if not resp["tool_calls"]:                       # (4) stop: the model says it is done
                return {"output": resp["content"] or "", "turns": turn + 1, "stop": "done",
                        "trace_id": tracer.trace_id, "messages": msgs}
            for c in resp["tool_calls"]:
                out = call_tool(self.tools, c["name"], c["arguments"])
                tracer.span("execute_tool", tool=c["name"], ok=not out.startswith("ERROR"))
                msgs.append({"role": "tool", "tool_call_id": c["id"], "name": c["name"], "content": out[:4000]})
        return {"output": "STOPPED: turn budget exhausted", "turns": self.max_turns, "stop": "max_turns",
                "trace_id": tracer.trace_id, "messages": msgs}  # (4) stop: never loop forever


# (5) independent evaluator: different model, fresh context, strict brief
def evaluate(task: str, artifact: str, model: str = "reviewer") -> tuple[bool, str]:
    verdict = chat([{"role": "system", "content": "You are a strict reviewer. Reply PASS or FAIL with reasons. "
                                                  "FAIL any claim without a [source: ...] tag or any unmasked ID number."},
                    {"role": "user", "content": f"Task: {task}\n\nArtifact:\n{artifact}"}], model)["content"] or ""
    return verdict.strip().upper().startswith("PASS"), verdict


def update_features(path: pathlib.Path, feature_id: str, passes: bool) -> None:
    """Agents may flip only the 'passes' field (Anthropic long-running pattern)."""
    data = json.loads(path.read_text(encoding="utf-8"))
    for f in data:
        if f["id"] == feature_id:
            f["passes"] = bool(passes)
    path.write_text(json.dumps(data, indent=2), encoding="utf-8")


if __name__ == "__main__":
    from m2_harness.tools import file_tools

    ws = HERE / "workspace"
    h = Harness("lab-b", (HERE / "SYSTEM.md").read_text(encoding="utf-8"), file_tools(ws), state_dir=ws)
    task = "Read customer_brief.md, list 5 automation opportunities, then write opportunities.md"
    r = h.run(task)
    ok, verdict = evaluate(task, (ws / "opportunities.md").read_text(encoding="utf-8") if (ws / "opportunities.md").exists() else r["output"])
    update_features(HERE / "features.json", "opp-list", ok)
    print(f"turns={r['turns']} stop={r['stop']} trace_id={r['trace_id']}\nevaluator: {verdict}")
