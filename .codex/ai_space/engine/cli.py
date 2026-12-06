from __future__ import annotations
import argparse, json, sys
from pathlib import Path
from core import Engine, Error, read, require
from coordination import ProjectLockError
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from visualise import render
from learning import propose, list_candidates, curate

def emit(x): print(json.dumps(x,indent=2,ensure_ascii=False))
def parser():
    p=argparse.ArgumentParser(description='InitAI workflow engine'); p.add_argument('--root',type=Path,default=Path(__file__).resolve().parents[3]); sub=p.add_subparsers(dest='group',required=True)
    sub.add_parser('registry'); repo=sub.add_parser('repository').add_subparsers(dest='action',required=True); q=repo.add_parser('validate'); q.add_argument('manifest',type=Path); q=repo.add_parser('exec'); q.add_argument('manifest',type=Path); q.add_argument('repository'); q.add_argument('--write-scope',action='append',default=[]); q.add_argument('command',nargs=argparse.REMAINDER); l=sub.add_parser('learning').add_subparsers(dest='action',required=True); l.add_parser('list'); q=l.add_parser('propose'); q.add_argument('run'); q.add_argument('--candidate',type=Path,required=True); q=l.add_parser('curate'); q.add_argument('candidate'); q.add_argument('--decision',choices=['promote','reject','reclassify'],required=True); q.add_argument('--reason',required=True); q.add_argument('--human-approved',action='store_true'); w=sub.add_parser('workflow').add_subparsers(dest='action',required=True)
    w.add_parser('list'); q=w.add_parser('catalogue'); q.add_argument('--out',type=Path); q=w.add_parser('conflicts'); q.add_argument('workflow'); q.add_argument('--inputs',type=Path); q.add_argument('--write-scope',action='append',default=[]); q.add_argument('--spec-edit-authorised',action='store_true')
    for a in ('show','validate','visualise','retain'):
        q=w.add_parser(a); q.add_argument('workflow');
        if a=='visualise': visualargs(q)
    r=sub.add_parser('run').add_subparsers(dest='action',required=True); r.add_parser('list'); q=r.add_parser('start'); q.add_argument('workflow'); q.add_argument('--objective'); q.add_argument('--inputs',type=Path); q.add_argument('--repository-manifest',type=Path); q.add_argument('--no-retain',action='store_true'); q.add_argument('--write-scope',action='append',default=[]); q.add_argument('--spec-edit-authorised',action='store_true')
    for a in ('status','ready','next','pause','resume','cancel','evaluate','visualise','claim','complete','release','expand','revise'):
        q=r.add_parser(a); q.add_argument('run')
        if a=='visualise': visualargs(q)
        if a=='resume': q.add_argument('--restart',action='store_true'); q.add_argument('--revalidated',action='store_true'); q.add_argument('--selective',action='store_true')
        if a=='revise':
            q.add_argument('--definition',type=Path,required=True); q.add_argument('--reason',required=True); q.add_argument('--reopen',action='append',default=[])
        if a=='expand':
            q.add_argument('--source',required=True); q.add_argument('--field',required=True); q.add_argument('--workflow',required=True); q.add_argument('--join',required=True); q.add_argument('--max-instances',type=int,default=20)
        if a=='claim': q.add_argument('node'); q.add_argument('--worker',required=True); q.add_argument('--web-tool')
        if a=='complete': q.add_argument('node'); q.add_argument('--token',required=True); q.add_argument('--result',type=Path,required=True)
        if a=='release': q.add_argument('node'); q.add_argument('--token',required=True); q.add_argument('--reason',required=True); q.add_argument('--worker-stopped',action='store_true')
    q=l.add_parser('completion-review'); q.add_argument('run'); q.add_argument('--transcript',type=Path,required=True); q.add_argument('--reviews',type=Path); q.add_argument('--propose',action='store_true')
    return p

def visualargs(p):
    p.add_argument('--format',choices=['mermaid','ascii','svg','html'],default='mermaid'); p.add_argument('--detail',choices=['all','stages','skills','agents','dataflow','resources','timing'],default='all'); p.add_argument('--out',type=Path)
def output_visual(e,a,g,r=None):
    text=render(g,a.format,r,a.detail)
    if a.out:
        # Rendering is confined to the repository, not arbitrary system paths.
        p=a.out.absolute(); require(p.is_relative_to(e.root),'Output path must be inside the repository'); from core import scope; scope(e.root,p.relative_to(e.root).as_posix()); require(not p.exists(),'Refusing to overwrite an existing file'); p.parent.mkdir(parents=True,exist_ok=True); p.write_text(text,encoding='utf-8'); print(p)
    else: print(text)

