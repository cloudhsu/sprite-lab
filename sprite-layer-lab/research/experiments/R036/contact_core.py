"""Fixed scene-window replacement and comparable visible image-feature intervals."""
from pathlib import Path
import importlib.util
import math

import numpy as np
from PIL import Image

BASE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location("r036_existing_intervals",BASE.parent/"R031/measurement_core.py")
legacy=importlib.util.module_from_spec(spec);spec.loader.exec_module(legacy)


def replace_window(baseline, raw, mapping):
    raw=raw.convert("RGBA");baseline=baseline.convert("RGBA")
    if raw.width!=raw.height or raw.width<=0:raise ValueError("No inverse for nonsquare model return; retain raw")
    side=mapping["side"];x,y=mapping["origin"]
    if not isinstance(side,int) or side<=0 or min(x,y)<0 or x+side>baseline.width or y+side>baseline.height:raise ValueError("Fixed window outside baseline")
    window=raw.resize((side,side),Image.Resampling.NEAREST)
    result=baseline.copy()
    result.paste(window,(x,y))  # No alpha-as-mask: preserve all four channels exactly.
    before=np.asarray(baseline);after=np.asarray(result);inside=after[y:y+side,x:x+side]
    assert np.array_equal(inside,np.asarray(window))
    outside=np.ones(before.shape[:2],dtype=bool);outside[y:y+side,x:x+side]=False
    assert np.array_equal(before[outside],after[outside])
    return window,result


def map_point(point,canvas,mapping):
    if len(canvas)!=2 or canvas[0]!=canvas[1] or canvas[0]<=0:raise ValueError("Square actual canvas required")
    if point.get("xy") is None:return {"xy":None,"radius":None,"status":"UNKNOWN_UNOBSERVABLE"}
    xy=point["xy"];radius=point.get("uncertainty_radius_px")
    if len(xy)!=2 or radius is None or radius<0 or not all(math.isfinite(v) for v in [*xy,radius]):raise ValueError("Invalid native feature observation")
    factor=mapping["side"]/canvas[0]
    return {"xy":[o+(v+.5)*factor-.5 for v,o in zip(xy,mapping["origin"])],"radius":radius*factor,"status":"OBSERVED_2D_FEATURE"}


def compare_feature(source,candidate,source_canvas,candidate_canvas,mapping,tolerance=3):
    first=map_point(source,source_canvas,mapping);second=map_point(candidate,candidate_canvas,mapping)
    result={"source":first,"candidate":second,"biological_joint_or_contact_pass":False,"used_for_fit":False}
    if source.get("feature_kind")!=candidate.get("feature_kind"):
        return {**result,"verdict":"UNKNOWN_NOT_COMPARABLE"}
    if first["xy"] is None or second["xy"] is None:
        return {**result,"verdict":"UNKNOWN_UNOBSERVABLE"}
    error=math.dist(first["xy"],second["xy"]);radius=first["radius"]+second["radius"]
    low=max(0,error-radius);high=error+radius
    return {**result,"error":error,"error_interval":[low,high],"allowed":[0,tolerance],"verdict":legacy.verdict(low,high,[0,tolerance])}
