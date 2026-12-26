# Format — AI and machine-layer notes (v2)

*Policy 986 AED · (c) 2018-2026 Antwerp Designs | Ionity Global (Pty) Ltd — TM2*

## Neumathway (shipped)

Neumathway is the local neuro-symbolic guide. The rules live once in `neumathway/rules.json` and the scoring core in `neumathway/core.py`; `PartitionMaster.ps1`, `format.sh`, `Format.exe` and `scripts/ai_in_the_loop.py` (MCP) all call that one core, so Windows, Linux, macOS and WSL answer identically.

- **Symbolic layer** — an explicit rule graph over the facts read from the disk stack
  (bus, size, partition style, boot/system flags). Deterministic: the same disk always
  gets the same recommendation.
- **Neural-style layer** — weighted term overlap over a small local corpus, so natural
  questions match the right rule without a network or model download.
- **No data leaves the machine.** No telemetry, no cloud calls, no model files.
- **Surfaces:** `-Ask "..."`, menu option 6, and a pre-wipe suggestion from the disk summary.

## RAAW AI logs

RAAW AI (research and agentic work logs) stays in its own store, separate from product
logs. Format writes only to stdout/stderr; it has no logging backend and does not touch
RAAW, ML, or account data.

## POPIA / POPI

Format processes no personal data. The guide corpus holds technical text only. Terms
and the licence state POPIA applicability; the site has no trackers, no cookies.

## Intentionally not shipped (roadmap)

The following were considered and deliberately left out of v2 so the tool stays fast,
offline and small. They belong to a separate cloud service, not this desktop tool:

- **RAG / vector search over the guide** — the rule graph is ~10 rules; a vector store
  would add weight without improving answers. A hosted RAG index would live behind an
  authenticated API, not in the installed tool.
- **SFT / LoRA / QLoRA knowledge distillation** — needs a training pipeline, GPUs and a
  guardrailed dataset; a future *Ionity model* track, never bundled here.
- **GAT / graph neural scoring** — the symbolic graph already returns exact answers;
  a GAT would add dependencies and latency without a measurable gain at this scale.
- **Cookie-derived personalisation** — the site sets no cookies by design.
- **Cloud VM agent worker / Cloud Run / BigQuery / FCM / Crashlytics** — the product is
  an offline disk tool; those services are not enabled or quoted for it.
- **Authentication** — there is nothing private to protect in the site or the tool.
  The only private surface is the GitHub repository and the Firebase project console.

## Security baseline

- No network calls, no telemetry, no third-party binaries in the engines.
- Boot / system / read-only disk refusal, typed `WIPE` / `FORMAT` confirmation, UAC
  elevation only on destructive paths.
- The site ships strict headers (CSP is delivered by Firebase Hosting headers:
  `X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy`, `Permissions-Policy`, HSTS).
- Website source is public on GitHub (`Ionity-Global`, `Ionity-Global-Pty-Ltd`).


### Cross-platform layer (v2.1)

- `neumathway/rules.json` — 14 rules (file systems, cluster sizes, wipe, GPT, safe, boot, eject, linux, macos, error-locked, error-dirty) + intents.
- `neumathway/core.py` — scoring, confidence, JSON output, `suggest_for(disk)` from real disk facts.
- Engines degrade gracefully: PowerShell reads `rules.json` directly if Python is absent; bash prints a hint.
- Tests: `tests/test_neumathway.py` (pytest, 7 assertions) run in CI.
