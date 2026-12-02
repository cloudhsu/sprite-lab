"""Use the established guarded pose-series renderer; no image-generation calls."""
from pathlib import Path
import importlib.util
BASE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('pose_devlog',BASE.parent/'POSE-R003-P002/build_v2.py')
module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
module.main(BASE)
