"""Isolate all regression tests from the caller's actual private workspace."""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
os.environ['PYTHONDONTWRITEBYTECODE'] = '1'


def main():
    with tempfile.TemporaryDirectory(prefix='phd-compass-tests-') as temporary:
        os.environ['PHD_COMPASS_HOME'] = temporary
        os.environ['PHD_RESEARCH_KEY_FILE'] = str(Path(temporary) / 'private/acquisition.key')
        from phd_hub import profile
        fixture = json.loads((ROOT / 'tests/fixtures/profile.json').read_text(encoding='utf-8'))
        fixture['confirmed'] = True
        profile.save(fixture)
        engine_tests = ROOT / 'skills/phd-supervisor-research/tests'
        sys.path.insert(0, str(engine_tests))
        loader = unittest.TestLoader()
        suite = unittest.TestSuite([loader.discover(str(engine_tests)), unittest.TestLoader().discover(str(ROOT / 'tests'), top_level_dir=str(ROOT))])
        result = unittest.TextTestRunner(verbosity=1).run(suite)
        return 0 if result.wasSuccessful() else 1


if __name__ == '__main__':
    raise SystemExit(main())
