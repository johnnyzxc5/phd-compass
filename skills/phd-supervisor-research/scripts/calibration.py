"""Explicit user calibration, versioned locally. No model inference or network."""
import copy
import json
import os
import re
import threading
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path

LOCK = threading.RLock()
TEXT_FIELDS = ('display_name', 'language', 'research_question', 'background', 'contributions',
               'learning_goals', 'methods', 'domains', 'avoid_topics', 'preferred_regions',
               'funding', 'timeline', 'work_style', 'other_constraints')
LIST_FIELDS = ('excluded_country_codes', 'restricted_region_country_codes', 'allowed_region_institutions')


def home():
    return Path(os.environ.get('PHD_COMPASS_HOME', str(Path.home() / '.phd-compass'))).expanduser().resolve()


def stamp():
    return datetime.now(timezone.utc).isoformat(timespec='microseconds')


def atomic_json(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(path.suffix + '.tmp')
    temp.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    temp.replace(path)


def blank():
    return dict(contract='phd-compass-profile/1', confirmed=False, profile_version=0,
                **{k: ('en' if k == 'language' else '') for k in TEXT_FIELDS},
                **{k: [] for k in LIST_FIELDS}, anchors=[], budgets={'A': 12, 'B': 8, 'C': 12})


def load():
    path = home() / 'profile/profile.json'
    return json.loads(path.read_text(encoding='utf-8')) if path.is_file() else blank()


def validate(value):
    if not isinstance(value, dict):
        raise ValueError('Profile must be a JSON object')
    allowed = set(blank()) | {'updated_at', 'authority'}
    if set(value) - allowed:
        raise ValueError('Unknown profile fields: ' + ', '.join(sorted(set(value) - allowed)))
    out = blank()
    for field in TEXT_FIELDS:
        text = value.get(field, out[field])
        if not isinstance(text, str) or len(text) > 10000:
            raise ValueError(f'{field} must be text, at most 10000 characters')
        out[field] = text.strip()
    if out['language'] not in ('en', 'es'):
        raise ValueError('Supported interface languages: en, es')
    for field in LIST_FIELDS:
        values = value.get(field, [])
        if not isinstance(values, list) or len(values) > 250 or any(not isinstance(v, str) or not v.strip() or len(v) > 200 for v in values):
            raise ValueError(f'{field} must be a list of nonempty strings')
        out[field] = list(dict.fromkeys(v.strip().upper() if field.endswith('country_codes') else v.strip() for v in values))
        if field.endswith('country_codes') and any(not re.fullmatch('[A-Z]{2}', v) or v == 'ZZ' for v in out[field]):
            raise ValueError('Country restrictions use two-letter ISO country codes; unknown country stays unknown')
    if set(out['excluded_country_codes']) & set(out['restricted_region_country_codes']):
        raise ValueError('A country cannot be both excluded and institution-restricted')
    budgets = value.get('budgets', out['budgets'])
    if not isinstance(budgets, dict) or set(budgets) != {'A', 'B', 'C'} or any(type(v) is not int or not 1 <= v <= 60 for v in budgets.values()):
        raise ValueError('A/B/C budgets must be integers from 1 to 60')
    out['budgets'] = budgets.copy()
    anchors = value.get('anchors', [])
    if not isinstance(anchors, list) or len(anchors) > 30:
        raise ValueError('Use at most 30 calibration examples')
    for anchor in anchors:
        if not isinstance(anchor, dict) or set(anchor) != {'title', 'reaction', 'reason'}:
            raise ValueError('Each example needs title, reaction and reason')
        if anchor['reaction'] not in ('POSITIVE', 'MODERATE', 'NEGATIVE', 'CONTRAST'):
            raise ValueError('Unknown example reaction')
        if any(not isinstance(anchor[k], str) or not anchor[k].strip() or len(anchor[k]) > 4000 for k in ('title', 'reason')):
            raise ValueError('Describe each example and why it appeals or does not appeal')
        out['anchors'].append(copy.deepcopy(anchor))
    if type(value.get('confirmed', False)) is not bool:
        raise ValueError('confirmed must be a boolean')
    out['confirmed'] = value.get('confirmed', False)
    if out['confirmed'] and (not out['research_question'] or not out['background'] or not out['learning_goals']):
        raise ValueError('A confirmed profile needs a research question, background and learning goals')
    return out


def objective(profile):
    titles = {'research_question': 'Research direction / open question', 'background': 'Existing preparation',
              'contributions': 'Contribution and evidence', 'learning_goals': 'Desired learning',
              'methods': 'Methods of interest', 'domains': 'Domains and applications',
              'avoid_topics': 'Topics to avoid and why', 'work_style': 'Training and work preferences'}
    lines = ['# Candidate scientific objective', '', 'Authority: USER_PROVIDED. These are preferences and self-reported preparation, not verified scientific claims.', '']
    for key, title in titles.items():
        lines.extend(['## ' + title, profile[key] or 'Not specified; ask only when decision-relevant.', ''])
    lines.extend(['## Human examples', 'Examples describe taste. Verify any project characteristics separately before using them as evidence.'])
    for anchor in profile['anchors']:
        lines.append(f"- {anchor['reaction']}: {anchor['title']} — {anchor['reason']}")
    lines.extend(['', '## Practical preferences (separate from science)'])
    for key in ('preferred_regions', 'funding', 'timeline', 'other_constraints'):
        lines.append(f"- {key}: {profile[key] or 'Not specified'}")
    lines.extend(['', 'No scalar fit ranking. A vacancy is not a prerequisite for scientific interest. Keep scientific relevance, supervision, opportunity/funding, geography and personal appeal independent.'])
    return '\n'.join(lines) + '\n'


@contextmanager
def update_lock():
    path = home() / 'profile/update.lock'
    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        descriptor = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    except FileExistsError:
        raise ValueError('Another calibration save is in progress. Retry after it completes; inspect an interrupted save before clearing a stale lock.')
    try:
        os.close(descriptor)
        yield
    finally:
        path.unlink(missing_ok=True)


def save(value):
    with LOCK, update_lock():
        out = validate(value)
        previous = load()
        out.update(profile_version=previous.get('profile_version', 0) + 1, updated_at=stamp(), authority='USER_PROVIDED')
        base = home() / 'profile'
        root = base / 'versions' / f"{out['profile_version']:04d}"
        while root.exists():
            out['profile_version'] += 1
            root = base / 'versions' / f"{out['profile_version']:04d}"
        # Profile is written last so a first calibration cannot be used half-written.
        root.mkdir(parents=True, exist_ok=False)
        policy = dict(source='CURRENT_USER_INSTRUCTION',
                      user_instruction='Geographic exclusions and institution exceptions explicitly confirmed in the local candidate profile. No implicit regional restriction.',
                      recorded_on=out['updated_at'][:10], override_instruction=None,
                      **{key: out[key] for key in LIST_FIELDS})
        atomic_json(root / 'current-user-constraints.json', policy)
        preferences = dict(contract='phd-preferences/2.0.0', profile_id='local-candidate',
                           profile_version=str(out['profile_version']), human_ordering=[], patterns=[],
                           human_priorities=[dict(id=key, statement=out[key], authority='USER_PROVIDED', recorded_at=out['updated_at'], caution='Personal preference, not scientific evidence.') for key in ('research_question', 'learning_goals', 'avoid_topics') if out[key]],
                           safeguards=['Human examples are unverified descriptions of taste.', 'Model interpretations do not become research evidence.', 'No numeric ranking or prestige gate.'], examples=[])
        for i, anchor in enumerate(out['anchors'], 1):
            preferences['examples'].append(dict(id=f'H{i:03d}', title=anchor['title'], calibration_status=anchor['reaction'],
                user_preference=dict(authority='USER_PROVIDED', tier=None, rationale=anchor['reason']),
                source_verified=dict(authority='USER_DESCRIPTION_NOT_VERIFIED', raw_sha256=None, features=[]), model_derived=None))
        atomic_json(root / 'preference-calibration.json', preferences)
        (root / 'scientific-objective.md').write_text(objective(out), encoding='utf-8')
        atomic_json(root / 'profile.json', out)
        atomic_json(base / 'profile.json', out)
        return out


def main():
    import argparse
    import sys
    parser = argparse.ArgumentParser(description='PhD Compass calibration: save only explicit, user-reviewed preferences')
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument('--template', action='store_true')
    group.add_argument('--file', type=Path)
    group.add_argument('--show', action='store_true')
    args = parser.parse_args()
    try:
        value = blank() if args.template else load() if args.show else save(json.loads(args.file.read_text(encoding='utf-8-sig')))
        print(json.dumps(value, ensure_ascii=False, indent=2))
    except (ValueError, OSError) as error:
        print(str(error), file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()
