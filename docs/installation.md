# Installation and agent support

## Full local application

Python 3.11+ and a browser are required. Create a virtual environment, install requirements.txt, and run hub.py serve as shown in README.md. No model SDK, Node build or global package installation is needed. `--port 5174` changes the local port; `--no-browser` avoids opening a browser automatically. Stop with Ctrl+C.

The app uses only local assets and requests. There are no analytics, remote fonts or cloud synchronization. Network acquisition happens only when the research/literature tools are explicitly invoked by the agent.

Set the private workspace consistently for both app and skills when changing it:

```powershell
$env:PHD_COMPASS_HOME = 'D:\Private\PhDCompass'
```

```bash
export PHD_COMPASS_HOME="$HOME/private/phd-compass"
```

These are shell examples, not required absolute paths. `.env.example` lists optional variables; no .env loader is included. Do not put a live key in the repository. Do not reuse the author's local signing key.

## Install the agent skills

```bash
python scripts/install.py --host codex --dry-run
python scripts/install.py --host codex
```

Codex destination: `~/.agents/skills/`. Claude destination with `--host claude`: `~/.claude/skills/`. Use `--skill-dir /your/agent/skills` for another host. Both skills are copied together, and an existing destination stops the operation. Updates should be reviewed and installed in a new location or handled explicitly by the user; no overwrite switch is provided.

The full clone provides the browser app; copying skills alone provides calibration and research scripts, references and schemas. Keep a Python environment with requirements installed available to the agent. Codex supports repo/user skills and explicit or implicit invocation; if a newly installed skill does not appear, restart the host. See [official OpenAI skill documentation](https://learn.chatgpt.com/docs/build-skills).

## Capability matrix

| Host | Interview / profile / leads | Captures and literature | Attested semantic reviews |
|---|---|---|---|
| Codex with system rollout and literal apply_patch | Yes | Yes, with Python/file/network tools | Supported adapter; regression tests cover linkage |
| Antigravity with system transcript and model file tool | Yes | Yes | Retained adapter; regression tests cover linkage |
| Claude Code or another local agent | Yes, when it follows SKILL.md | Yes, when it has the required tools | Not implemented; retain unverified notes or add a tested adapter |
| Browser app alone | Yes; manual leads and curation | No autonomous research | No autonomous model reasoning |

Reading a skill does not give a host tools it lacks. Missing transcripts, network access or source text remain explicit limitations. Do not create substitute transcripts or weaken the controller to make a dossier pass. A no-key app is not a free AI service: the chosen agent's account, capabilities and quotas remain its own.

## Verify installation

Run `python hub.py --help`, `python scripts/run_tests.py`, then launch the app. A fresh workspace shows the interview and no candidate data. A research init without confirmed calibration fails with a setup message. The installer tests run entirely in temporary directories; they do not install into your real agent folders.
