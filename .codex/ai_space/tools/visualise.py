"""Deterministically render a compiled graph, with no external renderer."""
from html import escape
import json

def render(graph,fmt='mermaid',run=None,detail='all'):
    nodes=graph['nodes']; ids={n:f'n{i}' for i,n in enumerate(graph['order'])}; states=run['nodes'] if run else {}
    def label(n):
        v=nodes[n]; parts=[f'{n} · {v["stage"]}'];
        if detail in ('all','skills'): parts.append(', '.join(v['skills']))
        if detail in ('all','agents'): parts.append(f'{v["executor"]}: {v["agent"]}')
        if detail=='dataflow': parts.append(' → '.join(v.get('inputs',{}).values())+' → '+v.get('output','result'))
        if detail=='resources': parts.append('read: '+', '.join(v.get('read',[]))+' | write: '+', '.join(v.get('write',[]))+' | exclusive: '+', '.join(v.get('resources',[])))
        if detail=='timing' and run and 'started' in states[n]:
            import time
            parts.append(f"{states[n].get('finished',time.time())-states[n]['started']:.2f}s worker time")
        if run: parts.append(states[n]['status'])
        return parts
    notes=[]
    for n,v in nodes.items():
        if v.get('when'): notes.append(n+': conditional on '+str(v['when']))
        if v.get('recover_from'): notes.append(n+': retry '+v['recover_from']+' (max '+str(v['max_recoveries'])+')')
    if graph.get('repeat'): notes.append('Terminal retry repeats graph, max '+str(graph['repeat']['max_iterations']))
    if graph.get('specialised'): notes.extend(['Conformance PASS → DONE','Plan review REJECT → planning','Implementation review REJECT → planning','Implementation review ACCEPT → fresh conformance'])
    if fmt=='mermaid':
        lines=['flowchart TD']
        for n,i in ids.items():
            text=' / '.join(label(n)).replace('&','&amp;').replace('"','&quot;').replace('<','&lt;').replace('>','&gt;'); lines.append(f'    {i}["{text}"]')
            for d in nodes[n]['depends_on']:
                cond=nodes[n].get('when',{}).get(d); lines.append(f'    {ids[d]} -->'+(f'|{escape(cond)}| ' if cond else ' ')+i)
            if nodes[n].get('recover_from'): lines.append(f'    {i} -.->|retry max {nodes[n]["max_recoveries"]}| {ids[nodes[n]["recover_from"]]}')
        if graph.get('specialised'):
            lines.append('    finished["DONE: fresh full conformance"]'); lines.append(f'    {ids["conformance"]} -->|PASS| finished'); lines.append(f'    {ids["plan_review"]} -.->|REJECT| {ids["planning"]}'); lines.append(f'    {ids["implementation_review"]} -.->|REJECT| {ids["planning"]}'); lines.append(f'    {ids["implementation_review"]} -.->|ACCEPT then fresh review| {ids["conformance"]}')
        if graph['repeat']: lines.append(f'    note["On retry: bounded repeat (max {graph["repeat"]["max_iterations"]})"]'); lines.append(f'    {ids[graph["terminal"]]} -.-> note')
        return '\n'.join(lines)+'\n'
    if fmt=='ascii': return '\n'.join(f'{n}: {" | ".join(label(n)[1:])} <- {", ".join(nodes[n]["depends_on"]) or "START"}' for n in graph['order'])+'\n'+('\n'.join(notes)+'\n' if notes else '')
    levels={}
    for n in graph['order']: levels[n]=max((levels[d]+1 for d in nodes[n]['depends_on']),default=0)
    rows=[[n for n in graph['order'] if levels[n]==i] for i in range(max(levels.values())+1)]; width=max(340,max(len(row) for row in rows)*340); height=len(rows)*128+30+len(notes)*22; pos={n:((i+.5)*width/len(row)-155,20+j*128) for j,row in enumerate(rows) for i,n in enumerate(row)}
    colors={'completed':'#dcfce7','claimed':'#fef3c7','failed':'#fee2e2','blocked':'#ffedd5','pending':'#f1f5f9'}
    svg=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img"><title>{escape(graph["id"])}</title><defs><marker id="arrow" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0 0L8 4L0 8z" fill="#64748b"/></marker></defs><rect width="100%" height="100%" fill="white"/>']
    for n,(x,y) in pos.items():
        for d in nodes[n]['depends_on']:
            dx,dy=pos[d]; svg.append(f'<path d="M{dx+155} {dy+94} V{dy+109} L{x+155} {y-8} V{y}" fill="none" stroke="#64748b" marker-end="url(#arrow)"/>')
    for n,(x,y) in pos.items():
        v=nodes[n]; fill=colors.get(states.get(n,{}).get('status'),'#eff6ff'); svg.append(f'<g><title>{escape(json.dumps(v,ensure_ascii=False))}</title><rect x="{x}" y="{y}" width="310" height="94" rx="8" fill="{fill}" stroke="#64748b"/>')
        for i,line in enumerate(label(n)):
            shown=line if len(line)<=43 else line[:40]+'...'; svg.append(f'<text x="{x+155}" y="{y+22+i*19}" text-anchor="middle" font-family="sans-serif" font-size="12" fill="#0f172a">{escape(shown)}</text>')
        svg.append('</g>')
    for i,note in enumerate(notes): svg.append(f'<text x="12" y="{len(rows)*128+20+i*22}" font-family="sans-serif" font-size="12" fill="#0f172a">{escape(note)}</text>')
    svg.append('</svg>'); result=''.join(svg)
    if fmt=='svg': return result
    if fmt=='html':
        rows=''.join(f'<details><summary>{escape(n)} · {escape(nodes[n]["stage"])}</summary><pre>{escape(json.dumps({**nodes[n],"runtime":{k:v for k,v in states.get(n,{}).items() if k!="token"}},indent=2,ensure_ascii=False))}</pre></details>' for n in graph['order'])
        return f'<!doctype html><html><meta charset="utf-8"><title>{escape(graph["id"])}</title><style>body{{font:16px system-ui;margin:2rem;color:#0f172a}}.graph{{overflow:auto}}pre{{white-space:pre-wrap}}details{{padding:10px;border-bottom:1px solid #ddd}}</style><h1>{escape(graph["id"])}</h1><p>{escape(graph["description"])}</p><div class="graph">{result}</div><h2>Stage details</h2>{rows}</html>'
    raise ValueError('unknown format')


