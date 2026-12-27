"""Compact adult head, brow and hair inputs for this game. Optional rebuild.
Input: an offline HM08 asset directory as described in core/README.md.
No executable or plug-in from the source package is required. Only the face,
neck above the clothes, and fitting data for hair and eyes are retained.
"""
from pathlib import Path
from functools import lru_cache
from collections import defaultdict
import sys,hashlib,json,zlib
import numpy as np
from PIL import Image
HERE=Path(__file__).resolve().parent
OUTPUT=HERE/'core'
REV='30c159e4632ce72a6c0c6ec9650987cf432608cc'
STYLES=['short01','short02','short03','short04','bob01','bob02',
        'ponytail01','braid01','long01','afro01']
def read_obj(f):
    vertices=[];uv=[];groups=defaultdict(list);group='0'
    for line in Path(f).read_text().splitlines():
        row=line.split()
        if not row:continue
        if row[0]=='v':vertices.append(tuple(map(float,row[1:4])))
        if row[0]=='vt':uv.append((float(row[1]),1.-float(row[2])))
        if row[0]=='g':group=row[1]
        if row[0]=='f':
            if len(row)!=5:raise ValueError('Expected quads in '+str(f))
            groups[group].append([[int(t)-1 for t in pair.split('/')[:2]]for pair in row[1:]])
    return np.array(vertices),np.array(uv),{k:np.asarray(v)for k,v in groups.items()}

