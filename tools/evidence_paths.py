"""Per-Lab research authority and explicit read-only legacy-path compatibility.

Historical records keep their original strings/hashes. This module translates
only inventoried Lab evidence roots; it does not grant generation permission.
"""
from pathlib import Path, PurePath
import json
import os
from functools import lru_cache

REPO = Path(__file__).resolve().parents[1]
LABS = {'sprite-layer-lab':'layer', 'sprite-pose-lab':'pose',
        'sprite-anatomy-lab':'anatomy', 'sprite-video-lab':'video', 'comparisons':'comparison'}

@lru_cache(maxsize=16)
def _registry(path,stamp):
    return json.loads(Path(path).read_text(encoding='utf-8'))

def evidence_root(app):
    app=Path(app).resolve()
    if app.name in LABS and (app.parent/'lab-registry.json').is_file():
        registry_file=app.parent/'lab-registry.json'
        registry=_registry(str(registry_file),registry_file.stat().st_mtime_ns)
        row=next(x for x in registry['labs']if x['path']==app.name)
        path=(app.parent/row['research_root']).resolve()
        if path!=app/'research':raise ValueError('Research root must be exactly this Lab/research')
        return path
    # Disposable standalone fixtures do not acquire access to real evidence.
    return app/'evidence'

def relocate(value, repo=None):
    """Translate a Path, preserving non-path objects and unrelated fixture paths."""
    if not isinstance(value,PurePath):return value
    path=Path(value);root=Path(repo or REPO).resolve()
    absolute=Path(os.path.abspath(path))
    for lab,kind in LABS.items():
        for old in [root/lab/'evidence',root/'evidence'/kind]:
            if absolute.is_relative_to(old):return evidence_root(root/lab)/absolute.relative_to(old)
    return path

def lab_relative(path,app,**kwargs):
    """Lab-scoped logical path for historical receipts and existing viewer URLs."""
    path=relocate(Path(path));app=Path(app).resolve();path=path.resolve()
    if path.is_relative_to(app):return path.relative_to(app,**kwargs)
    evidence=evidence_root(app)
    if path.is_relative_to(evidence):return Path('evidence')/path.relative_to(evidence,**kwargs)
    return path.relative_to(app,**kwargs)  # Preserve the usual containment error.

def lab_contains(path,app):
    path=relocate(Path(path)).resolve();app=Path(app).resolve()
    return path.is_relative_to(app)or path.is_relative_to(evidence_root(app))

def resolve_lab_reference(app,value,source=None):
    """Resolve archived relative links using their original logical Lab location."""
    app=Path(app).resolve()
    parent=app if source is None else (app/lab_relative(source,app)).parent
    result=relocate((parent/value).resolve())
    if not lab_contains(result,app):raise ValueError('Reference outside this Lab')
    return result
