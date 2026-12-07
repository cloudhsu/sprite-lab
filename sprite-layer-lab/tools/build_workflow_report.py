"""Render registered Markdown into the existing unified workflow HTML.

Source documents are read-only. Historical one-shot R005/R006 record writers
were removed in R017; their previous source is retained in its input snapshot.
"""
from pathlib import Path
import sys as _evidence_sys
_evidence_tools = str(Path(__file__).resolve().parents[2] / 'tools')
if _evidence_tools not in _evidence_sys.path: _evidence_sys.path.insert(0, _evidence_tools)
from evidence_paths import relocate, lab_relative, lab_contains, resolve_lab_reference
from datetime import datetime, timezone
import hashlib
import html
import json
import math
import re
import unicodedata
from markdown_it import MarkdownIt

def _flow_lines(label, columns=18):
    """Wrap before XML escaping; CJK full-width characters take two columns."""
    lines=[]
    for paragraph in label.split('｜'):
        line='';used=0
        for token in re.findall(r'[A-Za-z0-9_]+(?:[./:-][A-Za-z0-9_]+)*|.',paragraph):
            sizes=[0 if unicodedata.combining(char) else (2 if unicodedata.east_asian_width(char) in {'F','W'} else 1) for char in token]
            if sum(sizes)<=columns:
                if line and used+sum(sizes)>columns:lines.append(line);line='';used=0
                line+=token;used+=sum(sizes)
            else:
                # Long identifiers can still break; short words such as Astra
                # move intact to the following line.
                for char,size in zip(token,sizes):
                    if line and used+size>columns:lines.append(line);line='';used=0
                    line+=char;used+=size
        lines.append(line)
    return lines


def flow_svg(source):
    # Mermaid whole-line comments must not introduce nodes or edges. Percent
    # signs inside a quoted label remain ordinary text.
    graph='\n'.join(line for line in source.splitlines() if not line.lstrip().startswith('%%'))
    # A declaration can sit on either end of an arrow. Remove labels before
    # parsing edges so text inside a label never becomes a graph connection.
    declaration=re.compile(r'(?<!\w)(\w+)\["([^"\n]*)"\]')
    labels={}
    for match in declaration.finditer(graph):labels[match.group(1)]=match.group(2)
    reduced=declaration.sub(lambda match:match.group(1),graph)
    # Lookahead retains both edges in A-->B-->C.
    edges=re.findall(r'(?=(?<!\w)(\w+)\s*(-->|-\.->)\s*(\w+)(?!\w))',reduced)
    for left,_,right in edges:
        labels.setdefault(left,left);labels.setdefault(right,right)
    if not labels:return '<pre>'+html.escape(source)+'</pre>'
    nodes=list(labels.items());wrapped={key:_flow_lines(label) for key,label in nodes}
    box_height=max(86,max(len(v) for v in wrapped.values())*23+26)
    pitch=box_height+64;cols=min(4,len(nodes));rows=math.ceil(len(nodes)/cols)
    width=cols*240;height=rows*pitch+25;positions={};items=[]
    for i,(key,label) in enumerate(nodes):
        row=i//cols;col=i%cols if row%2==0 else cols-1-i%cols;x=20+col*240;y=25+row*pitch;positions[key]=(x,y)
        parts=''.join(f'<tspan x="{x+100}" dy="{0 if j==0 else 23}">{html.escape(t)}</tspan>' for j,t in enumerate(wrapped[key]))
        items.append(f'<rect data-node-id="{html.escape(key)}" x="{x}" y="{y}" width="200" height="{box_height}" rx="13" fill="#f0f7f4" stroke="#83aaa0"/><text x="{x+100}" y="{y+26}" text-anchor="middle" font-size="17" fill="#234f48">{parts}</text>')
    paths=[]
    for a,kind,b in edges:
        x,y=positions[a];u,v=positions[b]
        if kind=='-.->':path=f'M{x+200},{y+15} Q{min(width-10,x+245)},{max(4,y-40)} {u+100},{v+box_height}';stroke='#ae7351';dash='stroke-dasharray="6 5"'
        elif y==v:
            direction=1 if u>x else -1;sx=x+200 if direction>0 else x;ex=u if direction>0 else u+200;path=f'M{sx},{y+box_height/2} L{ex},{v+box_height/2}';stroke='#4b8174';dash=''
        else:path=f'M{x+100},{y+box_height} L{u+100},{v}';stroke='#4b8174';dash=''
        paths.append(f'<path class="flow-edge" data-edge-from="{html.escape(a)}" data-edge-to="{html.escape(b)}" d="{path}" stroke="{stroke}" stroke-width="2.2" fill="none" marker-end="url(#arrow)" {dash}/>')
    return f'<div class="flow-scroll"><svg class="flowchart" viewBox="0 0 {width} {height}" role="img" aria-label="工作流程圖"><defs><marker id="arrow" markerWidth="10" markerHeight="10" refX="8" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8" fill="#4b8174"/></marker></defs>'+''.join(paths+items)+'</svg></div>'