def main():
    a=parser().parse_args()
    try:
        e=Engine(a.root)
        if a.group=='registry': emit(e.registry()); return
        if a.group=='repository':
            from repositories import load_manifest, execute
            manifest=a.manifest if a.manifest.is_absolute() else e.root/a.manifest
            require(manifest.is_file() and manifest.resolve().is_relative_to(e.root),'Repository manifest must be inside the Home Repo')
            repos=load_manifest(e.root,manifest)
            if a.action=='validate': emit({'repositories':[{**v,'root':str(v['root'])} for v in repos.values()]}); return
            while a.command and a.command[0]=='--write-scope':
                require(len(a.command)>1,'--write-scope needs a repository-qualified path')
                a.write_scope.append(a.command[1]); a.command=a.command[2:]
            require(a.command,'Supply a command after the manifest and repository')
            emit(execute(repos,a.repository,a.command,a.write_scope)); return
        if a.group=='learning':
            if a.action=='completion-review':
                from completion import evaluate, submit
                turns=read(a.transcript); reviews=read(a.reviews) if a.reviews else []
                result=evaluate(turns,reviews)
                if a.propose: result['learning_candidates']=submit(e,a.run,turns,reviews)
                emit(result)
            elif a.action=='list': emit(list_candidates(e))
            elif a.action=='propose': emit({'candidate':propose(e,a.run,read(a.candidate))})
            else: emit({'status':curate(e,a.candidate,a.decision,a.reason,a.human_approved)})
            return
        if a.group=='workflow':
            if a.action=='list':
                stats=e.library_stats(); emit([{'id':k,'category':b,**w['workflow'],'performance':stats.get(k,{'runs':0,'achieved':0,'other_terminal':0})} for k,(p,w,b) in e.library().items()]); return
            if a.action=='catalogue':
                from visualise import catalogue
                text=catalogue(e)
                if a.out:
                    from core import scope
                    p=a.out.absolute(); require(p.is_relative_to(e.root),'Output path must be inside the repository'); scope(e.root,p.relative_to(e.root).as_posix()); require(not p.exists(),'Refusing to overwrite an existing file'); p.parent.mkdir(parents=True,exist_ok=True); p.write_text(text,encoding='utf-8'); print(p)
                else: print(text)
                return
            w=e.load_workflow(a.workflow)
            if w['workflow'].get('engine')=='convergence':
                require(a.action!='retain','The specialised workflow is already retained')
                config=e.root/'.agents/workflow/workflow.toml'
                source=read(config)
                if a.action=='show': emit({**w,'definition':source}); return
                if a.action=='validate':
                    import subprocess
                    raise SystemExit(subprocess.call([sys.executable,str(e.root/'.agents/workflow/run.py'),'check','--repo',str(e.root)]))
                nodes={n:{'stage':n,'skills':[v['skill']] if 'skill' in v else [],'agent':v.get('agent','orchestrator'),'executor':'delegated','depends_on':v.get('depends_on',[]),'transitions':source['operations'].get(n,{}).get('transitions',{})} for n,v in source['nodes'].items()}
                from core import topo
                g={'id':'spec-convergence','description':'Specialised convergence runner; verdict transitions govern replanning and fresh conformance.','nodes':nodes,'order':topo(nodes),'terminal':'implementation_review','repeat':None,'specialised':True}
                output_visual(e,a,g); return
            g=e.compile(w)
            if a.action=='conflicts':
                from core import conflicts,ancestors,scope
                bound=e._bound_graph(g,[scope(e.root,p) for p in a.write_scope],a.spec_edit_authorised,read(a.inputs) if a.inputs else {})
                nodes=bound['nodes']; emit([{'nodes':[a,b],'reason':'resource or read/write overlap'} for i,a in enumerate(bound['order']) for b in bound['order'][i+1:] if a not in ancestors(nodes,b) and conflicts(nodes[a],nodes[b])]); return
            if a.action=='show': emit(w)
            elif a.action=='validate': emit(g)
            elif a.action=='retain':
                with e.transaction(): emit({'retained':e.retain(w,g)})
            else: output_visual(e,a,g)
        elif a.action=='list': emit(e.list_runs())
        elif a.action=='start':
            data=read(a.inputs) if a.inputs else {}; require(a.objective is not None or data,'Supply --objective or --inputs');
            if a.objective is not None: data['objective']=a.objective
            if a.repository_manifest:
                from repositories import load_manifest
                manifest=a.repository_manifest if a.repository_manifest.is_absolute() else e.root/a.repository_manifest
                require(manifest.is_file() and manifest.resolve().is_relative_to(e.root),'Repository manifest must be inside the Home Repo')
                repos=load_manifest(e.root,manifest)
                e.repository_manifest=[{'id':k,'root':str(v['root']),'write':v['write']} for k,v in repos.items()]
            emit({'run':e.start(e.load_workflow(a.workflow),data,not a.no_retain,a.write_scope,a.spec_edit_authorised)})
        elif a.action=='ready': emit(e.ready(a.run))
        elif a.action=='next': emit(e.next_actions(a.run))
        elif a.action=='status':
            r=e.get(a.run); emit({**r,'nodes':{n:{k:v for k,v in x.items() if k!='token'} for n,x in r['nodes'].items()}})
        elif a.action in ('pause','resume','cancel'):
            if a.action=='resume': require(a.restart or a.revalidated or a.selective,'Revalidate prior evidence, then use --revalidated, or use --restart to rerun the graph')
            emit({'status':e.control(a.run,a.action,getattr(a,'restart',False),getattr(a,'selective',False))})
        elif a.action=='evaluate': emit(e.evaluate(a.run))
        elif a.action=='revise': emit(e.revise(a.run,read(a.definition),a.reason,a.reopen))
        elif a.action=='expand': emit({'children':e.expand(a.run,a.source,a.field,a.workflow,a.join,a.max_instances)})
        elif a.action=='claim': emit(e.claim(a.run,a.node,a.worker,a.web_tool))
        elif a.action=='release':
            require(a.worker_stopped,'Confirm the worker is stopped before releasing its claim'); emit({'status':e.release(a.run,a.node,a.token,a.reason)})
        elif a.action=='complete': emit({'status':e.complete(a.run,a.node,a.token,read(a.result))})
        elif a.action=='visualise':
            r=e.get(a.run); output_visual(e,a,r['graph'],r)
    except ProjectLockError as exc:
        print(
            f"InitAI lock error: code={exc.code} phase={exc.phase} "
            f"path={exc.path} errno={exc.errno} winerror={exc.winerror} "
            f"retryable={exc.retryable}: {exc}",
            file=sys.stderr,
        )
        sys.exit(2)
    except (Error, OSError, ValueError, KeyError, TypeError) as exc:
        print(f'InitAI: {exc}',file=sys.stderr); sys.exit(2)
if __name__=='__main__': main()
