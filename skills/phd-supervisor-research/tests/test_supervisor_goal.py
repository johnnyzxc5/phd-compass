"""2.1.0 supervisor-goal regressions. Offline mocked sources/model traces only."""
import copy
import importlib.util
import io
import json
import subprocess
import sys
import tempfile
import unittest
import uuid
from datetime import date
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('research_supervisor_test',ROOT/'scripts/research.py')
r=importlib.util.module_from_spec(spec);spec.loader.exec_module(r)
URL='https://university.edu/research/jane'
BODY=b'Jane Doe is Professor at Example University. Jane Doe currently supervises doctoral researchers. The group develops geometric energy-based learned robot dynamics. Another project applies standard classifiers to sales forecasting. An open PhD vacancy is accepting applications this year. The vacancy is fully funded. The doctoral program accepts general applications through its admissions portal.'

class Response(io.BytesIO):
    def __init__(self):super().__init__(BODY);self.headers={'Content-Type':'text/plain; charset=utf-8'}
    def getcode(self):return 200
    def geturl(self):return URL

class SupervisorGoalTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.folder=Path(self.tmp.name)/'run';self.folder.mkdir()
        for name,value in [('KEY_PATH',Path(self.tmp.name)/'key'),('TRANSCRIPT_ROOT',Path(self.tmp.name)/'brain')]:
            p=patch.object(r,name,value);p.start();self.addCleanup(p.stop)
        self.trace=r.TRANSCRIPT_ROOT/'fixture'/'.system_generated/logs/transcript_full.jsonl'
        self.trace.parent.mkdir(parents=True);self.trace.touch()
        today=date.today().isoformat()
        self.run=dict(contract=r.SUPERVISOR_CONTRACT,run_id=str(uuid.uuid4()),request='Fixture professor at Example University in the United States.',mode='B',created_at=r.now(),updated_at=r.now(),as_of=today,recent_from=f'{date.today().year-3}-01-01',model_label='OFFLINE_FIXTURE',state='ACTIVE',budget=8,policy=r.read_json(ROOT/'tests/fixtures/current-user-constraints.json'),destination=dict(country_code='US',institution='Example University',location_claim_id=None,basis='USER_EXPLICIT',user_location_statement='Fixture professor at Example University in the United States.'),subjects=[dict(id='E001',label='Jane Doe',kind='PERSON',identity='UNRESOLVED',identity_claim_ids=[])],questions=[],actions=[],sources=[],claims=[],decision=None,events=[],objective_snapshot=r.snapshot_objective(self.folder),evidence_origin=None)
        r.apply_operation(self.run,self.folder,dict(op='plan',questions=[dict(subject_id='E001',area=area,question=question,decision_effect='Could change the relevant axis',public_research=True) for area,question in [('SCIENCE','Is there a scientific bridge?'),('IDENTITY','Who is the subject?'),('OPPORTUNITY','Is a public PhD vacancy advertised in the declared scope?')]]))
        r.save(self.run,self.folder)
        args=SimpleNamespace(question='Q001',url=URL,title='Official research and supervision fixture',authority='OFFICIAL',content_date=today,date_basis='Current official fixture')
        with patch.object(r,'urlopen',return_value=Response()):r.fetch(self.run,self.folder,args)
        self.add_observation('METHOD','The group develops geometric energy-based learned robot dynamics.','geometric energy-based learned robot dynamics')
        self.add_inference('FIT','There is a plausible physical-structure-to-AI bridge.',['C001'],route='EXPERTISE_TO_NEW_METHOD')
        self.add_observation('CURRENT_ROLE','Jane Doe is Professor at Example University.','Jane Doe is Professor at Example University.')
        self.add_observation('SUPERVISION','Jane Doe currently supervises doctoral researchers.','Jane Doe currently supervises doctoral researchers.')
        self.add_observation('IDENTITY','Jane Doe is the person on this official university page.','Jane Doe is Professor at Example University.',qid='Q002')
        r.apply_operation(self.run,self.folder,dict(op='identity',subject_id='E001',status='RESOLVED',claim_ids=['C005']))
        for qid,ids,state in [('Q001',['C001','C002'],'ANSWERED'),('Q002',['C005'],'ANSWERED'),('Q003',[],'DEFERRED')]:
            r.apply_operation(self.run,self.folder,dict(op='question',question_id=qid,state=state,claim_ids=ids,next_evidence=None,coverage='SAMPLED' if ids else 'NOT_SEARCHED',search_scope='Official fixture source' if ids else '',pending_cursors=[],closure_reason='Sufficient signal' if ids else 'Not required for a supervisor conversation'))
        r.save(self.run,self.folder)

    def emitted(self,response,packet_hash):
        records=[json.loads(x) for x in self.trace.read_text().splitlines() if x]
        i=len(records);path=self.folder/f'model-response-{i}.json'
        path.write_text(json.dumps(response),encoding='utf-8')
        with self.trace.open('a',encoding='utf-8') as f:
            f.write(json.dumps(dict(step_index=i,source='MODEL',type='GENERIC',content='Packet '+packet_hash))+'\n')
            f.write(json.dumps(dict(step_index=i+1,source='MODEL',type='PLANNER_RESPONSE',tool_calls=[dict(name='write_to_file',args=dict(TargetFile=str(path),CodeContent=json.dumps(response)))]))+'\n')
        return path,i,i+1

    def review(self,cid,status='SUPPORTED'):
        packet=r.packet(self.run,self.folder,'review',claim_id=cid)
        response=dict(claim_id=cid,status=status,reason='Frozen bounded fixture annotation.',missing_evidence=None if status=='SUPPORTED' else 'The supplied fixture does not establish this bridge.',packet_hash=packet['packet_hash'])
        path,a,b=self.emitted(response,packet['packet_hash']);r.commit_review(self.run,self.folder,path,self.trace,a,b)

    def add_observation(self,typ,text,quote,qid='Q001'):
        c=dict(question_id=qid,subject_id='E001',proposition=text,kind='OBSERVATION',claim_type=typ,route=None,status='SUPPORTED',time_scope='CURRENT',evidence=[dict(source_id='S001',quote=quote,locator='Fixture body',relation='SUPPORTS',subject_id='E001',time_scope='CURRENT')],premise_ids=[],uncertainty=None)
        r.apply_operation(self.run,self.folder,dict(op='claims',claims=[c]));cid=self.run['claims'][-1]['id'];self.review(cid);return cid

    def add_inference(self,typ,text,premises,route=None):
        c=dict(question_id='Q001',subject_id='E001',proposition=text,kind='INFERENCE',claim_type=typ,route=route,status='SUPPORTED',time_scope='UNSPECIFIED',evidence=[],premise_ids=premises,uncertainty=None)
        r.apply_operation(self.run,self.folder,dict(op='claims',claims=[c]));cid=self.run['claims'][-1]['id'];self.review(cid);return cid

    def proposal(self,science='RELEVANT',sup='CURRENTLY_SUPERVISES_PHD',opportunity=None,relevance=None):
        return dict(scientific_relevance=science,relevance_claim_ids=relevance or ['C002'],supervision=dict(status=sup,claim_ids=['C004'] if sup=='CURRENTLY_SUPERVISES_PHD' else ['C003'] if sup=='SUPERVISION_PLAUSIBLE' else []),opportunity=opportunity or dict(status='NOT_CHECKED',claim_ids=[],question_ids=[],funding_status='NOT_CHECKED',funding_claim_ids=[]),claim_ids=[c['id'] for c in self.run['claims']],routes=[dict(route='EXPERTISE_TO_NEW_METHOD',claim_ids=['C002'])] if science=='RELEVANT' else [dict(route='UNRESOLVED',claim_ids=[])],review_pending=False,packet_hash=r.packet(self.run,self.folder,'decide')['packet_hash'])

    def decide(self,**kwargs):
        p=self.proposal(**kwargs);file,a,b=self.emitted(p,p['packet_hash']);r.commit_decision(self.run,self.folder,file,self.trace,a,b);r.validate(self.run,self.folder);return self.run['decision']

    def open_opportunity(self):
        cid=self.add_observation('VACANCY','An open PhD vacancy is accepting applications this year.','An open PhD vacancy is accepting applications this year.')
        funded=self.add_observation('FUNDING','The vacancy is fully funded.','The vacancy is fully funded.')
        return dict(status='OPEN_PHD_VACANCY',claim_ids=[cid],question_ids=[],funding_status='CONFIRMED',funding_claim_ids=[funded])

    def no_public_vacancy(self):
        q=self.run['questions'][2];q.update(state='OPEN',closure_reason=None)
        a=r.reserve(self.run,'Q003','SEARCH','Fixture bounded vacancy query','MOCK_SEARCH');r.finish(a,'OK','No opening found in fixture scope')
        q.update(state='UNRESOLVED',next_evidence='Ask about future availability only if useful',coverage='SAMPLED',search_scope='One named official vacancy page/query fixture',closure_reason='No public opening found in this scope')
        return dict(status='NO_PUBLIC_VACANCY_FOUND',claim_ids=[],question_ids=['Q003'],funding_status='UNKNOWN',funding_claim_ids=[])

    def test_01_strong_science_no_public_vacancy_can_contact(self):
        d=self.decide(opportunity=self.no_public_vacancy());self.assertEqual(d['outreach_readiness'],'CONTACT_READY');self.assertEqual(d['action'],'CONTACT')

    def test_02_weak_science_open_vacancy_does_not_manufacture_fit(self):
        weak=self.add_observation('METHOD','Another project applies standard classifiers to sales forecasting.','standard classifiers to sales forecasting')
        mismatch=self.add_inference('RELEVANCE','The bounded sales-classifier line is outside the requested doctoral direction.',[weak])
        d=self.decide(science='NOT_RELEVANT',relevance=[mismatch],opportunity=self.open_opportunity());self.assertEqual(d['outreach_readiness'],'DO_NOT_CONTACT');self.assertEqual(d['action'],'DISCARD')

    def test_03_unclear_supervision_is_a_supervision_question(self):
        d=self.decide(sup='SUPERVISION_UNVERIFIED');self.assertEqual(d['outreach_readiness'],'VERIFY_SUPERVISION_FIRST');self.assertNotIn('vacancy search',d['next_action'].lower())

    def test_04_known_supervision_no_vacancy_check_can_contact(self):
        d=self.decide();self.assertEqual(d['opportunity']['status'],'NOT_CHECKED');self.assertEqual(d['outreach_readiness'],'CONTACT_READY')
        packet=r.packet(self.run,self.folder,'outreach');self.assertEqual(packet['stage'],'outreach');self.assertIn('not an email',packet['instruction'])

    def test_05_bridge_uncertain_despite_open_vacancy(self):
        d=self.decide(science='PLAUSIBLE_RELEVANCE',relevance=['C001'],opportunity=self.open_opportunity());self.assertEqual(d['outreach_readiness'],'DEEPEN_SCIENCE_FIRST')

    def test_06_geography_blocks_pursuit_not_scientific_relevance(self):
        self.run['request']+=' Fixture subject at Example Restricted University in Saudi Arabia.'
        self.run['destination']=dict(country_code='SA',institution='Example Restricted University',location_claim_id=None,basis='USER_EXPLICIT',user_location_statement='Fixture subject at Example Restricted University in Saudi Arabia.')
        d=self.decide();self.assertEqual(d['geography']['status'],'BLOCKED');self.assertEqual(d['scientific_relevance'],'RELEVANT');self.assertEqual(d['purpose'],'POTENTIAL_SUPERVISOR');self.assertEqual(d['outreach_readiness'],'DO_NOT_CONTACT');self.assertNotEqual(d['action'],'CONTACT')

    def test_07_no_vacancy_does_not_set_radar_or_reference(self):
        d=self.decide(opportunity=self.no_public_vacancy());self.assertEqual(d['purpose'],'POTENTIAL_SUPERVISOR');self.assertNotEqual(d['action'],'RADAR');self.assertEqual(d['scientific_relevance'],'RELEVANT')

    def test_08_general_application_route_cannot_be_scientific_basis(self):
        text='The doctoral program accepts general applications through its admissions portal.'
        cid=self.add_observation('VACANCY',text,text)
        opportunity=dict(status='GENERAL_APPLICATION_ROUTE',claim_ids=[cid],question_ids=[],funding_status='UNKNOWN',funding_claim_ids=[])
        p=self.proposal(relevance=[cid],opportunity=opportunity)
        file,a,b=self.emitted(p,p['packet_hash'])
        with self.assertRaisesRegex(ValueError,'subject-scoped science'):r.commit_decision(self.run,self.folder,file,self.trace,a,b)
        d=self.decide(opportunity=opportunity)
        self.assertEqual(d['scientific_relevance'],'RELEVANT');self.assertEqual(d['opportunity']['status'],'GENERAL_APPLICATION_ROUTE')

    def test_09_mode_c_bridge_confirmation_no_vacancy_can_contact(self):
        self.run['mode']='C';d=self.decide();self.assertEqual(d['outreach_readiness'],'CONTACT_READY')

    def test_10_mode_c_mismatch_open_vacancy_still_no_contact(self):
        self.run['mode']='C'
        ref=self.add_inference('RELEVANCE','Retain this fixture as a methodological reference, not the proposed supervisory route.',['C001'])
        d=self.decide(science='REFERENCE_ONLY',relevance=[ref],opportunity=self.open_opportunity());self.assertEqual(d['outreach_readiness'],'DO_NOT_CONTACT');self.assertEqual(d['purpose'],'SCIENTIFIC_REFERENCE')

    def test_11_historical_contract_preserved_without_mutation(self):
        # The real 35 are checked read-only in the audit; this unit test checks schema selection.
        legacy=copy.deepcopy(self.run);legacy['contract']=r.SEMANTIC_CONTRACT;legacy.pop('objective_snapshot');legacy.pop('evidence_origin')
        legacy['claims']=[c for c in legacy['claims'] if c['claim_type']!='SUPERVISION'];legacy['subjects'][0]['identity_claim_ids']=['C005']
        before=r.canonical(legacy);r.validate(legacy,self.folder);self.assertEqual(r.canonical(legacy),before)

    def test_12_new_contract_axes_remain_independent(self):
        p=self.proposal();prior=r.supervisor.project(self.run,copy.deepcopy(p),r.geography(self.run))
        opp=self.open_opportunity();p=self.proposal(opportunity=opp);after=r.supervisor.project(self.run,copy.deepcopy(p),r.geography(self.run))
        self.assertEqual(prior['scientific_relevance'],after['scientific_relevance']);self.assertEqual(prior['outreach_readiness'],after['outreach_readiness']);self.assertNotEqual(prior['opportunity']['status'],after['opportunity']['status'])

    def test_plausible_supervision_is_not_willingness(self):
        d=self.decide(sup='SUPERVISION_PLAUSIBLE');self.assertEqual(d['outreach_readiness'],'CONTACT_READY');self.assertIn('not willingness',d['rationale'])

    def test_new_rationale_cannot_contain_unreviewed_fact(self):
        self.decide();self.run['decision']['rationale']='The professor guarantees funding and admission.'
        with self.assertRaisesRegex(ValueError,'Decision prose must be projected'):r.validate(self.run,self.folder)

    def test_readiness_is_projected_not_caller_prefilled(self):
        p=self.proposal();p['outreach_readiness']='CONTACT_READY';file,a,b=self.emitted(p,p['packet_hash'])
        with self.assertRaisesRegex(ValueError,'Expected keys'):r.commit_decision(self.run,self.folder,file,self.trace,a,b)

    def test_reused_semantic_evidence_and_receipts_need_no_refetch(self):
        legacy=copy.deepcopy(self.run);legacy['contract']=r.SEMANTIC_CONTRACT;legacy.pop('objective_snapshot');legacy.pop('evidence_origin');legacy['claims']=[c for c in legacy['claims'] if c['claim_type']!='SUPERVISION']
        (self.folder/'run.json').write_text(json.dumps(legacy),encoding='utf-8')
        # Existing signed fixture reviews still bind this run ID and unchanged claims.
        before={p.relative_to(self.folder).as_posix():r.digest(p.read_bytes()) for p in self.folder.rglob('*') if p.is_file()}
        target=Path(self.tmp.name)/'supervisor-copy'
        with patch.object(r,'urlopen',side_effect=AssertionError('No network')):out=r.prepare_supervisor_review(self.folder,target,'Reinterpret supervisor decision; no new research','FIXTURE')
        copied=r.read_json(target/'run.json');r.validate(copied,target)
        self.assertEqual(out['reused_claim_reviews'],4);self.assertIsNone(copied['decision']);self.assertEqual(copied['contract'],r.SUPERVISOR_CONTRACT)
        after={p.relative_to(self.folder).as_posix():r.digest(p.read_bytes()) for p in self.folder.rglob('*') if p.is_file()};self.assertEqual(before,after)
        copied['claims'][0]['proposition']='A different asserted method.'
        with self.assertRaises(ValueError):r.validate(copied,target)

    def test_2_1_source_authenticity_still_fails_closed(self):
        self.run['questions'][2].update(state='OPEN',closure_reason=None)
        a=r.reserve(self.run,'Q003','READ','https://arxiv.org/abs/2505.11200','untrusted builder')
        with self.assertRaisesRegex(ValueError,'Caller-supplied bytes'):
            r.capture(self.run,self.folder,a,b'<html>Invented geometric robot abstract and title.</html>',a['target'],a['target'],'Invented paper','SCHOLARLY_PRIMARY','text/html','HTTP_BYTES',None,None)

    def test_new_raw_source_and_preference_tamper_detected(self):
        original=(self.folder/'sources/S001.raw').read_bytes()
        (self.folder/'sources/S001.raw').write_bytes(original+b' fake')
        with self.assertRaisesRegex(ValueError,'raw hash mismatch'):r.validate(self.run,self.folder)
        (self.folder/'sources/S001.raw').write_bytes(original)
        (self.folder/'scientific-objective.md').write_text('A changed objective.',encoding='utf-8')
        with self.assertRaisesRegex(ValueError,'preference snapshot hash'):r.validate(self.run,self.folder)

    def test_init_defaults_to_new_contract(self):
        target=Path(self.tmp.name)/'new-init'
        result=subprocess.run([sys.executable,str(ROOT/'scripts/research.py'),'init','--run',str(target),'--subject','Offline toy lead','--request','Fixture initialization only'],capture_output=True,text=True,encoding='utf-8')
        self.assertEqual(result.returncode,0,result.stderr);run=r.read_json(target/'run.json');self.assertEqual(run['contract'],r.SUPERVISOR_CONTRACT);self.assertEqual(run['claims'],[])

    def test_unresolved_affiliation_does_not_manufacture_reference_only(self):
        self.run['destination']=dict(country_code=None,institution=None,location_claim_id=None,basis='UNRESOLVED',user_location_statement=None)
        d=self.decide();self.assertEqual(d['scientific_relevance'],'RELEVANT');self.assertEqual(d['purpose'],'POTENTIAL_SUPERVISOR');self.assertEqual(d['outreach_readiness'],'VERIFY_DESTINATION_FIRST')

    def test_admin_premise_cannot_be_laundered_through_fit(self):
        cid=self.add_inference('FIT','The advertised vacancy allegedly establishes a scientific bridge.',['C003'],route='EXPERTISE_TO_NEW_METHOD')
        p=self.proposal(relevance=[cid]);p['routes']=[dict(route='EXPERTISE_TO_NEW_METHOD',claim_ids=[cid])]
        file,a,b=self.emitted(p,p['packet_hash'])
        with self.assertRaisesRegex(ValueError,'Administrative/opportunity claim'):r.commit_decision(self.run,self.folder,file,self.trace,a,b)

    def test_inaccessible_vacancy_page_is_unknown_not_a_negative_search(self):
        opportunity=self.no_public_vacancy();self.run['actions'][-1]['outcome']='FAILED'
        p=self.proposal(opportunity=opportunity);file,a,b=self.emitted(p,p['packet_hash'])
        with self.assertRaisesRegex(ValueError,'successful recorded search/read'):r.commit_decision(self.run,self.folder,file,self.trace,a,b)

if __name__=='__main__':unittest.main()
