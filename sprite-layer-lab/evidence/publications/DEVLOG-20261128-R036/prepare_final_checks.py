"""Reuse the series' framed Git preservation checker, scoped to this phase."""
from pathlib import Path
import json
BASE=Path(__file__).resolve().parent
APP=BASE.parents[2]


def main():
    old=BASE.parent/'DEVLOG-20261128-R034-R035/verify-preservation.py'
    text=old.read_text('utf-8').replace('3a33fc2d68f20649345d0e54a59189f7da15365e','920bee1ead0e932caaa5804dca27340fee997203')
    text=text.replace('len(names)==295','len(names)==302').replace('public_count==294','public_count==301').replace('range(17,36)','range(17,38)')
    with (BASE/'verify-preservation.py').open('x',encoding='utf-8') as stream:stream.write(text)
    with (BASE/'checks/checker-lineage.json').open('x',encoding='utf-8') as stream:
        json.dump({'source':old.relative_to(APP).as_posix(),'changes':'Only baselinecommit,43publicpostcount andthroughR037frozenrange; original checkerretained. No publicartifactwrites.'},stream,ensure_ascii=False,indent=2);stream.write('\n')


if __name__=='__main__':main()
