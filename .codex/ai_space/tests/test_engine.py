import copy, json, shutil, subprocess, sys, tempfile, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]; sys.path.insert(0,str(ROOT/'.codex/ai_space/engine')); sys.path.insert(0,str(ROOT/'.codex/ai_space/tools'))
from core import Engine, Error
from visualise import render
from learning import propose, curate, CRITERIA

class TestEngine(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.root=Path(self.tmp.name)/'repo'; shutil.copytree(ROOT,self.root,ignore=shutil.ignore_patterns('__pycache__','sessions','learning_candidates','temp','.git')); self.e=Engine(self.root)
    def tearDown(self): self.tmp.cleanup()
    def node(self,stage='goal',deps=(),**kw):
        s=self.e.stages[stage]; return {'stage':stage,'skills':s['recommended_skills'],'depends_on':list(deps),'inputs':{'objective':'$input.objective'},**kw}
    def graph(self,wid='custom',stage='goal',**kw):
        return {'workflow':{'id':wid,'description':'Test'},'inputs':{'required':['objective']},'nodes':{'a':self.node(stage,**kw),'done':self.node('done',['a'],inputs={'objective':'$input.objective','a':'a.'+self.e.stages[stage]['output']})},'completion':{'node':'done'}}
    def start(self,w=None): return self.e.start(w or self.graph(),{'objective':'task'},retain=False)
    def finish(self,r,n,worker='main',verdict='pass'):
        c=self.e.claim(r,n,worker); return self.e.complete(r,n,c['token'],{'verdict':verdict,'output':{'x':1},'evidence':['Observed test evidence'],'reason':'test outcome'})
    def test_standard_workflows(self):
        lib=self.e.library(); self.assertEqual(len(lib),14)
        for _,w,_ in lib.values():
            if w["workflow"].get("engine")!="convergence": self.e.compile(w)
    def test_lifecycle(self):
        r=self.start(); self.assertEqual(self.e.ready(r),['a']); self.finish(r,'a'); self.assertEqual(self.e.ready(r),['done']); self.assertEqual(self.finish(r,'done',verdict='done'),'completed')
    def test_input_resolution_and_token(self):
        r=self.start(); c=self.e.claim(r,'a','main'); self.assertEqual(c['resolved_inputs']['objective'],'task')
        with self.assertRaises(Error): self.e.complete(r,'a','bad',{'verdict':'pass','output':'yes','evidence':['x']})
        with self.assertRaises(Error): self.e.complete(r,'a',c['token'],{'verdict':'pass','output':'yes','evidence':[]})
        self.e.complete(r,'a',c['token'],{'verdict':'pass','output':'artifact','evidence':['x']}); self.assertEqual(self.e.claim(r,'done','main')['resolved_inputs']['a'],'artifact')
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
        a=self.start(self.graph(stage='implement',write=['src'],read=['src'])); b=self.start(self.graph(stage='inspect',read=['src/sub'])); c=self.start(self.graph(stage='implement',write=['docs'],read=['docs'])); self.e.claim(a,'a','w1'); self.assertEqual(self.e.ready(b),[]); self.assertEqual(self.e.ready(c),['a'])
    def test_independent_review(self):
        w=self.graph(); w['nodes']['done'].update(independent_of=['a'],agent='initai-reviewer',executor='delegated'); r=self.start(w); self.finish(r,'a','main');
        with self.assertRaises(Error): self.e.claim(r,'done','main')
        self.finish(r,'done','other',verdict='done')
    def test_pause_drain_resume(self):
        r=self.start(); c=self.e.claim(r,'a','main'); self.assertEqual(self.e.control(r,'pause'),'pausing'); self.e.complete(r,'a',c['token'],{'verdict':'pass','output':'x','evidence':['x']}); self.assertEqual(self.e.get(r)['status'],'paused'); self.e.control(r,'resume'); self.assertEqual(self.e.ready(r),['done'])
    def test_cancel_drain(self):
        r=self.start(); self.finish(r,'a'); c=self.e.claim(r,'done','main'); self.e.control(r,'cancel'); self.assertEqual(self.e.complete(r,'done',c['token'],{'verdict':'done','output':'x','evidence':['x']}),'cancelled')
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
        r=self.start(); p=self.root/'.agents/skills/define-goal/SKILL.md'; p.write_text('changed');
        with self.assertRaises(Error): self.e.claim(r,'a','main')
    def test_scoped_write_and_audit(self):
        w=self.graph(stage='implement',read=['src'])
        with self.assertRaises(Error): self.start(w)
        r=self.e.start(w,{'objective':'task'},retain=False,write_scope=['src'])
        c=self.e.claim(r,'a','writer'); (self.root/'src').mkdir(); (self.root/'src'/'result.txt').write_text('work')
        self.assertEqual(self.e.complete(r,'a',c['token'],{'verdict':'pass','output':'written','evidence':['file exists'],'changed_files':['src/result.txt']}),'running')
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
    def test_cross_engine_reservation(self):
        r=self.start(); folder=self.e.runtime/'legacy'; folder.mkdir(); (folder/'state.json').write_text(json.dumps({'claims':{'C1':{'agent':'worker'}}}))
        self.assertEqual(self.e.ready(r),[])
        with self.assertRaises(Error): self.e.claim(r,'a','main')
    def test_learning(self):
        r=self.start(); candidate={k:'specific '+k for k in ('title','trigger','rule','reason','evidence')}; candidate['criteria']={k:'justification' for k in CRITERIA}; cid=propose(self.e,r,candidate)
        with self.assertRaises(Error): curate(self.e,cid,'promote','reviewed')
        curate(self.e,cid,'promote','reviewed',True); self.assertIn(cid,(self.e.space/'AI_LEARNINGS.md').read_text())

if __name__=="__main__": unittest.main()
