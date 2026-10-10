"""Offline spending gate for JSON discovery cards; never scientific verification."""
import argparse
import hashlib
import json
from pathlib import Path
from calibration import atomic_json, stamp
from profile_paths import profile_file


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=False).encode()).hexdigest()


def load(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def snapshot(batch):
    data = load(Path(batch) / 'snapshot.json')
    packet_hash = data.pop('packet_hash')
    if digest(data) != packet_hash:
        raise ValueError('Qualification snapshot changed')
    data['packet_hash'] = packet_hash
    return data


def prepare(args):
    batch = Path(args.batch).resolve()
    if batch.exists():
        raise ValueError('Use a new qualification directory')
    cards = [json.loads(line) for line in args.input.read_text(encoding='utf-8-sig').splitlines() if line.strip()]
    if not 1 <= len(cards) <= 100:
        raise ValueError('A qualification batch supports 1 to 100 discovery cards')
    keys = {'lead_id', 'name', 'institution_hint', 'scientific_note', 'user_notes', 'source_urls'}
    seen = set()
    for card in cards:
        if not isinstance(card, dict) or set(card) != keys or any(not isinstance(card[k], str) for k in keys - {'source_urls'}) or not card['lead_id'] or card['lead_id'] in seen:
            raise ValueError('Malformed or duplicate discovery card; see qualification reference')
        if not isinstance(card['source_urls'], list) or any(not isinstance(url, str) for url in card['source_urls']):
            raise ValueError('Source URLs must be a list of unverified pointers')
        seen.add(card['lead_id'])
    data = dict(contract='phd-compass-qualification/1', created_at=stamp(), request=args.request, cards=cards,
        scientific_objective=profile_file('scientific-objective.md').read_text(encoding='utf-8'),
        instructions='ZERO NETWORK. Use these unverified card fields only. Return VERIFY_IN_B, PARK_LEAD, REFERENCE_LEAD or IDENTITY_HOLD. Explain why spending fresh research effort is useful; do not assert fit, supervision, current affiliation or acceptance. Each reason lists exact basis_fields. Names and prestige are identity context, never scientific justification. No qualification result is evidence or a contact decision.')
    data['packet_hash'] = digest(data)
    batch.mkdir(parents=True)
    atomic_json(batch / 'snapshot.json', data)
    return data


def commit(args):
    data = snapshot(args.batch)
    result = load(args.file)
    if set(result) != {'packet_hash', 'results'} or result['packet_hash'] != data['packet_hash']:
        raise ValueError('Qualification response must bind the frozen packet')
    cards = {row['lead_id']: row for row in data['cards']}
    seen = set()
    allowed = {'scientific_note', 'user_notes', 'source_urls'}
    if not isinstance(result['results'], list) or len(result['results']) != len(cards):
        raise ValueError('Respond once for every card')
    for row in result['results']:
        if not isinstance(row, dict) or set(row) != {'lead_id', 'state', 'reason', 'basis_fields'} or row['lead_id'] not in cards or row['lead_id'] in seen:
            raise ValueError('Malformed or duplicate qualification result')
        if row['state'] not in ('VERIFY_IN_B', 'PARK_LEAD', 'REFERENCE_LEAD', 'IDENTITY_HOLD') or not isinstance(row['reason'], str) or not row['reason'].strip():
            raise ValueError('State and explicit reason required')
        basis = row['basis_fields']
        if not isinstance(basis, list) or not basis or any(field not in allowed or not cards[row['lead_id']][field] for field in basis):
            raise ValueError('Reason needs nonempty scientific-note, user-note or source-pointer fields; identity/prestige alone is insufficient')
        seen.add(row['lead_id'])
    target = Path(args.batch) / 'results.json'
    if target.exists():
        raise ValueError('Qualification results already committed')
    atomic_json(target, dict(**result, authority='MODEL_DERIVED_SPENDING_PROPOSAL', semantic_truth_certified=False))
    return {'valid': True, 'results': len(seen), 'research_evidence': False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    p = commands.add_parser('prepare')
    p.add_argument('--batch', required=True, type=Path)
    p.add_argument('--input', required=True, type=Path)
    p.add_argument('--request', required=True)
    p = commands.add_parser('packet'); p.add_argument('--batch', required=True, type=Path)
    p = commands.add_parser('commit'); p.add_argument('--batch', required=True, type=Path); p.add_argument('--file', required=True, type=Path)
    args = parser.parse_args()
    output = prepare(args) if args.command == 'prepare' else commit(args) if args.command == 'commit' else snapshot(args.batch)
    print(json.dumps(output, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    try:
        main()
    except (ValueError, OSError) as error:
        raise SystemExit(str(error))
