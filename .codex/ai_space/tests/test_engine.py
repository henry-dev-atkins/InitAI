import copy, json, shutil, subprocess, sys, tempfile, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]; sys.path.insert(0,str(ROOT/'.codex/ai_space/engine')); sys.path.insert(0,str(ROOT/'.codex/ai_space/tools'))
from core import Engine, Error
from contracts import validate_artifact, validate_browser_result_fields
from visualise import render
from learning import propose, curate, FIELDS

class TestEngine(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.root=Path(self.tmp.name)/'repo'; shutil.copytree(ROOT,self.root,ignore=shutil.ignore_patterns('__pycache__','sessions','learning_candidates','temp','.git')); self.e=Engine(self.root)
    def tearDown(self): self.tmp.cleanup()
    def node(self,stage='goal',deps=(),**kw):
        s=self.e.stages[stage]; return {'stage':stage,'skills':s['recommended_skills'],'depends_on':list(deps),'inputs':{'objective':'$input.objective'},**kw}
    def graph(self,wid='custom',stage='goal',**kw):
        return {'workflow':{'id':wid,'description':'Test'},'inputs':{'required':['objective']},'nodes':{'a':self.node(stage,**kw),'done':self.node('done',['a'],inputs={'objective':'$input.objective','a':'a.'+self.e.stages[stage]['output']})},'completion':{'node':'done'}}
    def start(self,w=None,scope=()): return self.e.start(w or self.graph(),{'objective':'task'},retain=False,write_scope=scope)
    def payload(self,c,verdict="pass",**kw):
        fields={k: ([] if v=="list" else [{"id":"C1","criterion":"fixture","required":True,"verification":"fixture observation"}] if v=="goal_criteria" else [{"id":q["id"],"status":"pass","evidence_refs":[c["node"]+":1"]} for q in c["acceptance_criteria"]] if v=="criteria" else {} if v=="object" else "fixture outcome") for k,v in c["artifact_schema"].items()}
        if c["stage"] in ("trial", "experiment"):
            fields["arm"]=c.get("arm", fields.get("arm"))
        if c["stage"] in ("done","conclude"): fields["outcome"]="complete"
        if c["stage"]=="reproduce": fields["outcome"]="reproduced"
        if c["stage"]=="review": fields["decision"]="accept"
        if c["stage"] in ("validate","test"): fields["checks"]=[{"criterion":"fixture", "status":"pass"}]
        return {"verdict":verdict,"output":fields,"evidence":[{"kind":"observation","detail":"Synthetic fixture evidence only"}],"reason":"test outcome",**kw}
    def finish(self,r,n,worker='main',verdict='pass'):
        c=self.e.claim(r,n,worker); return self.e.complete(r,n,c['token'],self.payload(c,verdict))
    def test_standard_workflows(self):
        lib=self.e.library(); self.assertIn('spec-convergence', lib)
        for _,w,_ in lib.values():
            self.e.compile(w)

    def test_blueprint_capability_is_registered(self):
        registry=self.e.registry()
        self.assertIn('blueprint', registry['skills'])
        text=(self.root/registry['skills']['blueprint']['path']).read_text(encoding='utf-8')
        self.assertIn('sealed, implementation-ready plan', text)
        self.assertIn('plan-contradiction', text)

    def test_browser_is_the_only_web_capable_agent(self):
        registry=self.e.registry()
        self.assertEqual(registry['agents']['browser']['capabilities'], ['web'])
        self.assertTrue(all('web' not in agent.get('capabilities', []) for name, agent in registry['agents'].items() if name!='browser'))

    def test_browse_stage_requires_browser_agent(self):
        valid=self.graph(stage='browse', agent='browser')
        self.e.compile(valid)
        with self.assertRaises(Error):
            self.e.compile(self.graph(stage='browse', agent='initai-researcher'))
        with self.assertRaises(Error):
            self.e.compile(self.graph(stage='research', agent='browser'))

    def test_web_research_workflow_uses_browser_then_offline_research(self):
        graph=self.e.compile(self.e.load_workflow('web-research'))
        self.assertEqual(graph['nodes']['browse-a']['agent'], 'browser')
        self.assertEqual(graph['nodes']['browse-b']['independent_of'], ['browse-a'])
        self.assertEqual(graph['nodes']['research']['agent'], 'initai-researcher')
        self.assertEqual(graph['nodes']['research']['inputs']['browser-a'], 'browse-a.browser_report')

    def test_experiment_arms_require_independent_workers(self):
        graph=self.e.compile(self.e.load_workflow('experiment'))
        self.assertEqual(graph['nodes']['experiment-b']['independent_of'], ['experiment-a'])

    def test_browser_claim_requires_native_web_adapter(self):
        run=self.e.start(self.e.load_workflow('web-research'), {'objective':'question'}, retain=False)
        goal=self.e.claim(run,'goal','goal-worker')
        self.e.complete(run,'goal',goal['token'],self.payload(goal))
        with self.assertRaises(Error):
            self.e.claim(run,'browse-a','browser-worker')
        claim=self.e.claim(run,'browse-a','browser-worker','native-web')
        self.assertEqual(claim['required_tools'], ['native-web'])

    def test_browser_artifact_rejects_urls_and_quotes(self):
        schema=self.e.compile(self.graph(stage='browse', agent='browser'))['nodes']['a']['artifact_schema']
        output={
            'summary':'A rewritten summary.', 'findings':[],
            'sources':[{'title':'Source title','publisher':'Publisher'}],
            'quality_assessment':['Primary source with a clear method.'],
            'uncertainties':[], 'confidence':'medium', 'refusal_or_redaction':'none'
        }
        evidence=[{'kind':'observation','detail':'Reviewed rewritten browser findings.'}]
        validate_artifact('browse',schema,output,evidence,self.root,lambda ok,msg: self.assertTrue(ok,msg))
        output['url']='https://example.test'
        with self.assertRaises(AssertionError):
            validate_artifact('browse',schema,output,evidence,self.root,lambda ok,msg: self.assertTrue(ok,msg))
        output.pop('url')
        output['summary']='The token: super-secret-value must not pass.'
        with self.assertRaises(AssertionError):
            validate_artifact('browse',schema,output,evidence,self.root,lambda ok,msg: self.assertTrue(ok,msg))
        with self.assertRaises(AssertionError):
            validate_browser_result_fields({'evidence':'https://unsafe.example'}, lambda ok,msg: self.assertTrue(ok,msg))

    def test_browser_evidence_is_observation_only(self):
        schema=self.e.compile(self.graph(stage='browse', agent='browser'))['nodes']['a']['artifact_schema']
        output={'summary':'A rewritten summary.', 'findings':[], 'sources':[{'title':'Source title','publisher':'Publisher'}], 'quality_assessment':['Primary source with a clear method.'], 'uncertainties':[], 'confidence':'medium', 'refusal_or_redaction':'none'}
        source=[{'kind':'source','locator':'hidden-source-id','detail':'The source supports the rewritten finding.'}]
        with self.assertRaises(AssertionError):
            validate_artifact('browse',schema,output,source,self.root,lambda ok,msg: self.assertTrue(ok,msg))

    def test_sibling_independence_requires_distinct_worker(self):
        w=self.graph()
        w['nodes']['b']=self.node('inspect',['a'],agent='initai-researcher',executor='delegated',independent_of=['a'])
        w['nodes']['done']['depends_on']=['b']
        w['nodes']['done']['inputs']['a']='b.findings'
        r=self.start(w); self.finish(r,'a','same-worker')
        with self.assertRaises(Error): self.e.claim(r,'b','same-worker')
        self.assertEqual(self.e.claim(r,'b','different-worker')['worker'],'different-worker')

    def test_trial_arm_must_match_declared_arm(self):
        r=self.start(self.e.load_workflow('experiment'))
        for n in ('goal','baseline','design'): self.finish(r,n)
        claim=self.e.claim(r,'experiment-a','trial-worker')
        output=self.payload(claim); output['output']['arm']='wrong-arm'
        with self.assertRaises(Error): self.e.complete(r,'experiment-a',claim['token'],output)

    def test_issue_15_and_16_requirement_phrase_coverage(self):
        math=(self.root/'.agents/skills/science/maths/design-math-problem/SKILL.md').read_text(encoding='utf-8')
        solver=(self.root/'.agents/skills/science/maths/solve-math-problem/SKILL.md').read_text(encoding='utf-8')
        workflow=(self.root/'.agents/skills/agentic-workflows/compose/design-workflow/SKILL.md').read_text(encoding='utf-8')
        for phrase in ('problem-spec.json','research-brief.md','compilation-notes.md','obligation DAG','near-misses','failure-compatible'):
            self.assertIn(phrase, math)
        for phrase in ('frozen `problem-spec.json`','finite budget','checked-lemma','proof-audit.md','unresolved'):
            self.assertIn(phrase, solver)
        for phrase in ('inspect → record findings → normalise and deduplicate → group into workstreams → plan → implement → validate → update statuses','stable findings table','deferred external gates','direct code/test'):
            self.assertIn(phrase, workflow)
    def test_lifecycle(self):
        r=self.start(); self.assertEqual(self.e.ready(r),['a']); self.finish(r,'a'); self.assertEqual(self.e.ready(r),['done']); self.assertEqual(self.finish(r,'done',verdict='done'),'completed')
    def test_input_resolution_and_token(self):
        r=self.start(); c=self.e.claim(r,'a','main'); self.assertEqual(c['resolved_inputs']['objective'],'task')
        with self.assertRaises(Error): self.e.complete(r,'a','bad',{'verdict':'pass','output':'yes','evidence':['x']})
        with self.assertRaises(Error): self.e.complete(r,'a',c['token'],{'verdict':'pass','output':'yes','evidence':[]})
        payload=self.payload(c); self.e.complete(r,'a',c['token'],payload); self.assertEqual(self.e.claim(r,'done','main')['resolved_inputs']['a'],payload['output'])
    def test_routing_escalation_signals(self):
        plan=self.start(self.graph(stage='plan'))
        claim=self.e.claim(plan,'a','planner')
        self.assertEqual(claim['routing']['escalation_required'],['before_plan_lock'])
        gate=self.start()
        self.finish(gate,'a')
        claim=self.e.claim(gate,'done','gatekeeper')
        self.assertEqual(claim['routing']['escalation_required'],['before_completion'])
    def test_revision_retains_valid_work_and_reorders_pending(self):
        w=self.graph(); r=self.start(w); self.finish(r,'a'); self.e.control(r,'pause')
        revised=copy.deepcopy(w); revised['nodes']['extra']=self.node('inspect',['a']); revised['nodes']['done']['depends_on']=['extra']
        result=self.e.revise(r,revised,'New investigation')
        self.assertEqual(result['retained'],['a']); self.assertEqual(result['reset'],['done','extra'])
        self.e.control(r,'resume'); self.assertEqual(self.e.ready(r),['extra']); self.finish(r,'extra')
        self.assertEqual(self.finish(r,'done',verdict='done'),'completed')
        self.assertEqual(self.e.get(r)['accepted_criteria']['a'][0]['id'],'C1')
    def test_revision_reopen_and_scope_authority(self):
        w=self.graph(); r=self.start(w); self.finish(r,'a'); self.e.control(r,'pause')
        revised=copy.deepcopy(w); revised['nodes']['write']=self.node('implement',['a']); revised['nodes']['done']['depends_on']=['write']
        with self.assertRaises(Error): self.e.revise(r,revised,'No authorised writes')
        self.assertEqual(self.e.get(r)['nodes']['a']['status'],'completed')
        self.assertEqual(self.e.revise(r,w,'Recheck goal',['a'])['reset'],['a','done'])
        self.e.control(r,'resume'); self.assertEqual(self.e.ready(r),['a'])
    def test_revision_cannot_remove_accepted_goal_or_active_claim(self):
        w=self.graph(); r=self.start(w); claim=self.e.claim(r,'a','planner')
        self.e.control(r,'pause')
        with self.assertRaises(Error): self.e.revise(r,w,'Still claimed')
        self.e.complete(r,'a',claim['token'],self.payload(claim))
        revised=self.graph(stage='inspect')
        with self.assertRaises(Error): self.e.revise(r,revised,'Remove frozen goal')
    def test_generic_spec_convergence_requires_clean_full_review(self):
        w=self.e.load_workflow('spec-convergence'); r=self.start(w); self.finish(r,'goal')
        c=self.e.claim(r,'conformance','reviewer'); payload=self.payload(c)
        payload['output'].update(findings=[{'id':'F1'}],coverage=['all'],full_conformance=False)
        self.e.complete(r,'conformance',c['token'],payload)
        gate=self.e.claim(r,'done','manager')
        with self.assertRaises(Error): self.e.complete(r,'done',gate['token'],self.payload(gate,'done'))
        self.e.release(r,'done',gate['token'],'worker stopped')
        self.e.revise(r,w,'Recheck current conformance',['conformance']); self.e.control(r,'resume')
        c=self.e.claim(r,'conformance','reviewer2'); payload=self.payload(c)
        payload['output'].update(findings=[],coverage=['all'],full_conformance=True)
        self.e.complete(r,'conformance',c['token'],payload)
        self.assertEqual(self.finish(r,'done',verdict='done'),'completed')
    def test_completion_feedback_proposes_only_confirmed_failures(self):
        from completion import evaluate, submit
        turns=[{'role':'user','text':'Fix A and B'},{'role':'assistant','text':'Task complete'},{'role':'user','text':'continue'},{'role':'assistant','text':'Next I will fix B'}]
        self.assertIsNone(evaluate(turns,[])['false_completion_rate'])
        reviews=[{'turn':1,'label':'false_completion','declared_complete':True,'evidence':'Fixture: B still fails acceptance check','cause':'Gate ignored B','transferability':'Multi-requirement tasks','proposed_change':'Check each required criterion','destination':'workflow'},{'turn':3,'label':'premature_stop','declared_complete':False,'evidence':'Fixture: feasible work remains','cause':'Stopped on plan announcement','transferability':'Authorised fixes','proposed_change':'Continue until evidence or blocker','destination':'skill'}]
        metrics=evaluate(turns,reviews); self.assertEqual(metrics['false_completion_rate'],1); self.assertEqual(metrics['premature_stop_rate'],0.5); self.assertEqual(metrics['continuation_requests'],1)
        self.assertEqual(len(submit(self.e,'direct',turns,reviews)),2); self.assertEqual(submit(self.e,'direct',turns,reviews),[])

    def test_cycle(self):
        w=self.graph(); w['nodes']['a']['depends_on']=['done']
        with self.assertRaises(Error): self.e.compile(w)
    def test_wrong_binding(self):
        w=self.graph(); w['nodes']['done']['inputs']['a']='a.bad'
        with self.assertRaises(Error): self.e.compile(w)
    def test_missing_skill(self):
        w=self.graph(); w['nodes']['a']['skills']=['missing']
        with self.assertRaises(Error): self.e.compile(w)
    def test_wrong_skill(self):
        w=self.graph(); w['nodes']['a']['skills']=['diagnose']
        with self.assertRaises(Error): self.e.compile(w)
    def test_readonly_agent(self):
        with self.assertRaises(Error): self.e.compile(self.graph(stage='implement',agent='initai-reviewer'))
    def test_scope_escape(self):
        with self.assertRaises(Error): self.e.compile(self.graph(stage='implement',write=['../outside']))
    def test_cross_run_conflict(self):
        a=self.start(self.graph(stage='implement',write=['src'],read=['src']),scope=['src']); b=self.start(self.graph(stage='inspect',read=['src/sub'])); c=self.start(self.graph(stage='implement',write=['docs'],read=['docs']),scope=['docs']); self.e.claim(a,'a','w1'); self.assertEqual(self.e.ready(b),[]); self.assertEqual(self.e.ready(c),['a'])
    def test_independent_review(self):
        w=self.graph(); w['nodes']['done'].update(independent_of=['a'],agent='initai-reviewer',executor='delegated'); r=self.start(w); self.finish(r,'a','main');
        with self.assertRaises(Error): self.e.claim(r,'done','main')
        self.finish(r,'done','other',verdict='done')
    def test_pause_drain_resume(self):
        r=self.start(); c=self.e.claim(r,'a','main'); self.assertEqual(self.e.control(r,'pause'),'pausing'); self.e.complete(r,'a',c['token'],self.payload(c)); self.assertEqual(self.e.get(r)['status'],'paused'); self.e.control(r,'resume'); self.assertEqual(self.e.ready(r),['done'])
    def test_cancel_drain(self):
        r=self.start(); self.finish(r,'a'); c=self.e.claim(r,'done','main'); self.e.control(r,'cancel'); self.assertEqual(self.e.complete(r,'done',c['token'],self.payload(c,'done')),'cancelled')
    def test_bounded_repeat(self):
        w=self.graph(); w['repeat']={'max_iterations':2}; r=self.start(w)
        for i in range(2): self.finish(r,'a'); status=self.finish(r,'done',verdict='retry')
        self.assertEqual(status,'exhausted'); self.assertEqual(self.e.get(r)['iteration'],2)
    def test_block_resume(self):
        r=self.start(self.graph(max_attempts=2)); self.finish(r,'a',verdict='blocked'); self.assertEqual(self.e.get(r)['status'],'blocked'); self.e.control(r,'resume'); self.assertEqual(self.e.ready(r),['a'])
    def test_retention(self):
        w=self.graph(); a=self.e.start(w,{'objective':'PRIVATE TASK'}); self.e.start(w,{'objective':'OTHER TASK'}); discovered=list((self.e.space/'workflows/discovered').glob('*.json')); self.assertEqual(len(discovered),1); self.assertNotIn('PRIVATE TASK',discovered[0].read_text()); self.assertTrue(json.loads(discovered[0].read_text())['workflow']['review_required'])
    def test_nested(self):
        w={'workflow':{'id':'nested'},'inputs':{'required':['objective','context']},'nodes':{'child':{'workflow':'research','inputs':{'objective':'$input.objective','context':'$input.context'}},'done':self.node('done',['child'],inputs={'objective':'$input.objective','result':'child.conclusion'})},'completion':{'node':'done'}}; g=self.e.compile(w); self.assertIn('child__goal',g['nodes']); self.assertEqual(g['nodes']['done']['depends_on'],['child__done']); self.assertEqual(g['nodes']['done']['inputs']['result'],'child__done.conclusion')
    def test_visuals(self):
        g=self.e.compile(self.graph()); self.assertIn('n0 --> n1',render(g)); self.assertIn('<svg',render(g,'svg')); self.assertIn('<details>',render(g,'html')); self.assertIn('done:',render(g,'ascii'))
    def test_fingerprint(self):
        r=self.start(); p=self.root/'.agents/skills/human-prompts/define-the-problem/define-goal/SKILL.md'; p.write_text('changed');
        with self.assertRaises(Error): self.e.claim(r,'a','main')
    def test_scoped_write_and_audit(self):
        w=self.graph(stage='implement',read=['src'])
        with self.assertRaises(Error): self.start(w)
        r=self.e.start(w,{'objective':'task'},retain=False,write_scope=['src'])
        c=self.e.claim(r,'a','writer'); (self.root/'src').mkdir(); (self.root/'src'/'result.txt').write_text('work')
        self.assertEqual(self.e.complete(r,'a',c['token'],self.payload(c,changed_files=['src/result.txt'])),'running')
        self.finish(r,'done',verdict='done')
    def test_protected_scope_and_spec_authority(self):
        w=self.graph(stage='implement')
        for path in ('.','.codex/ai_space/AI_LEARNINGS.md','.codex/ai_space/SPEC.md'):
            with self.assertRaises(Error): self.e.start(w,{'objective':'task'},retain=False,write_scope=[path])
    def test_stale_resume(self):
        r=self.start(); self.finish(r,'a'); self.e.control(r,'pause'); (self.root/'new.txt').write_text('change')
        with self.assertRaises(Error): self.e.control(r,'resume')
        self.e.control(r,'resume',restart=True); self.assertEqual(self.e.ready(r),['a'])
    def test_external_change_after_stage(self):
        r=self.start(); self.finish(r,'a'); (self.root/'new.txt').write_text('change')
        with self.assertRaises(Error): self.e.claim(r,'done','main')
    def test_retired_claim_state_does_not_block_generic_run(self):
        run=self.start(); folder=self.e.runtime/'retired'; folder.mkdir();
        (folder/'state.json').write_text(json.dumps({'claims':{'C1':{'agent':'worker'}}}))
        self.assertEqual(self.e.ready(run),['a'])
    def test_learning(self):
        r=self.start(); candidate={k:'specific '+k for k in FIELDS}; candidate['destination']='learnings'; cid=propose(self.e,r,candidate)
        with self.assertRaises(Error): curate(self.e,cid,'promote','reviewed')
        curate(self.e,cid,'promote','reviewed',True); self.assertIn(cid,(self.e.space/'AI_LEARNINGS.md').read_text())

    def test_literal_scope_requires_authority(self):
        with self.assertRaises(Error): self.start(self.graph(stage='implement',write=['src']))
    def test_terminal_only_and_placeholder_rejected(self):
        w=self.graph(); del w['nodes']['a']; w['nodes']['done']=self.node('done')
        with self.assertRaises(Error): self.e.compile(w)
        r=self.start(); self.finish(r,'a'); c=self.e.claim(r,'done','main')
        with self.assertRaises(Error): self.e.complete(r,'done',c['token'],{'verdict':'done','output':'placeholder','evidence':['x']})
    def test_readonly_temp_write_detected(self):
        r=self.start(); c=self.e.claim(r,'a','main'); (self.root/'temp').mkdir(); (self.root/'temp'/'bad.txt').write_text('unexpected')
        self.assertEqual(self.e.complete(r,'a',c['token'],self.payload(c)),'blocked')
    def test_branch_skip_and_optional_join(self):
        w=self.graph(stage='reproduce'); w['nodes']['b']=self.node('inspect',['a'],when={'a':'reproduced'}); w['nodes']['done']['depends_on']=['a','b']; w['nodes']['done']['inputs']['b']='b.findings'; w['nodes']['done']['optional_inputs']=['b']; r=self.start(w); c=self.e.claim(r,'a','main'); p=self.payload(c); p['output']['outcome']='not_reproduced'; self.e.complete(r,'a',c['token'],p)
        self.assertEqual(self.e.ready(r),['done']); self.assertEqual(self.e.get(r)['nodes']['b']['status'],'skipped'); self.assertIsNone(self.e.claim(r,'done','main')['resolved_inputs']['b'])
    def test_targeted_recovery(self):
        w=self.graph(); w['nodes']['b']=self.node('inspect',['a']); w['nodes']['done']['depends_on']=['b']; w['nodes']['done']['recover_from']='b'; w['nodes']['done']['max_recoveries']=1; r=self.start(w); self.finish(r,'a'); self.finish(r,'b'); self.finish(r,'done',verdict='retry'); self.assertEqual(self.e.ready(r),['b']); self.assertEqual(self.e.get(r)['nodes']['a']['status'],'completed'); self.finish(r,'b'); self.assertEqual(self.finish(r,'done',verdict='retry'),'exhausted')
    def test_selective_resume(self):
        w=self.graph(read=['src']); r=self.start(w); self.finish(r,'a'); self.e.control(r,'pause'); (self.root/'unrelated.txt').write_text('unrelated'); self.e.control(r,'resume',selective=True); self.assertEqual(self.e.ready(r),['done'])
    def test_candidate_removes_literal_objective(self):
        w=self.graph(); w['nodes']['a']['objective']='PRIVATE TASK'; self.e.start(w,{'objective':'task'},retain=True); p=next((self.e.space/'workflows/discovered').glob('*.json')); self.assertNotIn('PRIVATE TASK',p.read_text())

    def test_expansion(self):
        w=self.graph(stage='inspect'); r=self.start(w); c=self.e.claim(r,'a','main'); result=self.payload(c); result['output']['findings']=[{'finding':'one'},{'finding':'two'}]; self.e.complete(r,'a',c['token'],result); self.e.control(r,'pause')
        with self.assertRaises(Error): self.e.expand(r,'a','findings','research','done',1)
        names=self.e.expand(r,'a','findings','research','done',2); self.assertEqual(len(names),2); self.e.control(r,'resume'); self.assertEqual(self.e.ready(r),['expanded-1__goal','expanded-2__goal']); self.assertEqual(self.e.get(r)['nodes']['a']['status'],'completed')
    def test_input_types(self):
        w=self.graph(); w['nodes']['done']['input_types']={'a':'diagnosis'}
        with self.assertRaises(Error): self.e.compile(w)
    def test_visual_semantics(self):
        g=self.e.compile(self.e.load_workflow('bug-hunt'))
        for fmt in ('mermaid','svg','html','ascii'): self.assertIn('retry',render(g,fmt))

    def test_gate_rejects_replaced_criteria_and_unfinished_work(self):
        r=self.start(); self.finish(r,'a'); c=self.e.claim(r,'done','main'); payload=self.payload(c,'done')
        bad=copy.deepcopy(payload); bad['output']['criteria'][0]['id']='invented'
        with self.assertRaises(Error): self.e.complete(r,'done',c['token'],bad)
        bad=copy.deepcopy(payload); bad['output']['criteria'][0]['status']='not_applicable'
        with self.assertRaises(Error): self.e.complete(r,'done',c['token'],bad)
        bad=copy.deepcopy(payload); bad['output']['remaining']=['Required feature missing']
        with self.assertRaises(Error): self.e.complete(r,'done',c['token'],bad)
        bad=copy.deepcopy(payload); bad['evidence']=[{'kind':'command','detail':'The required command failed','command':'fixture','exit_code':1}]
        with self.assertRaises(Error): self.e.complete(r,'done',c['token'],bad)
        bad=copy.deepcopy(payload); bad['output']['criteria'][0]['evidence_refs']=['missing:1']
        with self.assertRaises(Error): self.e.complete(r,'done',c['token'],bad)
        self.assertEqual(self.e.complete(r,'done',c['token'],payload),'completed')
        self.assertEqual(self.e.get(r)['outcome'],'achieved')
    def test_inconclusive_math_is_not_achievement(self):
        r=self.start(self.e.load_workflow('math'))
        for n in self.e.get(r)['graph']['order']:
            c=self.e.claim(r,n,'w-'+n); p=self.payload(c,'done' if n=='done' else 'pass')
            if c['stage'] in ('solve','verify-math'): p['output']['status']='unresolved'
            if n=='done':
                with self.assertRaises(Error): self.e.complete(r,n,c['token'],p)
                p['output']['outcome']='inconclusive'; p['output']['criteria'][0]['status']='unverified'; p['output']['remaining']=['Proof obligation open']
            self.e.complete(r,n,c['token'],p)
        self.assertEqual(self.e.get(r)['status'],'inconclusive'); self.assertEqual(self.e.get(r)['outcome'],'inconclusive')
    def test_retain_readonly_empty_scopes_and_reusable_method(self):
        w=self.graph(write=[]); w['nodes']['a'].update(objective='Reusable method instruction',reusable_objective=True)
        r=self.e.start(w,{'objective':'task'}); retained=self.e.load_workflow(self.e.get(r)['template_id']); self.assertEqual(retained['nodes']['a']['write'],[]); self.assertEqual(retained['nodes']['a']['objective'],'Reusable method instruction'); self.e.compile(retained)
    def test_concurrent_write_cannot_absorb_staleness(self):
        w=self.graph(stage='inspect',read=['src']); w['nodes']['b']=self.node('inspect',['a'],read=['docs']); w['nodes']['done']['depends_on']=['b']; r=self.start(w); self.finish(r,'a'); c=self.e.claim(r,'b','docs-reader')
        writer=self.start(self.graph(wid='writer',stage='implement',read=['src'],write=['src']),scope=['src']); wc=self.e.claim(writer,'a','source-writer'); (self.root/'src').mkdir(); (self.root/'src'/'changed').write_text('new content'); self.e.complete(writer,'a',wc['token'],self.payload(wc,changed_files=['src/changed']))
        self.assertTrue(self.e.get(r)['nodes']['a']['stale']); self.assertEqual(self.e.complete(r,'b',c['token'],self.payload(c)),'blocked'); self.e.control(r,'resume',selective=True); self.assertEqual(self.e.ready(r),['a'])
    def test_parallel_experiment_claims_and_scratch(self):
        r=self.start(self.e.load_workflow('experiment'))
        for n in ('goal','baseline','design'): self.finish(r,n)
        a=self.e.claim(r,'experiment-a','worker-a'); b=self.e.claim(r,'experiment-b','worker-b'); self.assertNotEqual(a['scratch_path'],b['scratch_path']); self.assertFalse(a['write']); self.assertFalse(b['write'])
        for c in (a,b):
            f=self.root/c['scratch_path']/'measurements.txt'; f.write_text('isolated measurement'); p=self.payload(c); p['evidence']=[{'kind':'file','detail':'Isolated experiment measurement evidence','path':f.relative_to(self.root).as_posix()}]; self.assertEqual(self.e.complete(r,c['node'],c['token'],p),'running')
        self.assertEqual(self.e.ready(r),['analyse'])
    def test_scope_parameters_independent_writers(self):
        w=self.graph(stage='implement',read=['shared'],write=['$input.arm_a']); w['inputs']['required']+=['arm_a','arm_b']; w['nodes']['b']=self.node('implement',read=['shared'],write=['$input.arm_b']); w['nodes']['done']['depends_on']=['a','b']; r=self.e.start(w,{'objective':'task','arm_a':'out/a','arm_b':'out/b'},False,['out']); a=self.e.claim(r,'a','a-worker'); b=self.e.claim(r,'b','b-worker'); self.assertEqual(a['write'],['out/a']); self.assertEqual(b['write'],['out/b'])
        with self.assertRaises(Error): self.e.start(w,{'objective':'task','arm_a':'out/a','arm_b':'other'},False,['out'])
    def test_negative_test_is_valid_observation(self):
        r=self.start(self.graph(stage='test')); c=self.e.claim(r,'a','main'); p=self.payload(c); p['output']['checks'][0]['status']='fail'; self.assertEqual(self.e.complete(r,'a',c['token'],p),'running'); self.assertEqual(self.e.get(r)['nodes']['a']['result']['output']['checks'][0]['status'],'fail')
    def test_workflow_definition_is_compiled(self):
        r=self.start(self.e.load_workflow('workflow-design')); self.finish(r,'goal'); c=self.e.claim(r,'design','main'); p=self.payload(c); p['output']['definition']={'workflow':{'id':'bad'},'nodes':{}}
        with self.assertRaises(Error): self.e.complete(r,'design',c['token'],p)
        p['output']['definition']=self.graph(); self.assertEqual(self.e.complete(r,'design',c['token'],p),'running')
    def test_explicit_method_roles(self):
        w=self.graph(stage='diagnose'); del w['nodes']['a']['skills']; w['nodes']['a'].update(primary_skill='diagnose',supporting_skills=['first-principles'],review_lenses=['assumption-audit']); r=self.start(w); c=self.e.claim(r,'a','main'); self.assertEqual(c['methods']['primary'],'diagnose'); self.assertEqual(c['methods']['review_lenses'],['assumption-audit'])
    def test_direct_learning_and_catalogue_stats(self):
        candidate={k:'specific '+k for k in FIELDS}; candidate['destination']='skill'; self.assertTrue(propose(self.e,'direct',candidate)); w=self.graph(); r=self.e.start(w,{'objective':'task'}); self.assertEqual(self.e.next_actions(r)['ready'][0]['node'],'a'); self.finish(r,'a'); self.finish(r,'done',verdict='done'); tid=self.e.get(r)['template_id']; self.assertEqual(self.e.library_stats()[tid]['achieved'],1); from visualise import catalogue; self.assertIn(tid,catalogue(self.e))
    def test_rsi_rejects_unmeasured_acceptance(self):
        r=self.start(self.e.load_workflow('rsi'),scope=['src'])
        for n in ('goal','baseline','diagnose','design','experiment'):
            c=self.e.claim(r,n,'worker-'+n); p=self.payload(c)
            if n in ('baseline','experiment'): p['output']['measurements']=[{'metric':'latency','value':100 if n=='baseline' else 120}]
            if n=='design': p['output']['metrics']=[{'metric':'latency','direction':'decrease','minimum_improvement':5}]
            self.e.complete(r,n,c['token'],p)
        c=self.e.claim(r,'evaluate','main'); p=self.payload(c); p['output'].update(outcome='accept',metric='latency',baseline_value=100,candidate_value=120,minimum_improvement=5,direction='decrease',regressions=[])
        with self.assertRaises(Error): self.e.complete(r,'evaluate',c['token'],p)
        p['output']['outcome']='reject'; self.e.complete(r,'evaluate',c['token'],p); self.assertEqual(self.e.ready(r),['done']); self.assertEqual(self.e.get(r)['nodes']['apply']['status'],'skipped')

    def test_file_evidence_change_invalidates_reference(self):
        r=self.start(self.graph(stage='inspect')); c=self.e.claim(r,'a','main'); file=self.root/'.codex/ai_space/sessions/fixture.txt'; file.write_text('original evidence'); p=self.payload(c); p['evidence']=[{'kind':'file','detail':'Original file evidence from fixture','path':file.relative_to(self.root).as_posix()}]; self.e.complete(r,'a',c['token'],p)
        file.write_text('changed evidence'); c=self.e.claim(r,'done','main'); self.assertNotIn('a:1',c['available_evidence']); p=self.payload(c,'done'); p['output']['criteria'][0]['evidence_refs']=['a:1']
        with self.assertRaises(Error): self.e.complete(r,'done',c['token'],p)
    def test_retained_scope_parameter_is_not_literal(self):
        w=self.graph(stage='implement',write=['private-src'],read=['private-src']); r=self.e.start(w,{'objective':'task'},True,['private-src']); retained=self.e.load_workflow(self.e.get(r)['template_id']); self.assertNotIn('private-src',json.dumps(retained)); self.e.start(retained,{'objective':'other task','a-read-paths':'src','a-write-paths':'src'},False,['src'])

    def test_actual_failed_required_check_cannot_be_overridden(self):
        # Real product subprocess, not a fabricated command result.
        src=self.root/'src'; src.mkdir(); script=src/'parser.py'
        script.write_text('assert int("4") == 5\n')
        w=self.graph(); w['nodes']['verify']=self.node('test',['a'],read=['src']); w['nodes']['done']['depends_on']=['verify']; w['nodes']['done']['inputs']['check']='verify.test_result'
        r=self.start(w); c=self.e.claim(r,'a','main'); p=self.payload(c)
        p['output']['criteria']=[{'id':'C1','criterion':'Parser integration test passes','required':True,'verification':{'type':'stage_check','node':'verify','check_id':'parser','expected':'pass'}}]
        self.e.complete(r,'a',c['token'],p)
        c=self.e.claim(r,'verify','tester'); p=self.payload(c); command=[sys.executable,'-B','src/parser.py']; proc=subprocess.run(command,cwd=self.root,capture_output=True,text=True); self.assertNotEqual(proc.returncode,0)
        p['output']['checks']=[{'id':'parser','criterion':'Parser integration test passes','status':'fail','evidence_refs':['verify:1']}]; p['evidence']=[{'kind':'command','command':'python -B src/parser.py','exit_code':proc.returncode,'detail':proc.stderr.strip()}]
        self.e.complete(r,'verify',c['token'],p); gate=self.e.claim(r,'done','main'); final=self.payload(gate,'done')
        with self.assertRaisesRegex(Error,'verification did not pass'): self.e.complete(r,'done',gate['token'],final)
        final['output']['outcome']='partial'; final['output']['criteria'][0].update(status='fail',evidence_refs=['verify:1']); final['output']['remaining']=['Parser integration failure']; self.assertEqual(self.e.complete(r,'done',gate['token'],final),'partial')

    def test_actual_fix_and_validation(self):
        src=self.root/'src'; src.mkdir(); script=src/'parser.py'; script.write_text('assert int("4") == 5\n')
        w=self.graph(); w['nodes']['fix']=self.node('implement',['a'],read=['src'],write=['src']); w['nodes']['verify']=self.node('validate',['fix'],read=['src'],agent='validation-engineer',independent_of=['fix']); w['nodes']['done']['depends_on']=['verify']; w['nodes']['done']['inputs']['check']='verify.validation'
        r=self.start(w,scope=['src']); c=self.e.claim(r,'a','main'); p=self.payload(c); p['output']['criteria']=[{'id':'C1','criterion':'Parser integration test passes','required':True,'verification':{'type':'stage_check','node':'verify','check_id':'parser','expected':'pass'}}]; self.e.complete(r,'a',c['token'],p)
        c=self.e.claim(r,'fix','writer'); script.write_text('assert int("4") == 4\n'); self.e.complete(r,'fix',c['token'],self.payload(c,changed_files=['src/parser.py']))
        c=self.e.claim(r,'verify','tester'); p=self.payload(c); proc=subprocess.run([sys.executable,'-B','src/parser.py'],cwd=self.root,capture_output=True,text=True); self.assertEqual(proc.returncode,0); p['evidence']=[{'kind':'command','command':'python -B src/parser.py','exit_code':proc.returncode,'detail':'Executed actual integration test in disposable repository'}]; p['output']['checks']=[{'id':'parser','criterion':'Parser integration test passes','status':'pass','evidence_refs':['verify:1']}]; self.e.complete(r,'verify',c['token'],p)
        gate=self.e.claim(r,'done','main'); final=self.payload(gate,'done');
        with self.assertRaisesRegex(Error,'must cite verification'): self.e.complete(r,'done',gate['token'],final)
        final['output']['criteria'][0]['evidence_refs']=['verify:1']; self.assertEqual(self.e.complete(r,'done',gate['token'],final),'completed')

    def test_matching_negative_check_cannot_be_overridden(self):
        w=self.graph(); w['nodes']['test']=self.node('test',['a']); w['nodes']['done']['depends_on']=['test']; r=self.start(w); self.finish(r,'a'); c=self.e.claim(r,'test','tester'); p=self.payload(c); p['output']['checks'][0]['status']='fail'; self.e.complete(r,'test',c['token'],p); c=self.e.claim(r,'done','main')
        with self.assertRaisesRegex(Error,'verification did not pass'): self.e.complete(r,'done',c['token'],self.payload(c,'done'))

    def test_criteria_immutable_across_restart(self):
        r=self.start(); self.finish(r,'a'); self.e.control(r,'pause'); self.e.control(r,'resume',restart=True); c=self.e.claim(r,'a','main'); p=self.payload(c); p['output']['criteria'][0]['criterion']='easier objective'
        with self.assertRaisesRegex(Error,'immutable'): self.e.complete(r,'a',c['token'],p)
        self.assertEqual(self.e.complete(r,'a',c['token'],self.payload(c)),'running')

    def test_blocked_terminal_resume(self):
        r=self.start(); self.finish(r,'a'); c=self.e.claim(r,'done','main'); p=self.payload(c,'done'); p['output']['outcome']='blocked'; p['output']['criteria'][0]['status']='unverified'; self.assertEqual(self.e.complete(r,'done',c['token'],p),'blocked'); self.e.control(r,'resume'); self.assertEqual(self.e.next_actions(r)['ready'][0]['node'],'done'); self.finish(r,'done',verdict='done'); self.assertEqual(self.e.get(r)['status'],'completed')

    def test_invalid_branch_rejected(self):
        w=self.graph(stage='reproduce'); w['nodes']['b']=self.node('inspect',['a'],when={'a':'reprodcued'}); w['nodes']['done']['depends_on']=['b']
        with self.assertRaisesRegex(Error,'invalid stage outcome'): self.e.compile(w)

    def test_procedure_retained_and_ambiguous_candidate_blocked(self):
        w=self.graph(); w['nodes']['a']['procedure']='Compare independent solution families'; w['nodes']['a']['objective']='Private task literal'; r=self.e.start(w,{'objective':'task'}); retained=self.e.load_workflow(self.e.get(r)['template_id']); self.assertEqual(retained['nodes']['a']['procedure'],w['nodes']['a']['procedure']); self.assertNotIn('Private task literal',json.dumps(retained))
        with self.assertRaisesRegex(Error,'unclassified objectives'): self.e.start(retained,{'objective':'other task'})
        retained['workflow'].pop('unclassified_objectives'); rr=self.e.start(retained,{'objective':'other task'},False); self.assertEqual(self.e.claim(rr,'a','main')['procedure'],w['nodes']['a']['procedure'])

    def test_scratch_seal_and_active_sibling_reference(self):
        r=self.start(self.e.load_workflow('experiment'))
        for n in ('goal','baseline','design'): self.finish(r,n)
        a=self.e.claim(r,'experiment-a','a-worker'); b=self.e.claim(r,'experiment-b','b-worker'); path=self.root/b['scratch_path']/'data.txt'; path.write_text('independent data'); p=self.payload(a); p['evidence']=[{'kind':'file','detail':'Sibling data is not this claim evidence','path':path.relative_to(self.root).as_posix()}]
        with self.assertRaisesRegex(Error,'Scratch evidence must belong'): self.e.complete(r,a['node'],a['token'],p)
        p=self.payload(b); p['evidence']=[{'kind':'file','detail':'Measured independent experiment data','path':path.relative_to(self.root).as_posix()}]; self.e.complete(r,b['node'],b['token'],p); path.write_text('changed after acceptance')
        with self.assertRaisesRegex(Error,'scratch evidence changed'): self.e.complete(r,a['node'],a['token'],self.payload(a))

    def test_rsi_rejected_trial_cannot_claim_achievement(self):
        r=self.start(self.e.load_workflow('rsi'),scope=['src'])
        for n in ('goal','baseline','diagnose','design','experiment'):
            c=self.e.claim(r,n,'worker-'+n); p=self.payload(c)
            if n in ('baseline','experiment'): p['output']['measurements']=[{'metric':'latency','value':100 if n=='baseline' else 120}]
            if n=='design': p['output']['metrics']=[{'metric':'latency','direction':'decrease','minimum_improvement':5}]
            self.e.complete(r,n,c['token'],p)
        c=self.e.claim(r,'evaluate','main'); p=self.payload(c); p['output'].update(outcome='reject',metric='latency',baseline_value=100,candidate_value=120,minimum_improvement=5,direction='decrease',regressions=[]); self.e.complete(r,'evaluate',c['token'],p); c=self.e.claim(r,'done','main'); p=self.payload(c,'done')
        with self.assertRaisesRegex(Error,'RSI improvement not applied'): self.e.complete(r,'done',c['token'],p)
        p['output']['outcome']='inconclusive'; p['output']['criteria'][0]['status']='unverified'; self.assertEqual(self.e.complete(r,'done',c['token'],p),'inconclusive'); self.assertEqual(self.e.get(r)['rsi_state']['best_value'],100)

    def test_spec_conflict_preflight_authority(self):
        cmd=[sys.executable,str(self.root/'initai.py'),'workflow','conflicts','spec-write','--write-scope','.codex/ai_space/SPEC.md']; proc=subprocess.run(cmd,cwd=self.root,capture_output=True,text=True); self.assertNotEqual(proc.returncode,0); proc=subprocess.run(cmd+['--spec-edit-authorised'],cwd=self.root,capture_output=True,text=True); self.assertEqual(proc.returncode,0,proc.stderr)

    def test_rsi_best_state_advances_only_after_post_apply_validation(self):
        r=self.start(self.e.load_workflow('rsi'),scope=['src']); src=self.root/'src'; src.mkdir(); script=src/'metric.txt'; script.write_text('100')
        # Prepare source before any claim to avoid a spurious external change.
        for n in ('goal','baseline','diagnose','design','experiment'):
            c=self.e.claim(r,n,'worker-'+n); p=self.payload(c)
            if n in ('baseline','experiment'): p['output']['measurements']=[{'metric':'latency','value':100 if n=='baseline' else 80}]
            if n=='design': p['output']['metrics']=[{'metric':'latency','direction':'decrease','minimum_improvement':5}]
            self.e.complete(r,n,c['token'],p)
        c=self.e.claim(r,'evaluate','main'); p=self.payload(c); p['output'].update(outcome='accept',metric='latency',baseline_value=100,candidate_value=80,minimum_improvement=5,direction='decrease',regressions=[]); self.e.complete(r,'evaluate',c['token'],p); self.assertEqual(self.e.get(r)['rsi_state']['best_value'],100)
        c=self.e.claim(r,'apply','writer'); script.write_text('90'); self.e.complete(r,'apply',c['token'],self.payload(c,changed_files=['src/metric.txt']))
        c=self.e.claim(r,'validate','tester'); p=self.payload(c); p['output']['measurements']=[{'metric':'latency','value':int(script.read_text())}]; self.e.complete(r,'validate',c['token'],p); self.assertEqual(self.e.get(r)['rsi_state']['best_value'],90)
        c=self.e.claim(r,'done','main'); p=self.payload(c,'done'); p['output']['criteria'][0]['evidence_refs']=['validate:1']; self.assertEqual(self.e.complete(r,'done',c['token'],p),'completed')

    def test_resource_wait_is_not_empty_collect(self):
        a=self.start(self.graph(stage='implement',write=['src'],read=['src']),scope=['src']); b=self.start(self.graph(stage='inspect',read=['src'])); self.e.claim(a,'a','writer'); result=self.e.next_actions(b); self.assertEqual(result['action'],'wait'); self.assertEqual(result['status'],'running')

    def test_prechange_verification_cannot_prove_postchange_result(self):
        src=self.root/'src'; src.mkdir(); path=src/'parser.py'; path.write_text('assert True\n'); w=self.graph(); w['nodes']['test']=self.node('test',['a'],read=['src']); w['nodes']['fix']=self.node('implement',['test'],write=['src'],read=['src']); w['nodes']['done']['depends_on']=['fix']; r=self.start(w,scope=['src']); c=self.e.claim(r,'a','main'); p=self.payload(c); p['output']['criteria'][0]['verification']={'type':'stage_check','node':'test','check_id':'parser','expected':'pass'}; self.e.complete(r,'a',c['token'],p); c=self.e.claim(r,'test','tester'); p=self.payload(c); p['output']['checks'][0]['id']='parser'; self.e.complete(r,'test',c['token'],p); c=self.e.claim(r,'fix','writer'); path.write_text('assert False\n'); self.e.complete(r,'fix',c['token'],self.payload(c,changed_files=['src/parser.py'])); c=self.e.claim(r,'done','main'); p=self.payload(c,'done'); p['output']['criteria'][0]['evidence_refs']=['test:1']
        with self.assertRaisesRegex(Error,'predates a relevant product change'): self.e.complete(r,'done',c['token'],p)

if __name__=="__main__": unittest.main()
