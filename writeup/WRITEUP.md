<!-- DRAFT skeleton. Items marked TODO need paid runs. Limit: 2,000 words. -->

**Commit:** `TODO-40-character-SHA-of-the-submitted-commit`
**Repository:** TODO https://github.com/<account>/<repo>

# plan-verify: caching, not compaction, makes a long-horizon engineering agent affordable

**Headline.** On PLE's engineering tasks, a three-role harness (planner, worker, verifier)
running Claude Opus 5.5 spent most of its money re-sending the conversation. Moving from the
OpenAI-compatible endpoint to the native Messages API with prompt caching cut the cost of a
task from about $30 to about $7.5, with no loss in score (0.243 → 0.292 on
`wind-diaphragm-shear`). Trimming old tool output, the usual fix, saved only 16%, because
the agent made 37% more model calls to recover what had been cut.
TODO: restate with the 29-task numbers.

**Local evaluation setup.** Dev artifacts were generated with `model_api:
anthropic/claude-opus-5-5` on the entry's own API key, then `model_api` was switched to
`google-cloud/claude-opus-5-5` for submission (same model, different host). Judge:
claude-opus-5-5, as configured by the kit. Hardware: Apple-silicon Mac, Docker with 16 GB.

## 1. Harness design (Engineering Reasoning)

![Figure 1: architecture](figures/fig1_architecture.png)

- **Three roles, each with its own conversation.** The planner (read-only, at most 10% of the
  time) writes deliverables, paths, method and checks. The worker carries the plan out until
  25% of the time remains. The verifier starts fresh, reopens every file, recomputes key
  numbers and returns `PASS` or a list of gaps. Up to two fix rounds run while time allows.
- **Why a fresh verifier.** TODO: give one example of a gap the verifier caught that the
  worker had marked done (from the run logs).
- **Task MCP servers.** Small tool sets are offered to the model directly. Large ones go
  behind `mcp_find` / `mcp_call`, so the tool list stays within the prompt budget.
- **Time budget.** Every tool result carries the minutes left, and each role gets a hard
  wrap-up deadline, so deliverables are written before the 6-hour limit.
- **Robustness.** Retries with backoff on 408/409/429/5xx/529. Tool output is capped at
  12,000 characters. TODO: describe the fix for the gap found in testing. A billing 400
  ended a run without any deliverable on disk; the harness should write partial output first.

## 2. Insight and failure analysis

TODO: Figure 3, failure breakdown on the 29 dev tasks. Proposed categories:
missing deliverable, wrong format or path, wrong number (method), wrong number (units or
inputs), incomplete coverage, timeout, infrastructure.

Observed so far (`wind-diaphragm-shear`, best run): precision 0.98, recall 0.88. The answers
the agent gave were almost all right. Points were lost on items it never produced, so
**coverage, not accuracy**, is the first lever. TODO: confirm across tasks.

TODO: 2–3 concrete failure case studies, each with the cause and the harness change it led to.

## 3. Efficiency and scaling

| Configuration (`wind-diaphragm-shear`) | Score | Est. cost | Input tokens | Cached | Model calls | Minutes |
|---|---|---|---|---|---|---|
| Baseline: OpenAI-compatible endpoint, max effort | 0.243 | $30.4 | 6.99M | 0% | 93 | 46 |
| + trim old tool output (compaction) | 0.217 | $25.7 | 5.89M | 0% | 127 | 26 |
| Native API + prompt caching, high effort | **0.292** | **$7.5** | 14.0M | 97.2% | 132 | 46 |

Costs are first-party list prices for Opus 5.5: $4/M input, $5/M cache write, $0.20/M cache
read, $20/M output. Uncached input in cached runs is billed at the write rate, which makes
these estimates upper bounds. Source: `writeup/results/runs.csv`, built by
`writeup/tools/summarize_runs.py` from the kit's `results.json`.

**Why compaction disappointed.** Cutting old tool results shrank the average request by 38%.
But the model then re-ran commands to see what had been cut, making 37% more calls, so total
input fell only 16%. The score also dropped.

**Why caching works.** An agent loop is append-only by nature: each request is the previous
one plus one turn. With `cache_control` on the newest turn, almost the whole prefix is read
at 5% of the input price. The run used twice as many input tokens and cost a quarter as much.
Keeping the history append-only matters for a second reason: Claude's preserved thinking
requires it.

TODO: Figure 2, score vs. cost per task across configurations and models.
TODO: scaling. Cost and score against the time limit, or against fix rounds.

## 4. Cross-model comparison

TODO (at least 2 models). Planned: Opus 5.5 versus Sonnet 5.5 on the same harness and tasks.

| Model | Mean score (29 dev) | Mean cost / task | Cache share | Notes |
|---|---|---|---|---|
| claude-opus-5-5 (high) | TODO | TODO | TODO | |
| claude-sonnet-5-5 (high) | TODO | TODO | TODO | |

## 5. Limitations and next steps

- Results so far come from one task. TODO: replace with the 29-task set.
- Cost estimates are upper bounds (see section 3).
- TODO

## Reproducing

See the repository README: `uv run python eval/run.py <harness> --env-file <keys>`.
`kit check` and `kit artifacts` pass on the submitted commit (TODO: confirm).
