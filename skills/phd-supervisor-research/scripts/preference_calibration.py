"""Offline personal-preference sidecars. Never acquire, score or change research.

Validation establishes structure, frozen inputs and pointers, NOT semantic truth.
The host model interprets the research question; this helper has no classifier.
"""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path
import research as r
from profile_paths import profile_file

ROOT = Path(__file__).resolve().parents[1]
PROFILE = profile_file('preference-calibration.json')
CONTRACT = 'phd-preferences/2.0.0'
SCIENCE = {'METHOD', 'PLATFORM', 'TRAJECTORY', 'FIT', 'RELEVANCE'}
RESULT_FIELDS = {'contract', 'packet_hash', 'run_id', 'assessment_kind',
                 'preference_alignment', 'argument_scope', 'pattern_ids',
                 'basis_claim_ids', 'reason', 'transfer_leverage',
                 'learning_growth', 'uncertainties'}


def check(ok, message):
    if not ok: raise ValueError(message)


def sha(data): return hashlib.sha256(data).hexdigest()
def read(path): return json.loads(Path(path).read_text(encoding='utf-8-sig'))
def encoded(obj): return json.dumps(obj, ensure_ascii=False, indent=2).encode('utf-8')
def write_new(path, data):
    path = Path(path); path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as f: f.write(data)


def validate_profile(profile):
    check(profile['contract'] == CONTRACT, 'Unknown preference contract')
    examples = profile['examples']; ids = [e['id'] for e in examples]
    check(len(ids) == len(set(ids)), 'Duplicate calibration example')
    groups = profile['human_ordering']
    ordered = [eid for group in groups for eid in group['example_ids']]
    positives = [e['id'] for e in examples if e['calibration_status'] == 'POSITIVE']
    ranked = [e['id'] for e in examples if e['calibration_status'] == 'POSITIVE' and e['user_preference']['tier'] is not None]
    check(len(ordered) == len(set(ordered)) and set(ordered) == set(ranked), 'Ordering must contain ranked positive examples once, retaining ties; unranked feedback stays unranked')
    by_id = {e['id']: e for e in examples}
    check(all(by_id[eid]['user_preference']['tier'] == group['tier'] for group in groups for eid in group['example_ids']), 'Human tier disagrees with its ordered group')
    for e in examples:
        check(e['user_preference']['authority'] == 'USER_PROVIDED', 'Preference is human testimony, not a source fact')
        if e['calibration_status'] == 'EXCLUDED':
            check(e['calibration_signal'] == 'ZERO_SIGNAL' and e['user_preference']['tier'] is None
                  and not e['source_verified']['features'] and not e['model_derived'], 'Excluded example must contribute no positive or negative signal')
        else:
            check(e['calibration_status'] in ('POSITIVE', 'MODERATE', 'NEGATIVE', 'CONTRAST'), 'Unknown human reaction')
            authority = e['source_verified']['authority']
            if authority == 'USER_DESCRIPTION_NOT_VERIFIED':
                check(not e['source_verified']['raw_sha256'] and not e['source_verified']['features'], 'Unverified human descriptions cannot contain verified characteristics')
            else:
                check(authority == 'OFFICIAL_POSTING_CHARACTERISTICS' and e['source_verified']['raw_sha256'] and e['source_verified']['features'], 'Verified anchor needs captured source characteristics')
    pattern_ids = [p['id'] for p in profile['patterns']]
    check(len(pattern_ids) == len(set(pattern_ids)), 'Duplicate preference pattern')
    for p in profile['patterns']:
        check(p['authority'] == 'MODEL_DERIVED_GENERALIZATION' and set(p['example_ids']) <= {e['id'] for e in examples if e['calibration_status'] != 'EXCLUDED'}, 'Generalization cannot use excluded examples')
    return profile


def freeze(batch):
    batch = Path(batch).resolve()
    check(not batch.exists(), 'Use a fresh preference batch; never overwrite a snapshot')
    check(not any((parent/'run.json').is_file() for parent in batch.parents), 'Preference batch must be separate from research bundles')
    source_raw = PROFILE.read_bytes(); raw = encoded(validate_profile(json.loads(source_raw)))
    broad = (profile_file('scientific-objective.md')).read_bytes()
    batch.mkdir(parents=True)
    write_new(batch/'profile.json', raw); write_new(batch/'broad-profile.md', broad)
    write_new(batch/'manifest.json', encoded(dict(contract='phd-preference-batch/1', created_at=r.now(),
        profile_contract=CONTRACT, profile_sha256=sha(raw), broad_profile_sha256=sha(broad),
        source_profile=str(PROFILE), source_profile_sha256=sha(source_raw), semantics='PERSONAL_INTERPRETATION_NOT_RESEARCH_EVIDENCE',
        external_calls=0, validation_scope='STRUCTURE_AND_POINTERS_ONLY')))
    write_new(batch/'results.jsonl', b''); write_new(batch/'calls.jsonl', b'')
    return snapshot(batch)


