# Cursor — MVP Doc (Gemini-powered API Fuzzing Agent)

**Status:** MVP spec ready
**Owner:** Kulchandra
**Target:** Staging APIs only (non-destructive by default)

---

## 1. Purpose

Cursor is a lightweight, fast MVP of an AI-powered API fuzzing agent that uses **Gemini** for semantic payload generation, triage, and minimization guidance. The goal is to quickly find interesting/buggy responses in staging APIs and produce reproducible, minimized test cases and human-friendly triage notes.

## 2. Scope (MVP)

**Includes:**

* Ingest OpenAPI or manual endpoint list
* Baseline valid requests
* Dumb mutation engine (type/length/injection values)
* Gemini-guided semantic mutation (short prompts)
* Executor with concurrency & rate limiting
* Detector: status-code & simple response heuristics (5xx, stack traces, schema mismatch)
* Minimizer using delta-debugging driven by the executor and optional Gemini suggestions
* Findings persisted as JSON and exported as Markdown reports (one per finding)
* Safety: allowlist + disable destructive methods by default

**Excludes (post-MVP):**

* Full UI dashboard (only CLI + JSON/Markdown outputs)
* Stateful multi-step scenario automation (login flows) — minimal support only
* CI integration, advanced grammar-based fuzzing, distributed workers

---

## 3. High-level architecture

* **Cursor CLI / Controller** — starts a run, loads config and spec, keeps run context
* **Spec Parser** — OpenAPI -> internal endpoint model
* **Generator** — (1) Dumb mutator, (2) Gemini-guided mutator
* **Executor** — rate-limited HTTP worker(s) executing requests and collecting responses
* **Detector** — flags interesting responses using rules
* **Minimizer** — reduces failing payloads (DDMin) with assistance from Gemini
* **Reporter/Storage** — stores findings as JSON files and produces per-finding Markdown

Flow: `Controller -> Spec Parser -> Baseline -> Generator -> Executor -> Detector -> Minimizer -> Reporter`.

---

## 4. Minimal tech stack

* Language: **Python 3.11+**
* HTTP client: **httpx (async)**
* OpenAPI: **prance** or **openapi-spec-validator** for parsing (or custom minimal parser)
* Queue: Python `asyncio` tasks for MVP
* Storage: local filesystem (`/runs/<run-id>/findings.json`) + optionally SQLite
* LLM: **Gemini** via API (hosted provider you use) — small model for generation, larger for triage if needed

---

## 5. Configuration (example)

* `allowlist_domains`: ["staging.example.com"]
* `disable_methods`: ["DELETE","PUT","PATCH"]
* `rate_limit_rps`: 5
* `concurrency`: 10
* `max_payloads_per_endpoint`: 100
* `baseline_timeout_ms`: 2000
* `minimize_timeout_ms`: 5000

---

## 6. Gemini integration

### Roles for Gemini

1. **Generator role** — create semantic or targeted payloads based on schema & baseline.
2. **Triage role** — given payload + response + schema, produce a short human-readable triage note and severity (1–10).
3. **Minimizer assistant** — suggest which fields to remove/shorten first, or provide candidate smaller payloads.

### Model selection (MVP)

* Use a cost-efficient Gemini model for generation (e.g., `gemini-small`) for producing many payloads.
* Use a stronger Gemini (e.g., `gemini-medium` or `gemini-1.5`) for triage & minimizer steps where quality matters.

### Prompt templates (short & programmatic)

* **Generator prompt (JSON-only response expected)**

```
You are a payload generator. Endpoint: {method} {path}
Schema: {schema_json}
Baseline example: {example_json}
Generate up to {n} mutated JSON payloads exploring: type errors, boundary values, missing/extra fields, injection patterns, deep nesting. Return a JSON array of payload objects only.
```

* **Triage prompt (short answer)**

```
You are a vulnerability triage assistant. Given endpoint, request payload, response status and body, and schema, provide:
1) 2-line summary of why this is interesting
2) Severity 1-10
3) 3 short next tests to confirm/root-cause
Respond in JSON: {"summary":"...","severity":5,"next_tests":["...","...","..."]}
```

