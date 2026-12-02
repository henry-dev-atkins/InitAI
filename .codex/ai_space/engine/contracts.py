"""Mechanical artifact checks, not a proof that reported observations are true."""
from pathlib import Path
import math
import re

ACHIEVED = {'achieved', 'complete', 'answered', 'not_applicable'}
OUTCOMES = ACHIEVED | {'partial', 'inconclusive', 'blocked', 'failed'}

def text(value):
    return isinstance(value, str) and bool(value.strip())

SENSITIVE_OUTPUT = re.compile(r'(?i)(?:-----BEGIN [A-Z ]+ PRIVATE KEY-----|\b(?:sk|ghp|github_pat|xox[baprs])-[-_A-Za-z0-9]{12,}|\bAKIA[0-9A-Z]{16}\b|\bBearer\s+[A-Za-z0-9._~-]{12,}|\b(?:password|passwd|secret|token)\s*[:=]\s*\S+)')
URL_OUTPUT = re.compile(r'(?i)\b(?:https?|ftp)://|www\.')

def contains_sensitive_output(value):
    if isinstance(value, str): return bool(SENSITIVE_OUTPUT.search(value))
    if isinstance(value, dict): return any(contains_sensitive_output(k) or contains_sensitive_output(v) for k,v in value.items())
    if isinstance(value, list): return any(contains_sensitive_output(item) for item in value)
    return False

def validate_browser_result_fields(result, require):
    forbidden={'quote','quotes','quotation','quotations','excerpt','excerpts','verbatim','raw_text','raw_texts','url','urls','locator'}
    def walk(value):
        if isinstance(value, dict):
            require(not forbidden & {str(key).casefold() for key in value}, 'Browser results must not contain quotation, raw-text, URL or locator fields')
            for key, item in value.items():
                walk(key); walk(item)
        elif isinstance(value, list):
            for item in value: walk(item)
        elif isinstance(value, str):
            require(not URL_OUTPUT.search(value), 'Browser results must not contain URLs')
    walk(result)
    require(not contains_sensitive_output(result), 'Browser results must not contain credentials, tokens or secret material')

BRANCH_OUTCOMES = {
    'reproduce': {'reproduced', 'not_reproduced', 'expected_behaviour'},
    'compare-intervention': {'accept', 'reject'},
    'done': OUTCOMES, 'conclude': OUTCOMES,
}

def verification_valid(value):
    if text(value): return True
    return (isinstance(value, dict) and set(value) == {'type','node','check_id','expected'}
            and value['type']=='stage_check' and text(value['node']) and text(value['check_id'])
            and value['expected']=='pass')

