"""Small authoring kit for metric, skinned, modular game actors.

A part uses one array surface. Every influence addresses a named joint in a
common rest pose, with a maximum of four weights per vertex. Units are metres,
Y up, local -Z forward. No artist workstation or runtime importer required.
"""
from math import pi,tau,hypot,cos,sin
from pathlib import Path
from functools import lru_cache
import json,zlib
import numpy as np
from scipy.interpolate import CubicSpline,PchipInterpolator
from scipy.spatial.transform import Rotation
ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'game/data'
X=np.array((1.,0.,0.))
Y=np.array((0.,1.,0.))
Z=np.array((0.,0.,1.))
def vec(*p):return np.asarray(p,dtype=float)
def unit(v):return v/np.maximum(1e-12,np.linalg.norm(v,axis=-1,keepdims=True))
def rgb(color):
    if type(color)==str:return srgb(color)
    return np.array(color,float)
@lru_cache(None)
def srgb(s):return np.array(list(bytes.fromhex(s.strip('#'))))/255.
def orient(axis):
    t=unit(np.asarray(axis))
    seed=X if abs(t[0])<.75 else Y
    u=unit(seed-t*(seed@t))
    return np.stack([u,np.cross(t,u),t])
def rot(ax=0.,ay=0.,az=0.):return Rotation.from_euler('xyz',[ax,ay,az]).as_matrix().T
def miter(neck,limb,t):
    if neck==limb:return neck
    return {neck:1.-t,limb:t}
def hermite(knots,n):
    """Monotone dimensions, smooth centreline, including the original keys."""
    rows=np.asarray(knots,dtype=float)
    index=np.arange(len(rows))
    if n==1:return rows,index
    u=np.linspace(0,len(rows)-1,n*(len(rows)-1)+1)
    values=CubicSpline(index,rows,axis=0,bc_type='natural')(u)
    if values.shape[1]>3:values[:,3:]=PchipInterpolator(index,rows[:,3:],axis=0)(u)
    return values,u

class Rig:
    def __init__(self,name):
        self.name=name
        self.bones=[]
        self.ids={}
        self.rest={}
    def joint(self,key,parent,point):
        assert key not in self.ids
        idx=len(self.bones)
        self.ids[key]=idx
        self.rest[key]=np.array(point,dtype=float)
        self.bones.append(dict(name=key,parent=self.ids[parent]if parent else -1,position=list(point)))
        return key
    def influence(self,binding):
        if type(binding)==str:binding={binding:1.}
        indexes=np.zeros(4,dtype=np.int32)
        coeff=np.zeros(4,dtype=np.float32)
        weights=sorted(binding.items(),key=lambda v:-v[1])[:4]
        for j,(k,v) in enumerate(weights):
            indexes[j]=self.ids[k]
            coeff[j]=max(0.,v)
        assert coeff.sum()>.001
        coeff/=coeff.sum()
        return indexes,coeff

