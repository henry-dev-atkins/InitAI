"""Deterministically render a compiled graph, with no external renderer."""
from html import escape
import json

def render(graph,fmt='mermaid',run=None,detail='all'):
    nodes=graph['nodes']; ids={n:f'n{i}' for i,n in enumerate(graph['order'])}; states=run['nodes'] if run else {}
    def label(n):
        v=nodes[n]; parts=[f'{n} · {v["stage"]}'];
        if detail in ('all','skills'): parts.append(', '.join(v['skills']))
        if detail in ('all','agents'): parts.append(f'{v["executor"]}: {v["agent"]}')
        if run: parts.append(states[n]['status'])
        return parts
    if fmt=='mermaid':
        lines=['flowchart TD']
        for n,i in ids.items():
            text=' / '.join(label(n)).replace('&','&amp;').replace('"','&quot;').replace('<','&lt;').replace('>','&gt;'); lines.append(f'    {i}["{text}"]')
            for d in nodes[n]['depends_on']: lines.append(f'    {ids[d]} --> {i}')
        if graph.get('specialised'):
            lines.append('    finished["DONE: fresh full conformance"]'); lines.append(f'    {ids["conformance"]} -->|PASS| finished'); lines.append(f'    {ids["plan_review"]} -.->|REJECT| {ids["planning"]}'); lines.append(f'    {ids["implementation_review"]} -.->|REJECT| {ids["planning"]}'); lines.append(f'    {ids["implementation_review"]} -.->|ACCEPT then fresh review| {ids["conformance"]}')
        if graph['repeat']: lines.append(f'    note["On retry: bounded repeat (max {graph["repeat"]["max_iterations"]})"]'); lines.append(f'    {ids[graph["terminal"]]} -.-> note')
        return '\n'.join(lines)+'\n'
    if fmt=='ascii': return '\n'.join(f'{n}: {" | ".join(label(n)[1:])} <- {", ".join(nodes[n]["depends_on"]) or "START"}' for n in graph['order'])+'\n'
    levels={}
    for n in graph['order']: levels[n]=max((levels[d]+1 for d in nodes[n]['depends_on']),default=0)
    rows=[[n for n in graph['order'] if levels[n]==i] for i in range(max(levels.values())+1)]; width=max(340,max(len(row) for row in rows)*340); height=len(rows)*128+30; pos={n:((i+.5)*width/len(row)-155,20+j*128) for j,row in enumerate(rows) for i,n in enumerate(row)}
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
    svg.append('</svg>'); result=''.join(svg)
    if fmt=='svg': return result
    if fmt=='html':
        rows=''.join(f'<details><summary>{escape(n)} · {escape(nodes[n]["stage"])}</summary><pre>{escape(json.dumps({**nodes[n],"runtime":{k:v for k,v in states.get(n,{}).items() if k!="token"}},indent=2,ensure_ascii=False))}</pre></details>' for n in graph['order'])
        return f'<!doctype html><html><meta charset="utf-8"><title>{escape(graph["id"])}</title><style>body{{font:16px system-ui;margin:2rem;color:#0f172a}}.graph{{overflow:auto}}pre{{white-space:pre-wrap}}details{{padding:10px;border-bottom:1px solid #ddd}}</style><h1>{escape(graph["id"])}</h1><p>{escape(graph["description"])}</p><div class="graph">{result}</div><h2>Stage details</h2>{rows}</html>'
    raise ValueError('unknown format')
