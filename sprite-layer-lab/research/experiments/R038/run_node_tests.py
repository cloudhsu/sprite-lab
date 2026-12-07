"""Retain output from the standard Node test runner, not a custom harness."""
from pathlib import Path
import json,subprocess
BASE=Path(__file__).resolve().parent
ROOT=BASE.parents[3]


def main():
    command=['node','--test','tests/test_viewer_playback.mjs'];run=subprocess.run(command,cwd=ROOT,capture_output=True,text=True,encoding='utf-8')
    for name,value in [('stdout',run.stdout),('stderr',run.stderr)]:
        with (BASE/'checks'/('node-tests.'+name+'.log')).open('x',encoding='utf-8') as stream:stream.write(value)
    with (BASE/'checks/node-tests-result.json').open('x',encoding='utf-8') as stream:json.dump({'command':command,'exit_code':run.returncode},stream,indent=2);stream.write('\n')
    print(json.dumps({'standard_runner':'node --test','exit_code':run.returncode,'logs_saved':True}));raise SystemExit(run.returncode)


if __name__=='__main__':main()
