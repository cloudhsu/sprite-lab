"""Offline triangle Z-buffer for simple3D guide meshes, not final game artwork."""
import numpy as np

def render_triangles(meshes,projector,size,scale,origin,group=None):
    color=np.zeros((size,size,4),dtype=np.uint8);depth=np.full((size,size),-np.inf,dtype=np.float64);ids=np.zeros((size,size),dtype=np.uint16)
    light=np.array([.35,-.4,.85]);light/=np.linalg.norm(light)
    for item in meshes:
        if group is not None and item['group']!=group:continue
        world=np.asarray(item['vertices'],dtype=float);p=projector(world);p[:,:2]=p[:,:2]*scale+np.asarray(origin)
        for face in item['faces']:
            tri=p[face];lo=np.maximum(np.floor(tri[:,:2].min(axis=0)).astype(int),0);hi=np.minimum(np.ceil(tri[:,:2].max(axis=0)).astype(int),size-1)
            if np.any(hi<lo):continue
            a,b,c=tri;den=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1])
            if abs(den)<1e-12:continue
            y,x=np.mgrid[lo[1]:hi[1]+1,lo[0]:hi[0]+1];x=x+.5;y=y+.5
            u=((b[1]-c[1])*(x-c[0])+(c[0]-b[0])*(y-c[1]))/den
            v=((c[1]-a[1])*(x-c[0])+(a[0]-c[0])*(y-c[1]))/den;w=1-u-v
            z=u*a[2]+v*b[2]+w*c[2]
            section=(slice(lo[1],hi[1]+1),slice(lo[0],hi[0]+1));old=depth[section]
            mask=(u>=-1e-9)&(v>=-1e-9)&(w>=-1e-9)&(z>old+1e-10)
            if not mask.any():continue
            vertices=world[face];normal=np.cross(vertices[1]-vertices[0],vertices[2]-vertices[0]);n=np.linalg.norm(normal)
            brightness=.72+.28*abs(float(np.dot(normal/n,light))) if n else 1.0
            rgb=np.clip(np.asarray(item['color'])*brightness,0,255).astype(np.uint8)
            color[section][mask]=[*rgb,255];old[mask]=z[mask];ids[section][mask]=item['id']
    return color,depth,ids

def camera_project(points,yaw,pitch=30):
    yaw=np.radians(yaw);pitch=np.radians(pitch);f,r,h=np.asarray(points).T
    d=r*np.cos(yaw)-f*np.sin(yaw)
    return np.column_stack((f*np.cos(yaw)+r*np.sin(yaw),-h*np.cos(pitch)+d*np.sin(pitch),d*np.cos(pitch)+h*np.sin(pitch)))
