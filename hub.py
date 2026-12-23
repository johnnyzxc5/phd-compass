#!/usr/bin/env python3
"""Run python hub.py --help. No API key is required for local operation."""
import argparse
import importlib
import json
import sys
from pathlib import Path
from phd_hub import profile, store

ROOT = Path(__file__).resolve().parent
SCRIPTS = ROOT / 'skills/phd-supervisor-research/scripts'


def controller():
    sys.path.insert(0, str(SCRIPTS))
    return importlib.import_module('research')


def main():
    parser = argparse.ArgumentParser(description='PhD Compass local application and agent tools')
    commands = parser.add_subparsers(dest='command', required=True)
    commands.add_parser('init', help='Create the private workspace without creating a calibrated profile')
    p = commands.add_parser('serve', help='Open the local calibration and professor explorer')
    p.add_argument('--port', type=int, default=5173)
    p.add_argument('--no-browser', action='store_true')
    p = commands.add_parser('calibrate', help='Export questions or save an explicit reviewed profile')
    p.add_argument('--template', action='store_true')
    p.add_argument('--file', type=Path)
    p = commands.add_parser('add-lead', help='Add an unverified discovery lead from JSON')
    p.add_argument('--file', type=Path, required=True)
    p = commands.add_parser('import-run', help='Validate and import a completed research run')
    p.add_argument('--run', type=Path, required=True)
    p.add_argument('--lead-id', required=True)
    p = commands.add_parser('export', help='Export a private profile/portfolio JSON; keep exports private')
    p.add_argument('--out', type=Path, required=True)
    for name in ('research', 'literature', 'preferences', 'qualify'):
        p = commands.add_parser(name, add_help=False, help='Pass arguments to the bundled tool')
        p.add_argument('args', nargs=argparse.REMAINDER)
    modules = {'research': 'research', 'literature': 'literature', 'preferences': 'preference_calibration', 'qualify': 'lead_qualification'}
    if len(sys.argv) > 1 and sys.argv[1] in modules:
        # Hand over before parsing: argparse.REMAINDER rejects a leading option such as --help.
        module = modules[sys.argv[1]]
        sys.path.insert(0, str(SCRIPTS))
        sys.argv = [module] + sys.argv[2:]
        importlib.import_module(module).main()
        return
    args = parser.parse_args()
    if args.command == 'init':
        profile.home().mkdir(parents=True, exist_ok=True)
        output = {'workspace': str(profile.home()), 'calibration_required': not profile.load()['confirmed']}
    elif args.command == 'serve':
        from phd_hub.server import serve
        serve(args.port, not args.no_browser)
        return
    elif args.command == 'calibrate':
        if args.template == bool(args.file):
            parser.error('Choose --template or --file')
        output = profile.blank() if args.template else profile.save(json.loads(args.file.read_text(encoding='utf-8-sig')))
    elif args.command == 'add-lead':
        output = store.add_lead(json.loads(args.file.read_text(encoding='utf-8-sig')))
    elif args.command == 'import-run':
        output = store.import_run(args.run, args.lead_id, controller())
    else:
        profile.atomic_json(args.out, dict(profile=profile.load(), portfolio=store.read(), exported_at=profile.stamp()))
        output = {'export': str(args.out.resolve()), 'evidence_included': False}
    print(json.dumps(output, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    try:
        main()
    except (ValueError, OSError, KeyError, json.JSONDecodeError) as error:
        print(str(error), file=sys.stderr)
        sys.exit(1)
