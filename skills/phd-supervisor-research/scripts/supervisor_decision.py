"""Supervisor-centered decision projection. No acquisition or model calls."""

SCIENTIFIC_TYPES={'METHOD','PLATFORM','TRAJECTORY','FIT','RELEVANCE'}
ADMIN_TYPES={'IDENTITY','CURRENT_ROLE','SUPERVISION','VACANCY','FUNDING','ELIGIBILITY','ACCESS'}
PROPOSAL_FIELDS={'scientific_relevance','relevance_claim_ids','supervision','opportunity','claim_ids','routes','review_pending','packet_hash'}

def require(ok,message):
    if not ok: raise ValueError(message)

def claim(run,cid):
    found=[c for c in run['claims'] if c['id']==cid]
    require(len(found)==1,'Unknown/duplicate assessment claim: '+cid)
    return found[0]

def supported(c):return c['status']=='SUPPORTED' and bool(c['review'])

def scientific_basis(run,c,visited=None):
    """Administrative/funding premises cannot manufacture scientific relevance."""
    visited=set() if visited is None else visited
    require(c['id'] not in visited,'Cyclic scientific assessment basis')
    require(c['claim_type'] not in ADMIN_TYPES,'Administrative/opportunity claim cannot be scientific relevance evidence')
    for cid in c['premise_ids']:
        scientific_basis(run,claim(run,cid),visited|{c['id']})

def validate_assessment(run,d):
    subject=run['subjects'][0]['id']
    relevant=[claim(run,cid) for cid in d['relevance_claim_ids']]
    for c in relevant:
        require(c['subject_id']==subject and c['claim_type'] in SCIENTIFIC_TYPES,'Relevance basis must be subject-scoped science, not vacancy/funding/affiliation')
        scientific_basis(run,c)
    science=d['scientific_relevance']
    if science=='RELEVANT':
        require(any(supported(c) and c['claim_type']=='FIT' for c in relevant),'RELEVANT needs a reviewed supported route-specific FIT bridge')
        require(any(rt['route']!='UNRESOLVED' and set(rt['claim_ids'])&set(d['relevance_claim_ids']) for rt in d['routes']),'RELEVANT needs a scientific route linked to its relevance basis')
    elif science=='PLAUSIBLE_RELEVANCE':
        require(any(supported(c) for c in relevant),'Plausible relevance needs verified scientific signal, not an opening alone')
    elif science in ('REFERENCE_ONLY','NOT_RELEVANT'):
        require(any(supported(c) and c['claim_type']=='RELEVANCE' and c['kind']=='INFERENCE' for c in relevant),'Reference-only/mismatch needs a reviewed scoped RELEVANCE inference, never administrative absence')
    else:require(science=='UNRESOLVED','Invalid scientific relevance')

    sup=d['supervision']; cs=[claim(run,cid) for cid in sup['claim_ids']]
    require(all(c['subject_id']==subject and c['claim_type'] in ('SUPERVISION','CURRENT_ROLE','ACCESS') for c in cs),'Supervision basis must address this subject and supervisory/role evidence')
    if sup['status'] in ('CURRENTLY_SUPERVISES_PHD','NOT_A_PHD_SUPERVISOR'):
        require(any(supported(c) and c['claim_type']=='SUPERVISION' and c['kind']=='OBSERVATION' and c['time_scope']=='CURRENT' for c in cs),'Strong supervision state needs a current reviewed SUPERVISION observation')
    elif sup['status']=='SUPERVISION_PLAUSIBLE':
        require(any(supported(c) and c['time_scope']=='CURRENT' and c['claim_type'] in ('CURRENT_ROLE','SUPERVISION') for c in cs),'Plausible supervision needs reviewed current academic-role/supervision evidence')
    else:require(sup['status'] in ('SUPERVISION_UNVERIFIED','UNKNOWN'),'Invalid supervision state')

    opp=d['opportunity']; ocs=[claim(run,cid) for cid in opp['claim_ids']]
    require(all(c['subject_id']==subject and c['claim_type'] in ('VACANCY','FUNDING','ELIGIBILITY') for c in ocs),'Opportunity basis must be separately scoped administrative claims')
    status=opp['status']
    if status in ('OPEN_PHD_VACANCY','GENERAL_APPLICATION_ROUTE','KNOWN_FUNDING_ROUTE'):
        typ='FUNDING' if status=='KNOWN_FUNDING_ROUTE' else 'VACANCY'
        require(any(supported(c) and c['claim_type']==typ and c['time_scope']=='CURRENT' for c in ocs),'Positive opportunity state needs reviewed current official '+typ+' evidence')
    elif status=='NO_PUBLIC_VACANCY_FOUND':
        qs=[q for q in run['questions'] if q['id'] in opp['question_ids']]
        require(qs and len(qs)==len(opp['question_ids']),'No-vacancy finding needs bounded search question IDs')
        require(all(q['area']=='OPPORTUNITY' and q['state'] in ('ANSWERED','UNRESOLVED') and q['search_scope'] and q['coverage']!='NOT_SEARCHED' for q in qs),'No-vacancy finding needs recorded opportunity-search scope, not absence from a dossier')
        require(all(any(a['question_id']==q['id'] and a['outcome']=='OK' for a in run['actions']) for q in qs),'No-vacancy finding requires a successful recorded search/read; inaccessible sources mean UNKNOWN')
    else:require(status in ('NOT_CHECKED','UNKNOWN'),'Invalid opportunity status')
    if status=='NOT_CHECKED':require(not opp['claim_ids'] and not opp['question_ids'],'Unchecked opportunity cannot carry findings')
    for qid in opp['question_ids']:require(any(q['id']==qid for q in run['questions']),'Unknown opportunity question')
    funding=[claim(run,cid) for cid in opp['funding_claim_ids']]
    require(all(c['subject_id']==subject and c['claim_type']=='FUNDING' for c in funding),'Funding must have its own official claim basis')
    if opp['funding_status']=='CONFIRMED':
        require(any(supported(c) and c['time_scope']=='CURRENT' for c in funding),'Confirmed funding needs a reviewed current funding claim')
    elif opp['funding_status']=='NOT_CHECKED':require(not funding,'Unchecked funding cannot cite a funding result')
    else:require(opp['funding_status']=='UNKNOWN','Invalid funding status')
    required=set(d['relevance_claim_ids']+sup['claim_ids']+opp['claim_ids']+opp['funding_claim_ids'])
    require(required<=set(d['claim_ids']),'Decision must disclose all axis basis claims')

