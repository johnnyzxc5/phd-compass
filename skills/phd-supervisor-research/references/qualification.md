# Offline lead qualification

Use this optional tool for a backlog of **unverified discovery leads** before spending fresh Mode B effort. If the user already selected a person for research, start B directly. Qualification does not establish science, supervision, current geography or contact readiness.

Each JSONL card has exactly: lead_id, name, institution_hint, scientific_note, user_notes (strings), and source_urls (list of strings). Keep identity visible; names and institution prestige are not positive scientific reasons. All card facts remain unverified.

```bash
python hub.py qualify prepare --batch /private/qualification/new-batch --input /private/lead-cards.jsonl --request 'Which of these leads justify fresh supervisor research?'
python hub.py qualify packet --batch /private/qualification/new-batch
```

Use only the frozen packet with zero external calls. The model response contains packet_hash and results. Each result has lead_id, state, reason, basis_fields. States: VERIFY_IN_B, PARK_LEAD, REFERENCE_LEAD, IDENTITY_HOLD. basis_fields must point to nonempty scientific_note, user_notes or source_urls. Explain why an explicit scientific question is worth checking, never that fit is established. A source pointer can justify opening a page but cannot establish its contents. REFERENCE_LEAD needs a concrete methodological/bibliographic use. PARK_LEAD is reversible.

```bash
python hub.py qualify commit --batch /private/qualification/new-batch --file /private/model-qualification.json
```

The helper checks frozen inputs, field pointers and shape; it does not attest semantic truth or verify the reason's entailment. Output is MODEL_DERIVED_SPENDING_PROPOSAL. A promoted lead still needs the full ordinary B pipeline. Never convert a qualification reason into a SUPPORTED claim.
