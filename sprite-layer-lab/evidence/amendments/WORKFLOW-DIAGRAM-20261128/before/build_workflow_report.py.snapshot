"""Render registered Markdown into the existing unified workflow HTML.

Source documents are read-only. Historical one-shot R005/R006 record writers
were removed in R017; their previous source is retained in its input snapshot.
"""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import html
import json
import math
import re
from markdown_it import MarkdownIt

def flow_svg(source):
    nodes=re.findall(r'^\s*(\w+)\["(.*?)"\]\s*$',source,re.M);edges=re.findall(r'^\s*(\w+)\s+(-->|-\.->)\s+(\w+)\s*$',source,re.M)
    if not nodes:return '<pre>'+html.escape(source)+'</pre>'
    cols=min(4,len(nodes));rows=math.ceil(len(nodes)/cols);width=cols*240;height=rows*150+25;positions={};items=[]
    for i,(key,label) in enumerate(nodes):
        row=i//cols;col=i%cols if row%2==0 else cols-1-i%cols;x=20+col*240;y=25+row*150;positions[key]=(x,y)
        lines=label.split('｜',1);parts=''.join(f'<tspan x="{x+100}" dy="{0 if j==0 else 27}">{html.escape(t)}</tspan>' for j,t in enumerate(lines))
        items.append(f'<rect x="{x}" y="{y}" width="200" height="86" rx="13" fill="#f0f7f4" stroke="#83aaa0"/><text x="{x+100}" y="{y+31}" text-anchor="middle" font-size="17" fill="#234f48">{parts}</text>')
    paths=[]
    for a,kind,b in edges:
        if a not in positions or b not in positions:continue
        x,y=positions[a];u,v=positions[b]
        if kind=='-.->':path=f'M{x+200},{y+15} Q{x+245},{y-45} {u+100},{v+86}';stroke='#ae7351';dash='stroke-dasharray="6 5"'
        elif y==v:
            direction=1 if u>x else -1;sx=x+200 if direction>0 else x;ex=u if direction>0 else u+200;path=f'M{sx},{y+43} L{ex},{v+43}';stroke='#4b8174';dash=''
        else:path=f'M{x+100},{y+86} L{u+100},{v}';stroke='#4b8174';dash=''
        paths.append(f'<path d="{path}" stroke="{stroke}" stroke-width="2.2" fill="none" marker-end="url(#arrow)" {dash}/>')
    return f'<div class="flow-scroll"><svg class="flowchart" viewBox="0 0 {width} {height}" role="img" aria-label="工作流程圖"><defs><marker id="arrow" markerWidth="10" markerHeight="10" refX="8" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8" fill="#4b8174"/></marker></defs>'+''.join(paths+items)+'</svg></div>'


def build(root):
    root = Path(root).resolve()
    registry = json.loads((root / 'evidence/workflows/report-sources.json').read_text(encoding='utf-8'))
    engine = MarkdownIt('commonmark', {'html': False}).enable('table')
    default_fence = engine.renderer.rules.get('fence')
    def fence(tokens, idx, options, env):
        token = tokens[idx]
        return flow_svg(token.content) if token.info.strip() == 'mermaid' else default_fence(tokens, idx, options, env)
    engine.renderer.rules['fence'] = fence
    sections, manifest, nav = [], [], []
    for row in registry['sources']:
        name = row['method']
        source = (root / row['source_md']).resolve()
        if not source.is_relative_to(root):
            raise ValueError('External workflow source')
        raw = source.read_bytes()
        tokens = engine.parse(raw.decode('utf-8-sig'))
        def adjust(items):
            for token in items:
                if token.type in ['link_open', 'image']:
                    attr = 'href' if token.type == 'link_open' else 'src'
                    value = token.attrGet(attr)
                    if value and not re.match(r'^(?:[a-z]+:|#|/)', value):
                        resolved = (source.parent / value).resolve()
                        if not resolved.is_relative_to(root):
                            raise ValueError('External relative workflow link')
                        token.attrSet(attr, '../' + resolved.relative_to(root).as_posix())
                if token.children:
                    adjust(token.children)
        adjust(tokens)
        rendered = engine.renderer.render(tokens, engine.options, {})
        link = '../' + source.relative_to(root).as_posix()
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
    print(json.dumps(build(Path(__file__).resolve().parents[1]), ensure_ascii=False))
