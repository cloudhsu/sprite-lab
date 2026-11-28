"""Round-scoped read-only projected mesh and source-alpha cross sections."""
import math
import numpy as np


def axis(root,tip):
    root=np.asarray(root,dtype=float);tip=np.asarray(tip,dtype=float);delta=tip-root;length=float(np.linalg.norm(delta))
    if root.shape!=(2,) or tip.shape!=(2,) or not np.isfinite(delta).all() or length<=1e-9:raise ValueError('Unobservable axis')
    u=delta/length;return root,tip,u,np.array([-u[1],u[0]]),length


def convex_hull(points):
    points=sorted(set(map(tuple,np.asarray(points,dtype=float).tolist())))
    if len(points)<3:return np.asarray(points,dtype=float)
    def cross(o,a,b):return (a[0]-o[0])*(b[1]-o[1])-(a[1]-o[1])*(b[0]-o[0])
    lower=[];upper=[]
    for p in points:
        while len(lower)>=2 and cross(lower[-2],lower[-1],p)<=0:lower.pop()
        lower.append(p)
    for p in reversed(points):
        while len(upper)>=2 and cross(upper[-2],upper[-1],p)<=0:upper.pop()
        upper.append(p)
    return np.asarray(lower[:-1]+upper[:-1],dtype=float)


def line_interval(polygon,center,u,n,eps=1e-9):
    polygon=np.asarray(polygon,dtype=float);center=np.asarray(center,dtype=float);values=[]
    if len(polygon)<3:return None
    for first,second in zip(polygon,np.roll(polygon,-1,axis=0)):
        a=float(np.dot(first-center,u));b=float(np.dot(second-center,u))
        if abs(a)<=eps:values.append(float(np.dot(first-center,n)))
        if (a<-eps and b>eps) or (a>eps and b<-eps):
            q=-a/(b-a);values.append(float(np.dot(first+q*(second-first)-center,n)))
    if len(values)<2:return None
    return [min(values),max(values)]


def projected_section(points,faces,root,tip,fraction):
    root,tip,u,n,_=axis(root,tip);center=root+fraction*(tip-root);points=np.asarray(points,dtype=float);parts=[]
    for face in faces:
        tri=points[face];cross=(tri[1,0]-tri[0,0])*(tri[2,1]-tri[0,1])-(tri[1,1]-tri[0,1])*(tri[2,0]-tri[0,0])
        if abs(cross)<=1e-12:continue
        interval=line_interval(tri,center,u,n)
        if interval and interval[1]-interval[0]>1e-9:parts.append(interval)
    merged=[]
    for lo,hi in sorted(parts):
        if not merged or lo>merged[-1][1]+1e-8:merged.append([lo,hi])
        else:merged[-1][1]=max(merged[-1][1],hi)
    hull=line_interval(convex_hull(points),center,u,n)
    single=merged[0] if len(merged)==1 else None
    return {'status':'OBSERVED_PROJECTED_MESH' if single else 'UNKNOWN_EMPTY_OR_DISCONNECTED_TRIANGLE_UNION',
        'center':center.tolist(),'normal':n.tolist(),'triangle_union_intervals':merged,'triangle_union_covered_length':sum(b-a for a,b in merged),
        'negative_s':single[0] if single else None,'positive_s':single[1] if single else None,'width':single[1]-single[0] if single else None,
        'convex_hull_interval':hull,'convex_hull_matches_single_union':bool(single and hull and np.max(np.abs(np.array(single)-hull))<=1e-7),
        'negative_xy':(center+single[0]*n).tolist() if single else None,'positive_xy':(center+single[1]*n).tolist() if single else None}


def bilinear(alpha,xy):
    alpha=np.asarray(alpha,dtype=float);xy=np.asarray(xy,dtype=float);x,y=xy[:,0],xy[:,1];height,width=alpha.shape
    if not np.isfinite(xy).all() or np.any(x<0) or np.any(y<0) or np.any(x>width-1) or np.any(y>height-1):raise ValueError('Search outside source pixel-center domain')
    x0=np.floor(x).astype(int);y0=np.floor(y).astype(int);x1=np.minimum(x0+1,width-1);y1=np.minimum(y0+1,height-1);dx=x-x0;dy=y-y0
    return alpha[y0,x0]*(1-dx)*(1-dy)+alpha[y0,x1]*dx*(1-dy)+alpha[y1,x0]*(1-dx)*dy+alpha[y1,x1]*dx*dy