class Mesh:
    def __init__(self,rig):
        self.rig=rig
        self.chunks=[]
        self.faces=[]
        self.grids=[]
        self.count=0
    def emit(self,vertices,normals,uv,colors,tags,bindings,indices):
        p=vertices.reshape(-1,3)
        n=unit(normals).reshape(-1,3)
        coords=uv.reshape(-1,2)
        color=np.broadcast_to(rgb(colors),vertices.shape).reshape(-1,3)
        tag=np.broadcast_to(np.asarray(tags),vertices.shape[:-1]).reshape(-1,1)/255.
        if type(bindings)==tuple:
            joint,weight=bindings
            joint=np.broadcast_to(joint,(*vertices.shape[:-1],4)).reshape(-1,4)
            weight=np.broadcast_to(weight,(*vertices.shape[:-1],4)).reshape(-1,4)
        else:
            ids,ws=self.rig.influence(bindings)
            joint=np.broadcast_to(ids,(len(p),4))
            weight=np.broadcast_to(ws,(len(p),4))
        index=np.asarray(indices,dtype=int).reshape(-1,3)
        a,b,c=np.moveaxis(p[index],1,0)
        ax=np.cross(b-a,c-a)
        keep=np.linalg.norm(ax,axis=1)>1.e-11
        # Godot uses clockwise front faces. Normals are explicitly authored.
        flip=((ax*n[index].sum(axis=1)).sum(axis=1)>0)
        index[flip]=index[flip][:,[0,2,1]]
        self.faces.append(index[keep].reshape(-1)+self.count)
        self.grids.append(None)
        self.chunks.append((p,n,np.clip(np.concatenate([color,tag],axis=1),0,1),coords,joint,weight))
        self.count+=len(p)
    def grid(self,pts,normals,uv,colors,tag,bind):
        m,n=pts.shape[:2]
        j=np.arange(m*n).reshape(m,n)[:-1,:-1].reshape(-1)
        idx=np.column_stack([j,j+n,j+n+1,j,j+n+1,j+1])
        self.emit(pts,normals,uv,colors,tag,bind,idx)
        self.grids[-1]=(m,n)
    def ellipsoid(self,center,radii,color,bone,tag=0,n=12,bands=8,angles=None,flat=1.,deform=None):
        theta=np.linspace(0,tau,n+1)[None,:]
        a=np.linspace(-pi*.5,pi*.5,bands+1)[:,None]
        sphere=np.stack([np.sin(theta)*np.cos(a),np.sin(a)+theta*0.,-np.cos(theta)*np.cos(a)],axis=2)
        rest=np.sign(sphere)*np.abs(sphere)**flat
        nn=unit(np.sign(sphere)*np.abs(sphere)**(2.-flat)/radii)
        pts=rest*radii
        if deform is not None:
            pts=deform(pts,sphere)
            nn=surface_normals(pts,nn)
        R=rot(*angles) if angles is not None else np.eye(3)
        uv=np.stack([theta/tau+0*a,.5-a/pi+theta*0],axis=2)
        pigment=color(sphere) if callable(color)else color
        binding=bone(sphere) if callable(bone)else bone
        self.grid(pts@R+center,nn@R,uv,pigment,tag,binding)
    def tube(self,rows,color,bind,tag=0,n=12,steps=2,side=X,curve=None,shade=None,shape=1.,ends=True,fixed=None):
        if len(rows)<2:return
        if len(rows[0])==4:rows=[(*row,row[3])for row in rows]
        values,stations=hermite(rows,steps)
        mid=values[:,:3]
        rads=values[:,3:5]
        tan=unit(np.gradient(mid,axis=0))
        if fixed is not None:tan=np.tile(unit(np.array(fixed)),(len(mid),1))
        left=[]
        for direction in tan:
            a=side-(direction@side)*direction
            if np.linalg.norm(a)<.013:a=orient(direction)[0]
            side=unit(a)
            left.append(side)
        U=np.stack(left);V=np.cross(tan,U)
        angles=np.linspace(0,tau,n+1)
        q=np.stack([np.cos(angles),np.sin(angles)],axis=1)
        form=np.sign(q)*np.abs(q)**shape
        u=form[None,:,0:1]*rads[:,None,0:1]
        v=form[None,:,1:2]*rads[:,None,1:2]
        verts=mid[:,None,:]+U[:,None,:]*u+V[:,None,:]*v
        # Differential normals include changes of cross-section and curvature.
        aim=unit(U[:,None,:]*q[None,:,0:1]+V[:,None,:]*q[None,:,1:2])
        if curve is not None:verts=curve(verts,stations,angles)
        nn=surface_normals(verts,aim)
        path=np.r_[.0,np.cumsum(np.linalg.norm(np.diff(mid,axis=0),axis=1))]
        us,vs=np.meshgrid(angles/tau,path/max(.00001,path[-1]))
        texture=np.stack([us,vs],axis=2)
        if shade is not None:color=rgb(color)*shade(verts,stations,angles)
        if isinstance(bind,(list,tuple)):
            assert len(rows)==len(bind)
            w=np.zeros((len(stations),1,4))
            j=np.zeros_like(w,dtype=np.int32)
            for i,t in enumerate(stations):
                a=min(int(t),len(bind)-2);mix=t-a
                def weighted(v):return v if isinstance(v,dict) else {v:1.}
                aa,bb=weighted(bind[a]),weighted(bind[a+1])
                both={k:aa.get(k,0.)*(1-mix)+bb.get(k,0.)*mix for k in sorted(set(aa)|set(bb))}
                j[i,0],w[i,0]=self.rig.influence(both)
            bindings=(j,w)
        else:bindings=bind
        self.grid(verts,nn,texture,color,tag,bindings)
        if ends:
            for i,sign in [(0,-1.),(-1,1.)]:
                norm=tan[i]*sign
                points=np.vstack([mid[i],verts[i,:-1]])
                index=np.array([(0,1+k,1+(k+1)%n)for k in range(n)])
                tex=np.vstack([[.5,.5],.5+q[:-1]*.5])
                pigment=color if np.ndim(color)<2 else np.asarray(color)[i,0]
                take=bind[i] if type(bind)in(list,tuple)else bind
                self.emit(points,np.tile(norm,(n+1,1)),tex,pigment,tag,take,index)
    def stem(self,a,b,r,tone,bone,n=6,tag=0):
        a,b=np.asarray(a),np.asarray(b)
        u,v=(r,r)if np.ndim(r)==0 else r
        self.tube([(*a,u),(*b,v)],tone,bone,tag,n,1,orient(b-a)[0])
    def oval(self,center,radii,r,tone,bone,tag=0,angles=None,n=20):
        v=np.linspace(0,tau,n+1)
        q=np.column_stack([np.cos(v)*radii[0],np.sin(v)*radii[1],np.zeros(len(v))])
        if angles is not None:q=q@rot(*angles)
        q+=center
        self.tube([(*p,r)for p in q],tone,bone,tag,6,1,rot(*(angles or (0,0,0)))[2],ends=False)
    def plane(self,verts,colour,bone,tag=0):
        p=np.asarray(verts,float)
        norm=unit(np.cross(p[1]-p[0],p[2]-p[0]))
        uv=np.array([[0,0],[1,0],[1,1],[0,1]],float)
        self.emit(p,np.tile(norm,(len(p),1)),uv[:len(p)],colour,tag,bone,
                  [(0,i,i+1)for i in range(1,len(p)-1)])
    def flatten(self):
        arrays=[]
        for j,fields in enumerate(zip(*self.chunks)):
            data=np.vstack(fields).astype('<i4' if j==4 else '<f4')
            assert np.isfinite(data).all()
            arrays.append(data)
        index=np.concatenate(self.faces).astype('<i4')
        assert index.size%3==0 and 0<=index.min() and index.max()<self.count
        assert np.max(abs(arrays[5].sum(1)-1.))<.0001
        assert np.linalg.norm(arrays[1],axis=1).min()>.95
        return [*arrays,index]

