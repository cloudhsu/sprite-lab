"""Repair only the QA adapter; prior broad substitutions retained in history."""
from pathlib import Path
import json
BASE=Path(__file__).resolve().parent


def main():
    parent=BASE.parent/'DEVLOG-20261128-R036'
    text=(parent/'verify-reader.mjs').read_text('utf-8').replace(parent.name,BASE.name).replace('L044','L045')
    text=text.replace('topics.length===44','topics.length===45').replace("'44topics'","'45topics'").replace("includes('264')","includes('270')").replace("'264images'","'270images'")
    text=text.replace('data-number="44"','data-number="45"').replace("'44-fb'","'45-fb'").replace("'44-thread-'","'45-thread-'")
    text=text.replace("input.value='握劍畫順了'",'input.value=expected.title').replace('topics:44,images:264,published:6,drafts:38','topics:45,images:270,published:6,drafts:39').replace('>=123','>=133')
    assert 'R039-R039' not in text and BASE.name in text
    (BASE/'verify-reader.mjs').write_bytes(text.encode())
    with (BASE/'checks/reader-path-recovery.json').open('x',encoding='utf-8') as stream:json.dump({'status':'SCOPED_CHECKER_REPAIR','initial_failure':'ENOENT DEVLOG-20261128-R039-R039/stories.json',
        'cause':'Broad38to39 substitution unintentionally modified R038 inside publicationjobpath beforeopeningbrowser',
        'correction':'Only exact topic/count/selectors changed, correctjobpath unchanged; fullnewtitle used for exactsearch',
        'prior_code':'history/before-reader-path-fix','article_or_image_mutations':0,'image_calls':0},stream,indent=2);stream.write('\n')
    print('L045_READER_CHECK_PATH_FIXED_WITH_SCOPED_FIELDS')


if __name__=='__main__':main()
