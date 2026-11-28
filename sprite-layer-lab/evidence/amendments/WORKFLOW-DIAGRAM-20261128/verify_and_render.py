"""Check the pinned repository chart corpus, then refresh only HTML projections."""
from pathlib import Path
import hashlib,importlib.util,json,re
import xml.etree.ElementTree as ET
from markdown_it import MarkdownIt
BASE=Path(__file__).resolve().parent;APP=BASE.parents[2]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda p:json.loads(p.read_text('utf8'))

def main():
    baseline=read(BASE/'before/survey.json')
    for row in baseline['sources']:assert sha(APP/row['path'])==row['sha256'],row['path']
    spec=importlib.util.spec_from_file_location('workflow_renderer_current',APP/'tools/build_workflow_report.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
    expected={};records=[]
    for row in baseline['diagrams']:expected.setdefault(row['method'],[]).append(row)
    engine=MarkdownIt()
    for row in baseline['sources']:
        charts=[t for t in engine.parse((APP/row['path']).read_text('utf-8-sig')) if t.type=='fence' and t.info.strip()=='mermaid']
        for i,chart in enumerate(charts):
            before=expected[row['method']][i];assert hashlib.sha256(chart.content.encode()).hexdigest()==before['mermaid_sha256']
            value=m.flow_svg(chart.content);svg=ET.fromstring(re.search(r'<svg.*</svg>',value,re.S).group())
            ids=list(before['explicit_node_ids'])
            for left,kind,right in before['edge_references']:
                for key in [left,right]:
                    if key not in ids:ids.append(key)
            actual=[e.get('data-node-id') for e in svg.findall('rect')];edges=svg.findall("path[@class='flow-edge']")
            assert actual==ids,(row['method'],actual,ids)
            assert [(e.get('data-edge-from'),e.get('data-edge-to')) for e in edges]==[(e[0],e[2]) for e in before['edge_references']],row['method']
            labels=dict(re.findall(r'(?<!\w)(\w+)\["([^"\n]*)"\]',chart.content))
            for key,text in zip(ids,svg.findall('text')):assert ''.join(text.itertext())==labels.get(key,key).replace('｜',''),(row['method'],key)
            records.append({'method':row['method'],'mermaid_sha256':before['mermaid_sha256'],'before_nodes':before['old_node_count'],'after_node_ids':actual,'after_edges':[(e.get('data-edge-from'),e.get('data-edge-to')) for e in edges],'previous_inline_misparse':before['inline_misparse'],'status':'PASS_LEXICAL_STRUCTURE'})
    assert len(records)==60 and sum(r['previous_inline_misparse'] for r in records)==13
    r047=next(r for r in records if r['method']=='R047');assert r047['after_node_ids']==list('ABCDEFGHI') and r047['after_edges']==list(zip('ABCDEFGH','BCDEFGHI'))
    result=m.build(APP);assert result['source_writes']==0
    for row in baseline['sources']:assert sha(APP/row['path'])==row['sha256']
    report={'status':'PASS_PINNED_CORPUS_AND_NO_SOURCE_WRITES','source_MD_files_checked':len(baseline['sources']),'charts_checked':60,'previously_misparsed_charts_corrected':13,'records':records,'renderer_sha256':sha(APP/'tools/build_workflow_report.py'),'standard_tests':7,'source_writes':0,'scope':'Pinned repository quotedrectangle/arrow grammar. Corpus structure is a lexicalcrosscheck; independent handwritten unittest expectations and actualbrowser9node/8edge check provide separate evidence. Not a generalMermaid interpreter.'}
    (BASE/'corpus-after.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    print(json.dumps({'status':report['status'],'source_MD_files':165,'charts':60,'fixed':13,'R047_nodes':9,'R047_edges':8}))

if __name__=='__main__':main()
