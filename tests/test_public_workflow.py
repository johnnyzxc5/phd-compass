import copy
import json
import os
import subprocess
import sys
import tempfile
import threading
import unittest
from pathlib import Path
from unittest.mock import patch
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from phd_hub import profile, store
from phd_hub.server import Handler, ThreadingHTTPServer

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import install
import check_release


class LocalWorkspaceTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.env = patch.dict(os.environ, {'PHD_COMPASS_HOME': self.temp.name})
        self.env.start(); self.addCleanup(self.env.stop)
        self.fixture = json.loads((ROOT / 'tests/fixtures/profile.json').read_text(encoding='utf-8'))

    def confirm(self):
        self.fixture['confirmed'] = True
        return profile.save(self.fixture)

    def test_fresh_workspace_has_no_personal_data_or_silent_calibration(self):
        self.assertFalse(profile.load()['confirmed'])
        self.assertEqual(store.read()['leads'], [])
        result = subprocess.run([sys.executable, str(ROOT / 'hub.py'), 'research', 'init', '--run', str(Path(self.temp.name) / 'run'), '--subject', 'Fictional lead', '--request', 'Test setup requirement'], capture_output=True, text=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('Calibration is required', result.stderr)
        self.assertFalse((Path(self.temp.name) / 'run').exists())

    def test_documented_help_of_each_tool_works(self):
        self.confirm()
        for tool in ('research', 'literature', 'qualify', 'preferences'):
            result = subprocess.run([sys.executable, str(ROOT / 'hub.py'), tool, '--help'], capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, tool + ': ' + result.stderr)
            self.assertIn('usage:', result.stdout)

    def test_confirmation_required_fields_and_geography_are_explicit(self):
        value = profile.blank(); value['confirmed'] = True
        with self.assertRaises(ValueError):
            profile.save(value)
        saved = self.confirm()
        policy = json.loads((profile.home() / 'profile/versions/0001/current-user-constraints.json').read_text())
        self.assertEqual(policy['excluded_country_codes'], [])
        self.assertEqual(policy['restricted_region_country_codes'], [])
        self.fixture['excluded_country_codes'] = ['us']
        self.fixture['restricted_region_country_codes'] = ['US']
        with self.assertRaises(ValueError):
            profile.save(self.fixture)
        self.assertEqual(profile.load(), saved)

    def test_versions_preserve_previous_objective_and_unverified_human_examples(self):
        first = self.confirm()
        previous = profile.home() / 'profile/versions/0001/scientific-objective.md'
        old = previous.read_bytes()
        self.fixture['learning_goals'] = 'A new research training goal.'
        second = profile.save(self.fixture)
        self.assertEqual(first['profile_version'], 1)
        self.assertEqual(second['profile_version'], 2)
        self.assertEqual(previous.read_bytes(), old)
        preference = json.loads((profile.home() / 'profile/versions/0002/preference-calibration.json').read_text())
        self.assertEqual(preference['examples'][0]['source_verified']['features'], [])
        self.assertIsNone(preference['examples'][0]['source_verified']['raw_sha256'])

    def test_interrupted_revision_is_never_overwritten_and_concurrent_save_fails_cleanly(self):
        unfinished = profile.home() / 'profile/versions/0001'
        unfinished.mkdir(parents=True)
        marker = unfinished / 'scientific-objective.md'; marker.write_text('Interrupted save remains inspectable')
        current = self.confirm()
        self.assertEqual(current['profile_version'], 2)
        self.assertEqual(marker.read_text(), 'Interrupted save remains inspectable')
        lock = profile.home() / 'profile/update.lock'; lock.write_text('active operation')
        with self.assertRaises(ValueError):
            profile.save(self.fixture)
        self.assertEqual(profile.load()['profile_version'], 2)

    def test_preference_snapshot_keeps_unverified_examples_out_of_source_evidence(self):
        self.confirm()
        result = subprocess.run([sys.executable, str(ROOT / 'hub.py'), 'preferences', 'check-profile'], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)['contract'], 'phd-preferences/2.0.0')
        batch = Path(self.temp.name) / 'personal-preference-batch'
        result = subprocess.run([sys.executable, str(ROOT / 'hub.py'), 'preferences', 'freeze', '--batch', str(batch)], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        frozen = json.loads((batch / 'profile.json').read_text())
        self.assertEqual(frozen['examples'][0]['source_verified']['authority'], 'USER_DESCRIPTION_NOT_VERIFIED')
        self.assertEqual(store.read()['runs'], [])

    def test_standalone_install_can_calibrate_and_read_profile_without_clone_dependencies(self):
        destination = Path(self.temp.name) / 'agent-skills'
        install.install(destination)
        cal = destination / 'phd-supervisor-research/scripts/calibration.py'
        self.fixture['confirmed'] = True
        payload = Path(self.temp.name) / 'answers.json'; profile.atomic_json(payload, self.fixture)
        result = subprocess.run([sys.executable, str(cal), '--file', str(payload)], cwd=self.temp.name, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        script = destination / 'phd-supervisor-research/scripts/research.py'
        result = subprocess.run([sys.executable, str(script), 'init', '--run', str(Path(self.temp.name) / 'research'), '--subject', 'Fictional person', '--request', 'Synthetic fresh installation test', '--mode', 'B'], cwd=self.temp.name, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)['contract'], 'phd-research/3.0.0')

    def test_installer_collision_never_replaces_a_skill_and_dry_run_writes_nothing(self):
        target = Path(self.temp.name) / 'skills'
        install.install(target, dry_run=True)
        self.assertFalse(target.exists())
        existing = target / 'phd-supervisor-research'
        existing.mkdir(parents=True)
        marker = existing / 'SKILL.md'; marker.write_text('User-owned skill')
        with self.assertRaises(ValueError):
            install.install(target)
        self.assertEqual(marker.read_text(), 'User-owned skill')
        self.assertFalse((target / 'phd-compass-setup').exists())

    def test_curation_and_archive_are_reversible_and_cannot_change_science(self):
        lead = store.add_lead(dict(name='Fictional supervisor', scientific_note='A question worth investigating'))
        store.curate(lead['id'], dict(archived=True, favorite=True, notes='Human note'))
        store.curate(lead['id'], dict(archived=False))
        current = store.read()['leads'][0]
        self.assertFalse(current['archived'])
        self.assertTrue(current['favorite'])
        with self.assertRaises(ValueError):
            store.curate(lead['id'], {'scientific_relevance': 'RELEVANT'})
        with self.assertRaises(ValueError):
            store.add_lead(dict(name='Fictional', source_url='javascript:alert(1)'))

    def test_loopback_api_rejects_foreign_origin_and_preserves_state_after_bad_input(self):
        server = ThreadingHTTPServer(('127.0.0.1', 0), Handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True); thread.start()
        self.addCleanup(server.server_close); self.addCleanup(server.shutdown)
        base = f'http://127.0.0.1:{server.server_port}'
        def send(body, origin):
            return urlopen(Request(base + '/api/profile', data=json.dumps(body).encode(), headers={'Content-Type': 'application/json', 'Origin': origin}), timeout=5)
        with self.assertRaises(HTTPError) as failure:
            send(self.fixture, 'https://foreign.example')
        self.assertEqual(failure.exception.code, 403)
        self.assertFalse(profile.load()['confirmed'])
        self.fixture['confirmed'] = True
        with send(self.fixture, base) as response:
            self.assertEqual(response.status, 200)
        with self.assertRaises(HTTPError) as failure:
            send({'confirmed': True, 'background': 45}, base)
        self.assertEqual(failure.exception.code, 400)
        self.assertTrue(profile.load()['confirmed'])

    def test_qualification_freezes_context_and_never_produces_evidence(self):
        self.confirm()
        cards = Path(self.temp.name) / 'cards.jsonl'
        cards.write_text(json.dumps(dict(lead_id='lead-1', name='Fictional person', institution_hint='Example', scientific_note='Unverified model-experiment bridge', user_notes='', source_urls=[])) + '\n')
        batch = Path(self.temp.name) / 'batch'
        result = subprocess.run([sys.executable, str(ROOT / 'hub.py'), 'qualify', 'prepare', '--batch', str(batch), '--input', str(cards), '--request', 'Spend fresh research effort?'], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        snapshot = json.loads(result.stdout)
        response = Path(self.temp.name) / 'response.json'
        profile.atomic_json(response, dict(packet_hash=snapshot['packet_hash'], results=[dict(lead_id='lead-1', state='VERIFY_IN_B', reason='The unverified note suggests a bridge worth checking.', basis_fields=['scientific_note'])]))
        result = subprocess.run([sys.executable, str(ROOT / 'hub.py'), 'qualify', 'commit', '--batch', str(batch), '--file', str(response)], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse(json.loads(result.stdout)['research_evidence'])
        self.assertEqual(store.read()['runs'], [])

    def test_configured_call_budget_and_current_profile_snapshot_are_used(self):
        self.fixture['budgets'] = {'A': 6, 'B': 5, 'C': 7}; self.confirm()
        folder = Path(self.temp.name) / 'run'
        result = subprocess.run([sys.executable, str(ROOT / 'hub.py'), 'research', 'init', '--run', str(folder), '--subject', 'Example person', '--request', 'Synthetic profile scope'], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        run = json.loads(result.stdout)
        self.assertEqual(run['budget'], 5)
        self.assertIn('interpretable models', (folder / 'scientific-objective.md').read_text())


class ResearchImportTests(unittest.TestCase):
    setUp = LocalWorkspaceTests.setUp
    def test_validated_import_preserves_bytes_rejects_changed_ids_and_detects_tampering(self):
        from test_supervisor_goal import SupervisorGoalTests, r
        fixture = SupervisorGoalTests('test_init_defaults_to_new_contract')
        fixture.setUp(); self.addCleanup(fixture.doCleanups)
        fixture.decide()
        lead = store.add_lead({'name': 'Jane Doe'})
        original = store.bundle_hash(fixture.folder)
        record = store.import_run(fixture.folder, lead['id'], r)
        self.assertEqual(record['sha256'], original)
        self.assertEqual(store.import_run(fixture.folder, lead['id'], r), record)
        imported = profile.home() / 'imports' / record['id']
        self.assertEqual(store.bundle_hash(imported), original)
        other = store.add_lead({'name': 'Another Jane Doe'})
        with self.assertRaises(ValueError):
            store.import_run(fixture.folder, other['id'], r)
        (imported / 'scientific-objective.md').write_text('Changed after import')
        with self.assertRaises(ValueError):
            store.imported_run(record['id'])


class ReleaseBoundaryTests(unittest.TestCase):
    def test_scanner_identifies_secrets_and_private_artifacts_without_echoing_values(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            secret = 'ghp_' + 'x' * 40
            (root / 'README.md').write_text(secret)
            findings = check_release.inspect(root, ['README.md'])
            self.assertEqual(findings[0]['reason'], 'GitHub credential')
            self.assertNotIn(secret, json.dumps(findings))
            (root / 'personal.key').write_text('private signing bytes')
            findings = check_release.inspect(root, ['personal.key'])
            self.assertTrue(findings)
