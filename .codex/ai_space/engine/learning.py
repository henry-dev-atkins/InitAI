"""Candidate-only writes; promotion is an explicitly authorised human operation."""
from pathlib import Path
import secrets
from core import Error, require, ident, save, read
FIELDS=('observation','evidence','workflow_implication','transferability','proposed_change','destination')

def propose(engine,run,candidate):
    if run != "direct": engine.get(run)
    require(isinstance(candidate,dict),'Candidate must be an object')
    require(set(candidate)==set(FIELDS),'Candidate must contain the six learning fields')
    for k in FIELDS:
        require(isinstance(candidate[k],str) and 0<len(candidate[k].strip())<=1200,f'Invalid candidate {k}')
    require(candidate['destination'] in ('skill','workflow','engine','persona','routing','learnings'),'Invalid learning destination')
    cid='learning-'+secrets.token_hex(6); save(engine.space/'learning_candidates'/(cid+'.json'),{'id':cid,'run':run,'status':'proposed','candidate':candidate}); return cid

def list_candidates(engine):
    return [read(p) for p in sorted((engine.space/'learning_candidates').glob('*.json'))]

def curate(engine,cid,decision,reason,approved=False):
    ident(cid); require(decision in ('reject','reclassify','promote'),'Unknown decision'); require(reason.strip(),'Curation requires a reason'); require(decision!='promote' or approved,'Promotion requires explicit human approval')
    with engine.transaction():
        p=engine.space/'learning_candidates'/(cid+'.json'); data=read(p); require(data['status']=='proposed','Candidate already curated')
        if decision=='promote':
            c=data['candidate']; require(c['destination']=='learnings','Only general guidance may be promoted here; implement or reclassify other proposals'); target=engine.space/'AI_LEARNINGS.md'; current=target.read_text(encoding='utf-8'); require(c['proposed_change'].strip().casefold() not in current.casefold(),'Exact rule already recorded'); entry=f'\n### {cid} — {c["observation"]}\n\n**Trigger:** {c["transferability"]}\n\n**Rule:** {c["proposed_change"]}\n\n**Reason:** {c["workflow_implication"]}\n\n**Evidence:** {c["evidence"]}\n'; require(len(current+entry)<=8000,'Learning budget exceeded: consolidate first')
            # Atomically replace the Markdown file. A crash between this and the status write is detectable by ID.
            import os,tempfile
            fd,tmp=tempfile.mkstemp(dir=target.parent)
            try:
                with os.fdopen(fd,'w',encoding='utf-8') as f: f.write(current+entry); f.flush(); os.fsync(f.fileno())
                os.replace(tmp,target)
            finally:
                if os.path.exists(tmp): os.unlink(tmp)
        data.update(status=decision,curation_reason=reason); save(p,data); return data['status']