def readiness(run,d,geography):
    """Deliberately reads NO opportunity/funding fields, questions or web outcomes."""
    if run['subjects'][0]['kind']!='PERSON':return 'KEEP_ON_RADAR'
    if d['scientific_relevance'] in ('REFERENCE_ONLY','NOT_RELEVANT'):return 'DO_NOT_CONTACT'
    if d['scientific_relevance'] in ('PLAUSIBLE_RELEVANCE','UNRESOLVED') or d['review_pending']:return 'DEEPEN_SCIENCE_FIRST'
    if d['supervision']['status']=='NOT_A_PHD_SUPERVISOR':return 'DO_NOT_CONTACT'
    if geography['status']=='BLOCKED':return 'DO_NOT_CONTACT'
    if run['subjects'][0]['identity']!='RESOLVED':return 'VERIFY_IDENTITY_FIRST'
    if geography['status']=='UNRESOLVED':return 'VERIFY_DESTINATION_FIRST'
    if d['supervision']['status'] in ('SUPERVISION_UNVERIFIED','UNKNOWN'):return 'VERIFY_SUPERVISION_FIRST'
    return 'CONTACT_READY'

def project(run,d,geography):
    validate_assessment(run,d)
    state=readiness(run,d,geography)
    d['outreach_readiness']=state; d['geography']=geography
    science=d['scientific_relevance']
    d['purpose']='DISCOVERY_LEAD' if run['subjects'][0]['kind']!='PERSON' else ('SCIENTIFIC_REFERENCE' if science in ('REFERENCE_ONLY','NOT_RELEVANT') else 'POTENTIAL_SUPERVISOR')
    if state=='CONTACT_READY':action='CONTACT'
    elif science=='NOT_RELEVANT' and run['subjects'][0]['identity']=='RESOLVED':action='DISCARD'
    elif state in ('DO_NOT_CONTACT','KEEP_ON_RADAR'):action='RADAR'
    else:action='INVESTIGATE'
    d['action']=action
    facts=[]
    for cid in d['claim_ids']:
        c=claim(run,cid)
        if supported(c):facts.append(f'{cid} '+('observation: ' if c['kind']=='OBSERVATION' else 'reviewed inference: ')+c['proposition'])
    unknowns=[f'{q["id"]} unresolved: {q["question"]}' for q in run['questions'] if q['state']!='ANSWERED']
    d['rationale']='Scientific supervisor relevance: '+science+'. Supervision: '+d['supervision']['status']+(' (bounded inference, not willingness to accept the candidate)' if d['supervision']['status']=='SUPERVISION_PLAUSIBLE' else '')+'. Outreach readiness: '+state+'. '+(' '.join(facts+unknowns) or 'No established factual claim.')
    next_steps={
        'CONTACT_READY':'Prepare a scientifically grounded supervisor inquiry from reviewed works and the candidate-specific bridge. Public vacancy/funding is not a prerequisite. Send only with the candidate\'s explicit instruction.',
        'DEEPEN_SCIENCE_FIRST':'Resolve only the scientific bridge uncertainty that could change whether a supervisor conversation is worthwhile; use bounded Mode C if necessary.',
        'VERIFY_SUPERVISION_FIRST':'Check the smallest official indication of doctoral supervision or plausible supervisory capacity that could justify a supervisor conversation.',
        'VERIFY_IDENTITY_FIRST':'Resolve this person\'s identity from official/local identity evidence before preparing destination-directed contact; preserve the independent scientific signal.',
        'VERIFY_DESTINATION_FIRST':'Verify current affiliation/country only to apply the run geographic policy; this is not a vacancy or scientific-fit gate.',
        'KEEP_ON_RADAR':'Retain the discovery lead; identify a particular potential supervisor before applying person-level outreach readiness.',
        'DO_NOT_CONTACT':('Current run geography blocks PhD-destination outreach. Preserve scientific relevance and reference/network value separately; reconsider only after an explicit policy change.' if geography['status']=='BLOCKED' and science not in ('REFERENCE_ONLY','NOT_RELEVANT') else 'Do not prepare a PhD-supervisor inquiry on this scoped assessment; retain any concrete scientific-reference value without inventing a mismatch from missing vacancies.')}
    d['next_action']=next_steps[state]
    d['unknown_question_ids']=[q['id'] for q in run['questions'] if q['state']!='ANSWERED']
    d['stop_reason']='Bounded supervisor decision reached '+state+' with '+str(len(run['actions']))+' external actions. Opportunity/funding information is separate and need not be researched to stop.'
    return d
