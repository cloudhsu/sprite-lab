"""Reuse the existing project Markdown/SVG reader with pose as its root."""
from pathlib import Path
import importlib.util
import json
import sys

APP=Path(__file__).resolve().parents[1]
ROOT=APP.parent
sys.dont_write_bytecode=True
source=ROOT/'sprite-layer-lab/tools/build_workflow_report.py'
spec=importlib.util.spec_from_file_location('existing_workflow_reader',source)
module=importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
print(json.dumps(module.build(APP),ensure_ascii=False))