* **Minimizer hint prompt**

```
You are a minimization assistant. Given a failing payload and response, suggest an ordered list of fields or transformations to try removing/shortening to minimize the payload while preserving the failure. Return a JSON array like ["remove.notes","shorten.items[0].id","replace.user_id_with_small_int"].
```

### API usage notes

* Keep prompts short and deterministic. Use temperature=0.2 for generation and lower for triage.
* Rate-limit LLM calls; batch generation where possible.
* Cache Gemini outputs for identical prompt fingerprints.

---

## 7. Minimal CLI commands

* `cursor init --spec ./openapi.yml --out ./runs/run-2025-10-16` — create run folder
* `cursor run --run-dir ./runs/run-2025-10-16` — execute the fuzz run (non-destructive)
* `cursor report --run-dir ./runs/run-2025-10-16 --output findings.md` — generate human report
* `cursor replay --finding-id <id> --run-dir ...` — replay the minimized repro (prints curl)

---

## 8. Data model (files)

`/runs/<run-id>/`

* `config.json` — run configuration
* `spec.json` — parsed spec
* `baseline/` — baseline responses per endpoint
* `payloads/` — generated payloads (optional)
* `findings.json` — array of findings
* `findings/<id>.md` — human-readable report for finding

Finding JSON fields (minimal):

```json
{
  "id": "uuid",
  "endpoint": "POST /orders",
  "payload_minimized": {...},
  "response": {"status":500,"body":"...","headers":{...}},
  "severity": 7,
  "triage": {"summary":"...","next_tests":["..."]},
  "timestamps": {"discovered":"..."}
}
```

---

## 9. Detection rules (MVP)

* Status code >= 500
* Response body contains keywords: `stack trace`, `Exception`, `Traceback`, `at ` (heuristic)
* Response violates declared response schema (if schema available)
* Response latency > baseline * 10

---

## 10. Minimization

* Implement **DDMin** (delta debugging) loop with timeouts and maximum attempts.
* Optionally ask Gemini for prioritized field-removal hints before running full DDMin.
* Stop when payload size or field count cannot be reduced without losing the failure.

---

## 11. Safety & Operational controls

* **Default:** destructive HTTP methods disabled.
* **Require explicit `--unsafe` flag** plus an `AUTHORIZED_BY` env var to allow destructive tests.
* Use an allowlist of domains; refuse to run against IPs outside allowlist.
* Log all requests and decisions to `audit.log` in run folder.

---

## 12. Quick developer implementation plan (tasks)

1. Project scaffold + CLI (Typer / Click)
2. Spec parser + baseline runner
3. Dumb mutation engine + executor + detector
4. Gemini generator integration (small model) + caching
5. Minimizer (DDMin) + triage (Gemini medium)
6. Reporter + replay/curl generator
7. Add safety flags, allowlist enforcement, config

---

## 13. Example minimal triage report template (Markdown)

````
# Finding: {id}
Endpoint: {method} {path}
Severity: {severity}

## Minimized payload
```json
{...}
````

## Response

Status: {status}
{body}

## Triage summary

{summary}

## Next tests

* {test1}
* {test2}
* {test3}

## Replay

`curl -X {METHOD} '{url}' -H 'Content-Type: application/json' -d '{payload_json_escaped}'`

```

---

## 14. Next steps & optional improvements
- Add small web dashboard to quickly review findings
- Add stateful flows (login → token reuse) and session replay
- Add grammar-based fuzzing for complex fields (file uploads, multipart)
- Add CI integration to run nightly against staging

---

## 15. Open questions (for you / decisions)
- Which Gemini product & model names / quota do you want to use for generation vs triage?
- Do you want local storage only or a small DB (SQLite/Postgres)?
- Allowlist domains to seed into default config?

---

## 16. Acceptance criteria (MVP)
- Can ingest OpenAPI or endpoint list and run a non-destructive fuzz pass
- Finds at least one "interesting" response on a test staging API (simulated) and produces a minimized reproducer + triage note
- Safety flags and allowlist prevent accidental runs against production


---

*Document created for MVP development. Edit and iterate as you implement.*

```