def validate_artifact(stage, schema, output, evidence, root, require):
    require(isinstance(output,dict), 'Successful execution must return a structured artifact')
    for key, kind in schema.items():
        require(key in output, f'{stage}: missing artifact field {key}')
        value=output[key]
        if kind=='text': require(text(value) and len(value.strip())>=3,f'{stage}: invalid {key}')
        elif kind=='list': require(isinstance(value,list),f'{stage}: {key} must be a list')
        elif kind=='number': require(type(value) in (int,float) and math.isfinite(value),f'{stage}: {key} must be finite numeric')
        elif kind=='object': require(isinstance(value,dict),f'{stage}: {key} must be an object')
        elif kind=='goal_criteria':
            require(isinstance(value,list) and value,'Goal needs explicit criteria')
            require(all(isinstance(c,dict) and text(c.get('id')) and ':' not in c['id'] and text(c.get('criterion')) and type(c.get('required')) is bool and verification_valid(c.get('verification')) for c in value),'Goal criteria require id, criterion, required (boolean), verification')
            require(len({c['id'] for c in value})==len(value) and any(c['required'] for c in value),'Goal needs unique IDs and at least one required criterion')
        elif kind=='criteria':
            require(isinstance(value,list) and value and all(isinstance(c,dict) and text(c.get('id')) and c.get('status') in ('pass','fail','unverified','not_applicable') and isinstance(c.get('evidence_refs'),list) and all(text(r) for r in c['evidence_refs']) for c in value),'Gate criteria require id, status and evidence_refs')
        else: require(False,f'Unknown artifact field type {kind}')
    require(isinstance(evidence,list) and evidence, 'Concrete evidence required')
    if stage=='browse':
        forbidden={'quote','quotes','quotation','quotations','excerpt','excerpts','verbatim','raw_text','raw_texts','url','urls','locator'}
        require(not forbidden & set(output), 'Browser reports must contain rewritten content without quotations, raw text or URLs')
        require(not contains_sensitive_output(output), 'Browser reports must not contain credentials, tokens or secret material')
        require(all(isinstance(source,dict) and text(source.get('title')) and text(source.get('publisher')) and 'url' not in source and 'quote' not in source and 'verbatim' not in source for source in output['sources']), 'Browser sources require title and publisher without URLs or copied text')
        require(output['refusal_or_redaction'] in ('none','refused','redacted'), 'Browser refusal_or_redaction must be none, refused or redacted')
        require(all(isinstance(item,str) and text(item) for item in output['quality_assessment']), 'Browser quality assessments must be text')
        require(all(item.get('kind') == 'observation' for item in evidence), 'Browser evidence must contain rewritten observations only')
    for item in evidence:
        require(isinstance(item,dict) and item.get('kind') in ('observation','command','file','source') and text(item.get('detail')) and len(item['detail'].strip())>=12,'Evidence requires kind and concrete detail')
        if item['kind']=='command':
            require(text(item.get('command')) and type(item.get('exit_code')) is int,'Command evidence requires command and exit_code')
            require('expected_exit_code' not in item or type(item['expected_exit_code']) is int,'Invalid expected exit code')
        if item['kind']=='file':
            path=item.get('path'); require(text(path) and not Path(path).is_absolute(),'File evidence requires relative path')
            p=root/path; require(p.resolve().is_relative_to(root) and p.is_file() and not p.is_symlink(),'Evidence file must exist in repository')
        if item['kind']=='source': require(text(item.get('locator')),'Source evidence requires locator')
    if stage=='compare-intervention':
        require(output['direction'] in ('increase','decrease') and output['minimum_improvement']>0,'Comparison needs direction and a positive threshold')
        improvement=(output['candidate_value']-output['baseline_value'])*(1 if output['direction']=='increase' else -1)
        expected='accept' if improvement>=output['minimum_improvement'] and not output['regressions'] else 'reject'
        require(output['outcome']==expected,'Intervention decision contradicts measured improvement or regressions')
    if stage=='reproduce': require(output['outcome'] in ('reproduced','not_reproduced','expected_behaviour'),'Unknown reproduction outcome')
    if stage in ('done','conclude'): require(output['outcome'] in OUTCOMES,'Unknown workflow outcome')
    if stage=='review': require(output['decision'] in ('accept','reject','uncertain'),'Unknown review decision')
    if stage in ('test','validate'):
        require(output['checks'] and all(isinstance(c,dict) and c.get('status') in ('pass','fail','unverified','not_applicable') and text(c.get('criterion')) for c in output['checks']),'Checks require a substantive status; negative findings can be valid observations')
        ids=[c['id'] for c in output['checks'] if 'id' in c]
        require(all(text(i) for i in ids) and len(set(ids))==len(ids),'Check IDs must be unique nonempty text')
        for c in output['checks']:
            if 'evidence_refs' in c: require(isinstance(c['evidence_refs'],list) and c['evidence_refs'] and all(text(ref) for ref in c['evidence_refs']),'Check evidence_refs must be nonempty text references')
    if stage=='solve': require(output['status'] in ('proved','refuted','partial','unresolved'),'Invalid mathematical status')
    if stage=='verify-math': require(output['status'] in ('verified','partial','unresolved'),'Invalid mathematical verification status')

