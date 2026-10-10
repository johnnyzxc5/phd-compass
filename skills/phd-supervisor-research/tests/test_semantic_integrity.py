"""Focused 2.0.3 semantic-process and decision regressions (no live network)."""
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

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('research_semantic_test',ROOT/'scripts/research.py')
r=importlib.util.module_from_spec(spec); spec.loader.exec_module(r)
URL='https://research.university.edu/jane-doe'
BODY=b'Jane Doe studies compliant physical interaction with series-elastic actuators, energy-storage springs, and explicit robot dynamics. The laboratory tests wearable robotic systems. A separate project uses graph neural networks and reinforcement learning for multi-robot coordination.'

class Response(io.BytesIO):
    def __init__(self): super().__init__(BODY); self.headers={'Content-Type':'text/plain; charset=utf-8'}; self.url=URL
    def getcode(self): return 200
    def geturl(self): return URL

class SemanticIntegrityTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        root=Path(self.tmp.name); self.folder=root/'run'; self.folder.mkdir()
        for name,value in [('KEY_PATH',root/'key'),('TRANSCRIPT_ROOT',root/'brain')]:
            p=patch.object(r,name,value); p.start(); self.addCleanup(p.stop)
        self.transcript=r.TRANSCRIPT_ROOT/str(uuid.uuid4())/'.system_generated'/'logs'/'transcript_full.jsonl'
        self.transcript.parent.mkdir(parents=True)
        self.transcript.touch()
        today=date.today()
        self.run=dict(contract=r.SEMANTIC_CONTRACT,run_id=str(uuid.uuid4()),request='Test Jane Doe',mode='B',
            created_at=r.now(),updated_at=r.now(),as_of=today.isoformat(),recent_from=f'{today.year-3}-01-01',
            model_label='Gemini 3.8 Flash (High)',state='ACTIVE',budget=8,
            policy=r.read_json(ROOT/'tests/fixtures/current-user-constraints.json'),
            destination=dict(country_code=None,institution=None,location_claim_id=None,basis='UNRESOLVED',user_location_statement=None),
            subjects=[dict(id='E001',label='Jane Doe',kind='PERSON',identity='UNRESOLVED',identity_claim_ids=[])],
            questions=[],actions=[],sources=[],claims=[],decision=None,events=[])
        r.apply_operation(self.run,self.folder,dict(op='plan',questions=[
            dict(subject_id='E001',area='SCIENCE',question='Is there a structured robotics method worth investigating?',decision_effect='Could justify investigation',public_research=True),
            dict(subject_id='E001',area='IDENTITY',question='What is the current official affiliation?',decision_effect='Destination feasibility',public_research=True)]))
        r.save(self.run,self.folder)
        args=SimpleNamespace(question='Q001',url=URL,title='Jane Doe research page',authority='OFFICIAL',content_date=today.isoformat(),date_basis='Current official page fixture')
        with patch.object(r,'urlopen',return_value=Response()): self.assertEqual(r.fetch(self.run,self.folder,args)['outcome'],'OK')

    def append_trace(self,packet_hash,response):
        with self.transcript.open(encoding='utf-8') as stream: index=sum(1 for _ in stream)
        records=[dict(step_index=index,source='MODEL',type='GENERIC',content='Controller packet '+packet_hash),
                 dict(step_index=index+1,source='MODEL',type='PLANNER_RESPONSE',tool_calls=[dict(name='write_to_file',args=dict(CodeContent=json.dumps(response),TargetFile=str(self.folder/f'response-{index}.json')))])]
        with self.transcript.open('a',encoding='utf-8') as stream:
            for record in records: stream.write(json.dumps(record)+'\n')
        path=self.folder/f'response-{index}.json'; path.write_text(json.dumps(response),encoding='utf-8')
        return path,index,index+1

    def add_claims(self):
        quote='compliant physical interaction with series-elastic actuators, energy-storage springs, and explicit robot dynamics'
        claims=[dict(question_id='Q001',subject_id='E001',proposition='The page describes compliant physical interaction using series-elastic actuators, energy-storage springs, and explicit robot dynamics.',
            kind='OBSERVATION',claim_type='METHOD',route=None,status='SUPPORTED',time_scope='CURRENT',
            evidence=[dict(source_id='S001',quote=quote,locator='Research description',relation='SUPPORTS',subject_id='E001',time_scope='CURRENT')],premise_ids=[],uncertainty=None),
            dict(question_id='Q001',subject_id='E001',proposition='These physical-system methods offer a plausible structure-to-robotics research route.',
            kind='INFERENCE',claim_type='FIT',route='METHOD_TO_NEW_DOMAIN',status='SUPPORTED',time_scope='UNSPECIFIED',
            evidence=[],premise_ids=['C001'],uncertainty=None)]
        r.apply_operation(self.run,self.folder,dict(op='claims',claims=claims)); r.save(self.run,self.folder)

    def review(self,claim_id,status='SUPPORTED',missing=None):
        packet=r.packet(self.run,self.folder,'review',claim_id=claim_id)
        response=dict(claim_id=claim_id,status=status,reason='Bounded review of the displayed source and premise.',missing_evidence=missing,packet_hash=packet['packet_hash'])
        file,pstep,mstep=self.append_trace(packet['packet_hash'],response)
        self.assertEqual(r.discover_model_trace(file,self.transcript,packet['packet_hash']),(pstep,mstep))
        return r.commit_review(self.run,self.folder,file,self.transcript,pstep,mstep)

    def ready(self):
        self.add_claims(); self.review('C001'); self.review('C002')
        for qid in ('Q001','Q002'):
            r.apply_operation(self.run,self.folder,dict(op='question',question_id=qid,state='ANSWERED' if qid=='Q001' else 'UNRESOLVED',
                claim_ids=['C001','C002'] if qid=='Q001' else [],next_evidence=None if qid=='Q001' else 'Official current appointment page',coverage='SAMPLED',
                search_scope='One current official page' if qid=='Q001' else 'Official page unavailable',pending_cursors=[],
                closure_reason='Method signal inspected' if qid=='Q001' else 'Affiliation remains unresolved'))
        r.save(self.run,self.folder)

    def decision(self,route='METHOD_TO_NEW_DOMAIN',action='INVESTIGATE',scientific='INVESTIGATE'):
        packet=r.packet(self.run,self.folder,'decide')
        response=dict(action=action,purpose='PHD_DESTINATION',scientific_disposition=scientific,claim_ids=['C001','C002'],
            routes=[dict(route=route,claim_ids=['C002'])],review_pending=False,packet_hash=packet['packet_hash'])
        file,pstep,mstep=self.append_trace(packet['packet_hash'],response)
        return r.commit_decision(self.run,self.folder,file,self.transcript,pstep,mstep)

    def test_builder_cannot_self_review_or_decide(self):
        self.add_claims(); packet=r.packet(self.run,self.folder,'review',claim_id='C001')
        with self.assertRaisesRegex(ValueError,'builder cannot self-review'):
            r.apply_operation(self.run,self.folder,dict(op='review',claim_id='C001',status='SUPPORTED',reason='Canned',missing_evidence=None,packet_hash=packet['packet_hash']))
        with self.assertRaisesRegex(ValueError,'commit-decision'):
            r.apply_operation(self.run,self.folder,dict(op='decide',decision={}))
        response=dict(claim_id='C001',status='SUPPORTED',reason='Canned',missing_evidence=None,packet_hash=packet['packet_hash'])
        file=self.folder/'scripted.json'; file.write_text(json.dumps(response),encoding='utf-8')
        with self.transcript.open('w',encoding='utf-8') as stream:
            stream.write(json.dumps(dict(step_index=0,source='MODEL',type='GENERIC',content='Packet '+packet['packet_hash']))+'\n')
            stream.write(json.dumps(dict(step_index=1,source='MODEL',type='PLANNER_RESPONSE',tool_calls=[]))+'\n')
        with self.assertRaisesRegex(ValueError,'produced by a helper'):
            r.commit_review(self.run,self.folder,file,self.transcript,0,1)

    def test_model_response_must_target_the_submitted_file(self):
        self.add_claims(); packet=r.packet(self.run,self.folder,'review',claim_id='C001')
        response=dict(claim_id='C001',status='SUPPORTED',reason='Reviewed',missing_evidence=None,packet_hash=packet['packet_hash'])
        file,pstep,mstep=self.append_trace(packet['packet_hash'],response)
        other=self.folder/'builder-copy.json'; other.write_text(file.read_text(encoding='utf-8'),encoding='utf-8')
        with self.assertRaisesRegex(ValueError,'produced by a helper'):
            r.commit_review(self.run,self.folder,other,self.transcript,pstep,mstep)

    def test_waf_does_not_force_scientific_radar_and_unresolved_is_visible(self):
        self.ready(); result=self.decision()
        self.assertEqual(result['scientific_disposition'],'INVESTIGATE')
        self.assertEqual(self.run['decision']['action'],'INVESTIGATE')
        self.assertEqual(self.run['decision']['purpose'],'SCIENTIFIC_REFERENCE')
        self.assertIn('Q002 unresolved:',self.run['decision']['rationale'])
        self.assertNotIn('Associate Professor',self.run['decision']['rationale'])
        r.validate(self.run,self.folder)

    def test_unreviewed_new_fact_cannot_enter_rationale(self):
        self.ready(); self.decision()
        self.run['decision']['rationale']='Jane Doe is Associate Professor at UCL.'
        with self.assertRaisesRegex(ValueError,'Decision prose must be projected'):
            r.validate(self.run,self.folder)

    def test_semantic_receipt_tamper_detected(self):
        self.add_claims(); self.review('C001')
        path=self.folder/'semantic_reviews/C001.json'
        signed=json.loads(path.read_text(encoding='utf-8'))
        signed['payload']['review']['reason']='Tampered model review'
        path.write_text(json.dumps(signed),encoding='utf-8')
        with self.assertRaisesRegex(ValueError,'receipt does not bind current claim'):
            r.validate(self.run,self.folder)

    def test_route_mismatch_fails_but_conservative_route_passes(self):
        self.ready()
        with self.assertRaisesRegex(ValueError,'route-specific FIT'):
            self.decision(route='EXPERTISE_TO_NEW_METHOD')
        self.run['decision']=None; self.run['state']='ACTIVE'
        self.decision(route='METHOD_TO_NEW_DOMAIN')
        r.validate(self.run,self.folder)

    def test_gnn_rl_robotics_does_not_establish_physical_structure_to_ai(self):
        self.add_claims()
        observed=self.run['claims'][0]
        observed['proposition']='The page mentions graph neural networks and reinforcement learning for multi-robot coordination.'
        observed['evidence'][0]['quote']='graph neural networks and reinforcement learning for multi-robot coordination'
        fit=self.run['claims'][1]
        fit['route']='DIRECT_CONTINUITY'
        fit['proposition']='The described GNN/RL work offers a plausible robotics-first route.'
        self.review('C001'); self.review('C002')
        for qid in ('Q001','Q002'):
            r.apply_operation(self.run,self.folder,dict(op='question',question_id=qid,state='ANSWERED' if qid=='Q001' else 'UNRESOLVED',
                claim_ids=['C001','C002'] if qid=='Q001' else [],next_evidence=None if qid=='Q001' else 'Official current appointment page',
                coverage='SAMPLED',search_scope='One captured official page',pending_cursors=[],
                closure_reason='Method signal inspected' if qid=='Q001' else 'Affiliation remains unresolved'))
        with self.assertRaisesRegex(ValueError,'route-specific FIT'):
            self.decision(route='EXPERTISE_TO_NEW_METHOD')

    def test_overbroad_inference_requires_model_review_and_cannot_auto_support(self):
        self.add_claims()
        self.run['claims'][1]['proposition']='Jane Doe develops structure-preserving geometric AI.'
        packet=r.packet(self.run,self.folder,'review',claim_id='C002')
        response=dict(claim_id='C002',status='SUPPORTED',reason='Supported inference',missing_evidence=None,packet_hash=packet['packet_hash'])
        scripted=self.folder/'scripted-overbroad.json'; scripted.write_text(json.dumps(response),encoding='utf-8')
        with self.assertRaises(ValueError): r.commit_review(self.run,self.folder,scripted,self.transcript,0,1)
        self.review('C001')
        self.review('C002',status='UNRESOLVED',missing='No evidence for geometric or structure-preserving AI')
        self.assertEqual(self.run['claims'][1]['status'],'UNRESOLVED')
        r.validate(self.run,self.folder)

if __name__=='__main__': unittest.main()