class Source:
    def __init__(self,path):
        self.path=Path(path)
        self.files={}
        self.base,self.uv,self.groups=read_obj(self.tracked('base.obj'))
        self.slots={}
        self.raw=None
        self.maps=np.zeros((2048,2048,4),'u1')
    def tracked(self,name):
        p=self.path/name
        self.files[name]=hashlib.sha256(p.read_bytes()).hexdigest()
        return p
    def joint(self,xyz,group):
        return xyz[np.unique(self.groups[group][:,:,0])].mean(0)
    @lru_cache(None)
    def target(self,key):
        a=np.loadtxt(self.tracked(key+'.target.gz'))
        delta=np.zeros_like(self.base)
        delta[a[:,0].astype(int)]=a[:,1:]
        return delta
    def adult(self,form,age,shape):
        id1=['male','female'][form]
        a=self.base.copy()
        # Continuous blends of adult targets only. The selectors are style
        # controls, not claims to predict an age from a face.
        maturity=(.027,.389,.77)[age]
        a+=self.target('asian-'+id1+'-young')*(1.-maturity)+self.target('asian-'+id1+'-old')*maturity
        factors=[
            {'head-round':.167,'head-fat-incr':.147,'chin-width-decr':.087,'nose-scale-depth-decr':.13,
             'cheek-volume-incr':.15,'mouth-angles-up':.162,'eye-scale-incr':.085},
            {'head-oval':.25,'chin-width-decr':.227,'nose-scale-horiz-decr':.124,
             'mouth-angles-up':.064,'eye-corner1-up':.217,'eyebrows-angle-up':.166},
            {'head-square':.247,'head-rectangular':.123,'nose-scale-depth-incr':.146,
             'chin-width-incr':.113,'cheek-bones-incr':.232,'eyebrows-angle-down':.127,
             'mouth-scale-horiz-incr':.132},
            {'head-diamond':.221,'head-fat-decr':.14,'chin-height-incr':.123,'nose-base-up':.135,
             'eye-corner2-down':.113,'nose-scale-horiz-incr':.134,'eyebrows-trans-up':.175,
             'mouth-scale-horiz-decr':.064}][shape]
        factors.update({'eye-bag-incr':maturity*.254,'mouth-laugh-lines-in':maturity*.284})
        for name,amt in factors.items():
            if name.startswith(('cheek','eye-')):
                a+=amt*(self.target('l-'+name)+self.target('r-'+name))
            else:a+=self.target(name)*amt
        return a
    def mesh(self,pts,coords,faces,name):
        # The same 3D point can have two UVs at a seam. Keep one mapping
        # for normals and another one for draw vertices.
        keys,inverse=np.unique(faces.reshape(-1,2),axis=0,return_inverse=True)
        source,id0=np.unique(keys[:,0],return_inverse=True)
        quads=inverse.reshape(-1,4)
        if name+'_t' not in self.slots:
            self.slots[name+'_t']=coords[keys[:,1]].astype('<f4')
            self.slots[name+'_i']=id0.ravel().astype('<u2')
            self.slots[name+'_q']=quads.astype('<u2')
        else:
            assert np.array_equal(quads,self.slots[name+'_q'])
        return pts[source].astype('<f4')
    def locate(self,v):
        eye=self.joint(v,'joint-l-eye')
        top=v[np.unique(self.groups['body'][:,:,0]),1].max()
        scl=np.array([np.clip(.03187/eye[0],.101,.1177),.1118/(top-eye[1]),.1066/(top-eye[1])])
        def transform(data):
            # Eyes, cuffs, glasses and head joints share a metre grid.
            out=(data-np.array([0.,eye[1],eye[2]]))*scl*[-1.,1.,-1.]+[0.,1.627,-.0829]
            return out
        return transform
    @lru_cache(None)
    def fitting(self,sub):
        folder='core/'+sub
        mesh=self.tracked(folder+'.obj')
        v,t,q=read_obj(mesh)
        lines=self.tracked(folder+'.mhclo').read_text().splitlines()
        factors=[]
        for entry in lines:
            if entry[1:7]=='_scale':
                item,i,j,w=entry.split()
                factors.append(('xyz'.index(item[0]),int(i),int(j),float(w)))
        i=lines.index('verts 0')+1
        table=[]
        for row in lines[i:]:
            tok=row.split()
            if len(tok)==9 and tok[0].isdigit():table.append([float(a)for a in tok])
            if len(table)==len(v):break
        assert len(table)==len(v),sub
        return np.asarray(table),t,np.vstack(list(q.values())),factors
    def accessory(self,main,key,name):
        table,tex,faces,factors=self.fitting(key)
        scale=np.ones(3)
        for k,i,j,w in factors:
            scale[k]=abs(main[i,k]-main[j,k])/w
        mesh=(main[table[:,:3].astype(int)]*table[:,3:6,None]).sum(axis=1)+table[:,6:9]*scale
        return self.mesh(self.locate(main)(mesh),tex,faces,name)
    def tile(self,index):
        j,i=divmod(index,4)
        return self.maps[512*j:512*j+512,512*i:512*i+512]
    def material(self,pattern):
        p,=list((self.path/'core').glob(pattern))
        name=p.relative_to(self.path).as_posix()
        img=Image.open(self.tracked(name)).convert("RGBA")
        return img
    def heads(self):
        face=self.groups['body']
        primary=self.adult(0,0,0)
        alt=self.locate(primary)(primary)
        ids=face[np.min(alt[face[:,:,0],1],axis=1)>1.398]
        for form in range(2):
            for age in range(3):
                for look in range(4):
                    pts=self.adult(form,age,look)
                    v=self.locate(pts)(pts)
                    tag=f'_{form}_{age}_{look}'
                    self.slots['head'+tag]=self.mesh(v,self.uv,ids,'head')
                    self.slots['eye'+tag]=self.accessory(pts,'eyes/high-poly/high-poly','eye')
                    self.slots['brow'+tag]=self.accessory(pts,'eyebrows/eyebrow001/eyebrow001','brow')
            for step,level in enumerate(('young','middleage')):
                tile=2*step+form
                raw=np.asarray(self.material(f"skins/{level}_asian_{['male','female'][form]}/*diffuse*.png"))
                assert raw.shape==(2048,2048,4)
                self.tile(tile)[:]=raw[802:1314,1490:2002]
                xy=np.rint(self.slots['head_t']*2048-.5).astype('i').clip(0,2047)
                self.slots['tone_'+str(tile)]=raw[xy[:,1],xy[:,0],:3]
    def hair(self):
        for slot,key in enumerate(STYLES):
            vertices=np.stack([self.accessory(self.adult(form,0,1),'hair/'+key+'/'+key,key)for form in [0,1]])
            self.slots[key]=vertices.mean(axis=0).astype('<f4')
            raw=self.material('hair/'+key+'/*diffuse.png')
            rgba=np.asarray(raw.resize((512,512),Image.Resampling.LANCZOS))
            # Hair assets use many different hair dye conventions. Store
            # luminance with its own normalisation and the original alpha.
            tone=rgba[:,:,:3].astype('f').mean(axis=2)
            reference=np.percentile(tone[rgba[:,:,3]>91],79)
            self.tile(slot+4)[:,:,:3]=np.clip(tone[:,:,None]*176/max(5,reference),0,255).astype('u1')
            self.tile(slot+4)[:,:,3]=rgba[:,:,3]
        self.tile(14)[:]=np.asarray(self.material('eyes/materials/brown_eye.png').resize((512,512),Image.Resampling.LANCZOS))
        self.tile(15)[:]=np.asarray(self.material('eyebrows/eyebrow001/eyebrow001.png'))
    def export(self):
        self.heads()
        self.hair()
        OUTPUT.mkdir(exist_ok=True)
        assert min(float(self.slots[name][:,1].min())for name in self.slots if name.startswith('head_')and name[-1].isdigit())>1.21
        np.savez_compressed(OUTPUT/'heads.npz',**self.slots)
        (OUTPUT/'portrait.bin').write_bytes(zlib.compress(self.maps.tobytes(),7))
        sources={'revision':REV,'license':'CC0','origin':'https://github.com/makehumancommunity/mpfb2',
                 'system':'https://static.makehumancommunity.org/assets/assetpacks/makehuman_system_assets.html',
                 'sha256':self.files}
        (OUTPUT/'inputs.json').write_text(json.dumps(sources,indent=1)+'\n')
        print('Head inputs',len(self.files),'files,',len(self.slots),'arrays,',len(self.slots['head_q']),'quads per face')
if __name__=='__main__':
    if len(sys.argv)!=2:raise SystemExit("Pass the directory holding the extracted MPFB core assets")
    Source(sys.argv[1]).export()
