import json

from m2_harness.harness import Harness, evaluate, update_features
from m2_harness.tools import file_tools


def test_tool_loop_writes_file(tmp_path):
    (tmp_path / "customer_brief.md").write_text("- memos are slow\n- scans need retyping\n", encoding="utf-8")
    h = Harness("t", "brief", file_tools(tmp_path), state_dir=tmp_path)
    r = h.run("Read customer_brief.md, list 5 opportunities, then write opportunities.md")
    assert r["stop"] == "done" and (tmp_path / "opportunities.md").exists()
    assert "[source: read_file]" in (tmp_path / "opportunities.md").read_text(encoding="utf-8")


def test_progress_file_created_and_compaction(tmp_path):
    (tmp_path / "customer_brief.md").write_text("x" * 5000, encoding="utf-8")
    h = Harness("t", "brief", file_tools(tmp_path), state_dir=tmp_path, budget_chars=2000)
    h.run("Read customer_brief.md, then write out.md")
    assert "## Compaction" in (tmp_path / "PROGRESS.md").read_text(encoding="utf-8")


def test_turn_budget_stops(tmp_path):
    from m2_harness.tools import make_tool

    def read_file(path: str) -> str:
        return "again"

    h = Harness("t", "brief", {"read_file": make_tool(read_file, "x", {"path": {"type": "string"}})},
                state_dir=tmp_path, max_turns=1)
    assert h.run("Read a.md forever")["stop"] == "max_turns"


def test_workspace_escape_is_blocked(tmp_path):
    from m2_harness.tools import call_tool
    out = call_tool(file_tools(tmp_path), "read_file", {"path": "../../etc/passwd"})
    assert out.startswith("ERROR: PermissionError")


def test_evaluator_and_features(tmp_path):
    assert evaluate("t", "- fact [source: crm]")[0]
    assert not evaluate("t", "- fact with no source")[0]
    f = tmp_path / "features.json"
    f.write_text(json.dumps([{"id": "a", "passes": False}]))
    update_features(f, "a", True)
    assert json.loads(f.read_text())[0]["passes"] is True
