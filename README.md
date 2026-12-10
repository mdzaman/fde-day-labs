# FDE Day labs

The tested code for the one-day Forward Deployed Engineer workshop. Every lab builds one layer of a
self-hosted AI employee stack, and every checkpoint prints evidence you paste into the course page.

| Lab | Folder | Checkpoint | Command |
|---|---|---|---|
| A · serving + gateway | `m1_serving/` | CP-1 | `make cp1` (needs a live model) |
| B · harness from scratch | `m2_harness/` | CP-2 | `make cp2` |
| C · MCP servers + skills | `m3_mcp/` | CP-3 | `make cp3` |
| E · RAG + memory | `m4_rag/` | CP-4 | `make cp4` |
| D · AI employee team + approval | `m5_team/` | CP-5 | `make cp5` |
| F · evals, tracing, guardrails | `m6_quality/` | CP-6 | `make cp6` |
| G · outputs + deploy | `m7_deploy/` | CP-7 | `make cp7` then `make pins` |
| Industry research | `research/` | before CP-8 | INDUSTRY.md: 12 lenses, sources, scored opportunities |
| Capstone | `capstone/` | CP-8 | rubric on the course page |

## Quick start
    git clone <this repo> && cd fde-day-labs
    make setup
    make offline          # every checkpoint without a model, about a minute

Then point at a real model: `cp .env.example .env`, set `FDE_FAKE_LLM=0`, start Ollama or the shared
vLLM server, and run `make cp1`.

## Two modes
- **Real**: any OpenAI-compatible endpoint (`GW_URL`). This is what you deploy.
- **Fake** (`FDE_FAKE_LLM=1`): a deterministic stand-in with the same tool-calling contract. It makes
  tests and CI run without a GPU and lets weak laptops finish every lab. Its prose is deliberately crude;
  judge quality only with a real model.

## What was fixed against the original course snippets
- MCP Python SDK 2.x renamed `FastMCP` to `MCPServer`; servers and the client adapter use the 2.x API.
- `agents.py` now implements the four employees; `team_graph.py` exports `run_once` and `decide` used by evals and the API.
- The harness creates `PROGRESS.md` on first run and never starts a compacted history on an orphan tool result.
- Retrieved documents are scanned for injected instructions before indexing; memory writes are allow-listed.
- PII masking covers Bangla digits; output checks flag unsupported numbers and claimed external sends.
- The API serves the generated files, checks an API key and blocks path traversal.
- Compose refuses to start the gateway without a digest; `make pins` fails on `:latest` and `:main`.

## Versions
Tested on 8 Dec 2026 with Python 3.13, langgraph 1.2.25, mcp 2.3.0, openai 3.66, fastapi 0.165.
Pin and hash-lock before client work. NeMo Guardrails (0.25) and the OTel GenAI conventions are pre-1.0.

## Companion repos
- `fde-depth-labs`: weeks 1–4 depth labs (CI/CD, SSO and roles, observability, legacy integration, eval rigour, model bake-off, cloud, security drills, day-2 operations)
- `fde-programme-kit`: the 12-week programme, assessment, governance and business templates

## Every file (tap to open, handy on a phone)