def snapshot(batch):
    batch = Path(batch); m = read(batch/'manifest.json')
    check(m['contract'] == 'phd-preference-batch/1', 'Not a preference batch')
    raw = (batch/'profile.json').read_bytes(); broad = (batch/'broad-profile.md').read_bytes()
    check(sha(raw) == m['profile_sha256'] and sha(broad) == m['broad_profile_sha256'], 'Preference snapshot hash mismatch')
    return m, validate_profile(json.loads(raw)), broad.decode('utf-8')


def bundle_digest(folder):
    folder = Path(folder)
    rows = [(p.relative_to(folder).as_posix(), sha(p.read_bytes())) for p in sorted(folder.rglob('*')) if p.is_file()]
    return sha(r.canonical(rows))


def compact_profile(profile):
    compact = dict(contract=profile['contract'], profile_id=profile['profile_id'],
        human_ordering=profile['human_ordering'], patterns=profile['patterns'], safeguards=profile['safeguards'],
        anchors=[dict(id=e['id'], title=e['title'], calibration_status=e['calibration_status'],
            human_preference=e['user_preference'],
            advertised_characteristics=[f['characteristic'] for f in e['source_verified']['features']],
            interpretive_caveat=e['model_derived']['caveat'] if e['model_derived'] else None) for e in profile['examples']])
    # Keep prior frozen packet projection identical when no interview layer exists.
    if 'human_priorities' in profile:
        compact['human_priorities'] = profile['human_priorities']
    return compact


def packet(batch, folder):
    batch = Path(batch).resolve(); folder = Path(folder).resolve()
    check(not batch.is_relative_to(folder) and not folder.is_relative_to(batch), 'Preference batch must be separate from research bundles')
    m, profile, broad = snapshot(batch)
    run = read(folder/'run.json'); r.validate(run, folder)
    check(r.source_hardened(run) and r.semantic_hardened(run), 'Use authenticated, semantically reviewed inputs; legacy summaries are leads only')
    check(run['decision'] is not None, 'Complete ordinary research before personal preference interpretation')
    primary = run['subjects'][0]
    science = [c for c in run['claims'] if c['subject_id'] == primary['id'] and c['claim_type'] in SCIENCE]
    supported = [c for c in science if c['status'] == 'SUPPORTED' and c['review']]
    data = dict(contract=CONTRACT, stage='personal-preference', run_id=run['run_id'],
        input_bundle=dict(path=str(folder), contract=run['contract'], sha256=bundle_digest(folder)),
        profile_sha256=m['profile_sha256'], broad_profile_sha256=m['broad_profile_sha256'],
        subject=primary, profile_reference=str(batch/'profile.json'), calibration_context=compact_profile(profile), broad_scientific_profile=broad,
        scientific_context={k: run['decision'].get(k) for k in ('scientific_relevance', 'scientific_disposition', 'routes')},
        reviewed_scientific_claims=[{k: c[k] for k in ('id', 'claim_type', 'kind', 'proposition', 'status', 'time_scope', 'premise_ids')} for c in supported],
        unresolved_scientific_claims=[{k: c[k] for k in ('id', 'proposition', 'status')} for c in science if c not in supported],
        instructions='Interpret personal appeal from the research question and methodology, not keywords, prestige, old rankings or vacancy. Use only reviewed_scientific_claims for factual premises. Do not import project-anchor facts into this person. Explain leverage and learning growth separately; neither must be maximal. VERY_HIGH/HIGH need an argued methodological connection, not transfer-only familiarity. Missing evidence means UNRESOLVED or explicit conditional uncertainty, not rejection. Preserve science, routes and contact decisions unchanged. No network. This is a MODEL_DERIVED_PREFERENCE proposal, not a semantic certification or SUPPORTED claim.')
    data['packet_hash'] = sha(r.canonical(data))
    return data


def validate_packet(data):
    check(data['contract'] == CONTRACT and data['stage'] == 'personal-preference', 'Not a preference packet')
    unsigned = {k: v for k, v in data.items() if k != 'packet_hash'}
    check(sha(r.canonical(unsigned)) == data['packet_hash'], 'Preference packet changed')
    raw = Path(data['profile_reference']).read_bytes()
    check(sha(raw) == data['profile_sha256'], 'Packet profile differs from frozen bytes')
    profile = validate_profile(json.loads(raw))
    check(data['calibration_context'] == compact_profile(profile), 'Compact calibration differs from its frozen profile')
    check(sha(data['broad_scientific_profile'].encode('utf-8')) == data['broad_profile_sha256'], 'Packet broad profile changed')
    folder = Path(data['input_bundle']['path'])
    check(bundle_digest(folder) == data['input_bundle']['sha256'], 'Input research bundle changed')
    r.validate(read(folder/'run.json'), folder)


