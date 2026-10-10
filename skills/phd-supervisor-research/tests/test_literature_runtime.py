"""Offline literature economy and genuine host-trace contract regressions."""
import copy
import io
import json
import sys
import tempfile
import unittest
import uuid
from datetime import date
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'scripts'))
import research as r
import literature as lib
import runtime_trace as rt

BODY = b'The example laboratory investigates learned dynamics. The measured experiment used simulation only. '
URL = 'https://example.edu/method'


class Response(io.BytesIO):
    def __init__(self, raw, url=URL, content_type='text/plain', status=200):
        super().__init__(raw); self.url=url; self.status=status; self.headers={'Content-Type':content_type}
    def getcode(self): return self.status
    def geturl(self): return self.url


def oa(rows=None, cursor='NEXT'):
    if rows is None:
        rows=[dict(id='https://openalex.org/W123',title='Example method',doi='https://doi.org/10.1234/example',publication_date='2026-01-01',
                   authorships=[dict(author=dict(id='https://openalex.org/A123',display_name='Example Author'))],
                   primary_location=dict(landing_page_url=URL,pdf_url=None))]
    return json.dumps(dict(meta=dict(count=8,next_cursor=cursor,cost_usd=0.0001),results=rows)).encode()


class LiteratureRuntimeTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory(); self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name); self.folder=self.root/'run'; self.folder.mkdir()
        for field,value in [('KEY_PATH',self.root/'key'),('CODEX_TRANSCRIPT_ROOT',self.root/'sessions')]:
            p=patch.object(r,field,value); p.start(); self.addCleanup(p.stop)
        self.run=dict(contract=r.SUPERVISOR_CONTRACT,run_id=str(uuid.uuid4()),request='Engineering fixture only',mode='B',
                      created_at=r.now(),updated_at=r.now(),as_of=date.today().isoformat(),recent_from=f'{date.today().year-3}-01-01',
                      model_label='OFFLINE_FIXTURE',state='ACTIVE',budget=8,policy=r.read_json(ROOT/'tests/fixtures/current-user-constraints.json'),
                      destination=dict(country_code=None,institution=None,location_claim_id=None,basis='UNRESOLVED',user_location_statement=None),
                      subjects=[dict(id='E001',label='Example Author',kind='PERSON',identity='UNRESOLVED',identity_claim_ids=[])],
                      questions=[],actions=[],sources=[],claims=[],decision=None,events=[],objective_snapshot=r.snapshot_objective(self.folder),evidence_origin=None)
        r.apply_operation(self.run,self.folder,dict(op='plan',questions=[dict(subject_id='E001',area='SCIENCE',question='What does the method establish?',decision_effect='Could change a scientific follow-up',public_research=True)]))
        r.save(self.run,self.folder)
        self.trace=r.CODEX_TRANSCRIPT_ROOT/'2026/10/02/rollout-fixture.jsonl'
        self.trace.parent.mkdir(parents=True)

    def search(self, raw=None, **kwargs):
        url=lib.search_url('openalex','works','learned dynamics',limit=5)
        with patch.object(lib,'urlopen',return_value=Response(raw or oa(),url,'application/json')):
            return lib.search(self.run,self.folder,'Q001','openalex',query='learned dynamics',**kwargs)

    def fetch_source(self, body=BODY):
        args=SimpleNamespace(question='Q001',url=URL,title='Fixture method',authority='SCHOLARLY_PRIMARY',content_date=date.today().isoformat(),date_basis='Fixture date')
        with patch.object(r,'urlopen',return_value=Response(body)):
            r.fetch(self.run,self.folder,args)

    def pending_claim(self):
        self.fetch_source()
        claim=dict(question_id='Q001',subject_id='E001',proposition='The laboratory investigates learned dynamics.',kind='OBSERVATION',claim_type='METHOD',route=None,
                   status='UNRESOLVED',time_scope='CURRENT',evidence=[dict(source_id='S001',quote='investigates learned dynamics',locator='char 31',relation='SUPPORTS',subject_id='E001',time_scope='CURRENT')],premise_ids=[],uncertainty='Pending review')
        r.apply_operation(self.run,self.folder,dict(op='claims',claims=[claim])); r.save(self.run,self.folder)
        return dict(claim_id='C001',status='SUPPORTED',reason='The bounded method is explicitly reported; no hardware guarantee is asserted.',missing_evidence=None,packet_hash=r.review_packet_hash(self.run,self.run['claims'][0]))

    def codex_trace(self, response=None, model_code=None, packet=True):
        response=response or dict(packet_hash='a'*64,status='UNRESOLVED')
        file=self.folder/'model-response.json'; file.write_text(json.dumps(response),encoding='utf-8')
        packet_obj=dict(packet_hash=response['packet_hash'],stage='review',contract=r.SUPERVISOR_CONTRACT,run_id=self.run['run_id'],claim={'id':'C001'})
        patchtext='*** Begin Patch\n*** Add File: '+file.as_posix()+'\n+'+json.dumps(response)+'\n*** End Patch'
        code=model_code or 'text(await tools.apply_patch('+json.dumps(patchtext)+'));'
        rows=[dict(type='session_meta',payload=dict(id='fixture-codex')),
              dict(type='response_item',payload=dict(type='custom_tool_call_output',call_id='packet',output=[dict(type='input_text',text=json.dumps(packet_obj) if packet else response['packet_hash'])])),
              dict(type='response_item',payload=dict(type='custom_tool_call',name='exec',call_id='model',input=code))]
        self.trace.write_text('\n'.join(json.dumps(x) for x in rows)+'\n',encoding='utf-8')
        return file

    def test_search_is_logged_and_cannot_become_a_primary_capture(self):
        out=self.search(); self.assertEqual(out['evidence_role'],'DISCOVERY_ONLY')
        self.assertEqual(len(self.run['actions']),1); self.assertFalse(self.run['sources']); self.assertFalse(self.run['claims'])
        self.assertEqual(self.run['actions'][0]['kind'],'SEARCH'); self.assertEqual(out['next_cursor'],'NEXT')
        r.validate(self.run,self.folder)

    def test_same_run_cache_makes_no_network_call_or_extra_action(self):
        first=self.search()
        with patch.object(lib,'urlopen',side_effect=AssertionError('No network')):
            cached=lib.search(self.run,self.folder,'Q001','openalex',query='learned dynamics')
        self.assertTrue(cached['cached']); self.assertEqual(len(self.run['actions']),1)
        self.assertEqual(first['retrieved_at'],cached['retrieved_at'])

    def test_budget_and_failed_http_are_enforced(self):
        self.run['budget']=1
        a=r.reserve(self.run,'Q001','SEARCH','Earlier bounded query','fixture');r.finish(a,'FAILED','Earlier query unavailable')
        with self.assertRaisesRegex(ValueError,'Budget exhausted'): self.search()
        self.run['budget']=8
        with patch.object(lib,'urlopen',side_effect=OSError('HTTP 429 limit')):
            with self.assertRaises(OSError):lib.search(self.run,self.folder,'Q001','openalex',query='learned dynamics')
        self.assertEqual(self.run['actions'][-1]['outcome'],'FAILED'); self.assertFalse(self.run['sources'])

    def test_malformed_200_retained_but_not_accepted(self):
        with self.assertRaisesRegex(ValueError,'Malformed OpenAlex'):self.search(b'{"error":"rate limited"}')
        self.assertEqual(self.run['actions'][0]['outcome'],'FAILED')
        self.assertIsNotNone(self.run['actions'][0]['capture_sha256'])

    def test_compact_author_disambiguation_never_auto_resolves(self):
        raw=oa([dict(id='https://openalex.org/A1',display_name='Same Name',orcid=None,last_known_institutions=[{'id':'I1'}]),
                dict(id='https://openalex.org/A2',display_name='Same Name',orcid=None,last_known_institutions=[])])
        out=lib.compact(raw,'openalex','authors')
        self.assertEqual(len(out['results']),2); self.assertTrue(all(x['identity']=='UNRESOLVED' for x in out['results']))
        self.assertIn('historical_institution_pointers',out['results'][0])

    def test_limit_exact_id_dedup_and_coverage(self):
        self.assertIn('authorships.author.id%3AA123',lib.search_url('openalex','works','',author_id='A123'))
        with self.assertRaises(ValueError):lib.search_url('openalex','works','',author_id='Similar Name')
        with self.assertRaises(ValueError):lib.search_url('openalex','works','x',limit=100)
        row=json.loads(oa())['results'][0]
        out=lib.compact(oa([row,row]),'openalex','works')
        self.assertEqual(out['returned'],1);self.assertEqual(out['coverage'],'NOT_COMPLETE')
        self.assertEqual(lib.compact(oa([],None),'openalex','works')['coverage'],'EXHAUSTED_QUERY_RESULTS')

    def test_api_key_in_header_only(self):
        url=lib.search_url('openalex','works','learned dynamics')
        with patch.dict(lib.os.environ,{'OPENALEX_API_KEY':'SECRET-FIXTURE'}),patch.object(lib,'urlopen',return_value=Response(oa(),url,'application/json')) as request:
            out=lib.search(self.run,self.folder,'Q001','openalex',query='learned dynamics')
        self.assertEqual(request.call_args.args[0].get_header('Authorization'),'Bearer SECRET-FIXTURE')
        self.assertNotIn('SECRET-FIXTURE',json.dumps(out));self.assertNotIn('SECRET-FIXTURE',json.dumps(self.run))

    def test_arxiv_query_keeps_exact_versions_and_pagination(self):
        raw=b'''<feed xmlns="http://www.w3.org/2005/Atom" xmlns:o="http://a9.com/-/spec/opensearch/1.1/">
        <o:totalResults>2</o:totalResults><entry><id>https://arxiv.org/abs/1706.03762v1</id><title>Example Paper</title>
        <author><name>Example Author</name></author><published>2017-06-01T00:00:00Z</published><updated>2017-06-01T00:00:00Z</updated></entry></feed>'''
        out=lib.compact(raw,'arxiv','works');self.assertTrue(out['has_more']);self.assertEqual(out['next_start'],1)
        self.assertEqual(out['results'][0]['id'],'1706.03762v1')
        self.assertIn('submittedDate',lib.search_url('arxiv','works','ti:example',since='2025-01-01'))

    def test_bounded_read_and_passages_are_exact_and_offline(self):
        body=BODY*200;self.fetch_source(body); before=copy.deepcopy(self.run)
        with patch.object(r,'urlopen',side_effect=AssertionError('No refetch')):
            out=lib.read_source(self.run,self.folder,'S001',max_chars=300)
            hits=lib.read_source(self.run,self.folder,'S001',find='simulation',max_chars=600,max_hits=2)
        self.assertEqual(out['text'],body.decode()[:300]);self.assertEqual(out['next_start'],300)
        self.assertTrue(hits['truncated']);self.assertLessEqual(sum(len(p['text']) for p in hits['passages']),600)
        text=(self.folder/'sources/S001.txt').read_text(encoding='utf-8')
        for p in hits['passages']:self.assertEqual(p['text'],text[p['start']:p['end']])
        self.assertEqual(self.run,before)

    def test_local_read_rejects_source_tamper_and_bad_offsets(self):
        self.fetch_source()
        with self.assertRaises(ValueError):lib.read_source(self.run,self.folder,'S001',start=100000)
        (self.folder/'sources/S001.raw').write_bytes(b'Tampered source')
        with self.assertRaisesRegex(ValueError,'hash mismatch'):lib.read_source(self.run,self.folder,'S001')

    def test_codex_literal_model_review_can_commit_signed_receipt(self):
        response=self.pending_claim();file=self.codex_trace(response)
        steps=r.discover_model_trace(file,self.trace,response['packet_hash']);self.assertEqual(steps,(1,2))
        r.commit_review(self.run,self.folder,file,self.trace,*steps)
        signed=r.read_json(self.folder/'semantic_reviews/C001.json')
        self.assertEqual(signed['payload']['trace']['runtime'],'CODEX');r.validate(self.run,self.folder)

    def test_codex_helper_cannot_self_review(self):
        file=self.codex_trace(model_code='text(await tools.exec_command({cmd:"python create_review.py"}));')
        with self.assertRaisesRegex(ValueError,'literal model'):r.discover_model_trace(file,self.trace,'a'*64)

    def test_codex_dynamic_patch_is_not_a_model_authored_response(self):
        file=self.codex_trace(model_code='const result=builder(); await tools.apply_patch(result);')
        with self.assertRaises(ValueError):r.discover_model_trace(file,self.trace,'a'*64)

    def test_codex_packet_hash_in_prose_is_insufficient(self):
        file=self.codex_trace(packet=False)
        with self.assertRaises(ValueError):r.discover_model_trace(file,self.trace,'a'*64)

    def test_codex_response_tamper_and_foreign_transcript_fail(self):
        file=self.codex_trace(); file.write_text('{"packet_hash":"'+('a'*64)+'","status":"SUPPORTED"}',encoding='utf-8')
        with self.assertRaises(ValueError):r.verify_model_trace(file,self.trace,1,2,'a'*64)
        foreign=self.root/'rollout-foreign.jsonl';foreign.write_bytes(self.trace.read_bytes())
        with self.assertRaises(ValueError):rt.verify(file,foreign,1,2,'a'*64,r.CODEX_TRANSCRIPT_ROOT)

    def test_codex_direct_patch_is_accepted_and_extra_statements_are_not(self):
        file=self.codex_trace()
        rows=[json.loads(x) for x in self.trace.read_text().splitlines()]
        payload=rows[2]['payload']; patchtext=rt.patch_input(payload)
        self.assertEqual(rt.emitted_json(dict(type='custom_tool_call',name='apply_patch',input=patchtext),file),r.read_json(file))
        payload['input']+='\nawait tools.exec_command({cmd:"builder"});'
        self.assertIsNone(rt.emitted_json(payload,file))

    def test_review_and_decide_keep_one_complete_claim_copy(self):
        self.pending_claim()
        factual=r.packet(self.run,self.folder,'review','C001')
        self.assertNotIn('scientific_objective',factual);self.assertEqual(factual['claim']['proposition'],self.run['claims'][0]['proposition'])
        self.assertIn('evidence_context',factual)
        out=r.packet(self.run,self.folder,'decide')
        self.assertEqual(out['scientific_claim_ids'],['C001']);self.assertNotIn('scientific_claims',out)
        self.assertEqual(out['claims'],self.run['claims'])
        self.assertIn('scientific_objective',out)

    def test_scientific_inference_review_retains_full_preference_memory(self):
        self.pending_claim()
        claim=dict(question_id='Q001',subject_id='E001',proposition='A possible physical-structure-to-AI bridge.',kind='INFERENCE',claim_type='FIT',route='EXPERTISE_TO_NEW_METHOD',
                   status='UNRESOLVED',time_scope='CURRENT',evidence=[],premise_ids=['C001'],uncertainty='Bridge is not yet established')
        r.apply_operation(self.run,self.folder,dict(op='claims',claims=[claim]));r.save(self.run,self.folder)
        out=r.packet(self.run,self.folder,'review','C002')
        self.assertEqual(out['scientific_objective'], (self.folder/'scientific-objective.md').read_text(encoding='utf-8'))
        self.assertEqual(out['premises'][0]['id'],'C001');self.assertTrue(out['premise_evidence_context'])


if __name__ == '__main__': unittest.main()
