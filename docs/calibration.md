# Calibration

Calibration records explicit human preferences and self-reported preparation. It does not make claims about a supervisor, prove a candidate's abilities or predict admission.

The browser has four stages: scientific direction and preparation; practical preferences; human examples and budgets; a review with explicit confirmation. The setup skill conducts the same interview conversationally. Either route writes the same versioned profile.

The only required scientific answers are research direction, background and desired learning. Contributions, methods, domains, negative interests, examples and logistics can stay unspecified. Concrete examples usually improve calibration because the reasons reveal distinctions that topic labels miss. A disliked application does not automatically rule out every researcher using a related method.

Soft regional preferences are descriptive. Only `excluded_country_codes`, `restricted_region_country_codes` and `allowed_region_institutions` enforce geography. Empty lists impose no geographic block on an established destination. Unknown affiliation remains UNRESOLVED. Funding, starting window and working environment remain separate practical context; the engine does not invent a financial eligibility rule from free text.

`python hub.py calibrate --template` prints a blank JSON. Save user answers in a private file, keep `confirmed: false` while drafting, and set true only after the user reviews the summary. `--file` validates and versions it. Do not use the fictional fixture as a real candidate's profile.

Each save creates immutable resources under `profile/versions/NNNN/` and updates the current profile pointer last. A controller process selects one version on first access. A run snapshots the scientific objective and geographic policy, and checks the objective hash thereafter. Recalibration affects new work, not old judgments. Personal preference sidecars freeze their own calibration and never modify research claims or decisions.

Suggested call budgets are 12/8/12 for A/B/C; accepted values are 1–60. Budgets limit acquisition, not completeness. The agent should stop when a next action is supported, even with unanswered questions.