def catalogue(engine):
    """Static inspectable catalogue; no external JS, server or model."""
    stats=engine.library_stats(); sections=[]
    for key,(_,definition,bucket) in engine.library().items():
        meta=definition['workflow']; counts=stats.get(key,{'runs':0,'achieved':0,'other_terminal':0})
        if meta.get('engine')=='convergence': body='<p>Specialised convergence runner; use workflow visualise spec-convergence.</p>'
        else:
            try: body=render(engine.compile(definition),'svg')
            except Exception as exc: body='<p>Compilation failed: '+escape(str(exc))+'</p>'
        sections.append('<details><summary>'+escape(key)+' · '+escape(bucket)+' · '+str(counts['achieved'])+'/'+str(counts['runs'])+' achieved</summary><p>'+escape(meta.get('description',''))+'</p><p>'+escape(str(meta.get('applicability','Review applicability before reuse.')))+'</p><div style="overflow:auto">'+body+'</div><pre>'+escape(json.dumps(definition,indent=2,ensure_ascii=False))+'</pre></details>')
    return '<!doctype html><html><meta charset="utf-8"><title>InitAI workflow catalogue</title><style>body{font:16px system-ui;margin:2rem}details{padding:1rem;border-bottom:1px solid #ddd}pre{white-space:pre-wrap}</style><h1>InitAI workflow catalogue</h1><p>Counts are recorded outcomes, not independent quality certifications.</p>'+''.join(sections)+'</html>'
