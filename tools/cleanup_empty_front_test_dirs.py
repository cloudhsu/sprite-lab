"""Remove only empty, task-owned R006 test temp directories after ACL-safe readback."""
from pathlib import Path
import json
import os

ROOT=Path(__file__).resolve().parents[1]
TARGET=(ROOT/'sprite-pixel-lab/runtime/tests-R006').resolve()
EXPECTED=ROOT/'sprite-pixel-lab/runtime/tests-R006'


def main():
    if TARGET!=EXPECTED or not TARGET.is_relative_to(ROOT):raise ValueError('Unexpected resolved temp target')
    if not TARGET.exists():return
    errors=[];files=[];directories=[]
    for path,dirs,names in os.walk(TARGET,onerror=errors.append):
        files.extend(Path(path)/name for name in names)
        directories.extend(Path(path)/name for name in dirs)
    if errors or files:raise ValueError('Only a fully readable tree with zero files may be removed')
    for path in directories:
        if path.is_symlink() or not path.resolve().is_relative_to(TARGET):raise ValueError('Unexpected temp link/escape')
    for path in sorted(directories,key=lambda p:len(p.parts),reverse=True):path.rmdir()
    TARGET.rmdir()
    receipt=ROOT/'sprite-pixel-lab/research/experiments/R006/checks/temp-cleanup.json'
    with receipt.open('x',encoding='utf-8')as stream:stream.write(json.dumps({'resolved_target':str(TARGET),'empty_directories_removed':len(directories)+1,'files_removed':0,'method':'Verified workspace containment, no symlinks, no files, then empty-directory rmdir only.'},indent=2)+'\n')
    print('Removed task-owned empty temp directories only:',len(directories)+1)


if __name__=='__main__':main()
