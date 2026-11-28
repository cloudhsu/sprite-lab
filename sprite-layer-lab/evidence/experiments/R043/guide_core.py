"""Proper 2D similarity for input-only geometry calibration, never output fitting."""
import numpy as np
def similarity(source_root,source_tip,target_root,target_tip):
    values=[np.asarray(p,dtype=float) for p in (source_root,source_tip,target_root,target_tip)]
    if any(p.shape!=(2,) or not np.isfinite(p).all() for p in values):raise ValueError('Finite two-dimensional landmarks required')
    a,b,c,d=values;u=b-a;v=d-c;nu=float(np.linalg.norm(u));nv=float(np.linalg.norm(v))
    if min(nu,nv)<=1e-9:raise ValueError('Degenerate guide axis')
    cosine=float(np.dot(u,v)/(nu*nv));sine=float((u[0]*v[1]-u[1]*v[0])/(nu*nv));rotation=np.array([[cosine,-sine],[sine,cosine]]);scale=nv/nu;matrix=scale*rotation;translation=c-matrix@a
    return matrix,translation
def apply(points,matrix,translation):return np.asarray(points,dtype=float)@np.asarray(matrix).T+np.asarray(translation)
