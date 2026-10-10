"""Local discovery/curation and immutable validated research imports."""
import hashlib
import json
import re
import shutil
import uuid
from pathlib import Path
from urllib.parse import urlsplit
from .profile import LOCK, atomic_json, home, stamp


def read():
    path = home() / 'portfolio.json'
    return json.loads(path.read_text(encoding='utf-8')) if path.is_file() else {'contract': 'phd-compass-portfolio/1', 'leads': [], 'runs': []}


def write(value):
    path = home() / 'portfolio.json'
    if path.is_file():
        atomic_json(home() / ('backups/portfolio-' + stamp().replace(':', '-') + '.json'), read())
    atomic_json(path, value)


def text(value, limit=10000):
    if not isinstance(value, str) or len(value) > limit:
        raise ValueError('Expected text within the field length limit')
    return value.strip()


def add_lead(value):
    with LOCK:
        if not isinstance(value, dict) or set(value) - {'name', 'institution', 'country', 'scientific_note', 'source_url'}:
            raise ValueError('Unexpected lead fields')
        lead = {key: text(value.get(key, ''), 1000 if key != 'scientific_note' else 10000) for key in ('name', 'institution', 'country', 'scientific_note', 'source_url')}
        if not lead['name']:
            raise ValueError('A lead needs a name or group label')
        url = urlsplit(lead['source_url'])
        if lead['source_url'] and (url.scheme not in ('http', 'https') or not url.netloc or url.username or url.password):
            raise ValueError('Source link must be HTTP(S) without credentials')
        lead.update(id=str(uuid.uuid4()), created_at=stamp(), kind='DISCOVERY_LEAD', favorite=False, archived=False, notes='', run_ids=[])
        data = read()
        data['leads'].append(lead)
        write(data)
        return lead


def curate(identifier, value):
    with LOCK:
        if not isinstance(value, dict) or not value or set(value) - {'favorite', 'archived', 'notes'}:
            raise ValueError('Only favorite, archived and notes are curation fields')
        data = read()
        lead = next((row for row in data['leads'] if row['id'] == identifier), None)
        if lead is None:
            raise ValueError('Unknown lead')
        for key, val in value.items():
            if key == 'notes':
                lead[key] = text(val)
            elif type(val) is bool:
                lead[key] = val
            else:
                raise ValueError('Curation flags must be booleans')
        write(data)
        return lead


def bundle_hash(folder):
    files = []
    for path in sorted(folder.rglob('*')):
        if path.is_symlink():
            raise ValueError('Research imports cannot contain symlinks')
        if path.is_file():
            files.append((path.relative_to(folder).as_posix(), hashlib.sha256(path.read_bytes()).hexdigest()))
    return hashlib.sha256(json.dumps(files, separators=(',', ':')).encode()).hexdigest()


def import_run(folder, lead_id, controller):
    with LOCK:
        folder = Path(folder).resolve(strict=True)
        run = controller.read_json(folder / 'run.json')
        if run['contract'] != controller.SUPERVISOR_CONTRACT or not run['decision']:
            raise ValueError('Import requires a completed public-contract research assessment')
        controller.validate(run, folder)
        identifier = run['run_id']
        if not re.fullmatch(r'[a-f0-9-]{36}', identifier):
            raise ValueError('Unexpected run ID')
        data = read()
        lead = next((row for row in data['leads'] if row['id'] == lead_id), None)
        if not lead:
            raise ValueError('Select an existing lead explicitly; names do not establish identity')
        fingerprint = bundle_hash(folder)
        existing = next((row for row in data['runs'] if row['id'] == identifier), None)
        if existing:
            if existing['sha256'] != fingerprint or existing['lead_id'] != lead_id:
                raise ValueError('Run ID already imported with different bytes or identity')
            return existing
        destination = home() / 'imports' / identifier
        if destination.exists():
            raise ValueError('Unindexed import folder exists; inspect it before retrying')
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copytree(folder, destination)
        if bundle_hash(destination) != fingerprint:
            raise ValueError('Run changed during copy; import not registered')
        controller.validate(controller.read_json(destination / 'run.json'), destination)
        record = dict(id=identifier, lead_id=lead_id, sha256=fingerprint, imported_at=stamp(),
                      as_of=run['as_of'], subject=run['subjects'][0]['label'], decision=run['decision'])
        data['runs'].append(record)
        lead['run_ids'].append(identifier)
        write(data)
        return record


def imported_run(identifier):
    record = next((row for row in read()['runs'] if row['id'] == identifier), None)
    if not record:
        raise ValueError('Unknown imported run')
    folder = home() / 'imports' / identifier
    if bundle_hash(folder) != record['sha256']:
        raise ValueError('Imported bundle changed; do not rely on this assessment')
    return json.loads((folder / 'run.json').read_text(encoding='utf-8'))
