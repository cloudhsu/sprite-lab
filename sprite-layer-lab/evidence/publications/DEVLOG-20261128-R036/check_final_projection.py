"""Retain actual final checker exits and the corrected invocation lookup."""
from pathlib import Path
import json,subprocess,sys
BASE=Path(__file__).resolve().parent
APP=BASE.parents[2]
ROOT=APP.parent


def main():
    rows=[]
    for name,args in [('labs-check',[sys.executable,'tools/validate_labs.py']),('series-check',[sys.executable,'tools/devlog_series.py','--check'])]:
        run=subprocess.run(args,cwd=ROOT,capture_output=True,text=True,encoding='utf-8')
        row={'command':args,'exit_code':run.returncode,'stdout':run.stdout,'stderr':run.stderr}
        with (BASE/'checks'/(name+'.json')).open('x',encoding='utf-8') as stream:json.dump(row,stream,ensure_ascii=False,indent=2);stream.write('\n')
        rows.append({'name':name,'exit_code':run.returncode});assert run.returncode==0,name
    with (BASE/'checks/checker-entry-lookup.json').open('x',encoding='utf-8') as stream:
        json.dump({'status':'RECOVERED_TOOL_LOOKUP','initial_attempt':'python tools/check_labs.py','result':'File does not exist, nothing executed',
            'actual_existing_entry':'python tools/validate_labs.py','actual_result':'PASS;see labs-check.json','source_mutations':0},stream,indent=2);stream.write('\n')
    print(json.dumps({'status':'PASS','checks':rows}))


if __name__=='__main__':main()
