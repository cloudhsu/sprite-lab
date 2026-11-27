"""Retain actual standard lab/series checker exits for this completed draft."""
from pathlib import Path
import json,subprocess,sys
BASE=Path(__file__).resolve().parent
ROOT=BASE.parents[3]


def main():
    rows=[]
    for name,args in [('labs-check',[sys.executable,'tools/validate_labs.py']),('series-check',[sys.executable,'tools/devlog_series.py','--check'])]:
        result=subprocess.run(args,cwd=ROOT,capture_output=True,text=True,encoding='utf-8')
        with (BASE/'checks'/(name+'.json')).open('x',encoding='utf-8') as stream:json.dump({'command':args,'exit_code':result.returncode,'stdout':result.stdout,'stderr':result.stderr},stream,ensure_ascii=False,indent=2);stream.write('\n')
        assert result.returncode==0,name;rows.append({'name':name,'exit_code':result.returncode})
    print(json.dumps({'status':'PASS','checks':rows}))


if __name__=='__main__':main()
