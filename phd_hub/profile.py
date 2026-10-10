"""Use the same calibration implementation as a standalone installed skill."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'skills/phd-supervisor-research/scripts'))
from calibration import LOCK, TEXT_FIELDS, LIST_FIELDS, home, stamp, atomic_json, blank, load, validate, objective, save
