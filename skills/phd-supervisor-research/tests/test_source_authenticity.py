"""Offline regression fixtures for the v2.0.2 acquisition boundary."""
import importlib.util
import io
import json
import tempfile
import unittest
import uuid
from datetime import date
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('research_auth_test', ROOT/'scripts/research.py')
r = importlib.util.module_from_spec(spec)
spec.loader.exec_module(r)

ARXIV_URL = 'https://arxiv.org/abs/1706.03762'
TITLE = 'Attention Is All You Need'
HTML = b'''<!doctype html><html><head>
<meta name="citation_arxiv_id" content="1706.03762">
<meta name="citation_title" content="Attention Is All You Need">
<meta name="citation_author" content="Vaswani, Ashish">
<meta name="citation_author" content="Shazeer, Noam">
</head><body><h1>Attention Is All You Need</h1>
<p>We propose a new simple network architecture, the Transformer, based solely on attention mechanisms.</p>
</body></html>'''
FABRICATED = b'''<html><h1>Geometric Robot Learning on Manifolds &amp; Lie Groups</h1>
<p>Frank Park invented the geometric robot learning method in this paper.</p></html>'''


class Response(io.BytesIO):
    def __init__(self, body, url=ARXIV_URL, status=200, content_type='text/html; charset=utf-8'):
        super().__init__(body)
        self.url = url
        self.status = status
        self.headers = {'Content-Type': content_type}

    def getcode(self): return self.status
    def geturl(self): return self.url


class SourceAuthenticityTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.folder = Path(self.temp.name)/'run'
        self.folder.mkdir()
        key_patch = patch.object(r, 'KEY_PATH', Path(self.temp.name)/'receipt.key')
        key_patch.start()
        self.addCleanup(key_patch.stop)
        today = date.today()
        self.run = dict(contract=r.HARDENED_CONTRACT, run_id=str(uuid.uuid4()), request='Test a bounded paper lead',
                        mode='B', created_at=r.now(), updated_at=r.now(), as_of=today.isoformat(),
                        recent_from=f'{today.year-3}-01-01', model_label='FIXTURE', state='ACTIVE', budget=8,
                        policy=r.read_json(ROOT/'tests/fixtures/current-user-constraints.json'),
                        destination=dict(country_code=None, institution=None, location_claim_id=None,
                                         basis='UNRESOLVED', user_location_statement=None),
                        subjects=[dict(id='E001', label='Ashish Vaswani', kind='PERSON', identity='UNRESOLVED', identity_claim_ids=[])],
                        questions=[], actions=[], sources=[], claims=[], decision=None, events=[])
        r.apply_operation(self.run,self.folder,dict(op='plan',questions=[dict(subject_id='E001',area='SCIENCE',question='What does the paper establish?',decision_effect='Decide whether to investigate',public_research=True)]))
        r.save(self.run,self.folder)

    def fetched(self, body=HTML, title=TITLE, url=ARXIV_URL, final_url=None):
        args=SimpleNamespace(question='Q001',url=url,title=title,authority='SCHOLARLY_PRIMARY',content_date=None,date_basis=None)
        with patch.object(r,'urlopen',return_value=Response(body,final_url or url)):
            action=r.fetch(self.run,self.folder,args)
        return action

    def claim(self, claim_type='AUTHORSHIP', name='Ashish Vaswani', source_id='S001'):
        self.run['subjects'][0]['label']=name
        quote='We propose a new simple network architecture'
        claim=dict(id='C001',question_id='Q001',subject_id='E001',proposition=f'{name} authored the method paper',
                   kind='OBSERVATION',claim_type=claim_type,status='SUPPORTED',time_scope='HISTORICAL',
                   evidence=[dict(source_id=source_id,quote=quote,locator='Abstract',relation='SUPPORTS',subject_id='E001',time_scope='HISTORICAL')],
                   premise_ids=[],uncertainty=None,review=None)
        self.run['claims']=[claim]
        self.run['questions'][0]['claim_ids']=['C001']

    def test_fabricated_arxiv_body_cannot_be_registered_as_http(self):
        action=r.reserve(self.run,'Q001','READ','https://arxiv.org/abs/2505.11200','builder')
        with self.assertRaisesRegex(ValueError,'Caller-supplied bytes'):
            r.capture(self.run,self.folder,action,FABRICATED,action['target'],action['target'],
                      'Geometric Robot Learning on Manifolds & Lie Groups','SCHOLARLY_PRIMARY',
                      'text/html','HTTP_BYTES',None,None)
        self.assertFalse(self.run['sources'])

    def test_exact_old_failure_class_quote_and_hash_still_fails(self):
        # Even if a builder writes self-consistent local bytes/quote/hash into run.json,
        # it cannot supply the controller-issued receipt required before claim support.
        action=r.reserve(self.run,'Q001','READ','https://arxiv.org/abs/2505.11200','builder')
        r.finish(action,'OK','Locally fabricated source')
        (self.folder/'sources').mkdir()
        (self.folder/'sources/S001.raw').write_bytes(FABRICATED)
        (self.folder/'sources/S001.txt').write_bytes(FABRICATED)
        self.run['sources'].append(dict(id='S001',action_id=action['id'],url=action['target'],final_url=action['target'],
            title='Geometric Robot Learning on Manifolds & Lie Groups',authority='SCHOLARLY_PRIMARY',captured_at=r.now(),
            capture='HTTP_BYTES',content_type='text/html',raw_path='sources/S001.raw',raw_sha256=r.digest(FABRICATED),
            text_path='sources/S001.txt',text_sha256=r.digest(FABRICATED),content_date=None,date_basis=None,
            metadata=dict(provider='NONE',identifier=None,title=None,authors=None,published=None,updated=None,venue=None,status=None),
            receipt_path=None,derived_from=None))
        with self.assertRaises(ValueError): r.validate(self.run,self.folder)

    def test_low_level_writer_cannot_issue_remote_receipt(self):
        action=r.reserve(self.run,'Q001','READ',ARXIV_URL,'builder')
        r._write_capture(self.run,self.folder,action,HTML,ARXIV_URL,ARXIV_URL,TITLE,
                         'SCHOLARLY_PRIMARY','text/html','HTTP_BYTES',None,None)
        with self.assertRaisesRegex(ValueError,'acquisition receipt'):
            r.validate(self.run,self.folder)

    def test_wrong_paper_id_and_title_fail(self):
        self.assertEqual(self.fetched(url='https://arxiv.org/abs/2505.11200')['outcome'],'FAILED')
        self.assertFalse(self.run['sources'])
        self.assertEqual(self.fetched(title='A Different Paper')['outcome'],'FAILED')
        self.assertFalse(self.run['sources'])

    def test_valid_capture_and_clean_authorship_claim_pass(self):
        self.assertEqual(self.fetched()['outcome'],'OK')
        self.claim()
        r.validate(self.run,self.folder)
        receipt=r.read_json(self.folder/'receipts/S001.json')['receipt']
        self.assertEqual(receipt['sha256'],r.digest(HTML))
        self.assertEqual(receipt['byte_length'],len(HTML))
        self.assertEqual(receipt['http_status'],200)
        self.assertEqual(self.run['sources'][0]['metadata']['authors'][0],'Vaswani, Ashish')

    def test_authenticated_capture_can_be_reused_without_network_or_old_mutation(self):
        self.fetched()
        before={p.relative_to(self.folder).as_posix():r.digest(p.read_bytes()) for p in self.folder.rglob('*') if p.is_file()}
        fresh=Path(self.temp.name)/'rereview'
        with patch.object(r,'urlopen',side_effect=AssertionError('No refetch permitted')):
            result=r.prepare_rereview(self.folder,fresh,'Semantic re-review of captured paper','Gemini 3.8 Flash (High)')
        copied=r.read_json(fresh/'run.json')
        self.assertEqual(result['reused_sources'],1)
        self.assertEqual(copied['contract'],r.SEMANTIC_CONTRACT)
        self.assertNotEqual(copied['run_id'],self.run['run_id'])
        self.assertEqual(copied['sources'][0]['reused_from_run_id'],self.run['run_id'])
        self.assertEqual(copied['claims'],[])
        self.assertIsNone(copied['decision'])
        r.validate(copied,fresh)
        after={p.relative_to(self.folder).as_posix():r.digest(p.read_bytes()) for p in self.folder.rglob('*') if p.is_file()}
        self.assertEqual(before,after)

    def test_authorship_mismatch_fails(self):
        self.fetched()
        self.claim(name='Frank Park')
        with self.assertRaisesRegex(ValueError,'lacks candidate authorship'):
            r.validate(self.run,self.folder)

    def test_derived_cannot_masquerade_as_remote_but_may_be_stored(self):
        self.fetched()
        action=r.reserve(self.run,'Q001','READ',ARXIV_URL,'browser')
        derived=b'An extracted paragraph from the paper for local reading.'
        with self.assertRaisesRegex(ValueError,'Caller-supplied bytes'):
            r.capture(self.run,self.folder,action,derived,ARXIV_URL,ARXIV_URL,TITLE,'SCHOLARLY_PRIMARY','text/plain','HTTP_BYTES',None,None)
        r.capture(self.run,self.folder,action,derived,ARXIV_URL,ARXIV_URL,'Extracted text','SCHOLARLY_PRIMARY','text/plain','DERIVED_TEXT',None,None,derived_from='S001')
        self.assertEqual(self.run['sources'][1]['derived_from'],'S001')
        r.validate(self.run,self.folder)

    def test_raw_tamper_detected(self):
        self.fetched()
        (self.folder/'sources/S001.raw').write_bytes(HTML+b' tampered')
        with self.assertRaisesRegex(ValueError,'raw hash mismatch'): r.validate(self.run,self.folder)

    def test_metadata_tamper_detected(self):
        self.fetched()
        metadata=self.run['sources'][0]['metadata']
        for field,wrong in (('title','Invented title'),('identifier','2505.11200'),('authors',['Frank Park'])):
            original=metadata[field]; metadata[field]=wrong
            with self.assertRaisesRegex(ValueError,'metadata differs'): r.validate(self.run,self.folder)
            metadata[field]=original

    def test_receipt_tamper_detected(self):
        self.fetched()
        path=self.folder/'receipts/S001.json'
        signed=r.read_json(path); signed['receipt']['final_url']='https://example.edu/fake'
        path.write_text(json.dumps(signed),encoding='utf-8')
        with self.assertRaisesRegex(ValueError,'altered acquisition receipt'): r.validate(self.run,self.folder)

    def test_search_snippet_and_derived_text_cannot_support(self):
        self.fetched()
        search=r.reserve(self.run,'Q001','SEARCH','paper authors search','browser')
        with self.assertRaisesRegex(ValueError,'Search captures'):
            r.capture(self.run,self.folder,search,b'Search snippet claiming paper authorship',ARXIV_URL,ARXIV_URL,TITLE,'SEARCH','text/plain','DERIVED_TEXT',None,None,derived_from='S001')
        action=r.reserve(self.run,'Q001','READ',ARXIV_URL,'browser')
        r.capture(self.run,self.folder,action,b'We propose a new simple network architecture in a summary.',ARXIV_URL,ARXIV_URL,'Summary','SECONDARY','text/plain','DERIVED_TEXT',None,None,derived_from='S001')
        self.claim(source_id='S002')
        with self.assertRaisesRegex(ValueError,'authenticated remote source bytes'): r.validate(self.run,self.folder)

    def test_legacy_bundle_remains_readable_but_not_hardened(self):
        self.run['contract']=r.LEGACY_CONTRACT
        action=r.reserve(self.run,'Q001','READ',ARXIV_URL,'legacy builder')
        r.capture(self.run,self.folder,action,FABRICATED,ARXIV_URL,ARXIV_URL,'Fabricated legacy page','SCHOLARLY_PRIMARY','text/html','HTTP_BYTES',None,None)
        r.validate(self.run,self.folder)
        self.assertNotEqual(self.run['contract'],r.HARDENED_CONTRACT)


if __name__=='__main__': unittest.main()
