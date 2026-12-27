"""Generate two single-draw skinned views for each NPC silhouette.

Keep the original skin weights, joint axes, materials and closed seams. Select
samples on the original parametric patches, so a hand cannot be welded to a
jacket or the two trouser legs to each other during simplification.
"""
import json
from pathlib import Path
import numpy as np
from figurekit import Collection, Mesh, DATA
from .common import SKIN, HAIR, IRIS, EYEWHITE, PUPIL, BROW, LIP, TINT, THREAD

def indices(length,target):
    return np.linspace(0,length-1,min(length,target+1)).round().astype(int)

def reduced(key,src,far):
    dst=Mesh(src.rig)
    offset=0
    bounds=[np.prod(np.maximum(.001,np.ptp(row[0],axis=0))) for row in src.chunks]
    biggest=int(np.argmax(bounds))
    for j,(rows,tri,layout) in enumerate(zip(src.chunks,src.faces,src.grids)):
        points,normals,colors,uv,joints,weight=rows
        count=len(points)
        f=tri.reshape(-1,3)-offset
        offset+=count
        tag=int(np.round(colors[0,3]*255))
        width,height,depth=extent=np.ptp(points,axis=0)
        size=np.max(extent)
        if j!=biggest:
            if far and tag in [THREAD,LIP]:continue
            if tag in [IRIS,EYEWHITE,PUPIL,BROW]:
                if size<.009:continue
            elif size<(.06 if far else .021):continue
            if key.startswith('hair_') and tag==HAIR and layout and min(extent)<(.024 if far else .009) and np.median(extent)<(.063 if far else .029):continue
            if far and layout:
                m,n=layout
                ring_diameter=np.max(np.ptp(points.reshape(m,n,3),axis=1))
                if ring_diameter<.011 and not key.startswith('frames_'):continue
        if layout:
            m,n=layout
            grid=points.reshape(m,n,3)
            closed=np.max(np.abs(grid[:,0]-grid[:,-1]))<1.e-5
            # Keep the four cardinal axes when reducing a cylinder.
            a=np.linalg.norm(np.diff(grid,axis=0),axis=2).sum(axis=0).max()
            b=np.linalg.norm(np.diff(grid,axis=1),axis=2).sum(axis=1).max()
            pitch=.105 if far else .052
            aa=int(np.clip(np.ceil(a/pitch),2,8 if far else 16))
            bb=int(np.clip(np.ceil(b/pitch),1,8 if far else 16))
            if closed:
                bb=max(4,((bb+3)//4)*4)
                if n>10 and b<.12:bb=min(6,bb)
            if tag==SKIN and key.startswith('face') and j==biggest:
                aa,bb=(9,12) if far else (17,24)
            if tag==HAIR and j==biggest:
                aa,bb=(8,12) if far else (13,20)
            if key.startswith('lower_') and n>38:bb=max(bb,16 if far else 32)
            rr,cc=indices(m,aa),indices(n,bb)
            sel=(rr[:,None]*n+cc[None,:]).flatten()
            keep_n=len(cc)
            q=np.arange(len(sel)).reshape(len(rr),keep_n)[:-1,:-1].flatten()
            f=np.column_stack([q,q+keep_n,q+keep_n+1,q,q+keep_n+1,q+1]).reshape(-1,3)
        else:
            sel=np.arange(count)
        dst.emit(points[sel],normals[sel],uv[sel],colors[sel,:3],colors[sel,3]*255.,
                 (joints[sel],weight[sel]),f)
    assert offset==src.count
    return dst

def outfit(v):
    return ['face_%d_%d'%(v['form'],v['face']),'hands','hair_'+v['hair'],
            'shirt_%d_%s'%(v['form'],v['shirt']),'lower_%d_%s'%(v['form'],v['lower']),
            'shoe_'+v['shoe']]+[k+'_'+v[k] for k in ('frames','extra','bag','badge') if v[k]!='none']

def seasonal(v):
    changed={}
    if v['shirt'] in ('tee','stage','shirt'):changed['shirt']='varsity' if v['id']!='run' else 'track'
    elif v['shirt']=='knit':changed['shirt']='hoodie'
    if v['lower'] in ('shorts','skort','pleats'):changed['lower']='jogger' if v['id']=='run' else 'straight'
    return changed

def editions(rec):
    yield '',{}
    winter=seasonal(rec)
    if winter:yield '_winter',winter
    if rec['id'] in ('union','linen','contrast','nova','locking','band'):
        skirt=rec['id'] in ('linen','nova')
        yield '_concert',dict(bag='none',badge='none',extra='none',
            shirt='knit' if skirt else 'shirt',shoe='loafers',
            lower='pleats' if skirt else 'straight')
    if rec['id'] in ('run','locking','dance','everyday','linen'):
        yield '_track',dict(shirt='tee',lower='shorts',shoe='runners',
                             frames='none',bag='none',extra='none',badge='none')

class Wardrobe(Collection):
    def __init__(self):
        super().__init__('people')
        self.simple=[{},{}]
    def add(self,key,part,**properties):
        super().add(key,part,**properties)
        for level in [0,1]:
            self.simple[level][key]=reduced(key,part,level==1)
    def save(self):
        lookbook=json.loads((DATA/'wardrobe.json').read_text())['outfits']
        catalog=Collection('population')
        styles={}
        for rec in lookbook:
            for suffix,delta in editions(rec):
                style={**rec,**delta}
                id=rec['id']+suffix
                keys=outfit(style)
                styles[id]=dict(base=rec['id'],changes=delta,pieces=keys)
                original=sum(self.items[k]['indices']//3 for k in keys)
                sizes=[original]
                for level,parts in enumerate(self.simple):
                    out=Mesh(parts['hands'].rig)
                    for k in keys:
                        surface=parts[k]
                        out.chunks.extend(surface.chunks)
                        out.faces.extend([f+out.count for f in surface.faces])
                        out.count+=surface.count
                    catalog.add(id+'_'+str(level+1),out)
                    sizes.append(sum(len(f)//3 for f in out.faces))
                assert sizes[1]<.39*sizes[0] and sizes[2]<.72*sizes[1],(id,sizes)
                print('%17s'%id,*sizes)
        super().save()
        catalog.save({'styles':styles})
