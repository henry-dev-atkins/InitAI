"""File-backed workflow compiler and scheduler. Python 3.11+, standard library only."""
from __future__ import annotations
import contextlib, hashlib, json, os, re, secrets, tempfile, time, tomllib, subprocess, sys, stat
from pathlib import Path

class Error(Exception): pass
ID = re.compile(r'^[a-zA-Z0-9][a-zA-Z0-9_-]{0,79}$')
TERMINAL = {'completed','failed','cancelled','exhausted'}
SUCCESS = {'pass','done'}

def require(ok, msg):
    if not ok: raise Error(msg)

def ident(x):
    require(isinstance(x,str) and ID.fullmatch(x), f'Invalid identifier: {x!r}')
    return x

def read(path):
    text=path.read_text(encoding='utf-8-sig')
    def unique(pairs):
        result={}
        for key,value in pairs:
            require(key not in result,f'Duplicate JSON key: {key}')
            result[key]=value
        return result
    def invalid(value): raise Error(f'Non-finite JSON value: {value}')
    return tomllib.loads(text) if path.suffix=='.toml' else json.loads(text,object_pairs_hook=unique,parse_constant=invalid)

def save(path, data):
    path.parent.mkdir(parents=True,exist_ok=True)
    fd,tmp=tempfile.mkstemp(dir=path.parent,prefix='.tmp-')
    try:
        with os.fdopen(fd,'w',encoding='utf-8') as f:
            json.dump(data,f,indent=2,ensure_ascii=False,allow_nan=False); f.write('\n'); f.flush(); os.fsync(f.fileno())
        os.replace(tmp,path)
    finally:
        if os.path.exists(tmp): os.unlink(tmp)

