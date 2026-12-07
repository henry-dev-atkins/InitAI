"""File-backed workflow compiler and scheduler. Python 3.11+, standard library only."""
from __future__ import annotations
import contextlib, hashlib, json, os, re, secrets, tempfile, time, tomllib, subprocess, sys, stat
from pathlib import Path

class Error(Exception): pass
ID = re.compile(r'^[a-zA-Z0-9][a-zA-Z0-9_-]{0,79}$')
TERMINAL = {'completed','partial','inconclusive','failed','cancelled','exhausted'}
SUCCESS = {'pass','done'}

def require(ok: object, msg: str) -> None:
    """Reject a violated engine invariant."""
    if not ok:
        raise Error(msg)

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
        # Optional authorised Home Repo manifest propagated to every worker claim.
        self.repository_manifest=None
        scope(self.root,'.codex/ai_space/sessions/state.json')
        scope(self.root,'.codex/ai_space/engine')
        self.stages=read(self.space/'engine'/'stages.toml')['stages']
        self.policy=read(self.space/'engine'/'policy.toml')
        self.contracts=read(self.space/'engine'/'artifact-contracts.json')

    def _scope_value(self,p):
        if isinstance(p,str) and '::' in p:
            from repositories import split_qualified
            split_qualified(p)
            return p
        return scope(self.root,p)

    def _authorised_scopes(self,paths):
        result=[]; manifest={x['id']:x for x in (self.repository_manifest or [])}
        for value in paths:
            if isinstance(value,str) and '::' in value:
                from repositories import split_qualified
                repo,relative=split_qualified(value); require(repo in manifest,'Scope names an unregistered repository'); result.append(f'{repo}::{relative}')
            else: result.append(scope(self.root,value))
        return result
    def registry(self):
        contracts=read(self.space/'engine'/'skill-contracts.json'); skills={}; agents={'self':{'description':'Current orchestrating agent','effects':['read','write'],'path':None}}
        for p in sorted((self.root/'.agents'/'skills').rglob('SKILL.md')):
            rel=scope(self.root,p.relative_to(self.root).as_posix())
            content=p.read_text(encoding='utf-8-sig'); match=re.search(r'^name:\s*([^\n]+)',content.split('---',2)[1] if content.startswith('---') else '',re.M)
            require(match is not None,f'Missing skill name: {rel}')
            k=ident(match.group(1).strip().strip('\"\'')); require(k not in skills,f'Duplicate skill: {k}')
            skills[k]={'description':markdown_description(p),'path':rel,'supports':contracts.get(k,[]) if isinstance(contracts.get(k,[]),list) else contracts[k]['supports'],'contract':contracts.get(k,{}) if isinstance(contracts.get(k),dict) else {}}
        for p in sorted((self.root/'.codex'/'agents').glob('*.toml')):
            data=read(p); k=data.get('name',p.stem); ident(k)
            require(k not in agents,f'Duplicate agent: {k}')
            # Unknown imported personas default to read-only until explicitly authorised.
            caps=self.policy.get('agent_effects',{}).get(k,['read']); capabilities=self.policy.get('agent_capabilities',{}).get(k,[])
            require('write' not in caps or data.get('sandbox_mode')=='workspace-write',f'Write capability requires workspace-write persona: {k}')
            require('web' not in capabilities or k==self.policy.get('web_agent'),f'Web capability is restricted to the browser agent: {k}')
            agents[k]={'description':data.get('description',''),'path':p.relative_to(self.root).as_posix(),'effects':caps,'capabilities':capabilities,'reasoning':data.get('model_reasoning_effort'),'model':data.get('model')}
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
        require(isinstance(w,dict) and set(w)<= {'workflow','inputs','nodes','completion','repeat'},'Unknown workflow fields'); wid=ident(w['workflow']['id']); require(w['workflow'].get('engine','graph')=='graph','Workflow must use the generic graph engine'); require(wid not in stack,'Recursive workflow reference'); require(len(stack)<5,'Workflow nesting too deep')
        reg=self.registry(); inputs=w.get('inputs',{}); req=inputs.get('required',[]); opt=inputs.get('optional',[])
        require(isinstance(req,list) and isinstance(opt,list) and all(isinstance(x,str) and ID.fullmatch(x) for x in req+opt) and len(set(req+opt))==len(req+opt),'Invalid workflow input declaration')
        raw=w.get('nodes',{}); require(isinstance(raw,dict) and raw,'Workflow has no nodes'); nodes={}; aliases={}; pending=[]
        for n,x in raw.items():
            ident(n); require(isinstance(x,dict),f'{n}: invalid node'); require(set(x)<= {'stage','skills','agent','executor','depends_on','inputs','read','write','resources','independent_of','objective','max_attempts','workflow','allow_untyped_skills','profile','when','optional_inputs','recover_from','max_recoveries','input_types','primary_skill','supporting_skills','review_lenses','scratch','reusable_objective','procedure','arm'},f'{n}: unknown fields'); deps=x.get('depends_on',[]); bind=x.get('inputs',{})
            require(isinstance(deps,list) and len(set(deps))==len(deps) and all(isinstance(d,str) and d in raw for d in deps),f'{n}: unknown dependency'); require(isinstance(bind,dict) and all(isinstance(v,str) for v in bind.values()),f'{n}: invalid input bindings')
            if 'workflow' in x:
                require(set(x)<= {'workflow','depends_on','inputs'},f'{n}: invalid subworkflow override')
                child=self.compile(self.load_workflow(x['workflow']),stack+(wid,)); require(not child['repeat'],f'{n}: nested repetition is not supported; use a separate run')
                require(set(child['required'])<=set(bind)<=set(child['required']+child['optional']),f'{n}: invalid subworkflow bindings')
                childnodes=child['nodes']; prefix=n+'__'; aliases[n]=prefix+child['terminal'];
                for cn,cv in childnodes.items():
                    nn=prefix+cn; ident(nn); require(nn not in nodes and nn not in raw,f'Node collision: {nn}')
                    new=json.loads(json.dumps(cv)); new['depends_on']=[prefix+d for d in cv['depends_on']]; new['independent_of']=[prefix+d for d in cv['independent_of']]; new['inputs']={}; new['when']={prefix+k:v for k,v in cv.get('when',{}).items()}; new['recover_from']=prefix+cv['recover_from'] if cv.get('recover_from') else None
                    for k,v in cv['inputs'].items():
                        if v.startswith('$input.'):
                            key=v[7:]; require(key in bind,f'{n}: missing nested binding {key}'); new['inputs'][k]=bind[key]; pending.append((nn,k,bind[key]))
                        else: new['inputs'][k]=prefix+v
                    for field in ('read','write'):
                        require(all(not p.startswith('$input.') or (p[7:] in bind and bind[p[7:]].startswith('$input.')) for p in cv[field]),f'{n}: child scope parameters require direct parent input bindings')
                        new[field]=[bind.get(p[7:],p) if p.startswith('$input.') else p for p in cv[field]]
                        require(all(not p.startswith('$input.') or p[7:] in req+opt for p in new[field]),f'{n}: scope parameter must bind to a parent workflow input')
                    if not cv['depends_on']: new['external_deps']=deps
                    nodes[nn]=new
                continue
            s=x.get('stage'); require(s in self.stages,f'{n}: unknown stage {s}'); contract=self.stages[s]; skills=x.get('skills',[])
            if 'primary_skill' in x:
                require(not skills,f'{n}: choose skills or explicit method roles, not both'); skills=[x['primary_skill'],*x.get('supporting_skills',[]),*x.get('review_lenses',[])]
            require(isinstance(skills,list) and skills and len(set(skills))==len(skills) and all(k in reg['skills'] for k in skills),f'{n}: unknown, missing or duplicate skills'); require(any(s in reg['skills'][k]['supports'] for k in skills) or x.get('allow_untyped_skills') is True,f'{n}: no registered skill supports {s}; review contracts or explicitly allow untyped skills')
            agent=x.get('agent','self'); mode=x.get('executor','local' if agent=='self' else 'delegated'); require(agent in reg['agents'] and ((agent=='self' and mode=='local') or (agent!='self' and mode=='delegated')),f'{n}: invalid agent/executor')
            require(contract['effect'] in reg['agents'][agent]['effects'],f'{n}: agent lacks {contract["effect"]} capability')
            required_capabilities=contract.get('capabilities',[])
            require(all(capability in reg['agents'][agent].get('capabilities',[]) for capability in required_capabilities),f'{n}: agent lacks required capability {required_capabilities}')
            if required_capabilities:
                require(agent==self.policy.get('web_agent'),f'{n}: web capability is restricted to the browser agent')
            require(agent!=self.policy.get('web_agent') or s=='browse',f'{n}: browser agent may only run the browse stage')
            r=x.get('read',['.']); wr=x.get('write',['$write_scope'] if contract['effect']=='write' else []); require(isinstance(r,list) and isinstance(wr,list),f'{n}: invalid scopes'); require(contract['effect']=='write' or not wr,f'{n}: read stage cannot write'); require(contract['effect']!='write' or wr,f'{n}: write stage needs scope')
            ind=x.get('independent_of',[]); require(isinstance(ind,list) and all(i in raw and i!=n for i in ind),f'{n}: bad independence reference')
            arm=x.get('arm'); require(arm is None or (s=='trial' and isinstance(arm,str) and arm.strip()),f'{n}: arm is only valid as nonempty text on trial nodes')
            if s=='trial': require(arm is not None,f'{n}: trial nodes require an explicit arm')
            expected=contract.get('inputs',['objective']); require(set(expected)<=set(bind),f'{n}: missing stage inputs {set(expected)-set(bind)}')
            resources=x.get('resources',[]); require(isinstance(resources,list) and len(set(resources))==len(resources) and all(isinstance(v,str) and ID.fullmatch(v) for v in resources),f'{n}: invalid resources')
            profile=x.get('profile','standard'); require(profile in self.policy.get('profiles',{}),f'{n}: invalid executor profile')
            nodes[n]={'stage':s,'skills':skills,'agent':agent,'executor':mode,'depends_on':deps,'inputs':bind,'output':contract['output'],'effect':contract['effect'],'read':[p if isinstance(p,str) and p.startswith('$input.') else self._scope_value(p) for p in r],'write':[p if p=='$write_scope' or (isinstance(p,str) and p.startswith('$input.')) else self._scope_value(p) for p in wr],'resources':resources,'profile':profile,'independent_of':ind,'arm':arm,'objective':x.get('objective',''),'procedure':x.get('procedure',''),'max_attempts':x.get('max_attempts',1),'gate':contract.get('gate',False),'origin':wid,'when':x.get('when',{}),'optional_inputs':x.get('optional_inputs',[]),'recover_from':x.get('recover_from'),'max_recoveries':x.get('max_recoveries',0),'artifact_schema':self.contracts[s],'input_types':x.get('input_types',{}),'methods':{'primary':skills[0],'supporting':x.get('supporting_skills',skills[1:]),'review_lenses':x.get('review_lenses',[])},'scratch':x.get('scratch',s in ('diagnose','reproduce','baseline','test','validate','experiment','trial','solve','verify-math'))}
            require(type(nodes[n]['max_attempts']) is int and 1<=nodes[n]['max_attempts']<=5,f'{n}: invalid max_attempts'); aliases[n]=n
        for n,x in nodes.items():
            if n in raw:
                x['depends_on']=[aliases[d] for d in x['depends_on']]; x['independent_of']=[aliases[d] for d in x['independent_of']]
                x['when']={aliases.get(k,k):v for k,v in x['when'].items()}; x['recover_from']=aliases.get(x['recover_from'],x['recover_from']); x['inputs']={k:(v if v.startswith('$input.') else aliases.get(v.split('.')[0],v.split('.')[0])+'.'+v.split('.',1)[1] if '.' in v else v) for k,v in x['inputs'].items()}
            elif 'external_deps' in x: x['depends_on'] += [aliases[d] for d in x.pop('external_deps')]
        for n,k,v in pending:
            if not v.startswith('$input.') and '.' in v: nodes[n]['inputs'][k]=aliases.get(v.split('.')[0],v.split('.')[0])+'.'+v.split('.',1)[1]
        require(len(nodes)<=self.policy.get('max_nodes',100),'Too many nodes')
        order=topo(nodes)
        for n,x in nodes.items():
            a=ancestors(nodes,n); require(type(x['scratch']) is bool,f'{n}: scratch must be boolean'); require(not x['independent_of'] or x['executor']=='delegated',f'{n}: independent review requires a delegated executor')
            require(isinstance(x['when'],dict) and set(x['when'])<=set(x['depends_on']) and all(isinstance(v,str) and v for v in x['when'].values()),f'{n}: condition must reference direct dependency and outcome')
            from contracts import BRANCH_OUTCOMES
            require(all(v in BRANCH_OUTCOMES.get(nodes[d]['stage'],set()) for d,v in x['when'].items()),f'{n}: condition refers to an invalid stage outcome')
            require(isinstance(x['procedure'],str),f'{n}: procedure must be text')
            require(isinstance(x['optional_inputs'],list) and set(x['optional_inputs'])<=set(x['inputs']),f'{n}: invalid optional inputs')
            require(not x['recover_from'] or (x['recover_from'] in a and type(x['max_recoveries']) is int and 1<=x['max_recoveries']<=5),f'{n}: invalid bounded recovery')
            require(isinstance(x['input_types'],dict) and set(x['input_types'])<=set(x['inputs']),f'{n}: invalid input type declarations')
            for k,v in x['inputs'].items():
                if k in x['input_types']: require(not v.startswith('$input.') and v.split('.')[-1]==x['input_types'][k],f'{n}: incompatible artifact type for {k}')
                if v.startswith('$input.'):
                    require(v[7:] in req+opt,f'{n}: undeclared workflow input {v}')
                else:
                    parts=v.split('.'); require(len(parts)==2 and parts[0] in a and nodes[parts[0]]['output']==parts[1],f'{n}: invalid artifact binding {v}')
            for p in x['read']+x['write']:
                if p.startswith('$input.'): require(p[7:] in req+opt,f'{n}: undeclared scope parameter {p}')
            for skill in x['skills']:
                contract=reg['skills'][skill]['contract']
                required_artifacts=contract.get('requires_artifacts',[]) if x['stage'] in contract.get('supports',[]) else []
                for artifact in required_artifacts:
                    require(any(not ref.startswith('$input.') and ref.rsplit('.',1)[-1]==artifact for ref in x['inputs'].values()),f'{n}: {skill} requires {artifact}')
        completion=w.get('completion',{}); require(isinstance(completion,dict) and set(completion)<= {'node','requirements','fresh_stage','independent'},'Invalid completion policy')
        terminal=aliases.get(completion.get('node')); require(terminal in nodes and nodes[terminal]['gate'], 'Completion must name a gate stage'); require(ancestors(nodes,terminal)==set(nodes)-{terminal},'All nodes must lead to completion gate')
        requirements=completion.get('requirements',[]); require(isinstance(requirements,list), 'Completion requirements must be a list')
        for requirement in requirements:
            require(isinstance(requirement,dict) and set(requirement)<= {'node','field','equals','non_empty'} and isinstance(requirement.get('node'),str) and requirement['node'] in nodes and isinstance(requirement.get('field'),str) and ('equals' in requirement or 'non_empty' in requirement), 'Invalid completion requirement')
        fresh_stage=completion.get('fresh_stage'); require(fresh_stage is None or isinstance(fresh_stage,str), 'Invalid fresh completion stage')
        if fresh_stage is not None: require(any(x['stage']==fresh_stage for x in nodes.values()), 'Fresh completion stage is not present')
        require(completion.get('independent',False) in (True,False), 'Invalid completion independence policy')
        require(len(nodes)>1 and not nodes[terminal]['when'], 'Terminal gate must have upstream work and cannot be conditional')
        repeat=w.get('repeat');
        if repeat:
            require(type(repeat.get('max_iterations')) is int and 2<=repeat['max_iterations']<=10,'Repeat must be bounded (2–10)')
        return {'id':wid,'required':req,'optional':opt,'nodes':nodes,'order':order,'terminal':terminal,'repeat':repeat,'completion':completion,'description':w['workflow'].get('description','')}
    @contextlib.contextmanager
    def transaction(self):
        from coordination import project_lock
        scope(self.root,'.codex/ai_space/sessions/state.json')
        with project_lock(self.root):
            state=read(self.db) if self.db.exists() else {'runs':{}}
            yield state
            save(self.db,state)

    def _inventory(self,paths=None):
        """Hash active regular files without following linked directories. Control results are excluded."""
        out={}
        repository_roots={Path(entry['root']).resolve() for entry in (self.repository_manifest or []) if isinstance(entry,dict) and entry.get('root')}
        for base,dirs,files in os.walk(self.root,followlinks=False):
            here=Path(base)
            for d in list(dirs):
                child=here/d; rel=child.relative_to(self.root).as_posix()
                if child.resolve() in repository_roots:
                    # Child repositories have their own Git inventory and must
                    # not appear as unqualified Home Repo changes.
                    dirs.remove(d); continue
                if d in {'.git','__pycache__','.pytest_cache','.ruff_cache'} or rel in {'.codex/ai_space/sessions','.codex/ai_space/learning_candidates','.codex/ai_space/workflows/discovered'}:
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

    def _repository_inventory(self, manifest):
        """Capture Git working-tree paths for every authorised repository."""
        if not manifest:
            return {}
        from repositories import git_paths
        result={}
        for entry in manifest:
            require(isinstance(entry,dict) and entry.get('id') and entry.get('root'),'Invalid persisted repository manifest')
            root=Path(entry['root']).resolve()
            require((root/'.git').exists(),f"{entry['id']}: repository root is unavailable")
            result[entry['id']]=sorted(git_paths(root))
        return result

    def _changed(self,before,after):
        return sorted(k for k in set(before)|set(after) if before.get(k)!=after.get(k))

    def _protected(self,p):
        return any(overlaps(p,x) for x in ('.git','.codex/ai_space/sessions','.codex/ai_space/learning_candidates','.codex/ai_space/AI_LEARNINGS.md','.codex/ai_space/engine','.codex/ai_space/workflows','.agents','.codex/agents','.codex/hooks','.codex/rules','.codex/config.toml','AGENTS.md','initai.py'))

    def _bound_graph(self,g,write_scope,spec_edit,inputs=None):
        inputs=inputs or {}
        def resolve(items):
            out=[]
            for p in items:
                value=inputs.get(p[7:]) if p.startswith('$input.') else p
                if isinstance(value,str): value=[value]
                require(isinstance(value,list) and value,'Missing or invalid scope input: '+p)
                out.extend(self._scope_value(z) for z in value)
            return out
        for n,x in g['nodes'].items():
            x['read']=resolve(x['read']); x['write']=resolve([p for p in x['write'] if p!='$write_scope'])+(['$write_scope'] if '$write_scope' in x['write'] else [])
            if x['effect']=='write':
                require(write_scope,f'{n}: supply explicit --write-scope PATH for write stages')
                x['write']=[z for p in x['write'] for z in (write_scope if p=='$write_scope' else [p])]
                require(all(any(within(p,w) for w in write_scope) for p in x['write']),f'{n}: template write scope exceeds caller authority')
                require(x['write'] and all(not self._protected(p) for p in x['write']),f'{n}: write scope includes protected control state; choose precise paths')
                require(all(not overlaps(p,'.codex/ai_space/SPEC.md') or spec_edit for p in x['write']),f'{n}: explicit human spec-edit authority required')
        return g

    def _run(self,state,rid):
        require(rid in state['runs'],f'Unknown run {rid}'); return state['runs'][rid]
    def _event(self,r,event,**kwargs): r['events'].append({'time':time.time(),'event':event,**kwargs})
    def _new_nodes(self,g): return {n:{'status':'pending','attempts':0} for n in g['nodes']}
    def _fingerprints(self,g):
        reg=self.registry(); paths={self.space/'engine'/'stages.toml',self.space/'engine'/'policy.toml',self.space/'engine'/'skill-contracts.json',self.space/'engine'/'artifact-contracts.json',self.space/'engine'/'contracts.py'}
        paths.update((self.space/'engine').glob('*.py'))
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
        require(not w.get('workflow',{}).get('unclassified_objectives'),'Candidate omitted unclassified objectives; review exact original run and supply reusable procedure before starting'); g=self._bound_graph(self.compile(w),self._authorised_scopes(write_scope),spec_edit,inputs); require(isinstance(inputs,dict) and set(g['required'])<=set(inputs)<=set(g['required']+g['optional']),'Missing or unexpected run inputs'); require(all(inputs[k] not in (None,'') for k in g['required']),'Empty required run input')
        rid='run-'+secrets.token_hex(6)
        with self.transaction() as state:
            template_id=self.retain(w,g) if retain else g['id']
            r={'id':rid,'template_id':template_id,'graph':g,'graph_hash':digest(g),'inputs':inputs,'status':'running','iteration':1,'nodes':self._new_nodes(g),'history':[],'events':[],'fingerprints':self._fingerprints(g),'created':time.time(),'inventory':self._inventory(),'repository_inventory':self._repository_inventory(self.repository_manifest),'spec_edit':spec_edit,'recoveries':{},'definition':w,'write_scope':list(write_scope),'repository_manifest':self.repository_manifest,'expansion_count':0,'accepted_criteria':{},'rsi_state':{}}; state['runs'][rid]=r; self._event(r,'started')
        return rid
    def retain(self,w,g):
        # Concrete definitions stay in run state. Candidate literals are never auto-promoted.
        lib=self.library(); wid=g['id']
        if wid in lib and digest(lib[wid][1])==digest(w): return wid
        new=json.loads(json.dumps(w)); new['workflow']={'id':wid,'description':'Discovered candidate; review applicability and literal scopes before reuse.','status':'discovered','review_required':True}
        for name,node in new['nodes'].items():
            if node.get('objective') and not node.get('reusable_objective',False):
                node.pop('objective')
                new['workflow'].setdefault('unclassified_objectives',[]).append(name)
            # Parameterise literal narrow paths, without widening them or destroying empty scopes.
            for field in ('read','write'):
                if field not in node: continue
                paths=node[field]; literals=[p for p in paths if p!='.' and not p.startswith('$')]
                if literals:
                    key=f'{name[:50]}-{field}-paths'
                    declared=new.setdefault('inputs',{}); existing=declared.get('required',[])+declared.get('optional',[])
                    while key in existing: key+='-x'
                    declared.setdefault('required',[]).append(key)
                    node[field]=[p for p in paths if p not in literals]+['$input.'+key]
        h=digest(new); new['workflow']['id']=wid[:55]+'-'+h[:12]
        self.compile(new)
        p=self.space/'workflows'/'discovered'/(new['workflow']['id']+'.json')
        if not p.exists(): save(p,new)
        return new['workflow']['id']
    def library_stats(self):
        runs=self.list_runs(); stats={}
        for run in runs:
            entry=stats.setdefault(run['template_id'],{'runs':0,'achieved':0,'other_terminal':0})
            entry['runs']+=1
            entry['achieved']+=run.get('outcome')=='achieved'
            entry['other_terminal']+=run['status'] in TERMINAL and run.get('outcome')!='achieved'
        return stats
    def list_runs(self):
        with self.transaction() as s: return [{'id':r['id'],'workflow':r['graph']['id'],'template_id':r['template_id'],'status':r['status'],'outcome':r.get('outcome'),'iteration':r['iteration']} for r in s['runs'].values()]
    def get(self,rid):
        with self.transaction() as s: return self._run(s,rid)
    def _settle(self,r):
        g=r['graph']; states=r['nodes']
        for n in g['order']:
            x=g['nodes'][n]; v=states[n]
            if v['status']!='pending' or not all(states[d]['status'] in ('completed','skipped') for d in x['depends_on']): continue
            condition=any(states[d]['status']=='skipped' or states[d].get('result',{}).get('output',{}).get('outcome')!=wanted for d,wanted in x.get('when',{}).items())
            missing=any(not ref.startswith('$input.') and states[ref.split('.')[0]]['status']=='skipped' and k not in x.get('optional_inputs',[]) for k,ref in x['inputs'].items())
            rejected=any(states[d].get('result',{}).get('output',{}).get('decision') in ('reject','uncertain') for d in x['depends_on']) and x['effect']=='write'
            if rejected:
                v['status']='blocked'; r['status']='blocked'; self._event(r,'review-not-accepted',node=n)
            elif condition or missing:
                if n==g['terminal']:
                    v['status']='blocked'; r['status']='blocked'; self._event(r,'missing-gate-input',node=n)
                else:
                    v['status']='skipped'; self._event(r,'skipped',node=n)
    def _ready(self,s,r):
        if r['status']!='running' or any(v.get('stale') for v in r['nodes'].values()): return []
        self._settle(r)
        if r['status']!='running': return []
        g=r['graph']; active=[rr['graph']['nodes'][n] for rr in s['runs'].values() for n,v in rr['nodes'].items() if v['status']=='claimed']; limit=self.policy.get('max_active_claims',4)
        if len(active)>=limit: return []
        return [n for n in g['order'] if r['nodes'][n]['status']=='pending' and all(r['nodes'][d]['status'] in ('completed','skipped') for d in g['nodes'][n]['depends_on']) and not any(conflicts(g['nodes'][n],a) for a in active)]
    def ready(self,rid):
        with self.transaction() as s: return self._ready(s,self._run(s,rid))
    def _criteria(self,r,n):
        """Goal criteria are scoped to the current (possibly nested) workflow."""
        graph=r['graph']['nodes']; parent=n.rsplit('__',1)[0]+'__' if '__' in n else ''
        goals=[k for k in ancestors(graph,n) if graph[k]['stage']=='goal' and (k.rsplit('__',1)[0]+'__' if '__' in k else '')==parent and r['nodes'][k]['status']=='completed']
        result=[]
        for k in sorted(goals):
            for c in r.get('accepted_criteria',{}).get(k,r['nodes'][k]['result']['output']['criteria']):
                result.append({'id':f'{k}:{c["id"]}','criterion':c['criterion'],'required':c['required'],'verification':({**c['verification'],'node':parent+c['verification']['node']} if isinstance(c['verification'],dict) and parent and not c['verification']['node'].startswith(parent) else c['verification'])})
        if not result:
            objective=graph[n]['inputs'].get('objective','$input.objective'); text=r['inputs'].get(objective[7:]) if objective.startswith('$input.') else None
            result=[{'id':'objective','criterion':str(text or r['inputs'].get('objective','Requested outcome')),'required':True,'verification':'Demonstrate requested outcome with evidence'}]
        return result
    def _verification_checks(self,r,n):
        checks=[]
        graph=r['graph']['nodes']
        upstream=ancestors(graph,n)
        for k in r['graph']['order']:
            v=r['nodes'][k]
            if k not in upstream or v['status']!='completed' or v.get('stale') or graph[k]['stage'] not in ('test','validate'): continue
            # A later durable change to the checked scope makes a pre-change check
            # historical. A bound criterion must use current evidence instead.
            if any(z['status']=='completed' and z.get('finished',0)>v.get('finished',0) and any(overlaps(p,q) for p in z.get('result',{}).get('changed_files',[]) for q in graph[k]['read']) for j,z in r['nodes'].items() if j in upstream and k in ancestors(graph,j)):
                historical=True
            else: historical=False
            for check in v['result']['output']['checks']:
                checks.append({'node':k,'check':check,'ancestors':sorted(ancestors(graph,k)),'historical':historical,'refs':[f'{k}:{i+1}' for i in range(len(v['result']['evidence']))]})
        return checks

    def _scratch_snapshot(self,path):
        scope(self.root,path)
        base=self.root/path; out={}
        require(base.is_dir(),'Allocated scratch directory missing')
        for parent,dirs,files in os.walk(base,followlinks=False):
            for name in list(dirs)+files:
                item=Path(parent)/name; rel=item.relative_to(base).as_posix()
                require(not linked(item),f'Linked scratch evidence prohibited: {rel}')
                if item.is_file(): out[rel]=hashlib.sha256(item.read_bytes()).hexdigest()
        return out

    def _check_sealed_scratch(self,r):
        # Accepted scratch is immutable for the lifetime of this run. Live scratch
        # is not attributable by polling: actual worker isolation is still needed.
        for v in [*r['nodes'].values(),*(v for h in r['history'] for v in h['nodes'].values())]:
            if 'scratch_seal' in v:
                require(self._scratch_snapshot(v['scratch'])==v['scratch_seal'],'Previously accepted scratch evidence changed; stop and investigate before further execution')

    def _evidence(self,r,n):
        evidence={}
        for k in sorted(ancestors(r['graph']['nodes'],n)):
            v=r['nodes'][k]
            if v['status']!='completed' or v.get('stale'): continue
            for i,item in enumerate(v.get('result',{}).get('evidence',[])):
                if item['kind']=='file':
                    p=self.root/item['path']; expected=v.get('file_evidence_hashes',{}).get(str(i))
                    if not expected or not p.is_file() or linked(p) or not p.resolve().is_relative_to(self.root) or hashlib.sha256(p.read_bytes()).hexdigest()!=expected: continue
                evidence[f'{k}:{i+1}']=item
        return evidence
    def _mark_stale(self,r,changes,exclude=()):
        affected=set()
        for k,v in r['nodes'].items():
            if k in exclude or v['status']!='completed': continue
            x=r['graph']['nodes'][k]
            if any(overlaps(p,q) for p in changes for q in x['read']+x['write']): affected.add(k)
        affected|={k for k in r['nodes'] if r['nodes'][k]['status']=='completed' and ancestors(r['graph']['nodes'],k)&affected}
        for k in affected: r['nodes'][k]['stale']=True
        if affected: self._event(r,'evidence-stale',nodes=sorted(affected),paths=changes)
        return affected
    def next_actions(self,rid):
        """Atomic snapshot of dispatch hints. Claims remain explicit and atomic."""
        with self.transaction() as state:
            r=self._run(state,rid)
            if r['status'] in TERMINAL: return {'action':'finished','status':r['status'],'outcome':r.get('outcome')}
            if any(v.get('stale') for v in r['nodes'].values()): return {'action':'recover','reason':'Stale evidence: pause/drain and selectively resume'}
            if r['status']!='running': return {'action':'blocked','status':r['status']}
            ready=self._ready(state,r); reg=self.registry()
            if r['status']!='running': return {'action':'blocked','status':r['status']}
            active=[{'node':n,'worker':v['worker']} for n,v in r['nodes'].items() if v['status']=='claimed']
            if not ready and not active:
                waiting=any(v['status']=='claimed' for rr in state['runs'].values() for v in rr['nodes'].values())
                if not waiting:
                    r['status']='blocked'; self._event(r,'no-executable-work')
                return {'action':'wait' if waiting else 'blocked','status':r['status'],'reason':'No ready or active nodes; inspect dependencies or recover explicitly','ready':[],'active':[]}
            return {'action':'work' if ready else 'collect','ready':[{'node':n,**r['graph']['nodes'][n],'skill_paths':[reg['skills'][k]['path'] for k in r['graph']['nodes'][n]['skills']]} for n in ready],'active':active}
    def claim(self,rid,n,worker,web_tool=None):
        ident(worker)
        with self.transaction() as s:
            r=self._run(s,rid); self._check_fingerprints(r); self._check_sealed_scratch(r); require(not any(v.get('stale') for v in r['nodes'].values()),'Prior evidence is stale: pause and resume --selective'); require(n in self._ready(s,r),f'Node not ready: {n}'); g=r['graph']['nodes'][n]; v=r['nodes'][n]
            require(not any(v.get('worker')==worker and v['status']=='claimed' for rr in s['runs'].values() for v in rr['nodes'].values()),'Worker already has an active claim'); require(all(r['nodes'][d].get('worker')!=worker for d in g['independent_of']),'Independent reviewer must have distinct worker identity')
            for p in g['read']+g['write']: self._scope_value(p)
            require(not any(v.get('stale') for v in r['nodes'].values()),'Prior evidence is stale: pause and resume --selective')
            current=self._inventory()
            repository_current=self._repository_inventory(r.get('repository_manifest'))
            external=self._changed(r['inventory'],current)
            concurrent=[w for rr in s['runs'].values() for nn,vv in rr['nodes'].items() if vv['status']=='claimed' for w in rr['graph']['nodes'][nn]['write']]
            external=[p for p in external if not any(within(p,w) for w in concurrent)]
            prior=[rr for nn,rr in r['graph']['nodes'].items() if r['nodes'][nn]['status']=='completed']
            require(not any(overlaps(p,q) for p in external for rr in prior for q in rr['read']+rr['write']), 'Prior evidence may be stale: pause and resume --restart')
            token=secrets.token_hex(16); scratch=None
            if g['scratch']:
                scratch=f'.codex/ai_space/sessions/{rid}/scratch/{n}/{secrets.token_hex(8)}'; scope(self.root,scratch); (self.root/scratch).mkdir(parents=True,exist_ok=False)
            v.pop('scratch_seal',None)
            v.update(status='claimed',worker=worker,token=token,attempts=v['attempts']+1,started=time.time(),inventory=current,repository_inventory=repository_current,scratch=scratch); self._event(r,'claimed',node=n,worker=worker)
            values={k:(r['inputs'].get(ref[7:]) if ref.startswith('$input.') else r['nodes'][ref.split('.')[0]].get('result',{}).get('output')) for k,ref in g['inputs'].items()}
            escalation=[]
            if g['stage'] in ('plan','workflow-definition','review'): escalation.append('before_plan_lock')
            if v['attempts']>1 or v.get('result',{}).get('verdict') in ('retry','fail'): escalation.append('after_repeated_errors')
            if g['gate']: escalation.append('before_completion')
            require((g['stage']!='browse' and web_tool is None) or (g['stage']=='browse' and web_tool==self.policy.get('web_adapter')), 'Browser claims require the approved native-web adapter')
            reg=self.registry(); return {'run':rid,'node':n,'token':token,'worker':worker,**g,'required_tools':([self.policy.get('web_adapter')] if g['stage']=='browse' else []),'resolved_inputs':values,'acceptance_criteria':self._criteria(r,n) if g['gate'] else [],'available_evidence':self._evidence(r,n),'verification_checks':self._verification_checks(r,n),'rsi_state':r.get('rsi_state',{}),'repository_manifest':r.get('repository_manifest'),'repository_inventory':repository_current,'scratch_path':scratch,'previous_attempt':v.get('result'),'previous_iteration':(r['history'][-1]['nodes'].get(n,{}).get('result') if r['history'] else None),'skill_paths':[reg['skills'][k]['path'] for k in g['skills']],'agent_path':reg['agents'][g['agent']]['path'],'routing':{'requested':self.policy['profiles'][g['profile']], 'persona_reasoning':reg['agents'][g['agent']].get('reasoning'),'persona_model':reg['agents'][g['agent']].get('model'),'escalation':self.policy.get('escalation',{}),'escalation_required':escalation},'result_contract':{'verdict':'pass | done | retry | fail | blocked','output':g['artifact_schema'],'evidence':'browser claims require rewritten observation items only; URLs, quotations and locators are forbidden','changed_files':'exact list of repository files added, moved or modified by this claim','reason':'required for blocked/fail/retry'}}
    def complete(self,rid,n,token,result):
        with self.transaction() as s:
            r=self._run(s,rid); require(n in r['nodes'],'Unknown node'); v=r['nodes'][n]; g=r['graph']['nodes'][n]; require(v['status']=='claimed' and secrets.compare_digest(v['token'],token),'Invalid or stale claim'); self._check_fingerprints(r)
            self._check_sealed_scratch(r)
            for other in s['runs'].values():
                if other['id']!=rid and other['status'] not in TERMINAL: self._check_sealed_scratch(other)
            previous_status=r['status']; require(isinstance(result,dict) and set(result)<= {'verdict','output','evidence','changed_files','reason','measurements'},'Unknown result fields'); verdict=result.get('verdict'); require(verdict in {'pass','done','retry','fail','blocked'},'Invalid verdict'); 
            if verdict in SUCCESS:
                from contracts import validate_artifact, validate_browser_result_fields
                if g['stage']=='browse':
                    validate_browser_result_fields(result,require)
                    require(not result.get('changed_files'), 'Browser claims cannot change repository files')
                    require(not result.get('measurements'), 'Browser claims cannot return measurements')
                validate_artifact(g['stage'],g['artifact_schema'],result.get('output'),result.get('evidence'),self.root,require)
                if g['stage']=='trial': require(result['output']['arm']==g['arm'], 'Trial result arm does not match the declared arm')
                for item in result['evidence']:
                    if item['kind']=='file' and item['path'].startswith('.codex/ai_space/sessions/') and '/scratch/' in item['path']:
                        allowed=[v.get('scratch')]+[r['nodes'][k].get('scratch') for k in ancestors(r['graph']['nodes'],n) if r['nodes'][k]['status']=='completed' and not r['nodes'][k].get('stale')]
                        require(any(path and within(item['path'],path) for path in allowed),'Scratch evidence must belong to this claim or an accepted ancestor')
                if g['stage']=='workflow-definition': self.compile(result['output']['definition'])
                if g['stage']=='goal':
                    old=r.setdefault('accepted_criteria',{}).get(n)
                    if old is not None: require(result['output']['criteria']==old,'Acceptance criteria are immutable across repeat and recovery; start a new authorised run to revise them')
                    for c in result['output']['criteria']:
                        obligation=c['verification']
                        if isinstance(obligation,dict):
                            prefix=n.rsplit('__',1)[0]+'__' if '__' in n else ''
                            target=prefix+obligation['node'] if prefix and not obligation['node'].startswith(prefix) else obligation['node']
                            require(target in r['graph']['nodes'] and r['graph']['nodes'][target]['stage'] in ('test','validate') and n in ancestors(r['graph']['nodes'],target),'Verification obligation must name a downstream test or validation stage')
                if g['stage']=='compare-intervention':
                    resolved={key:r['nodes'][ref.split('.')[0]]['result']['output'] for key,ref in g['inputs'].items() if not ref.startswith('$input.')}
                    out=result['output']
                    if r['graph']['id']=='rsi' and r.get('rsi_state',{}).get('protocol'):
                        protocol=r['rsi_state']['protocol']; require(all(out[k]==protocol[k] for k in ('metric','direction','minimum_improvement')),'RSI measurement protocol cannot change during iteration')
                        require(out['baseline_value']==r['rsi_state']['best_value'],'RSI baseline must match last verified best state; reconcile measurement drift before continuing')
                    for key,field in (('baseline','baseline_value'),('trial','candidate_value')):
                        matches=[m for m in resolved[key].get('measurements',[]) if isinstance(m,dict) and m.get('metric')==out['metric'] and m.get('value')==out[field]]
                        require(matches,f'Intervention comparison {field} must match upstream recorded measurement')
                    rules=resolved['design'].get('metrics',[])
                    require(any(isinstance(m,dict) and m.get('metric')==out['metric'] and m.get('direction')==out['direction'] and m.get('minimum_improvement')==out['minimum_improvement'] for m in rules),'Intervention threshold and direction must be predeclared in protocol')
                if r['graph']['id']=='rsi' and n=='validate':
                    from contracts import validate_rsi_measurement
                    decision=r['nodes']['evaluate']['result']['output']
                    validate_rsi_measurement(decision,result['output'],require)
                if g['gate']:
                    from contracts import validate_gate
                    validate_gate(self._criteria(r,n),self._evidence(r,n),n,result,require,self._verification_checks(r,n))
                    if result['output']['outcome'] in ('achieved','complete','answered','not_applicable'):
                        prior=[(r['graph']['nodes'][k]['stage'],r['nodes'][k].get('result',{}).get('output',{})) for k in ancestors(r['graph']['nodes'],n) if r['nodes'][k]['status']=='completed']
                        math_checks=[o for st,o in prior if st=='verify-math']
                        if math_checks: require(all(o['status']=='verified' and not o['objections'] for o in math_checks) and any(st=='solve' and o['status'] in ('proved','refuted') and not o['gaps'] for st,o in prior),'Mathematical obligations remain unresolved')
                        require(not any(st=='review' and o['decision']!='accept' for st,o in prior),'Required review did not accept')
                        require(not any(st=='validate' and any(c.get('status')!='pass' for c in o['checks']) for st,o in prior),'Required validation did not pass')
                        require(not any(st in ('done','conclude') and o['outcome'] not in ('achieved','complete','answered','not_applicable') for st,o in prior),'A child workflow did not achieve its objective')
                if n==r['graph']['terminal']:
                    require(any(z['status']=='completed' for k,z in r['nodes'].items() if k!=n),'Gate requires completed upstream work')
                    completion=r['graph']['completion']
                    for requirement in completion.get('requirements',[]):
                        value=r['nodes'][requirement['node']]['result']['output']
                        for part in requirement['field'].split('.'):
                            require(isinstance(value,dict) and part in value, f"Completion requirement field is missing: {requirement['node']}.{requirement['field']}")
                            value=value[part]
                        if 'equals' in requirement:
                            require(value==requirement['equals'], f"Completion requirement failed: {requirement['node']}.{requirement['field']}")
                        if 'non_empty' in requirement and requirement['non_empty']:
                            require(bool(value), f"Completion requirement is empty: {requirement['node']}.{requirement['field']}")
                    if completion.get('fresh_stage') is not None:
                        completed=[(k,v) for k,v in r['nodes'].items() if v['status']=='completed' and r['graph']['nodes'][k]['stage']==completion['fresh_stage']]
                        require(completed, f"Fresh {completion['fresh_stage']} stage required")
                        latest, check=max(completed,key=lambda item:item[1]['finished'])
                        writers=[(k,v) for k,v in r['nodes'].items() if v['status']=='completed' and r['graph']['nodes'][k]['effect']=='write']
                        require(all(k in ancestors(r['graph']['nodes'],latest) and v['finished']<=check['started'] for k,v in writers), 'Fresh completion stage must follow all writes')
                        if completion.get('independent'):
                            require(all(v.get('worker')!=check.get('worker') for _,v in writers), 'Fresh completion stage must use an independent worker')
                    if r['graph']['id']=='rsi' and result['output']['outcome'] in ('achieved','complete','answered','not_applicable'):
                        require(r['nodes']['evaluate'].get('result',{}).get('output',{}).get('outcome')=='accept' and r['nodes']['apply']['status']=='completed' and r['nodes']['validate']['status']=='completed' and r.get('rsi_state',{}).get('last_applied',{}).get('accepted') is True,'RSI improvement not applied and validated; report partial/inconclusive or retry')
                    if r['graph']['id']=='bug-hunt' and result['output']['outcome'] in ('achieved','complete','answered','not_applicable'):
                        outcome=r['nodes']['reproduce']['result']['output']['outcome']; require(outcome=='expected_behaviour' or (outcome=='reproduced' and r['nodes']['validate']['status']=='completed'),'Defect remains unresolved; report blocked or retry')
            if r['graph']['id']=='rsi' and n=='done' and verdict=='retry':
                require(r['nodes']['apply']['status']!='completed' or r.get('rsi_state',{}).get('last_applied',{}).get('accepted') is True,'Applied intervention failed validation; restore authorised prior state and start a new run before further trials')
            require(verdict!='done' or g['gate'],'Only gate stages may return done'); require(n!=r['graph']['terminal'] or verdict!='pass','Final gate must explicitly return done');
            if verdict not in SUCCESS: require(isinstance(result.get('reason'),str) and result['reason'].strip(),'Non-success requires a reason')
            current=self._inventory(); repository_current=self._repository_inventory(r.get('repository_manifest')); changed=self._changed(v['inventory'],current)
            own=[p for p in changed if any(within(p,w) for w in g['write'])]
            other_writes=[w for rr in s['runs'].values() for nn,vv in rr['nodes'].items() if (rr['id'],nn)!=(rid,n) and (vv['status']=='claimed' or vv.get('finished',0)>=v['started']) for w in rr['graph']['nodes'][nn]['write']]
            unexpected=[p for p in changed if p not in own and not any(within(p,w) for w in other_writes)]
            declared=result.get('changed_files',[]); require(isinstance(declared,list) and all(isinstance(p,str) for p in declared),'changed_files must be a list of paths')
            qualified=[]; local=[]
            repositories={x['id']:x for x in (r.get('repository_manifest') or [])}
            for value in declared:
                if value.startswith('.codex/ai_space/sessions/'):
                    require(within(value,f'.codex/ai_space/sessions/{rid}'),'changed_files session path must belong to this run')
                    continue
                if '::' in value:
                    from repositories import split_qualified
                    repo,relative=split_qualified(value); require(repo in repositories,'changed_files names an unregistered repository'); require(repositories[repo].get('write') is True,'changed_files names a repository without write authority'); qualified.append(f'{repo}::{relative}')
                else:
                    local.append(scope(self.root,value))
            repo_before=v.get('repository_inventory',{})
            repo_changed={repo:sorted(set(repository_current.get(repo,[]))-set(repo_before.get(repo,[])) | set(repo_before.get(repo,[]))-set(repository_current.get(repo,[]))) for repo in repository_current}
            foreign_actual=sorted(f'{repo}::{path}' for repo,paths in repo_changed.items() if repo != (next((x['id'] for x in (r.get('repository_manifest') or []) if Path(x['root']).resolve()==self.root),None)) for path in paths)
            foreign_unexpected=[p for p in foreign_actual if p not in qualified]
            if foreign_actual and g['effect']!='write': foreign_unexpected=foreign_actual
            if unexpected or foreign_unexpected or sorted(local)!=own or any(self._protected(p) for p in own) or sorted(qualified)!=foreign_actual:
                result={'verdict':'blocked','reason':f'Unexpected repository change: outside scope={unexpected or foreign_unexpected}; observed own={own}; declared={declared}','changed_files':own+foreign_actual}; verdict='blocked'
            same_run_writes=[w for nn,vv in r['nodes'].items() if nn!=n and vv['status']=='claimed' for w in r['graph']['nodes'][nn]['write']]
            external=[p for p in self._changed(r['inventory'],current) if p not in own and not any(within(p,w) for w in same_run_writes)]
            self._mark_stale(r,external,exclude=(n,))
            for rr in s['runs'].values():
                if rr['id']!=rid and rr['status'] not in TERMINAL: self._mark_stale(rr,own)
            if verdict in SUCCESS and any(r['nodes'][k].get('stale') for k in ancestors(r['graph']['nodes'],n)):
                result={'verdict':'blocked','reason':'Upstream evidence changed during execution; revalidate selectively','changed_files':own}; verdict='blocked'
            v.pop('inventory',None); v.pop('repository_inventory',None)
            v.pop('token'); v.update(result=result,finished=time.time(),file_evidence_hashes={str(i):hashlib.sha256((self.root/e['path']).read_bytes()).hexdigest() for i,e in enumerate(result.get('evidence',[])) if isinstance(e,dict) and e.get('kind')=='file'} if verdict in SUCCESS else {}); r['inventory']=current; r['repository_inventory']=repository_current; self._event(r,'result',node=n,verdict=verdict)
            if verdict in SUCCESS:
                if g['stage']=='goal': r.setdefault('accepted_criteria',{}).setdefault(n,result['output']['criteria'])
                if v.get('scratch'): v['scratch_seal']=self._scratch_snapshot(v['scratch'])
                if r['graph']['id']=='rsi':
                    from contracts import record_rsi
                    record_rsi(r,n,result['output'])
                v['status']='completed'
                if n==r['graph']['terminal']:
                    outcome=result['output']['outcome'];
                    if outcome=='blocked': v['status']='blocked'
                    r['outcome']='achieved' if outcome in ('achieved','complete','answered','not_applicable') else outcome; r['status']='completed' if r['outcome']=='achieved' else r['outcome']
            elif verdict=='retry' and previous_status not in {'cancelling','failed','blocked'} and n==r['graph']['terminal'] and r['graph']['repeat']:
                v['status']='failed'
                if r['iteration']>=r['graph']['repeat']['max_iterations']: r['status']='exhausted'
                else: r['history'].append({'iteration':r['iteration'],'nodes':r['nodes']}); r['iteration']+=1; r['nodes']=self._new_nodes(r['graph']); r['status']='running'; self._event(r,'iteration',iteration=r['iteration'])
            elif verdict=='retry' and g.get('recover_from') and previous_status=='running' and not any(z['status']=='claimed' for k,z in r['nodes'].items() if k!=n):
                key=n; count=r['recoveries'].get(key,0)
                if count>=g['max_recoveries']: v['status']='failed'; r['status']='exhausted'
                else:
                    target=g['recover_from']; affected={k for k in r['nodes'] if k==target or target in ancestors(r['graph']['nodes'],k)}
                    r['history'].append({'iteration':r['iteration'],'reason':'targeted-recovery','nodes':{k:r['nodes'][k] for k in affected}})
                    for k in affected: r['nodes'][k]={'status':'pending','attempts':0}
                    r['recoveries'][key]=count+1; self._event(r,'recovery',node=n,target=target)
            elif verdict=='retry' and v['attempts']<g['max_attempts']:
                v['status']='pending'
            elif verdict=='blocked': v['status']='blocked'; r['status']='blocked'
            else: v['status']='failed'; r['status']='failed'
            if previous_status=='cancelling': r['status']='cancelling' if any(x['status']=='claimed' for x in r['nodes'].values()) else 'cancelled'
            elif previous_status in {'failed','blocked','exhausted'}: r['status']=previous_status
            elif previous_status=='pausing' and r['status']=='running': r['status']='pausing' if any(x['status']=='claimed' for x in r['nodes'].values()) else 'paused'
            elif previous_status=='pausing' and r['status']=='pausing' and not any(x['status']=='claimed' for x in r['nodes'].values()): r['status']='paused'
            return r['status']
    def control(self,rid,action,restart=False,selective=False):
        with self.transaction() as s:
            r=self._run(s,rid); active=any(v['status']=='claimed' for v in r['nodes'].values()); status=r['status']
            if action=='pause': require(status=='running','Only running runs can pause'); r['status']='pausing' if active else 'paused'
            elif action=='resume':
                require(status in {'paused','blocked'} and not active,'Run not resumable'); self._check_fingerprints(r)
                require(restart or selective or (not any(v.get('stale') for v in r['nodes'].values()) and r['inventory']==self._inventory()),'Repository changed since the run paused; restart the graph to refresh evidence')
                # Caller must revalidate prior results against current repository state.
                if restart:
                    r['history'].append({'iteration':r['iteration'],'reason':'resume-revalidate','nodes':r['nodes']}); r['nodes']=self._new_nodes(r['graph']); r['inventory']=self._inventory()
                elif selective:
                    current=self._inventory(); changes=self._changed(r['inventory'],current); affected={k for k,x in r['graph']['nodes'].items() if r['nodes'][k]['status'] in ('completed','skipped','blocked') and (r['nodes'][k]['status']=='blocked' or r['nodes'][k].get('stale') or any(overlaps(p,q) for p in changes for q in x['read']+x['write']))}
                    affected|={k for k in r['nodes'] if ancestors(r['graph']['nodes'],k)&affected}
                    r['history'].append({'iteration':r['iteration'],'reason':'selective-resume','nodes':{k:r['nodes'][k] for k in affected}})
                    for k in affected: r['nodes'][k]={'status':'pending','attempts':0}
                    r['inventory']=current
                else:
                    for v in r['nodes'].values():
                        if v['status']=='blocked':
                            if v.get('result',{}).get('output',{}).get('outcome')=='blocked': v['attempts']=0
                            require(v['attempts']<r['graph']['nodes'][next(n for n,x in r['nodes'].items() if x is v)]['max_attempts'],'Retry budget exhausted; restart explicitly'); v['status']='pending'
                r['status']='running'; r.pop('outcome',None)
                self._settle(r)
                if not any(v['status']=='pending' for v in r['nodes'].values()): r['status']='blocked'
            elif action=='cancel': require(status not in TERMINAL,'Already terminal'); r['status']='cancelling' if active else 'cancelled'
            else: raise Error('Unknown control')
            self._event(r,action); return r['status']
    def revise(self, rid: str, definition: dict, reason: str, reopen: list[str] | None = None) -> dict:
        """Replace a drained graph, retaining only unchanged, current results."""
        require(isinstance(reason, str) and reason.strip(), 'Revision requires a reason')
        reopen = set(reopen or [])
        with self.transaction() as state:
            r = self._run(state, rid)
            require(r['status'] in {'paused', 'blocked', 'partial', 'inconclusive', 'completed', 'failed', 'exhausted'}, 'Pause and drain before revision')
            require(not any(v['status'] == 'claimed' for v in r['nodes'].values()), 'Drain active claims before revision')
            self._check_fingerprints(r)
            self._check_sealed_scratch(r)
            old = r['graph']
            previous_manifest = self.repository_manifest
            try:
                self.repository_manifest = r.get('repository_manifest')
                new = self._bound_graph(self.compile(definition), self._authorised_scopes(r['write_scope']), r['spec_edit'], r['inputs'])
            finally:
                self.repository_manifest = previous_manifest
            require(new['id'] == old['id'], 'Revision must preserve workflow identity')
            require(new['required'] == old['required'] and new['optional'] == old['optional'], 'Revision cannot change accepted inputs')
            require(new['repeat'] == old['repeat'], 'Revision cannot reset repetition policy')
            require(reopen <= set(old['nodes']), 'Unknown reopen node')
            # Frozen goal identities and obligations cannot disappear or change meaning.
            for goal, criteria in r.get('accepted_criteria', {}).items():
                require(goal in new['nodes'] and new['nodes'][goal] == old['nodes'][goal], 'Accepted goal must remain unchanged')
                require(goal in ancestors(new['nodes'], new['terminal']), 'Accepted goal must reach terminal gate')
                for criterion in criteria:
                    verification = criterion['verification']
                    if isinstance(verification, dict):
                        prefix = goal.rsplit('__', 1)[0] + '__' if '__' in goal else ''
                        target = verification['node']
                        if prefix and not target.startswith(prefix):
                            target = prefix + target
                        require(target in new['nodes'] and new['nodes'][target]['stage'] in ('test', 'validate') and goal in ancestors(new['nodes'], target), 'Revision must retain required verification stage')
            # Nested gate criteria are scoped by prefix. Do not move the outer gate into a child.
            require('__' not in new['terminal'], 'Revision must use a top-level terminal gate')
            if old['id'] in ('rsi', 'bug-hunt'):
                protected = {'rsi': ('evaluate', 'apply', 'validate', 'done'), 'bug-hunt': ('reproduce', 'validate')}[old['id']]
                require(all(k in new['nodes'] and new['nodes'][k]['stage'] == old['nodes'][k]['stage'] for k in protected), 'Revision must preserve built-in workflow obligations')
            current = self._inventory()
            repository_current = self._repository_inventory(r.get('repository_manifest'))
            changes = self._changed(r['inventory'], current)
            changed_repos = self._changed(r.get('repository_inventory', {}), repository_current)
            invalid = set(reopen) | {old['terminal'], new['terminal']}
            for n, node in new['nodes'].items():
                prior = r['nodes'].get(n, {})
                if old['nodes'].get(n) != node or prior.get('status') != 'completed' or prior.get('stale') or any(overlaps(p, q) for p in changes for q in node['read'] + node['write']) or any(q.startswith(repo + '::') for repo in changed_repos for q in node['read'] + node['write']):
                    invalid.add(n)
            invalid |= {n for n in new['nodes'] if ancestors(new['nodes'], n) & invalid}
            retained = {n for n in new['nodes'] if n not in invalid}
            retired = set(old['nodes']) - set(new['nodes'])
            r['history'].append({'iteration': r['iteration'], 'reason': 'revision: ' + reason, 'nodes': {n: v for n, v in r['nodes'].items() if n not in retained}, 'definition': r['definition']})
            nodes = self._new_nodes(new)
            for n in retained:
                nodes[n] = r['nodes'][n]
            r.update(graph=new, graph_hash=digest(new), definition=definition, nodes=nodes,
                     fingerprints=self._fingerprints(new), inventory=current, repository_inventory=repository_current, status='paused')
            r.pop('outcome', None)
            self._event(r, 'revised', reason=reason, retained=sorted(retained), reset=sorted(set(nodes)-retained), removed=sorted(retired))
            return {'retained': sorted(retained), 'reset': sorted(set(nodes)-retained), 'removed': sorted(retired), 'status': 'paused'}

    def expand(self,rid,source,field,workflow,join,max_instances=20):
        """Expand a completed list into child workflows, preserving existing work and permissions."""
        require(type(max_instances) is int and 1<=max_instances<=50,'Expansion bound must be 1–50')
        with self.transaction() as state:
            r=self._run(state,rid); require(r['status']=='paused' and not any(v['status']=='claimed' for v in r['nodes'].values()),'Pause and drain before expansion'); self._check_fingerprints(r)
            require(r['inventory']==self._inventory(),'Revalidate repository changes before expansion')
            require(source in r['nodes'] and r['nodes'][source]['status']=='completed','Expansion source must be completed')
            require(join==r['graph']['terminal'] and r['nodes'][join]['status']=='pending','Expansion join must be the pending terminal gate')
            items=r['nodes'][source]['result']['output'].get(field); require(isinstance(items,list) and len(items)<=max_instances,'Expansion requires a bounded list artifact')
            child=self.load_workflow(workflow); childgraph=self.compile(child); require(not childgraph['repeat'],'Expansion child cannot repeat')
            require('objective' in childgraph['required'] and 'context' in childgraph['required']+childgraph['optional'] and set(childgraph['required'])<={'objective','context'},'Expansion child must accept objective and context')
            definition=json.loads(json.dumps(r['definition'])); require(source in definition['nodes'] and join in definition['nodes'],'Use top-level source and gate for expansion')
            require(isinstance(r['inputs'].get('objective'),str),'Expansion requires parent objective')
            require(r.get('expansion_count',0)+len(items)<=50,'Total expansion budget exhausted')
            if not items: return []
            inp=dict(r['inputs']); names=[]; counter=r.get('expansion_count',0); gate=definition['nodes'][join]
            for i,item in enumerate(items):
                key=f'expanded-{counter+i+1}'; require(key not in definition['nodes'] and key not in inp,'Expansion ID collision'); inp[key]=item
                definition.setdefault('inputs',{}).setdefault('required',[]).append(key)
                definition['nodes'][key]={'workflow':workflow,'depends_on':[source],'inputs':{'objective':'$input.objective','context':'$input.'+key}}
                gate.setdefault('depends_on',[]).append(key); gate.setdefault('inputs',{})[key]=key+'.'+childgraph['nodes'][childgraph['terminal']]['output']; names.append(key)
            compiled=self._bound_graph(self.compile(definition),[scope(self.root,x) for x in r.get('write_scope',[])],r['spec_edit'],inp)
            for n,old in r['graph']['nodes'].items():
                require(n in compiled['nodes'] and (n==join or old==compiled['nodes'][n]),f'Expansion changed existing node {n}')
            r['nodes'].update({n:{'status':'pending','attempts':0} for n in compiled['nodes'] if n not in r['nodes']}); r.update(graph=compiled,graph_hash=digest(compiled),definition=definition,inputs=inp,fingerprints=self._fingerprints(compiled),expansion_count=counter+len(items)); self._event(r,'expanded',source=source,field=field,children=names); return names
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
        r=self.get(rid); groups=[*[h['nodes'] for h in r['history']],r['nodes']]; durations={k:max(0,v.get('finished',time.time())-v['started']) if 'started' in v else 0 for k,v in r['nodes'].items()}; critical={}
        for k in r['graph']['order']: critical[k]=durations[k]+max((critical[d] for d in r['graph']['nodes'][k]['depends_on']),default=0)
        counts={status:sum(v['status']==status for v in r['nodes'].values()) for status in ('completed','pending','claimed','blocked','failed','skipped')}
        return {'run':rid,'status':r['status'],'outcome':r.get('outcome'),'iterations':r['iteration'],'elapsed_seconds':round(time.time()-r['created'],2),'attempts':sum(v['attempts'] for group in groups for v in group.values()),'completed_nodes':counts['completed'],'total_nodes':len(r['nodes']),'counts':counts,'critical_path_seconds_current_iteration':round(max(critical.values(),default=0),2),'worker_seconds_current_iteration':round(sum(durations.values()),2),'recoveries':r.get('recoveries',{}),'outcomes':{k:v['result']['output'] for k,v in r['nodes'].items() if v['status']=='completed' and r['graph']['nodes'][k]['gate']},'event_count':len(r['events'])}
