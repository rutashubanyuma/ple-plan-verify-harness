# plan-verify: a cached, MCP-aware planner–worker–verifier harness for PLE

An agent harness for [Physical-Engineering's Last Exam (PLE)](https://github.com/google-research/ple).
It started from the kit's `plan-verify` sample and adds three changes, each measured on the dev set:

1. **Native Claude Messages API with prompt caching.** Anthropic's OpenAI-compatible
   endpoint ignores `cache_control`, so every turn re-billed the whole conversation.
   For Claude models the harness now calls the native API and keeps the history
   append-only; on `wind-diaphragm-shear` about 97% of input tokens were read from cache and the
   cost per task fell from about $30 to about $7.5.
2. **Task MCP servers.** The harness connects to every MCP server the task lists and
   offers their tools (documents, spreadsheets, email, CAD) to all three roles: directly
   when the tool set is small, through `mcp_find` / `mcp_call` when it is large.
3. **High reasoning effort** instead of max (`REASONING_EFFORT` in `submission.yaml`).

## How it works

`solve()` in `serve.py` runs three roles, each in its own conversation:

1. **Planner** (read-only tools + the task's MCP tools for look-ups) inspects the project
   files and writes a plan: each deliverable, its path and format, the method, and how to check it.
2. **Worker** (bash, read_file, write_file, MCP tools) carries out the plan and writes the
   deliverables; its last answer is the task's final message.
3. **Verifier** (read-only) starts fresh with only the task, the plan and the worker's summary,
   opens every deliverable, and replies `PASS` or a numbered list of gaps. Gaps go back to the
   worker for up to two fix rounds while time allows.

| Step | Wraps up when |
|---|---|
| Planner | 10% of the task time is used (`PLAN_SHARE`) |
| Worker | 25% of the task time remains (`CHECK_SHARE`) |
| Verifier | 12.5% of the task time remains |
| Fix round | 4 minutes remain (`WRAP_UP_SEC`) |

### Model routes

| Model | Route | Context handling |
|---|---|---|
| Claude (`ANTHROPIC_BASE_URL` set) | Native Messages API, adaptive thinking, `cache_control` on the system prompt and newest turn | Append-only history (required by Claude's preserved thinking); tool output capped at 12,000 characters before it is first sent |
| Any other model | OpenAI-compatible Chat Completions | Tool results older than the 6 newest cut to 1,500 characters (`KEEP_FULL`, `OLD_KEEP`) |

`NATIVE_ANTHROPIC=0` under `env:` forces the OpenAI-compatible route for Claude too.

## Files

| File | Purpose |
|---|---|
| `serve.py` | Roles, agent loops (native and OpenAI-compatible), MCP client wiring, time budget |
| `taskbridge.py` | Serve protocol and MCP client (from the PLE kit) |
| `requirements.txt` | Pinned `anthropic`, `openai`, `websockets` |
| `submission.yaml` | Model, build and serve commands, `env:` settings |
| `writeup/` | Draft writeup, figures, run summary (`results/runs.csv`) and the scripts that build them |
| `artifacts/` | Dev-set outputs written by `eval/run.py` (added before submission) |

## Running it

From a clone of the PLE kit, with this repository next to it and keys in an env file outside both:

```bash
uv run python -m kit check ../my-harness --env-file ../local.env
uv run python eval/run.py ../my-harness --env-file ../local.env --tasks wind-diaphragm-shear
```

On Apple-silicon Macs, Harbor builds its egress-control sidecar image for arm64 while task
containers run as amd64; rebuild that image with `docker build --platform linux/amd64` under
the same tag if tasks fail at start with "does not provide the specified platform (linux/amd64)".

## License

Apache 2.0 (see `LICENSE`). `taskbridge.py` and the starting `serve.py` are from the PLE kit
(Copyright 2026 Google LLC, Apache 2.0).
