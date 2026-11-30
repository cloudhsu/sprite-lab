"""P003 adapter to the same guarded pose-series renderer."""
from pathlib import Path
import importlib.util
BASE=Path(__file__).resolve().parent
producer=BASE.parent/'POSE-R003-P002/build.py'
spec=importlib.util.spec_from_file_location('pose_devlog',producer)
module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
module.main(BASE)