def validate_result(data, result):
    validate_packet(data)
    check(set(result) == RESULT_FIELDS, 'Preference response has missing/forbidden fields; no scientific verdict, route, action or score may be written')
    check(result['contract'] == CONTRACT and result['packet_hash'] == data['packet_hash'] and result['run_id'] == data['run_id'], 'Response/input mismatch')
    check(result['assessment_kind'] == 'MODEL_DERIVED_PREFERENCE', 'Preference interpretation is not observed fact or research evidence')
    alignment = result['preference_alignment']
    check(alignment in ('VERY_HIGH', 'HIGH', 'MODERATE', 'LOW', 'UNRESOLVED'), 'Invalid qualitative preference')
    scope = result['argument_scope']
    check(scope in ('METHODOLOGICAL_CONNECTION', 'KEYWORD_ONLY', 'TRANSFER_ONLY', 'INSUFFICIENT_INFORMATION'), 'Invalid argument scope')
    check(alignment not in ('VERY_HIGH', 'HIGH') or scope == 'METHODOLOGICAL_CONNECTION', 'Keywords or familiar transfer alone cannot justify high preference')
    patterns = result['pattern_ids']; ids = result['basis_claim_ids']
    check(isinstance(patterns, list) and len(patterns) == len(set(patterns)) and set(patterns) <= {p['id'] for p in data['calibration_context']['patterns']}, 'Unknown/duplicate preference pattern')
    basis = {c['id'] for c in data['reviewed_scientific_claims']}
    check(isinstance(ids, list) and len(ids) == len(set(ids)) and set(ids) <= basis, 'Factual preference premises need reviewed subject-scoped science; no invented/administrative claim IDs')
    check(alignment == 'UNRESOLVED' or bool(ids), 'Resolved personal interpretation needs scientific basis')
    check(alignment not in ('VERY_HIGH', 'HIGH') or bool(patterns), 'High preference needs an explained methodological pattern')
    for name, cap in [('reason', 650), ('transfer_leverage', 300), ('learning_growth', 300)]:
        check(isinstance(result[name], str) and 1 <= len(result[name]) <= cap, 'Use compact reasoning: '+name)
    check(isinstance(result['uncertainties'], list) and len(result['uncertainties']) <= 4
          and all(isinstance(s, str) and 1 <= len(s) <= 300 for s in result['uncertainties']), 'Use bounded explicit uncertainty')
    if not basis: check(alignment == 'UNRESOLVED', 'No reviewed scientific evidence means unresolved, not low preference')
    if alignment in ('VERY_HIGH', 'HIGH') and data['scientific_context'].get('scientific_relevance') in ('PLAUSIBLE_RELEVANCE', 'UNRESOLVED'):
        check(bool(result['uncertainties']), 'High personal interest with unresolved science must retain conditional uncertainty')
    return dict(valid=True, validation_scope='STRUCTURE_AND_POINTERS_ONLY',
                scientific_claim_authority=False, semantic_truth_proven=False)


def record(batch, data, result):
    batch = Path(batch); m, _, _ = snapshot(batch)
    check(data['profile_sha256'] == m['profile_sha256'] and data['broad_profile_sha256'] == m['broad_profile_sha256'], 'Packet belongs to a different preference snapshot')
    valid = validate_result(data, result)
    rows = [json.loads(line) for line in (batch/'results.jsonl').read_text(encoding='utf-8').splitlines()]
    check(not any(row['result']['run_id'] == result['run_id'] for row in rows), 'Already assessed in this batch; use a new batch for reconsideration')
    entry = dict(recorded_at=r.now(), result=result, input_bundle=data['input_bundle'],
                 profile_sha256=data['profile_sha256'], validation=valid)
    with (batch/'results.jsonl').open('a', encoding='utf-8') as f: f.write(json.dumps(entry, ensure_ascii=False)+'\n')
    with (batch/'calls.jsonl').open('a', encoding='utf-8') as f:
        f.write(json.dumps(dict(recorded_at=r.now(), run_id=result['run_id'], packet_hash=data['packet_hash'], raw_response=result, external_calls=0))+'\n')
    return entry


def main():
    cli = argparse.ArgumentParser(description=__doc__); sub = cli.add_subparsers(dest='operation', required=True)
    sub.add_parser('check-profile')
    p = sub.add_parser('freeze'); p.add_argument('--batch', required=True)
    p = sub.add_parser('packet'); p.add_argument('--batch', required=True); p.add_argument('--run', required=True)
    p = sub.add_parser('validate'); p.add_argument('--packet', required=True); p.add_argument('--file', required=True)
    p = sub.add_parser('record'); p.add_argument('--batch', required=True); p.add_argument('--packet', required=True); p.add_argument('--file', required=True)
    args = cli.parse_args()
    try:
        if args.operation == 'check-profile': out = validate_profile(read(PROFILE))
        elif args.operation == 'freeze': out = freeze(args.batch)[0]
        elif args.operation == 'packet': out = packet(args.batch, args.run)
        elif args.operation == 'validate': out = validate_result(read(args.packet), read(args.file))
        else: out = record(args.batch, read(args.packet), read(args.file))
        print(json.dumps(out, ensure_ascii=False, indent=2))
    except (ValueError, KeyError, OSError, TypeError) as exc: cli.exit(1, str(exc)+'\n')


if __name__ == '__main__': main()
