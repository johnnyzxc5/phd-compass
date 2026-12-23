# PhD Compass

[Español](README.es.md)

**You are looking for a PhD supervisor. How do you know who is worth writing to?**

A ranking can't tell you. It doesn't know what question makes you curious, what you can already do, or what you want to learn.

PhD Compass starts there. It is a small program that runs on your own computer and opens in your browser. First it interviews you. Then you add the names that you come across, and your AI agent reads their work and comes back with evidence: the exact sentences, and where it found them. You decide who to write to.

```mermaid
flowchart LR
  A[You answer<br>an interview] --> B[You add a name<br>that looks interesting]
  B --> C[Your agent reads<br>their work]
  C --> D[Five separate answers,<br>with evidence]
  D --> E[You decide<br>who to write to]
```

It works for any field of research.

## Five questions instead of one score

| Question | Keep in mind |
|---|---|
| Is their science close to what you want to do? | It is not enough that the topic sounds similar. You should be able to say what you would bring and what you would learn |
| Do they supervise PhD students? | Some excellent researchers don't |
| Is there a position, or funding? | If you don't find a vacancy, the science is still just as interesting |
| Are they in a place where you can go? | Only the limits that you wrote yourself count |
| Is there enough to write a good first message? | This depends on the science, the supervision and the place. It does not depend on the vacancy |

The program does not add them up into a number. A person can be perfect for your research and impossible for your life, and you should see both things.

## Start

You need Python 3.11 or newer.

```powershell
# Windows
git clone https://github.com/johnnyzxc5/phd-compass.git
cd phd-compass
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe hub.py serve
```

```bash
# macOS / Linux
git clone https://github.com/johnnyzxc5/phd-compass.git
cd phd-compass
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python hub.py serve
```

Your browser opens with the interview, in English or in Spanish. **[Your first session](docs/first-session.md)** goes through it with an example, from the first question to the first name on your list.

## Let your agent do the reading

The interview and the list work without any AI. To investigate a person you need an agent that can open web pages and files, for example Codex. You can ask it to install everything:

> Install PhD Compass from this repository in a separate folder. Read AGENTS.md and docs/installation.md. Create a Python virtual environment, install requirements, and install its two skills for my agent without replacing existing skills. Use phd-compass-setup to interview me in my language. Show me the proposed scientific profile and practical restrictions for confirmation before enabling research. Keep my profile, evidence and credentials outside Git. Start the local explorer when ready.

Or install the two skills yourself:

```bash
python scripts/install.py --host codex
```

Then use **`$phd-compass-setup`** for the interview and **`$phd-supervisor-research`** to investigate a name. For Claude Code there is `--host claude`, and for any other agent `--skill-dir`.

For now, only **Codex and Antigravity** can produce reviewed answers, because the program checks them against the record of the conversation. With other agents, Claude Code included, you can do the interview, keep your list and save notes, and those notes stay marked as unverified. [Installation](docs/installation.md) explains what works with each one.

## What it does not do

* It does not send emails or applications. You write to people yourself.
* It does not predict if somebody will answer you, accept you or have funding.
* It shows where each statement comes from. That does not make the statement true, so read the papers before you write.
* If a page can't be opened, the answer stays unknown. It never counts against the person.
* The program is free and needs no key. Your agent may need its own account and have its own limits. Searching in OpenAlex is optional and may need your own key.

## Your data

Your profile, your list and your notes stay in a folder of your computer, `~/.phd-compass/`, outside this repository. To use another folder, set `PHD_COMPASS_HOME` before you start the program. The program only accepts connections from your own computer. When your agent searches for papers, the search itself goes to services such as OpenAlex or arXiv. [Data and privacy](docs/data-and-privacy.md) has the details.

## More to read

| Page | What it answers |
|---|---|
| [Your first session](docs/first-session.md) | How do I use it? |
| [Calibration](docs/calibration.md) | How does the interview work, and what does it decide? |
| [Tools and commands](docs/tools.md) | What is included, and how do I use it from the terminal? |
| [Installation](docs/installation.md) | How do I install the skills, and what works with my agent? |
| [Architecture](docs/architecture.md) | How is it made? |
| [Validation](docs/validation.md) | What has been tested, and what has not? |

This is the first public version, v0.1.0. It comes from a private tool that its author used, and it does not include their profile or their list of professors.

## Help to improve it

```bash
python scripts/run_tests.py
python scripts/check_release.py
python scripts/release.py --out ../phd-compass-v0.1.0.zip
```

The tests use invented data and never read your profile. See [Contributing](CONTRIBUTING.md) and [how to report a security problem](SECURITY.md).

License: [MIT](LICENSE).
