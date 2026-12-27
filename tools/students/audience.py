"""Repose and cluster student-kit meshes for the audience rows.

Pose the same 31 bones in the bind coordinate system. Keep a separate far
mesh per seated silhouette, a single draw per model and event. No billboard
images or pictures of real students. The figures in the stands are scenery.
"""
import json
import zlib
import numpy as np
from figurekit import DATA,Collection,Mesh,rot,unit
from .common import skeleton
from .distance import outfit
from math import sin,cos,pi

def pose(rig,kind):
    xyz=[];matrix=[];original=[]
    by={}
    def turn(q,*euler):by[q]=rot(*euler).T
    seated=kind<4
    if seated:
        turn('spine',-.079-.028*kind,0.,.021*(kind-1))
        turn('neck',.093*kind/3.,.101*(kind-1))
    for s,k in ((-1,'l'),(1,'r')):
        if seated:
            turn('thigh_'+k,1.394+(.014*s*kind),-.104*s,.028*s)
            turn('knee_'+k,-1.866+.076*s*sin(kind))
            turn('ankle_'+k,.472-.08*s*sin(kind))
        if kind in [0,1]:
            turn('arm_'+k,.263,.0,.071*s)
            turn('elbow_'+k,.949+.083*s,0.,-.185*s)
        elif kind in [2,4]:
            turn('arm_'+k,.604,.0,.148*s)
            turn('elbow_'+k,1.14,.692*s,-.034*s)
        elif k=='l' or kind==3:
            turn('arm_'+k,.443,.1,1.716*s)
            turn('elbow_'+k,.357,.0,.498*s)
        else:
            turn('arm_'+k,.117,.0,.11*s)
            turn('elbow_'+k,.519)
    for b in rig.bones:
        p=b['parent']
        at=np.array(b['position'])
        original.append(at)
        if p<0:
            xyz.append(at+np.array([0.,-.819,-.008] if seated else [0.,0.,0.]))
            matrix.append(np.eye(3))
        else:
            xyz.append(xyz[p]+matrix[p]@(at-original[p]))
            matrix.append(matrix[p]@by.get(b['name'],np.eye(3)))
    return np.array(original),np.array(xyz),np.array(matrix)

def clustered(surface,key,src,index,trans,near):
    off=index['offset']
    raw=zlib.decompress(src[off:off+index['size']])
    n=index['vertices']
    def read(k,dim,dtype='<f4'):
        return np.frombuffer(raw,dtype,count=dim*n,offset=n*k).reshape(-1,dim)
    p=read(0,3);nrm=read(12,3);tint=read(24,4)
    joints=read(48,4,'<i4');weight=read(64,4)
    faces=np.frombuffer(raw,'<i4',offset=80*n).reshape(-1,3)
    rest,y,r=trans
    pts=np.zeros((n,3));norm=np.zeros_like(pts)
    for i in range(4):
        j=joints[:,i]
        w=weight[:,i,None]
        pts+=w*(y[j]+np.einsum('nij,nj->ni',r[j],p-rest[j]))
        norm+=w*np.einsum('nij,nj->ni',r[j],nrm)
    # Avoid joining the silhouette to the adjacent sleeve or hair volume.
    code=np.rint(tint[:,3]*255).astype('i')
    spacing=.053 if key.startswith('face') else .053 if key.startswith('hair') else .076
    if key=='hands':spacing=.049
    if key.startswith('shoe'):spacing=.048
    if near:
        spacing*=.59
        if key.startswith('face'):
            # At ~5 m retain lips, pupils, brows and the eye whites.
            spacing=np.where(np.isin(code,[3,4,5,6,7,8]),.00262,.0167)[:,None]
        elif key.startswith('hair_'):spacing=.0192
    cells=np.column_stack((np.floor(pts/spacing+.331),code))
    _,take,buckets,counts=np.unique(cells,axis=0,return_index=True,return_inverse=True,return_counts=True)
    buckets=buckets.ravel()
    def mean(v):
        return np.array([np.bincount(buckets,weights=q)/counts for q in v.T]).T
    coords=mean(pts)
    normals=unit(mean(norm))
    mask=np.linalg.norm(normals,axis=1)<.5
    normals[mask]=unit(norm[take][mask])
    colors=mean(tint)
    colors[:,3]=tint[take,3]
    f=buckets[faces]
    f=f[(f[:,0]!=f[:,1])&(f[:,0]!=f[:,2])&(f[:,1]!=f[:,2])]
    ids=np.unique(np.sort(f,axis=1),axis=0,return_index=True)[1]
    f=f[ids]
    if len(f)==0:return
    surface.emit(coords,normals,np.zeros((len(coords),2)),colors[:,:3],colors[:,3]*255,'hips',f)

def build():
    index=json.loads((DATA/'people.json').read_text())['parts']
    source=(DATA/'people.bin').read_bytes()
    wardrobe=json.loads((DATA/'wardrobe.json').read_text())
    book=Collection('spectators')
    ring=skeleton()
    for k,name in enumerate(['everyday','linen','dance','locking']):
        preset=next(d for d in wardrobe['outfits'] if d['id']==name).copy()
        if preset['lower'] not in ['wide','jogger','straight']:preset['lower']='straight'
        trans=pose(ring,k)
        for near in (True,False):
            model=Mesh(ring)
            for key in outfit(preset):
                if key.startswith(('extra','bag','badge','frames')):continue
                clustered(model,key,source,index[key],trans,near)
            book.add('audience_'+str(k)+('_near' if near else ''),model,still=True,
                     source=name,seated=True,near=near)
    book.save()
if __name__=='__main__':build()
