# What is included, and the commands

This page is a reference. If you are new here, start with [your first session](first-session.md).

## What is included

| Component | Purpose |
|---|---|
| Browser interview | Confirm and version scientific direction, preparation, learning goals, examples and practical preferences |
| Professor Explorer | Search leads and reviewed profiles; view independent decision axes and exact evidence; favorite, note and reversibly archive |
| Research controller | Bounded discovery (A), supervisor triage (B), targeted follow-up (C), captured sources, atomic claims and model-authored reviews |
| Literature tools | Bounded OpenAlex/arXiv discovery, paging and exact local source passages |
| Offline qualification | Decide whether an unverified lead deserves fresh research effort |
| Preference sidecars | Interpret personal appeal separately from scientific evidence and contact readiness |
| Import/export tools | Validate completed runs, preserve original bytes, explicitly link identity, export private profile/portfolio JSON |
| Release checks and CI | Test calibration, source integrity, process linkage and packaging; scan release files for recognizable secrets/private artifacts |

No email or application is sent automatically. CONTACT_READY means preparing a scientifically grounded conversation is justified; it is not a prediction of willingness, admission or funding. Hashes and signatures establish local traceability, not universal factual truth.

## Work with the tools

Use your virtual-environment Python in place of `python` below. An agent normally drives these commands.

```bash
python hub.py calibrate --template
python hub.py calibrate --file /private/path/to/reviewed-profile.json
python hub.py research --help
python hub.py literature --help
python hub.py qualify --help
python hub.py preferences --help
```

Research requires a confirmed profile. Runs belong in a private directory, outside the repository. After a completed run is validated, import it with the explicitly chosen lead ID from the explorer:

```bash
python hub.py import-run --run /private/path/to/run --lead-id LEAD_UUID
```

Read [research workflow](../skills/phd-supervisor-research/references/workflow.md), [calibration](calibration.md), [data and privacy](data-and-privacy.md), and [architecture and compatibility](architecture.md).

`preferences` needs a confirmed profile, so finish the interview before you use it.

## Status

First public release, v0.1.0. This is a clean general edition derived from the private PhD Portfolio Hub workflow. It includes the research engine and a new local interface; the private application's Excel migration, legacy scoring views and accumulated datasets are not public features. Public research uses `phd-research/3.0.0` and generic routes; private 2.1.0 bundles are not interchangeable. See the compatibility guide before migrating.
