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
