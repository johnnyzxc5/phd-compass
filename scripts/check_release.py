"""Inspect release candidates, reporting locations only and never secret values."""
import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOP_FILES = {'README.md', 'README.es.md', 'AGENTS.md', 'LICENSE', 'CONTRIBUTING.md', 'SECURITY.md', '.gitignore', '.gitattributes', '.env.example', 'requirements.txt', 'hub.py'}
TOP_DIRS = {'skills', 'phd_hub', 'web', 'scripts', 'tests', 'docs', '.github'}
PATTERNS = {
    'OpenAI-style secret': r'\bsk-(?:proj-)?[A-Za-z0-9_-]{24,}',
    'GitHub credential': r'\b(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,})',
    'Google API credential': r'\bAIza[A-Za-z0-9_-]{30,}',
    'Private key': r'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----',
    'Personal absolute home path': r'(?i)(?:[A-Z]:[/\\]Users[/\\][^/\\\s]+|/(?:Users|home)/[A-Za-z0-9_.-]+/)',
}
BLOCKED_SUFFIXES = {'.key', '.pem', '.sqlite', '.db', '.xlsx', '.zip', '.raw', '.jsonl'}


def candidates(root=ROOT):
    result = subprocess.run(['git', 'ls-files', '--cached', '--others', '--exclude-standard', '-z'], cwd=root, capture_output=True, check=True)
    return sorted(set(p for p in result.stdout.decode().split('\0') if p))


def inspect(root, files):
    findings = []
    for relative in files:
        path = root / relative
        parts = Path(relative).parts
        if (len(parts) == 1 and relative not in TOP_FILES) or (len(parts) > 1 and parts[0] not in TOP_DIRS):
            findings.append({'file': relative, 'reason': 'File outside the public release allowlist'})
        if path.is_symlink() or path.suffix.lower() in BLOCKED_SUFFIXES or '.env' == path.name:
            findings.append({'file': relative, 'reason': 'Private/runtime artifact or symlink'})
            continue
        try:
            content = path.read_text(encoding='utf-8')
        except (UnicodeError, OSError):
            findings.append({'file': relative, 'reason': 'Unreviewed binary or unreadable artifact'})
            continue
        # Scanner implementation includes the regex examples it must detect.
        if relative == 'scripts/check_release.py':
            continue
        for label, pattern in PATTERNS.items():
            match = re.search(pattern, content)
            if match:
                findings.append({'file': relative, 'line': content.count('\n', 0, match.start()) + 1, 'reason': label})
    return findings


def check(root=ROOT):
    files = candidates(root)
    findings = inspect(root, files)
    if not files:
        raise ValueError('No release files found; use a Git checkout')
    if findings:
        print(json.dumps({'safe_to_package': False, 'findings': findings}, indent=2))
        raise ValueError('Resolve the reported release findings before packaging')
    return files


if __name__ == '__main__':
    try:
        files = check()
        print(json.dumps({'safe_to_package': True, 'files_checked': len(files), 'scope': 'allowlisted text files and recognizable secret/private-path patterns; manual review still required'}, indent=2))
    except (ValueError, subprocess.CalledProcessError) as error:
        raise SystemExit(str(error))