def build(root):
    root = relocate(Path(root)).resolve()
    registry = json.loads((relocate(root / 'evidence/workflows/report-sources.json')).read_text(encoding='utf-8'))
    engine = MarkdownIt('commonmark', {'html': False}).enable('table')
    default_fence = engine.renderer.rules.get('fence')
    def fence(tokens, idx, options, env):
        token = tokens[idx]
        return flow_svg(token.content) if token.info.strip() == 'mermaid' else default_fence(tokens, idx, options, env)
    engine.renderer.rules['fence'] = fence
    sections, manifest, nav = [], [], []
    for row in registry['sources']:
        name = row['method']
        source = relocate(root / row['source_md']).resolve()
        if not lab_contains(source, root):
            raise ValueError('External workflow source')
        raw = source.read_bytes()
        tokens = engine.parse(raw.decode('utf-8-sig'))
        def adjust(items):
            for token in items:
                if token.type in ['link_open', 'image']:
                    attr = 'href' if token.type == 'link_open' else 'src'
                    value = token.attrGet(attr)
                    if value and not re.match(r'^(?:[a-z]+:|#|/)', value):
                        resolved = resolve_lab_reference(root, value, source)
                        if not lab_contains(resolved, root):
                            raise ValueError('External relative workflow link')
                        token.attrSet(attr, '../' + lab_relative(resolved, root).as_posix())
                if token.children:
                    adjust(token.children)
        adjust(tokens)
        rendered = engine.renderer.render(tokens, engine.options, {})
        link = '../' + lab_relative(source, root).as_posix()
        safe = html.escape(name)
        sections.append(f'<section class="method-card" id="method-{safe}"><div class="method-kicker">{safe} <a href="{link}" target="_blank" rel="noopener">來源 Markdown ↗</a></div>{rendered}</section>')
        nav.append(f'<a href="#method-{safe}">{safe}</a>')
        manifest.append({**row, 'sha256': hashlib.sha256(raw).hexdigest()})
    stamp = datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')
    content = '<div class="workflow-report"><header class="report-head"><p class="eyebrow">METHODS / EXPERIMENT LOG</p><h1>方法流程與實驗紀錄</h1><p>Markdown 為來源，HTML 為本機閱讀版。各輪當時的流程、產物、改善與不足均保留。更新：' + stamp + '</p><nav>' + ''.join(nav) + '</nav></header>' + ''.join(sections) + '</div>'
    viewer = root / 'viewer'
    outputs = {
        viewer / 'workflow-content.html': content,
        viewer / 'workflows.html': '<!doctype html><html lang="zh-Hant"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>方法流程與實驗紀錄</title><link rel="stylesheet" href="workflows.css"></head><body>' + content + '</body></html>',
        viewer / 'workflow-build.json': json.dumps({'generated_at_utc': stamp, 'sources': manifest, 'markdown_renderer': 'markdown-it-py', 'chart_renderer': 'Existing ordered Mermaid subset to SVG', 'source_authority': 'Registered Markdown; source bytes never rewritten'}, ensure_ascii=False, indent=2) + '\n'}
    # All sources and links were read/validated before any projection write.
    for file, text in outputs.items():
        file.write_bytes(text.encode('utf-8'))
    return {'markdown_sources': len(manifest), 'source_writes': 0, 'HTML': 'viewer/workflows.html'}


if __name__ == '__main__':
    print(json.dumps(build(relocate(Path(__file__)).resolve().parents[1]), ensure_ascii=False))
