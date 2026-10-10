# PhD Compass

[Español](README.es.md)

**A local, open-source workspace for finding a PhD research conversation worth having.**

PhD Compass combines a calibrated candidate profile, an evidence-first supervisor research skill, command-line tools and a browser explorer. It starts with an interview about **your** scientific direction, preparation, desired learning and practical constraints. It does not ship the original author's profile, professor database, personal examples or credentials.

Use it in any research discipline. The agent reasons about a concrete contribution and learning bridge; no fixed Physical AI rubric or prestige ranking defines fit. A public vacancy is optional. Science, supervision, contact preparation, funding, geography and personal appeal remain separate.

> Local operation needs no model API key. Your chosen AI agent provides the reasoning and any browser/search capabilities. Its own service may require an account. OpenAlex access is optional and may need your own key or quota; failed access never becomes negative evidence.

## Start locally

Requirements: Python **3.11+**, a current browser, and an AI agent with file and web tools if you want assisted research. Node.js, Conda, Docker and a database server are not required.

Download or clone this repository, then in its folder:

```bash
git clone https://github.com/johnnyzxc5/phd-compass.git
cd phd-compass
```

```powershell
# Windows PowerShell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe hub.py serve
```

```bash
# macOS / Linux
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python hub.py serve
```

Open the printed `http://127.0.0.1:5173` URL. Complete the four-stage interview in English or Spanish, review your answers and confirm the profile. Then add a professor, group or project as an **unverified discovery lead**.

Personal data lives in `~/.phd-compass/`, outside the source repository. To choose another private location, set `PHD_COMPASS_HOME` before running the app or tools. The server binds to loopback and is intended for one person's local computer.

## Let an agent install and calibrate it

Give your agent this prompt with the repository URL or downloaded folder:

> Install PhD Compass from this repository in a separate folder. Read AGENTS.md and docs/installation.md. Create a Python virtual environment, install requirements, and install its two skills for my agent without replacing existing skills. Use phd-compass-setup to interview me in my language. Show me the proposed scientific profile and practical restrictions for confirmation before enabling research. Keep my profile, evidence and credentials outside Git. Start the local explorer when ready.

For Codex, install the bundled skills:

```bash
python scripts/install.py --host codex
```

Invoke **`$phd-compass-setup`**, then **`$phd-supervisor-research`**. The installer also has `--host claude` and an explicit `--skill-dir` for other agents. Installation does not establish full research compatibility: **attested reviews currently support Codex and Antigravity**. Other agents can conduct the interview, maintain leads and use unverified notes; they must not fabricate a supported transcript or bypass review validation. See [installation and host capabilities](docs/installation.md).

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

Read [research workflow](skills/phd-supervisor-research/references/workflow.md), [calibration](docs/calibration.md), [data and privacy](docs/data-and-privacy.md), and [architecture and compatibility](docs/architecture.md).

## Development

```bash
python scripts/run_tests.py
python scripts/check_release.py
python scripts/release.py --out ../phd-compass-v0.1.0.zip
```

Tests use temporary synthetic workspaces and mocked network responses. They do not read your calibration or research. [Contributing](CONTRIBUTING.md) and [security reporting](SECURITY.md).

**Status:** first public release, v0.1.0. This is a clean general edition derived from the private PhD Portfolio Hub workflow. It includes the research engine and a new local interface; the private application's Excel migration, legacy scoring views and accumulated datasets are not public features. Public research uses `phd-research/3.0.0` and generic routes; private 2.1.0 bundles are not interchangeable. See the compatibility guide before migrating.

License: [MIT](LICENSE).
