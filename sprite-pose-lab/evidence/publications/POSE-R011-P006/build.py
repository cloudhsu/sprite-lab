"""Use pinned pose-series v2 renderer; no new image generation for cards."""
from pathlib import Path
import importlib.util
BASE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('pose_devlog_v2',BASE.parent/'POSE-R003-P002/build_v2.py')
module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
module.main(BASE)