**(top level)**
- [.env.example](https://github.com/mdzaman/fde-day-labs/blob/main/.env.example)
- [.gitignore](https://github.com/mdzaman/fde-day-labs/blob/main/.gitignore)
- [AGENTS.md](https://github.com/mdzaman/fde-day-labs/blob/main/AGENTS.md)
- [Makefile](https://github.com/mdzaman/fde-day-labs/blob/main/Makefile)
- [README.md](https://github.com/mdzaman/fde-day-labs/blob/main/README.md)
- [docker-compose.yml](https://github.com/mdzaman/fde-day-labs/blob/main/docker-compose.yml)
- [requirements.txt](https://github.com/mdzaman/fde-day-labs/blob/main/requirements.txt)

**[.devcontainer/](https://github.com/mdzaman/fde-day-labs/tree/main/.devcontainer)**
- [.devcontainer/devcontainer.json](https://github.com/mdzaman/fde-day-labs/blob/main/.devcontainer/devcontainer.json)

**[.github/](https://github.com/mdzaman/fde-day-labs/tree/main/.github)**
- [.github/workflows/ci.yml](https://github.com/mdzaman/fde-day-labs/blob/main/.github/workflows/ci.yml)

**[research/](https://github.com/mdzaman/fde-day-labs/tree/main/research)**
- [research/INDUSTRY.md](https://github.com/mdzaman/fde-day-labs/blob/main/research/INDUSTRY.md)

**[capstone/](https://github.com/mdzaman/fde-day-labs/tree/main/capstone)**
- [capstone/discovery.md](https://github.com/mdzaman/fde-day-labs/blob/main/capstone/discovery.md)
- [capstone/eval_set.jsonl](https://github.com/mdzaman/fde-day-labs/blob/main/capstone/eval_set.jsonl)
- [capstone/handoff.md](https://github.com/mdzaman/fde-day-labs/blob/main/capstone/handoff.md)
- [capstone/scope.md](https://github.com/mdzaman/fde-day-labs/blob/main/capstone/scope.md)

**[checkpoints/](https://github.com/mdzaman/fde-day-labs/tree/main/checkpoints)**
- [checkpoints/__init__.py](https://github.com/mdzaman/fde-day-labs/blob/main/checkpoints/__init__.py)
- [checkpoints/cp.py](https://github.com/mdzaman/fde-day-labs/blob/main/checkpoints/cp.py)
- [checkpoints/pin_check.py](https://github.com/mdzaman/fde-day-labs/blob/main/checkpoints/pin_check.py)

**[fdekit/](https://github.com/mdzaman/fde-day-labs/tree/main/fdekit)**
- [fdekit/__init__.py](https://github.com/mdzaman/fde-day-labs/blob/main/fdekit/__init__.py)
- [fdekit/embed.py](https://github.com/mdzaman/fde-day-labs/blob/main/fdekit/embed.py)
- [fdekit/llm.py](https://github.com/mdzaman/fde-day-labs/blob/main/fdekit/llm.py)
- [fdekit/trace.py](https://github.com/mdzaman/fde-day-labs/blob/main/fdekit/trace.py)

**[m1_serving/](https://github.com/mdzaman/fde-day-labs/tree/main/m1_serving)**
- [m1_serving/check_endpoints.py](https://github.com/mdzaman/fde-day-labs/blob/main/m1_serving/check_endpoints.py)
- [m1_serving/docker-compose.gateway.yml](https://github.com/mdzaman/fde-day-labs/blob/main/m1_serving/docker-compose.gateway.yml)
- [m1_serving/litellm.yaml](https://github.com/mdzaman/fde-day-labs/blob/main/m1_serving/litellm.yaml)

**[m2_harness/](https://github.com/mdzaman/fde-day-labs/tree/main/m2_harness)**
- [m2_harness/SYSTEM.md](https://github.com/mdzaman/fde-day-labs/blob/main/m2_harness/SYSTEM.md)
- [m2_harness/__init__.py](https://github.com/mdzaman/fde-day-labs/blob/main/m2_harness/__init__.py)
- [m2_harness/features.json](https://github.com/mdzaman/fde-day-labs/blob/main/m2_harness/features.json)
- [m2_harness/harness.py](https://github.com/mdzaman/fde-day-labs/blob/main/m2_harness/harness.py)
- [m2_harness/tools.py](https://github.com/mdzaman/fde-day-labs/blob/main/m2_harness/tools.py)
- [m2_harness/workspace/customer_brief.md](https://github.com/mdzaman/fde-day-labs/blob/main/m2_harness/workspace/customer_brief.md)

**[m3_mcp/](https://github.com/mdzaman/fde-day-labs/tree/main/m3_mcp)**
- [m3_mcp/__init__.py](https://github.com/mdzaman/fde-day-labs/blob/main/m3_mcp/__init__.py)
- [m3_mcp/adapter.py](https://github.com/mdzaman/fde-day-labs/blob/main/m3_mcp/adapter.py)
- [m3_mcp/crm_server.py](https://github.com/mdzaman/fde-day-labs/blob/main/m3_mcp/crm_server.py)
- [m3_mcp/kb_server.py](https://github.com/mdzaman/fde-day-labs/blob/main/m3_mcp/kb_server.py)
- [m3_mcp/opencode.json](https://github.com/mdzaman/fde-day-labs/blob/main/m3_mcp/opencode.json)
- [m3_mcp/skills/report-writer/SKILL.md](https://github.com/mdzaman/fde-day-labs/blob/main/m3_mcp/skills/report-writer/SKILL.md)
- [m3_mcp/skills/report-writer/references/style.md](https://github.com/mdzaman/fde-day-labs/blob/main/m3_mcp/skills/report-writer/references/style.md)

**[m4_rag/](https://github.com/mdzaman/fde-day-labs/tree/main/m4_rag)**
- [m4_rag/__init__.py](https://github.com/mdzaman/fde-day-labs/blob/main/m4_rag/__init__.py)
- [m4_rag/data/credit_policy.md](https://github.com/mdzaman/fde-day-labs/blob/main/m4_rag/data/credit_policy.md)
- [m4_rag/data/customer_faq_bn.md](https://github.com/mdzaman/fde-day-labs/blob/main/m4_rag/data/customer_faq_bn.md)
- [m4_rag/data/sme_onboarding_sop.md](https://github.com/mdzaman/fde-day-labs/blob/main/m4_rag/data/sme_onboarding_sop.md)
- [m4_rag/eval_rag.py](https://github.com/mdzaman/fde-day-labs/blob/main/m4_rag/eval_rag.py)
- [m4_rag/ingest.py](https://github.com/mdzaman/fde-day-labs/blob/main/m4_rag/ingest.py)
- [m4_rag/memory.py](https://github.com/mdzaman/fde-day-labs/blob/main/m4_rag/memory.py)
- [m4_rag/rag_eval.jsonl](https://github.com/mdzaman/fde-day-labs/blob/main/m4_rag/rag_eval.jsonl)
- [m4_rag/retrieve.py](https://github.com/mdzaman/fde-day-labs/blob/main/m4_rag/retrieve.py)
- [m4_rag/schema.sql](https://github.com/mdzaman/fde-day-labs/blob/main/m4_rag/schema.sql)
- [m4_rag/store.py](https://github.com/mdzaman/fde-day-labs/blob/main/m4_rag/store.py)

**[m5_team/](https://github.com/mdzaman/fde-day-labs/tree/main/m5_team)**
- [m5_team/__init__.py](https://github.com/mdzaman/fde-day-labs/blob/main/m5_team/__init__.py)
- [m5_team/agents.py](https://github.com/mdzaman/fde-day-labs/blob/main/m5_team/agents.py)
- [m5_team/team_graph.py](https://github.com/mdzaman/fde-day-labs/blob/main/m5_team/team_graph.py)

**[m6_quality/](https://github.com/mdzaman/fde-day-labs/tree/main/m6_quality)**
- [m6_quality/__init__.py](https://github.com/mdzaman/fde-day-labs/blob/main/m6_quality/__init__.py)
- [m6_quality/conftest.py](https://github.com/mdzaman/fde-day-labs/blob/main/m6_quality/conftest.py)
- [m6_quality/promptfooconfig.yaml](https://github.com/mdzaman/fde-day-labs/blob/main/m6_quality/promptfooconfig.yaml)
- [m6_quality/rails.py](https://github.com/mdzaman/fde-day-labs/blob/main/m6_quality/rails.py)
- [m6_quality/rails/config.yml](https://github.com/mdzaman/fde-day-labs/blob/main/m6_quality/rails/config.yml)
- [m6_quality/rails/prompts.yml](https://github.com/mdzaman/fde-day-labs/blob/main/m6_quality/rails/prompts.yml)
- [m6_quality/test_evals.py](https://github.com/mdzaman/fde-day-labs/blob/main/m6_quality/test_evals.py)

**[m7_deploy/](https://github.com/mdzaman/fde-day-labs/tree/main/m7_deploy)**
- [m7_deploy/Dockerfile](https://github.com/mdzaman/fde-day-labs/blob/main/m7_deploy/Dockerfile)
- [m7_deploy/__init__.py](https://github.com/mdzaman/fde-day-labs/blob/main/m7_deploy/__init__.py)
- [m7_deploy/api.py](https://github.com/mdzaman/fde-day-labs/blob/main/m7_deploy/api.py)
- [m7_deploy/n8n/weekly-report.json](https://github.com/mdzaman/fde-day-labs/blob/main/m7_deploy/n8n/weekly-report.json)
- [m7_deploy/scheduler.py](https://github.com/mdzaman/fde-day-labs/blob/main/m7_deploy/scheduler.py)

**[tests/](https://github.com/mdzaman/fde-day-labs/tree/main/tests)**
- [tests/conftest.py](https://github.com/mdzaman/fde-day-labs/blob/main/tests/conftest.py)
- [tests/test_harness.py](https://github.com/mdzaman/fde-day-labs/blob/main/tests/test_harness.py)
- [tests/test_mcp.py](https://github.com/mdzaman/fde-day-labs/blob/main/tests/test_mcp.py)
- [tests/test_rag.py](https://github.com/mdzaman/fde-day-labs/blob/main/tests/test_rag.py)
- [tests/test_rails.py](https://github.com/mdzaman/fde-day-labs/blob/main/tests/test_rails.py)
- [tests/test_team_api.py](https://github.com/mdzaman/fde-day-labs/blob/main/tests/test_team_api.py)