def surface_normals(q,ideal):
    tan=(np.roll(q[:,:-1],-1,axis=1)-np.roll(q[:,:-1],1,axis=1))
    tan=np.concatenate([tan,tan[:,:1]],axis=1)
    norm=unit(np.cross(tan,np.gradient(q,axis=0)))
    norm*=np.where((norm*ideal).sum(2,keepdims=True)<0.,-1.,1.)
    return np.where(np.linalg.norm(norm,axis=2,keepdims=True)<.001,ideal,norm)

class Collection:
    def __init__(self,name):
        self.name=name
        self.rigs={}
        self.items={}
        self.buffer=bytearray()
    def add(self,key,part,**properties):
        assert key not in self.items
        rig=part.rig
        self.rigs[rig.name]=rig.bones
        arrays=part.flatten()
        payload=b''.join(x.tobytes()for x in arrays)
        zipped=zlib.compress(payload,3)
        self.items[key]=dict(rig=rig.name,offset=len(self.buffer),size=len(zipped),
            raw=len(payload),vertices=len(arrays[0]),indices=len(arrays[-1]),
            bounds=np.stack([arrays[0].min(0),arrays[0].max(0)]).astype(float).round(5).tolist(),**properties)
        self.buffer.extend(zipped)
    def save(self,extras=None):
        base=DATA/self.name
        obj=dict(version=1,rigs=self.rigs,parts=self.items,**(extras or {}))
        def canonical(d):
            if isinstance(d,dict):return {k:canonical(x)for k,x in d.items()}
            if isinstance(d,(tuple,list)):return [canonical(x)for x in d]
            if isinstance(d,(float,np.floating)):return round(float(d),6)
            if isinstance(d,np.integer):return int(d)
            return d
        base.with_suffix('.json').write_text(json.dumps(canonical(obj),indent=1,ensure_ascii=False)+'\n')
        base.with_suffix('.bin').write_bytes(self.buffer)
        print(self.name,len(self.rigs),'rigs',len(self.items),'parts',
              sum(a['indices']//3 for a in self.items.values()),'triangles',len(self.buffer),'bytes')

def accessory_strip(m,rows,tone,bone,tag=0,normal=None):
    """Two rails, e.g. bound piping or a cloth inset. UV along travel."""
    pts=np.asarray(rows,float)
    width=pts[:,1]-pts[:,0]
    tangent=np.gradient(pts.mean(axis=1),axis=0)
    norms=unit(np.cross(tangent,width))
    if normal is not None:
        norms*=np.where((norms@normal<0)[:,None],-1.,1.)
    uv=np.stack(np.meshgrid([0.,1.],np.linspace(0,1,len(rows))),2)
    m.grid(pts,np.repeat(norms[:,None],2,axis=1),uv,tone,tag,bone)
