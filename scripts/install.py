"""Install both PhD Compass skills without overwriting an existing skill."""
import argparse
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NAMES = ('phd-compass-setup', 'phd-supervisor-research')


def install(destination, dry_run=False):
    destination = Path(destination).expanduser().resolve()
    pairs = [(ROOT / 'skills' / name, destination / name) for name in NAMES]
    for source, target in pairs:
        if not (source / 'SKILL.md').is_file():
            raise ValueError(f'Missing bundled skill: {source.name}')
        if target.exists():
            raise ValueError(f'Existing skill must be reviewed before update: {target}')
        if any(path.is_symlink() for path in source.rglob('*')):
            raise ValueError('Skill source contains an unsupported symlink')
    if not dry_run:
        destination.mkdir(parents=True, exist_ok=True)
        for source, target in pairs:
            shutil.copytree(source, target, ignore=shutil.ignore_patterns('__pycache__', '*.pyc', 'tests'))
    return {'dry_run': dry_run, 'skills': [str(target) for _, target in pairs], 'existing_skills_overwritten': False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument('--host', choices=('codex', 'claude'))
    group.add_argument('--skill-dir', type=Path)
    parser.add_argument('--dry-run', action='store_true')
    args = parser.parse_args()
    destination = args.skill_dir or Path.home() / ('.agents/skills' if args.host == 'codex' else '.claude/skills')
    print(json.dumps(install(destination, args.dry_run), indent=2))


if __name__ == '__main__':
    try:
        main()
    except (ValueError, OSError) as error:
        raise SystemExit(str(error))
