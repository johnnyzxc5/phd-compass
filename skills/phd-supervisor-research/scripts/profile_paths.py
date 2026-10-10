"""Shared path contract for a cloned repository or a standalone installed skill."""
import json
import os
from pathlib import Path

ACTIVE_ROOT = None


def hub_home():
    return Path(os.environ.get('PHD_COMPASS_HOME', str(Path.home() / '.phd-compass'))).expanduser().resolve()


def profile_file(name):
    global ACTIVE_ROOT
    if ACTIVE_ROOT is None:
        marker = hub_home() / 'profile/profile.json'
        if not marker.is_file():
            raise ValueError('Calibration is required. Run PhD Compass setup or complete the browser interview and confirm your profile.')
        profile = json.loads(marker.read_text(encoding='utf-8'))
        if not profile.get('confirmed'):
            raise ValueError('Confirm your calibration before research.')
        ACTIVE_ROOT = marker.parent / 'versions' / f"{profile['profile_version']:04d}"
    root = ACTIVE_ROOT
    result = root / name
    if not result.is_file():
        raise ValueError(f'Profile resource missing: {name}. Re-save your confirmed calibration.')
    return result


def configured_budget(mode):
    profile = json.loads(profile_file('profile.json').read_text(encoding='utf-8'))
    return profile.get('budgets', {'A': 12, 'B': 8, 'C': 12})[mode]
