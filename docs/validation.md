# Public v0.1.0 validation

Local validation performed on Windows with Python 3.13. The isolated suite passed **74 tests**, using synthetic profiles, mocked primary sources and synthetic host traces. The matrix in GitHub Actions independently runs the suite on Windows, Linux and macOS with Python 3.11; its results should be read from the actual workflow, not inferred from local success.

Covered behaviors include:

- No personal data in a fresh workspace; research initialization fails before creating a run if calibration is missing.
- Confirmed profile requirements, explicit geographic restrictions, immutable profile versions, interrupted saves and concurrent-save refusal.
- Standalone skill installation and research initialization without depending on the full clone or personal computer paths; collision refusal preserves an existing installed skill.
- Source-byte authenticity, exact quote/context checks, objective integrity, arXiv identity checks, budgeted acquisition and literature paging/reuse.
- Model emission after an exact packet, real host record formats, rejection of fabricated/helper-generated semantic responses, decision-premise integrity and separate science/supervision/opportunity axes.
- Human examples remain unverified testimony in frozen preference profiles; qualification remains an offline spending proposal rather than evidence.
- Immutable research imports, explicit identity linkage, changed-ID rejection, duplicate import handling and detection of post-import tampering.
- Reversible curation; notes and favorites cannot modify scientific fields; loopback API rejects foreign-origin mutations and invalid input without replacing a valid profile.
- Recognizable credential/private-artifact scanning reports locations without echoing secret values.

Both SKILL.md packages passed the skill-creator frontmatter validator. JavaScript passed `node --check`. Browser verification exercised the Spanish interview, optional human example, explicit confirmation and creation of a fictional unverified lead. No real candidate data or live research was used for these checks.

Validation proves the tested behaviors, not scientific truth, academic outcomes, complete source-format support or compatibility with an untested agent host. Full semantic attestation adapters are implemented for Codex and Antigravity; cross-installation signature migration is not implemented.
