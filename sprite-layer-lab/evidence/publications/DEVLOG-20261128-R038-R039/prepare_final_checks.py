"""Scope existing framed-Git and reader checks to the reviewed L045 phase."""
from pathlib import Path
import json
BASE=Path(__file__).resolve().parent
APP=BASE.parents[2]


def main():
    parent=BASE.parent/'DEVLOG-20261128-R036'
    text=(parent/'verify-preservation.py').read_text('utf-8').replace('920bee1ead0e932caaa5804dca27340fee997203','c774aee6811956cea5195a66796cd6153dce1b34')
    text=text.replace('len(names)==302','len(names)==309').replace('public_count==301','public_count==308').replace('range(17,38)','range(17,40)')
    with (BASE/'verify-preservation.py').open('x',encoding='utf-8') as stream:stream.write(text)
    text=(parent/'verify-reader.mjs').read_text('utf-8').replace(parent.name,BASE.name).replace('L044','L045')
    text=text.replace('topics.length===44','topics.length===45').replace("'44topics'","'45topics'").replace("includes('264')","includes('270')").replace("'264images'","'270images'")
    text=text.replace('data-number="44"','data-number="45"').replace("'44-fb'","'45-fb'").replace("'44-thread-'","'45-thread-'")
    text=text.replace("input.value='握劍畫順了'",'input.value=expected.title').replace('topics:44,images:264,published:6,drafts:38','topics:45,images:270,published:6,drafts:39').replace('>=123','>=133')
    with (BASE/'verify-reader.mjs').open('x',encoding='utf-8') as stream:stream.write(text)
    with (BASE/'checks/checker-lineage.json').open('x',encoding='utf-8') as stream:json.dump({'source':parent.relative_to(APP).as_posix(),'changes':'Preservationbaseline c774aee and44posts/throughR039; reader45topics270images39drafts andnewtitle. Same existingAPIs, not newframework.'},stream,indent=2);stream.write('\n')
    print('L045_EXISTING_PRESERVATION_AND_READER_CHECKS_SCOPED')


if __name__=='__main__':main()
