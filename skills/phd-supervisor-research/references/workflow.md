# Bounded supervisor research

Run these commands with a Python environment containing jsonschema. In the repository use `python hub.py research ...`; with a standalone skill use `python PATH_TO_SKILL/scripts/research.py ...`. All run/batch paths are private and outside the repository. Read runtime.md before review/decision commits.

## Initialize and plan

```bash
python hub.py research init --run /private/research/unique-run --subject 'Exact person name' --request 'Investigate whether this supervisor has a grounded contribution and learning bridge for my confirmed profile' --mode B --model NOT_OBSERVED
python hub.py research template plan --out /private/research/unique-run/plan.json
python hub.py research apply --run /private/research/unique-run --file /private/research/unique-run/plan.json
```

Record the actual observed host model label or NOT_OBSERVED, never an inferred label. Edit the plan to one to three decision-relevant questions. Publicly unanswerable willingness, personality or future funding can remain unknown; do not spend calls trying to resolve them. Use `template subject` and `apply` for distinct people, groups, papers, institutions or opportunities.

The profile supplies the budget and the run's policy/objective snapshots. An explicit `--budget` can narrow or adjust the run within the supported schema. A one-run geography override requires `--policy-file` with source RUN_LOCAL_USER_INSTRUCTION, an exact override_instruction included in --request, and the same policy shape. Never edit the standing profile for a one-off override.

## Acquire evidence

`research.py --help` and `research.py fetch --help` show the exact options. Fetch primary pages through the controller; it reserves one action and stores HTTP bytes and acquisition receipts. External searches/browser calls use a `reserve` operation before the call and a `finish` operation after it. Search snippets and indexed metadata are discovery pointers, not captured primary evidence.

```bash
python hub.py research fetch --run /private/research/unique-run --question Q001 --url https://official-institution.example.edu/person --title 'Official profile' --authority OFFICIAL
python hub.py research packet --run /private/research/unique-run --stage extract --question Q001
python hub.py research template claims --out /private/research/unique-run/claims.json
```

The URL above illustrates syntax; use the actual inspected official URL. Do not pass fabricated HTML or model text as remote bytes. Exact arXiv ID/title/authorship checks remain enforced. Derived local text cannot independently support primary observations. A page that fails, blocks access or only exposes an abstract remains limited. Retry an identical target at most once, with every actual external call recorded. Negative searches mean not found in that declared scope, not nonexistent.

## Claims and review

Write at most six atomic claims from a small packet. Each has a subject, time, kind, type, exact evidence excerpts/locators and, for inference, premise IDs. Separate authorship from personal contribution and group resources from the person's role. Apply the claims operation, then get a fresh review packet for each claim:

```bash
python hub.py research apply --run /private/research/unique-run --file /private/research/unique-run/claims.json
python hub.py research packet --run /private/research/unique-run --stage review --claim C001
python hub.py research template review --out /private/research/unique-run/review-shape.json
```

The template explains the response shape; it is not a completed model review. After inspecting the packet, the model directly authors a new response using the host protocol in runtime.md. SUPPORTED needs scoped entailment; PARTIAL retains the gap; CONTRADICTED needs contrary evidence; CONFLICTED preserves both; failed inference can leave capability UNRESOLVED. Do not manufacture criticism or a positive result.

```bash
python hub.py research commit-review --run /private/research/unique-run --file /private/research/unique-run/model-review.json --transcript /actual/host/system/transcript
```

Packet hash, model response and real transcript ordering must match. The local signing key authenticates linkage; it is not an API key. No script can prefill status/reason and call it model-authored review.

## Independent assessment and close

Resolve identity/current destination with reviewed evidence or an exact user statement when needed. The destination operation records provenance; an unknown country/institution stays UNRESOLVED. Scientific relevance remains independent of logistics.

```bash
python hub.py research packet --run /private/research/unique-run --stage decide
python hub.py research template decide --out /private/research/unique-run/decision-shape.json
```

The model directly writes scientific_relevance and science-only relevance_claim_ids; supervision and basis; optional opportunity/funding and basis; claim_ids; route-specific FIT routes; review_pending; packet_hash. The controller derives outreach readiness, action, purpose and factual rationale. No arbitrary factual decision prose, acceptance prediction or vacancy gate.

Scientific relevance: RELEVANT, PLAUSIBLE_RELEVANCE, REFERENCE_ONLY, NOT_RELEVANT, UNRESOLVED. Supervision can be demonstrated, plausible from current role, unverified, not a PhD supervisor or unknown. A known vacancy or funding entitlement does not establish scientific fit. Opportunity/funding defaults to NOT_CHECKED. Personal appeal is interpreted separately after ordinary research if requested.

```bash
python hub.py research commit-decision --run /private/research/unique-run --file /private/research/unique-run/model-decision.json --transcript /actual/host/system/transcript
python hub.py research validate --run /private/research/unique-run
python hub.py research render --run /private/research/unique-run
```

Close/defer questions through ordinary question operations when sufficiently answered or low value. Use Mode C to resolve specific blockers; do not search vacancies just to obtain COMPLETE. Read the current packets instead of reusing prior model rhetoric. When contact preparation is ready, the outreach packet supplies a grounded conversation brief, not authorization to send anything.
