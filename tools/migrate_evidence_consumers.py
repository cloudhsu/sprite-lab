"""One-shot, source-preserving adapter edit for the EVIDENCE-001 migration."""
from pathlib import Path
import argparse,ast,json,re

ROOT=Path(__file__).resolve().parents[1]
def edit(source):
    raw=source.read_bytes()
    if b'from evidence_paths import'in raw:return None
    tree=ast.parse(raw);lines=raw.splitlines(keepends=True);offsets=[0]
    for line in lines:offsets.append(offsets[-1]+len(line))
    def span(node):return offsets[node.lineno-1]+node.col_offset,offsets[node.end_lineno-1]+node.end_col_offset
    def text(node):a,b=span(node);return raw[a:b].decode('utf-8')
    def render(node):
        start,end=span(node)
        if isinstance(node,ast.BinOp)and isinstance(node.op,ast.Div)and any(isinstance(x,ast.Constant)and isinstance(x.value,str)and 'evidence' in x.value for x in ast.walk(node)):
            return [(start,end,('relocate('+text(node)+')').encode('utf-8'))]
        edits=[]
        for child in ast.iter_child_nodes(node):
            if hasattr(child,'lineno'):edits+=render(child)
        segment=raw[start:end]
        for a,b,value in sorted(edits,reverse=True):segment=segment[:a-start]+value+segment[b-start:]
        if isinstance(node,ast.Call):
            if isinstance(node.func,ast.Name)and node.func.id=='Path':return [(start,end,b'relocate('+segment+b')')]
            if isinstance(node.func,ast.Attribute)and node.func.attr in ['relative_to','is_relative_to']and len(node.args)==1:
                def part(child):
                    a,b=span(child);v=raw[a:b]
                    for x,y,t in sorted([e for e in edits if a<=e[0]and e[1]<=b],reverse=True):v=v[:x-a]+t+v[y-a:]
                    return v
                name=b'lab_relative'if node.func.attr=='relative_to'else b'lab_contains'
                args=part(node.func.value)+b', '+part(node.args[0])
                for kw in node.keywords:args+=b', '+kw.arg.encode()+b'='+part(kw.value)
                return [(start,end,name+b'('+args+b')')]
            if isinstance(node.func,ast.Attribute)and node.func.attr=='resolve':
                a,b=span(node.func.value);receiver=raw[a:b]
                for x,y,t in sorted([e for e in edits if a<=e[0]and e[1]<=b],reverse=True):receiver=receiver[:x-a]+t+receiver[y-a:]
                if not receiver.startswith(b'relocate('):receiver=b'relocate('+receiver+b')'
                args=[text(arg).encode('utf-8')for arg in node.args]
                args += [kw.arg.encode()+b'='+text(kw.value).encode('utf-8')for kw in node.keywords]
                return [(start,end,receiver+b'.resolve('+b', '.join(args)+b')')]
        return edits
    edits=[]
    for node in tree.body:edits+=render(node)
    for a,b,value in sorted(edits,reverse=True):raw=raw[:a]+value+raw[b:]
    if not edits:return None
    source_text=raw.decode('utf-8');match=re.search(r'(?m)^from pathlib import [^\r\n]*\bPath\b[^\r\n]*',source_text)
    if not match:raise ValueError('Missing Path bootstrap: '+str(source))
    depth=2 if source.parent.parent.name in ['sprite-layer-lab','sprite-pose-lab']else 1
    newline='\r\n'if b'\r\n'in source.read_bytes()else'\n'
    bootstrap=newline+newline.join(['import sys as _evidence_sys',f"_evidence_tools = str(Path(__file__).resolve().parents[{depth}] / 'tools')",
        'if _evidence_tools not in _evidence_sys.path: _evidence_sys.path.insert(0, _evidence_tools)',
        'from evidence_paths import relocate, lab_relative, lab_contains'])
    result=source_text[:match.end()]+bootstrap+source_text[match.end():];ast.parse(result)
    return result.encode('utf-8')

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--apply',action='store_true');args=parser.parse_args()
    files=list((ROOT/'sprite-layer-lab/tools').glob('*.py'))+list((ROOT/'sprite-pose-lab/tools').glob('*.py'))
    files+=[ROOT/'tools'/n for n in ['devlog_series.py','devlog_format.py','initialize_labs.py','repository_audit.py','validate_labs.py']]
    files=[p for p in files if not p.name.startswith('test_')and p.name!='export_action_atlas.py']
    rows=[]
    for file in files:
        updated=edit(file)
        if updated is not None:
            rows.append({'path':file.relative_to(ROOT).as_posix()})
            if args.apply:file.write_bytes(updated)
    print(json.dumps({'apply':args.apply,'files':len(rows),'consumers':rows}))