def alpha_section(alpha,root,tip,fraction,threshold,selection='origin',span=48,step=.125,trusted_rect=None):
    root,tip,u,n,_=axis(root,tip);center=root+fraction*(tip-root)
    if not 0<threshold<=255 or span<=0 or step<=0 or selection not in ['origin','unique']:raise ValueError('Invalid declared profile policy')
    count=round(2*span/step)+1;s=np.linspace(-span,span,count);xy=center+s[:,None]*n
    out={'threshold':threshold,'center':center.tolist(),'normal':n.tolist(),'negative_s':None,'positive_s':None,'width':None,'selection':selection,
        'negative_status':'UNKNOWN','positive_status':'UNKNOWN','axis_origin_inside':False,'profile_runs':[]}
    if trusted_rect is not None:
        x0,y0,x1,y1=trusted_rect
        if np.any(xy[:,0]<x0) or np.any(xy[:,0]>=x1) or np.any(xy[:,1]<y0) or np.any(xy[:,1]>=y1):return {**out,'status':'UNKNOWN_OUTSIDE_PRECONFIRMED_BLADE_SEARCH_REGION'}
    try:values=bilinear(alpha,xy)
    except ValueError:return {**out,'status':'UNKNOWN_SOURCE_BOUNDARY'}
    inside=values>=threshold;starts=np.flatnonzero(np.diff(np.r_[False,inside,False].astype(int))==1);ends=np.flatnonzero(np.diff(np.r_[False,inside,False].astype(int))==-1)
    out['profile_runs']=[[float(s[a]),float(s[b-1])] for a,b in zip(starts,ends)];mid=count//2;out['axis_origin_inside']=bool(inside[mid])
    if selection=='unique':indices=list(range(len(starts))) if len(starts)==1 else []
    else:indices=[i for i,(a,b) in enumerate(zip(starts,ends)) if a<=mid<b]
    if len(indices)!=1:return {**out,'status':'UNKNOWN_NOT_UNIQUE_BLADE_RUN' if selection=='unique' else 'UNKNOWN_AXIS_NOT_FOREGROUND'}
    start,end=int(starts[indices[0]]),int(ends[indices[0]])
    def crossing(i,j):return float(s[i]+(threshold-values[i])/(values[j]-values[i])*(s[j]-s[i]))
    if start>0:out['negative_s']=crossing(start-1,start);out['negative_status']='OBSERVED_ALPHA_EDGE'
    else:out['negative_status']='UNKNOWN_SEARCH_WINDOW_BOUNDARY'
    if end<count:out['positive_s']=crossing(end-1,end);out['positive_status']='OBSERVED_ALPHA_EDGE'
    else:out['positive_status']='UNKNOWN_SEARCH_WINDOW_BOUNDARY'
    for name in ['negative','positive']:
        out[name+'_xy']=(center+out[name+'_s']*n).tolist() if out[name+'_s'] is not None else None
    if out['negative_s'] is not None and out['positive_s'] is not None:
        out.update(status='OBSERVED_ALPHA_CONTOUR_PROXY',width=out['positive_s']-out['negative_s'])
    else:out['status']='UNKNOWN_TRUNCATED_SELECTED_RUN'
    return out


def compare_final_edges(component,final,tolerance=1):
    result={'negative':{},'positive':{},'width':None,'scope':'Alphaedgecompatibilityonly; not exclusion of samepositionotherlayers'}
    for name in ['negative','positive']:
        a,b=component.get(name+'_s'),final.get(name+'_s');item={'component_s':a,'final_s':b}
        if not component.get('axis_origin_inside') or not final.get('axis_origin_inside'):item['status']='UNKNOWN_AXIS_NOT_IN_COMPONENT_BLADE'
        elif a is None or b is None:item['status']='UNKNOWN_EDGE_OR_SEARCH_BOUNDARY'
        elif abs(a-b)>tolerance:item.update(status='UNKNOWN_EXTRA_FOREGROUND_OR_COMPOSITION',delta=abs(a-b))
        else:item.update(status='COMPATIBLE_WITH_COMPONENT_EDGE',delta=abs(a-b))
        result[name]=item
    if all(result[n]['status']=='COMPATIBLE_WITH_COMPONENT_EDGE' for n in ['negative','positive']):result['width']=final['width']
    return result


def endpoint_offsets(radius):
    return [[0.,0.]]+[[radius*math.cos(i*math.pi/4),radius*math.sin(i*math.pi/4)] for i in range(8)]
