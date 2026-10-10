---
name: phd-compass-setup
description: Install and calibrate PhD Compass through a candidate interview, explicit practical constraints and human research examples. Use for first setup or deliberate recalibration, not supervisor research before a profile is confirmed.
---

# Set up PhD Compass

Help the user install the public repository or use the installed companion `phd-supervisor-research` skill. For a clone, follow its README and `docs/installation.md`; do not assume a particular operating system, agent provider or Python environment. The tools require Python 3.11+ and jsonschema, use the host agent for reasoning, and never require a separate model API key.

Locate the companion skill's `scripts/calibration.py`. Run `--show` to inspect the current profile, or `--template` for a blank questionnaire. Do not replace an existing calibration merely because the software was updated. The full repository also provides `python hub.py serve` for the browser interview.

Interview in the user's language, in manageable groups. Use the questions in [interview.md](references/interview.md), adapting follow-ups to what they already shared. Establish the scientific question, demonstrated preparation, desired contribution and desired learning before narrowing the search. Separate soft interests from hard practical restrictions. Never inherit the original author's discipline, geography, priorities or examples.

Ask for concrete examples of attractive and unattractive work with reasons, when available. Preserve unknowns and ambivalence. An example can inform taste without establishing its source characteristics. A CV or project can supply self-reported preparation; verification is separate. Do not ask for API keys, passwords, passport numbers or unnecessary identity documents.

Show a compact summary of the proposed profile and its practical restrictions. Obtain the user's confirmation of this calibration; installation authorization alone does not authorize invented preferences. Keep `confirmed: false` until that response. Then save a JSON matching the template with `confirmed: true` using `scripts/calibration.py --file PATH`. The helper versions the profile and generates objective, geography policy and preference sidecar resources. Model-derived patterns must remain distinct from human statements; do not silently generalize or broaden the search.

Report the private workspace location and offer the next useful action: add a discovery lead or run a bounded supervisor search. Revised preferences affect future runs; they never overwrite historical research. Host attestation support and capability limits are described in the research skill's runtime reference.
