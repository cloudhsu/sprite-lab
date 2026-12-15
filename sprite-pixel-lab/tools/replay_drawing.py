"""Replay one editable native source into a fresh ignored runtime directory."""
from pathlib import Path
import argparse,json,re
from pixel_paint import export
APP=Path(__file__).resolve().parents[1]

def main():
    p=argparse.ArgumentParser();p.add_argument('--source',required=True);p.add_argument('--name',required=True);a=p.parse_args()
    source=(APP/a.source).resolve()
    if not source.is_relative_to(APP/'research/experiments') or not re.fullmatch(r'drawing-A\d+\.json',source.name):raise ValueError('Expected a retained drawing source inside this Lab')
    if not re.fullmatch(r'[A-Za-z0-9_-]+',a.name):raise ValueError('Use a simple replay name')
    destination=APP/'runtime'/('REPLAY-'+a.name)
    result=export(source,destination)
    print(json.dumps({'source':str(source),'destination':str(destination),'replay_pixels_equal':result['replay_pixels_equal'],'model_calls':0}))

if __name__=='__main__':main()
