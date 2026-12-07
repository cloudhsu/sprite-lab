"""Reuse the existing project Markdown/SVG reader with pose as its root."""
from pathlib import Path
import sys as _evidence_sys
_evidence_tools = str(Path(__file__).resolve().parents[2] / 'tools')
if _evidence_tools not in _evidence_sys.path: _evidence_sys.path.insert(0, _evidence_tools)
from evidence_paths import relocate, lab_relative, lab_contains
import importlib.util
import json
import sys

APP=relocate(Path(__file__)).resolve().parents[1]
ROOT=APP.parent
sys.dont_write_bytecode=True
source=ROOT/'sprite-layer-lab/tools/build_workflow_report.py'
spec=importlib.util.spec_from_file_location('existing_workflow_reader',source)
module=importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
print(json.dumps(module.build(APP),ensure_ascii=False))