def validate_gate(criteria, evidence, node, result, require, checks=()):
    """Bind a reported assessment to the goal IDs, not newly invented criteria."""
    output=result['output']; achieved=output['outcome'] in ACHIEVED
    available={**evidence, **{f'{node}:{i+1}':e for i,e in enumerate(result['evidence'])}}
    expected={c['id']:c for c in criteria}; reported={c['id']:c for c in output['criteria']}
    require(len(reported)==len(output['criteria']) and set(reported)==set(expected),'Gate must assess exactly the original criterion IDs')
    for k,c in reported.items():
        refs=c['evidence_refs']; require(len(set(refs))==len(refs) and all(ref in available for ref in refs),f'{k}: unknown or duplicate evidence reference')
        if c['status']=='pass':
            obligation=expected[k]['verification']
            if isinstance(obligation,dict):
                matches=[x for x in checks if x['node']==obligation['node'] and x['check'].get('id')==obligation['check_id']]
                require(len(matches)==1,f'{k}: required verification check missing or ambiguous')
            else:
                matches=[x for x in checks if x['check'].get('criterion')==expected[k]['criterion'] or x['check'].get('criterion_id')==k]
                matches=[x for x in matches if not any(x['node'] in y['ancestors'] for y in matches)]
            for x in matches:
                require(not x.get('historical'),f'{k}: required verification predates a relevant product change')
                require(x['check']['status']=='pass',f'{k}: required verification did not pass')
                valid_refs=[ref for ref in x['refs'] if ref in available]
                check_refs=x['check'].get('evidence_refs',[])
                if check_refs:
                    require(isinstance(check_refs,list) and all(ref in valid_refs for ref in check_refs),f'{k}: invalid check evidence references')
                    valid_refs=check_refs
                require(set(refs)&set(valid_refs),f'{k}: assessment must cite verification evidence')
                require(all(available[ref]['kind']!='command' or available[ref]['exit_code']==available[ref].get('expected_exit_code',0) for ref in valid_refs),f'{k}: verification command failed')
            require(refs,f'{k}: passing criterion requires evidence')
            require(all(available[ref]['kind']!='command' or available[ref]['exit_code']==available[ref].get('expected_exit_code',0) for ref in refs),f'{k}: cited command did not meet its expected exit code')
        if achieved and expected[k]['required']: require(c['status']=='pass',f'{k}: required criterion not demonstrated')
    if achieved: require(not output['remaining'],'Achieved outcome cannot contain unresolved required work; put optional work in remaining_optional')


def validate_rsi_measurement(decision, output, require):
    measurements=output.get('measurements',[])
    require(isinstance(measurements,list),'RSI post-apply measurements required')
    values=[m.get('value') for m in measurements if isinstance(m,dict) and m.get('metric')==decision['metric']]
    require(len(values)==1 and type(values[0]) in (int,float) and math.isfinite(values[0]),'RSI validation requires one finite post-apply value for the protocol metric')
    return values[0]


def record_rsi(run,node,output):
    """Track measured best state; rejected trials never advance it."""
    state=run.setdefault('rsi_state',{})
    if node=='evaluate':
        state.setdefault('protocol',{k:output[k] for k in ('metric','direction','minimum_improvement')})
        state.setdefault('original_value',output['baseline_value'])
        state.setdefault('best_value',output['baseline_value'])
        state.setdefault('trials',[]).append({'iteration':run['iteration'],**output})
        state.pop('last_applied',None)
    if node=='validate':
        d=run['nodes']['evaluate']['result']['output']
        value=next(m['value'] for m in output['measurements'] if m['metric']==d['metric'])
        sign=1 if d['direction']=='increase' else -1
        accepted=(value-state['best_value'])*sign>=d['minimum_improvement'] and all(c['status']=='pass' for c in output['checks'])
        state['last_applied']={'iteration':run['iteration'],'value':value,'accepted':accepted}
        if accepted: state['best_value']=value