def digest(data):
    return hashlib.sha256(json.dumps(data,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def topo(nodes):
    remaining=set(nodes); order=[]
    while remaining:
        ready=sorted(x for x in remaining if set(nodes[x]['depends_on'])<=set(order))
        require(ready,'Cyclic dependency or unresolved dependency')
        order.extend(ready); remaining.difference_update(ready)
    return order

def ancestors(nodes,n):
    a=set(); todo=list(nodes[n]['depends_on'])
    while todo:
        x=todo.pop()
        if x not in a: a.add(x); todo.extend(nodes[x]['depends_on'])
    return a

def linked(path):
    if path.is_symlink(): return True
    try: return bool(getattr(path.lstat(),'st_file_attributes',0)&getattr(stat,'FILE_ATTRIBUTE_REPARSE_POINT',1024))
    except FileNotFoundError: return False

def scope(root,p):
    require(isinstance(p,str) and p and p==p.strip() and not any(c in p for c in '\\:*?[]<>|\x00\r\n') and not p.startswith('/'),f'Invalid scope: {p!r}')
    require(not any(x in ('','..') for x in p.split('/')),f'Invalid scope: {p!r}')
    if p=='.': return '.'
    require('.' not in p.split('/'),f'Invalid scope: {p!r}')
    cur=root
    for part in p.split('/'):
        cur=cur/part
        require(not linked(cur),f'Linked scope prohibited: {p}')
    require(cur.resolve().is_relative_to(root.resolve()),f'Outside repository: {p}')
    return p

def overlaps(a,b):
    a,b=a.casefold(),b.casefold()  # conservative on case-sensitive filesystems too
    return a=='.' or b=='.' or a==b or a.startswith(b+'/') or b.startswith(a+'/')

def within(path, root):
    path, root = path.casefold(), root.casefold()
    return root == "." or path == root or path.startswith(root + "/")

def conflicts(a,b):
    return bool(set(a.get('resources',[])) & set(b.get('resources',[]))) or any(overlaps(x,y) for x in a['write'] for y in b['read']+b['write']) or any(overlaps(x,y) for x in a['read'] for y in b['write'])

def markdown_description(path):
    lines=path.read_text(encoding='utf-8-sig').splitlines()
    if lines and lines[0].strip()=='---':
        for l in lines[1:]:
            if l.strip()=='---': break
            if l.startswith('description:'): return l.split(':',1)[1].strip().strip('"\'')
    return next((l.strip('# ') for l in lines if l.strip()),path.parent.name)

class Engine:
    def __init__(self,root):
        self.root=Path(root).resolve(); self.space=self.root/'.codex'/'ai_space'; self.runtime=self.space/'sessions'; self.db=self.runtime/'state.json'
        scope(self.root,'.codex/ai_space/sessions/state.json')
        scope(self.root,'.codex/ai_space/engine')
        self.stages=read(self.space/'engine'/'stages.toml')['stages']
        self.policy=read(self.space/'engine'/'policy.toml')
    def registry(self):
        contracts=read(self.space/'engine'/'skill-contracts.json'); skills={}; agents={'self':{'description':'Current orchestrating agent','effects':['read','write'],'path':None}}
        for p in sorted((self.root/'.agents'/'skills').rglob('SKILL.md')):
            rel=scope(self.root,p.relative_to(self.root).as_posix())
            content=p.read_text(encoding='utf-8-sig'); match=re.search(r'^name:\s*([^\n]+)',content.split('---',2)[1] if content.startswith('---') else '',re.M)
            require(match is not None,f'Missing skill name: {rel}')
            k=ident(match.group(1).strip().strip('\"\'')); require(k not in skills,f'Duplicate skill: {k}')
            skills[k]={'description':markdown_description(p),'path':rel,'supports':contracts.get(k,[])}
        for p in sorted((self.root/'.codex'/'agents').glob('*.toml')):
            data=read(p); k=data.get('name',p.stem); ident(k)
            require(k not in agents,f'Duplicate agent: {k}')
            # Unknown imported personas default to read-only until explicitly authorised.
            caps=self.policy.get('agent_effects',{}).get(k,['read']); require('write' not in caps or data.get('sandbox_mode')=='workspace-write',f'Write capability requires workspace-write persona: {k}')
            agents[k]={'description':data.get('description',''),'path':p.relative_to(self.root).as_posix(),'effects':caps}
        return {'stages':self.stages,'skills':skills,'agents':agents}
    def library(self):
        found={}
        for bucket in ('standard','project','discovered'):
            for p in sorted((self.space/'workflows'/bucket).glob('*')):
                if p.suffix not in ('.toml','.json'): continue
                w=read(p); k=ident(w['workflow']['id']); require(k not in found,f'Duplicate workflow id {k}')
                found[k]=(p,w,bucket)
        return found
    def load_workflow(self,ref):
        lib=self.library()
        if ref in lib: return lib[ref][1]
        p=Path(ref); p=p if p.is_absolute() else self.root/p; require(p.is_file() and p.resolve().is_relative_to(self.root),f'Unknown or external workflow: {ref}'); scope(self.root,p.resolve().relative_to(self.root).as_posix()); return read(p)
    def compile(self,w,stack=()):
        require(isinstance(w,dict) and set(w)<= {'workflow','inputs','nodes','completion','repeat'},'Unknown workflow fields'); wid=ident(w['workflow']['id']); require(w['workflow'].get('engine','graph')=='graph','Use the specialised convergence runner for spec-convergence'); require(wid not in stack,'Recursive workflow reference'); require(len(stack)<5,'Workflow nesting too deep')
        reg=self.registry(); inputs=w.get('inputs',{}); req=inputs.get('required',[]); opt=inputs.get('optional',[])
        require(isinstance(req,list) and isinstance(opt,list) and all(isinstance(x,str) and ID.fullmatch(x) for x in req+opt) and len(set(req+opt))==len(req+opt),'Invalid workflow input declaration')
        raw=w.get('nodes',{}); require(isinstance(raw,dict) and raw,'Workflow has no nodes'); nodes={}; aliases={}; pending=[]
        for n,x in raw.items():
            ident(n); require(isinstance(x,dict),f'{n}: invalid node'); require(set(x)<= {'stage','skills','agent','executor','depends_on','inputs','read','write','resources','independent_of','objective','max_attempts','workflow','allow_untyped_skills','profile'},f'{n}: unknown fields'); deps=x.get('depends_on',[]); bind=x.get('inputs',{})
            require(isinstance(deps,list) and len(set(deps))==len(deps) and all(isinstance(d,str) and d in raw for d in deps),f'{n}: unknown dependency'); require(isinstance(bind,dict) and all(isinstance(v,str) for v in bind.values()),f'{n}: invalid input bindings')
            if 'workflow' in x:
                require(set(x)<= {'workflow','depends_on','inputs'},f'{n}: invalid subworkflow override')
                child=self.compile(self.load_workflow(x['workflow']),stack+(wid,)); require(not child['repeat'],f'{n}: nested repetition is not supported; use a separate run')
                require(set(child['required'])<=set(bind)<=set(child['required']+child['optional']),f'{n}: invalid subworkflow bindings')
                childnodes=child['nodes']; prefix=n+'__'; aliases[n]=prefix+child['terminal'];
                for cn,cv in childnodes.items():
                    nn=prefix+cn; ident(nn); require(nn not in nodes and nn not in raw,f'Node collision: {nn}')
                    new=json.loads(json.dumps(cv)); new['depends_on']=[prefix+d for d in cv['depends_on']]; new['independent_of']=[prefix+d for d in cv['independent_of']]; new['inputs']={}
                    for k,v in cv['inputs'].items():
                        if v.startswith('$input.'):
                            key=v[7:]; require(key in bind,f'{n}: missing nested binding {key}'); new['inputs'][k]=bind[key]; pending.append((nn,k,bind[key]))
                        else: new['inputs'][k]=prefix+v
                    if not cv['depends_on']: new['external_deps']=deps
                    nodes[nn]=new
                continue
            s=x.get('stage'); require(s in self.stages,f'{n}: unknown stage {s}'); contract=self.stages[s]; skills=x.get('skills',[])
            require(isinstance(skills,list) and skills and len(set(skills))==len(skills) and all(k in reg['skills'] for k in skills),f'{n}: unknown, missing or duplicate skills'); require(any(s in reg['skills'][k]['supports'] for k in skills) or x.get('allow_untyped_skills') is True,f'{n}: no registered skill supports {s}; review contracts or explicitly allow untyped skills')
            agent=x.get('agent','self'); mode=x.get('executor','local' if agent=='self' else 'delegated'); require(agent in reg['agents'] and ((agent=='self' and mode=='local') or (agent!='self' and mode=='delegated')),f'{n}: invalid agent/executor')
            require(contract['effect'] in reg['agents'][agent]['effects'],f'{n}: agent lacks {contract["effect"]} capability')
            r=x.get('read',['.']); wr=x.get('write',['$write_scope'] if contract['effect']=='write' else []); require(isinstance(r,list) and isinstance(wr,list),f'{n}: invalid scopes'); require(contract['effect']=='write' or not wr,f'{n}: read stage cannot write'); require(contract['effect']!='write' or wr,f'{n}: write stage needs scope')
            ind=x.get('independent_of',[]); require(isinstance(ind,list) and all(i in raw for i in ind),f'{n}: bad independence reference')
            expected=contract.get('inputs',['objective']); require(set(expected)<=set(bind),f'{n}: missing stage inputs {set(expected)-set(bind)}')
            resources=x.get('resources',[]); require(isinstance(resources,list) and len(set(resources))==len(resources) and all(isinstance(v,str) and ID.fullmatch(v) for v in resources),f'{n}: invalid resources')
            profile=x.get('profile','standard'); require(profile in self.policy.get('profiles',{}),f'{n}: invalid executor profile')
            nodes[n]={'stage':s,'skills':skills,'agent':agent,'executor':mode,'depends_on':deps,'inputs':bind,'output':contract['output'],'effect':contract['effect'],'read':[scope(self.root,p) for p in r],'write':[p if p=='$write_scope' else scope(self.root,p) for p in wr],'resources':resources,'profile':profile,'independent_of':ind,'objective':x.get('objective',''),'max_attempts':x.get('max_attempts',1),'gate':contract.get('gate',False),'origin':wid}
            require(type(nodes[n]['max_attempts']) is int and 1<=nodes[n]['max_attempts']<=5,f'{n}: invalid max_attempts'); aliases[n]=n
        for n,x in nodes.items():
            if n in raw:
                x['depends_on']=[aliases[d] for d in x['depends_on']]; x['independent_of']=[aliases[d] for d in x['independent_of']]
                x['inputs']={k:(v if v.startswith('$input.') else aliases.get(v.split('.')[0],v.split('.')[0])+'.'+v.split('.',1)[1] if '.' in v else v) for k,v in x['inputs'].items()}
            elif 'external_deps' in x: x['depends_on'] += [aliases[d] for d in x.pop('external_deps')]
        for n,k,v in pending:
            if not v.startswith('$input.') and '.' in v: nodes[n]['inputs'][k]=aliases.get(v.split('.')[0],v.split('.')[0])+'.'+v.split('.',1)[1]
        require(len(nodes)<=self.policy.get('max_nodes',100),'Too many nodes')
        order=topo(nodes)
        for n,x in nodes.items():
            a=ancestors(nodes,n); require(set(x['independent_of'])<=a,f'{n}: independence target must be an ancestor'); require(not x['independent_of'] or x['executor']=='delegated',f'{n}: independent review requires a delegated executor')
            for k,v in x['inputs'].items():
                if v.startswith('$input.'):
                    require(v[7:] in req+opt,f'{n}: undeclared workflow input {v}')
                else:
                    parts=v.split('.'); require(len(parts)==2 and parts[0] in a and nodes[parts[0]]['output']==parts[1],f'{n}: invalid artifact binding {v}')
        terminal=aliases.get(w.get('completion',{}).get('node')); require(terminal in nodes and nodes[terminal]['gate'], 'Completion must name a gate stage'); require(ancestors(nodes,terminal)==set(nodes)-{terminal},'All nodes must lead to completion gate')
        repeat=w.get('repeat');
        if repeat:
            require(type(repeat.get('max_iterations')) is int and 2<=repeat['max_iterations']<=10,'Repeat must be bounded (2–10)')
        return {'id':wid,'required':req,'optional':opt,'nodes':nodes,'order':order,'terminal':terminal,'repeat':repeat,'description':w['workflow'].get('description','')}
    @contextlib.contextmanager
    def transaction(self):
        from coordination import project_lock
        scope(self.root,'.codex/ai_space/sessions/state.json')
        with project_lock(self.root):
            state=read(self.db) if self.db.exists() else {'runs':{}}
            yield state
            save(self.db,state)

    def _legacy_busy(self):
        from coordination import convergence_claims
        return bool(convergence_claims(self.root))

    def _inventory(self,paths=None):
        """Hash active regular files without following linked directories. Control results are excluded."""
        out={}
        for base,dirs,files in os.walk(self.root,followlinks=False):
            here=Path(base)
            for d in list(dirs):
                child=here/d; rel=child.relative_to(self.root).as_posix()
                if d in {'.git','__pycache__','.pytest_cache','.ruff_cache'} or rel in {'temp','.codex/ai_space/sessions','.codex/ai_space/learning_candidates','.codex/ai_space/workflows/discovered'}:
                    dirs.remove(d); continue
                if linked(child):
                    dirs.remove(d); out[rel]='linked:'+str(os.readlink(child) if child.is_symlink() else child.resolve())
            for f in files:
                child=here/f; rel=child.relative_to(self.root).as_posix()
                if paths is not None and not any(overlaps(rel,x) for x in paths): continue
                if linked(child): out[rel]='linked:'+str(os.readlink(child) if child.is_symlink() else child.resolve()); continue
                if child.is_file():
                    h=hashlib.sha256()
                    with child.open('rb') as handle:
                        for chunk in iter(lambda:handle.read(1024*1024),b''): h.update(chunk)
                    out[rel]=h.hexdigest()
        return out

    def _changed(self,before,after):
        return sorted(k for k in set(before)|set(after) if before.get(k)!=after.get(k))

    def _protected(self,p):
        return any(overlaps(p,x) for x in ('.git','.codex/ai_space/sessions','.codex/ai_space/learning_candidates','.codex/ai_space/AI_LEARNINGS.md','.codex/ai_space/engine','.codex/ai_space/workflows'))

    def _bound_graph(self,g,write_scope,spec_edit):
        for n,x in g['nodes'].items():
            if x['effect']=='write':
                require(write_scope or '$write_scope' not in x['write'],f'{n}: supply explicit --write-scope PATH for write stages')
                x['write']=[z for p in x['write'] for z in (write_scope if p=='$write_scope' else [p])]
                require(not write_scope or all(any(within(p,w) for w in write_scope) for p in x['write']),f'{n}: template write scope exceeds caller authority')
                require(x['write'] and all(not self._protected(p) for p in x['write']),f'{n}: write scope includes protected control state; choose precise paths')
                require(all(not overlaps(p,'.codex/ai_space/SPEC.md') or spec_edit for p in x['write']),f'{n}: explicit human spec-edit authority required')
        return g

    def _run(self,state,rid):
        require(rid in state['runs'],f'Unknown run {rid}'); return state['runs'][rid]
    def _event(self,r,event,**kwargs): r['events'].append({'time':time.time(),'event':event,**kwargs})
    def _new_nodes(self,g): return {n:{'status':'pending','attempts':0} for n in g['nodes']}
    def _fingerprints(self,g):
        reg=self.registry(); paths={self.space/'engine'/'stages.toml',self.space/'engine'/'policy.toml',self.space/'engine'/'skill-contracts.json'}
        for n in g['nodes'].values():
            for k in n['skills']:
                p=self.root/reg['skills'][k]['path']; paths.update(q for q in p.parent.rglob('*') if q.is_file() and not q.is_symlink())
            a=reg['agents'][n['agent']]['path'];
            if a: paths.add(self.root/a)
        return {p.relative_to(self.root).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(paths)}
    def _check_fingerprints(self,r):
        for p,h in r['fingerprints'].items():
            f=self.root/p; require(f.is_file() and hashlib.sha256(f.read_bytes()).hexdigest()==h,f'Capability changed during run: {p}; start a fresh run')
    def start(self,w,inputs,retain=True,write_scope=(),spec_edit=False):
        g=self._bound_graph(self.compile(w),[scope(self.root,p) for p in write_scope],spec_edit); require(isinstance(inputs,dict) and set(g['required'])<=set(inputs)<=set(g['required']+g['optional']),'Missing or unexpected run inputs'); require(all(inputs[k] not in (None,'') for k in g['required']),'Empty required run input')
        rid='run-'+secrets.token_hex(6)
        with self.transaction() as state:
            require(not self._legacy_busy(),'A convergence claim is active; finish or release it first')
            template_id=self.retain(w,g) if retain else g['id']
            r={'id':rid,'template_id':template_id,'graph':g,'graph_hash':digest(g),'inputs':inputs,'status':'running','iteration':1,'nodes':self._new_nodes(g),'history':[],'events':[],'fingerprints':self._fingerprints(g),'created':time.time(),'inventory':self._inventory(),'spec_edit':spec_edit}; state['runs'][rid]=r; self._event(r,'started')
        return rid
    def retain(self,w,g):
        # Only parameterised definitions; concrete node objectives can be task-specific, so don't auto-promote.
        lib=self.library(); wid=g['id']; h=digest(w)
        if wid in lib and digest(lib[wid][1])==h: return wid
        # Retain exact definition as a candidate; metadata for task-specific text must be reviewed.
        new=json.loads(json.dumps(w)); new['workflow']['id']=wid[:55]+'-'+h[:12]; new['workflow']['status']='discovered'; new['workflow']['review_required']=True
        p=self.space/'workflows'/'discovered'/(new['workflow']['id']+'.json')
        if not p.exists(): save(p,new)
        return new['workflow']['id']
    def list_runs(self):
        with self.transaction() as s: return [{'id':r['id'],'workflow':r['graph']['id'],'status':r['status'],'iteration':r['iteration']} for r in s['runs'].values()]
    def get(self,rid):
        with self.transaction() as s: return self._run(s,rid)
    def _ready(self,s,r):
        if r['status']!='running' or self._legacy_busy(): return []
        g=r['graph']; active=[rr['graph']['nodes'][n] for rr in s['runs'].values() for n,v in rr['nodes'].items() if v['status']=='claimed']; limit=self.policy.get('max_active_claims',4)
        if len(active)>=limit: return []
        return [n for n in g['order'] if r['nodes'][n]['status']=='pending' and all(r['nodes'][d]['status']=='completed' for d in g['nodes'][n]['depends_on']) and not any(conflicts(g['nodes'][n],a) for a in active)]
    def ready(self,rid):
        with self.transaction() as s: return self._ready(s,self._run(s,rid))
    def claim(self,rid,n,worker):
        ident(worker)
        with self.transaction() as s:
            r=self._run(s,rid); self._check_fingerprints(r); require(n in self._ready(s,r),f'Node not ready: {n}'); g=r['graph']['nodes'][n]; v=r['nodes'][n]
            require(not any(v.get('worker')==worker and v['status']=='claimed' for rr in s['runs'].values() for v in rr['nodes'].values()),'Worker already has an active claim'); require(all(r['nodes'][d].get('worker')!=worker for d in g['independent_of']),'Independent reviewer must have distinct worker identity')
            for p in g['read']+g['write']: scope(self.root,p)
            current=self._inventory()
            external=self._changed(r['inventory'],current)
            concurrent=[w for rr in s['runs'].values() for nn,vv in rr['nodes'].items() if vv['status']=='claimed' for w in rr['graph']['nodes'][nn]['write']]
            external=[p for p in external if not any(within(p,w) for w in concurrent)]
            prior=[rr for nn,rr in r['graph']['nodes'].items() if r['nodes'][nn]['status']=='completed']
            require(not any(overlaps(p,q) for p in external for rr in prior for q in rr['read']+rr['write']), 'Prior evidence may be stale: pause and resume --restart')
            token=secrets.token_hex(16); v.update(status='claimed',worker=worker,token=token,attempts=v['attempts']+1,started=time.time(),inventory=current); self._event(r,'claimed',node=n,worker=worker)
            values={k:(r['inputs'].get(ref[7:]) if ref.startswith('$input.') else r['nodes'][ref.split('.')[0]]['result']['output']) for k,ref in g['inputs'].items()}
            reg=self.registry(); return {'run':rid,'node':n,'token':token,'worker':worker,**g,'resolved_inputs':values,'previous_attempt':v.get('result'),'previous_iteration':(r['history'][-1]['nodes'].get(n,{}).get('result') if r['history'] else None),'skill_paths':[reg['skills'][k]['path'] for k in g['skills']],'agent_path':reg['agents'][g['agent']]['path'],'result_contract':{'verdict':'pass | done | retry | fail | blocked','output':g['output'],'evidence':'nonempty list of concrete evidence strings for pass/done','changed_files':'exact list of repository files added, moved or modified by this claim','reason':'required for blocked/fail/retry'}}
    def complete(self,rid,n,token,result):
        with self.transaction() as s:
            r=self._run(s,rid); require(n in r['nodes'],'Unknown node'); v=r['nodes'][n]; g=r['graph']['nodes'][n]; require(v['status']=='claimed' and secrets.compare_digest(v['token'],token),'Invalid or stale claim'); self._check_fingerprints(r)
            previous_status=r['status']; require(isinstance(result,dict) and set(result)<= {'verdict','output','evidence','changed_files','reason','measurements'},'Unknown result fields'); verdict=result.get('verdict'); require(verdict in {'pass','done','retry','fail','blocked'},'Invalid verdict'); require(verdict not in SUCCESS or (result.get('output') not in (None,'',[],{}) and isinstance(result.get('evidence'),list) and result['evidence'] and all(isinstance(x,str) and x.strip() for x in result['evidence'])),'Successful result needs nonempty output and evidence'); require(verdict!='done' or g['gate'],'Only gate stages may return done'); require(n!=r['graph']['terminal'] or verdict!='pass','Final gate must explicitly return done');
            if verdict not in SUCCESS: require(isinstance(result.get('reason'),str) and result['reason'].strip(),'Non-success requires a reason')
            current=self._inventory(); changed=self._changed(v['inventory'],current)
            own=[p for p in changed if any(within(p,w) for w in g['write'])]
            other_writes=[w for rr in s['runs'].values() for nn,vv in rr['nodes'].items() if (rr['id'],nn)!=(rid,n) and (vv['status']=='claimed' or vv.get('finished',0)>=v['started']) for w in rr['graph']['nodes'][nn]['write']]
            unexpected=[p for p in changed if p not in own and not any(within(p,w) for w in other_writes)]
            declared=result.get('changed_files',[]); require(isinstance(declared,list) and all(isinstance(p,str) for p in declared),'changed_files must be a list of paths')
            declared=[scope(self.root,p) for p in declared]
            if unexpected or sorted(declared)!=own or any(self._protected(p) for p in own):
                result={'verdict':'blocked','reason':f'Unexpected repository change: outside scope={unexpected}; observed own={own}; declared={declared}','changed_files':own}; verdict='blocked'
            v.pop('inventory',None)
            v.pop('token'); v.update(result=result,finished=time.time()); r['inventory']=current; self._event(r,'result',node=n,verdict=verdict)
            if verdict in SUCCESS:
                v['status']='completed'
                if n==r['graph']['terminal']: r['status']='completed'
            elif verdict=='retry' and previous_status not in {'cancelling','failed','blocked'} and n==r['graph']['terminal'] and r['graph']['repeat']:
                v['status']='failed'
                if r['iteration']>=r['graph']['repeat']['max_iterations']: r['status']='exhausted'
                else: r['history'].append({'iteration':r['iteration'],'nodes':r['nodes']}); r['iteration']+=1; r['nodes']=self._new_nodes(r['graph']); r['status']='running'; self._event(r,'iteration',iteration=r['iteration'])
            elif verdict=='retry' and v['attempts']<g['max_attempts']:
                v['status']='pending'
            elif verdict=='blocked': v['status']='blocked'; r['status']='blocked'
            else: v['status']='failed'; r['status']='failed'
            if previous_status=='cancelling': r['status']='cancelling' if any(x['status']=='claimed' for x in r['nodes'].values()) else 'cancelled'
            elif previous_status in {'failed','blocked','exhausted'}: r['status']=previous_status
            elif previous_status=='pausing' and r['status']=='running': r['status']='pausing' if any(x['status']=='claimed' for x in r['nodes'].values()) else 'paused'
            elif previous_status=='pausing' and r['status']=='pausing' and not any(x['status']=='claimed' for x in r['nodes'].values()): r['status']='paused'
            return r['status']
    def control(self,rid,action,restart=False):
        with self.transaction() as s:
            r=self._run(s,rid); active=any(v['status']=='claimed' for v in r['nodes'].values()); status=r['status']
            if action=='pause': require(status=='running','Only running runs can pause'); r['status']='pausing' if active else 'paused'
            elif action=='resume':
                require(status in {'paused','blocked'} and not active,'Run not resumable'); self._check_fingerprints(r)
                require(not self._legacy_busy(),'A convergence claim is active')
                require(restart or r['inventory']==self._inventory(),'Repository changed since the run paused; restart the graph to refresh evidence')
                # Caller must revalidate prior results against current repository state.
                if restart:
                    r['history'].append({'iteration':r['iteration'],'reason':'resume-revalidate','nodes':r['nodes']}); r['nodes']=self._new_nodes(r['graph']); r['inventory']=self._inventory()
                else:
                    for v in r['nodes'].values():
                        if v['status']=='blocked':
                            require(v['attempts']<r['graph']['nodes'][next(n for n,x in r['nodes'].items() if x is v)]['max_attempts'],'Retry budget exhausted; restart explicitly'); v['status']='pending'
                r['status']='running'
            elif action=='cancel': require(status not in TERMINAL,'Already terminal'); r['status']='cancelling' if active else 'cancelled'
            else: raise Error('Unknown control')
            self._event(r,action); return r['status']
    def release(self,rid,n,token,reason):
        require(isinstance(reason,str) and reason.strip(),'Release requires a reason and stopped worker')
        with self.transaction() as s:
            r=self._run(s,rid); v=r['nodes'][n]
            require(v['status']=='claimed' and secrets.compare_digest(v['token'],token),'Invalid or stale claim')
            v.pop('token'); v.pop('inventory',None); v.update(status='blocked',finished=time.time(),result={'verdict':'blocked','reason':reason})
            active=any(x['status']=='claimed' for x in r['nodes'].values())
            r['status']=('cancelling' if active else 'cancelled') if r['status']=='cancelling' else 'blocked'
            self._event(r,'released',node=n,reason=reason); return r['status']

    def evaluate(self,rid):
        r=self.get(rid); allnodes=[* [h['nodes'] for h in r['history']],r['nodes']]; return {'run':rid,'status':r['status'],'iterations':r['iteration'],'elapsed_seconds':round(time.time()-r['created'],2),'attempts':sum(v['attempts'] for group in allnodes for v in group.values()),'completed_nodes':sum(v['status']=='completed' for v in r['nodes'].values()),'total_nodes':len(r['nodes']),'event_count':len(r['events'])}
