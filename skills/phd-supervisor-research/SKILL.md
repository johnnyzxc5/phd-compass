---
name: phd-supervisor-research
description: Discover and research potential PhD supervisors using a confirmed candidate profile, captured primary evidence and separate scientific, supervision, opportunity and personal-preference decisions. Use for supervisor discovery, triage and targeted follow-up, not generic university rankings or automatic applications.
---

# PhD Compass research

Find supervisors worth a grounded scientific conversation for the current candidate. Read their local confirmed profile with `scripts/calibration.py --show` and the scientific objective returned in controller packets. No built-in candidate, discipline, region or prestigious institution defines fit.

If the profile is absent or unconfirmed, run the companion `phd-compass-setup` interview before fit judgments. Scripts resolve resources relative to this skill and private data under `PHD_COMPASS_HOME`, default `~/.phd-compass`. Use the user's selected host model. The tools never call an external language model or need an OpenAI API key.

Choose the smallest useful scope:

- **A — discovery:** bounded search of the requested scope; return unverified leads with pointers and an explicit scientific question.
- **B — triage:** one supervisor; establish recent science, a candidate-specific contribution/learning bridge and cheaply available supervision signals.
- **C — follow-up:** resolve up to three concrete uncertainties that could change the next action. A named deep research request may start here.

Budgets come from the confirmed profile (initial suggestions: 12/8/12 external calls). Stop earlier when the next decision is supported. Missing future willingness or unpublished funding is not a reason to keep searching.

Read [workflow.md](references/workflow.md) for controller operations and [runtime.md](references/runtime.md) before model-authored reviews. Use [literature-tools.md](references/literature-tools.md) for OpenAlex/arXiv lookup or exact local passages, [qualification.md](references/qualification.md) for an existing unverified backlog, and [preferences.md](references/preferences.md) for optional personal-appeal sidecars.

Keep these axes independent: scientific relevance, supervision, contact preparation, opportunity/funding, geography, and personal preference. A public vacancy is optional. A funding requirement can constrain practical pursuit without changing the scientific assessment. CONTACT_READY justifies preparing a brief; it does not authorize sending one.

Capture primary sources before factual claims. Store atomic observations, inferences and unknowns with exact excerpts and locators. Search snippets, historical dossiers, self-reported candidate preparation and human example descriptions are context or leads, not primary scientific evidence. Authorship does not establish personal contribution; a lab capability does not automatically transfer to every member.

The selected model must inspect fresh review/decision packets and author each response directly through the supported host file tool. Helpers cannot choose SUPPORTED or manufacture transcript evidence. Hashes and signatures establish local traceability and process linkage; they do not certify semantic truth. Unsupported hosts may produce clearly unverified leads or notes, but must not bypass attestation to emit reviewed research.

Use generic routes to describe the bridge: EXPERTISE_TO_NEW_METHOD, METHOD_TO_NEW_DOMAIN, DOMAIN_TO_NEW_METHOD, INTEGRATED_BRIDGE, DIRECT_CONTINUITY, ADJACENT_METHODOLOGY or UNRESOLVED. Each named route needs a reviewed FIT inference. No required keyword, hardware, theory, domain or scalar score establishes fit. Do not predict admission, acceptance, personality or mentoring quality.

Create runs outside the source repository. Preserve earlier evidence and profile snapshots. Import completed runs only after validation, with an explicitly chosen lead identity; a matching name is insufficient. Never send outreach or submit applications without the user's instruction.
