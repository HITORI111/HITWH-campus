"""Metric tree library and multi-view distance representations.

All botanical geometry is authored here or in avenue.py. No photograph is
sampled. Run the independent builder with python tools/woodland.py. The atlas
contains material cues rather than a pre-lit summer image, so seasons and
sun direction remain dynamic at a distance. See docs/woodland.md.
"""
from math import cos,sin,tau,pi,sqrt,hypot
from random import Random
import struct,zlib,json,subprocess,shutil,hashlib,os,tempfile
from pathlib import Path
import numpy as np
from scipy.ndimage import distance_transform_edt
from geo import ROOT
import avenue
UP=np.array((0.,1.,0.))
def unit(p):return p/max(1.e-9,sqrt(p@p))
def radial(a):return np.array((cos(a),0,sin(a)))
def ortho(p):return unit(np.cross(p,UP if abs(p[1])<.89 else [1.,0.,0.]))
def circ(v):
    a=ortho(v)
    return a,np.cross(v,a)

class Folioles:
    """Leaf local axes: the bottom of each tile anchors to the twig.
    Red holds blade illumination, green the mixed pigments and blue tilt.
    """
    def __init__(self,seed):
        g=Random(seed)
        self.rng=g
        self.r=g.uniform
        self.cv=np.zeros((512,512,4),np.float32)
    def leaf(self,x,y,angle,L,W,colour=0):
        r=self.r
        a=cos(angle);b=sin(angle)
        dx=L*a;dy=L*b
        sy=slice(max(0,int(y+min(0,dy)-W-3)),min(512,int(y+max(0,dy)+W+4)))
        sx=slice(max(0,int(x+min(0,dx)-W-3)),min(512,int(x+max(0,dx)+W+4)))
        if sy.start>=sy.stop or sx.start>=sx.stop:return
        Y,X=np.ogrid[sy,sx]
        u=((X-x)*a+(Y-y)*b)/L
        v=(-(X-x)*b+(Y-y)*a)/W
        curve=np.sin(pi*np.clip(u,0,1))
        v=v+r(-.36,.36)*curve
        color=r(.12,.955)
        if colour==0:
            w=curve**.766
        elif colour==1:
            w=(.485+.37*curve)*(1.-u*.42)
        elif colour==2:
            w=curve**.71*(.76+.22*u+.035*np.cos(u*54.))
        elif colour==3:
            color=.022
            w=np.sin(pi*np.clip(u,0,1)**1.6)**.575*(1.-.32*np.maximum(0,4.*u-3.)**4)
        else:
            color=.115
            w=.79-u*.306
        valid=(np.abs(v)<w)&(u>=0)&(u<1)
        on=self.cv[sy,sx]
        lit=r(.29,.818)+.235*u+.132*v+.116*(abs(v)<.045)
        on[...,0][valid]=lit[valid]
        on[...,1][valid]=color
        on[...,2][valid]=(.54+v*.365)[valid] if colour!=4 else .04
        on[...,3][valid]=1.
    def stem(self,p,q,w=2.):
        delta=q-p
        self.leaf(*p,np.arctan2(delta[1],delta[0]),np.linalg.norm(delta)+.25,w,4)
    def blossom(self):
        r=self.r
        petals=[]
        for j in range(7):
            t=(j-3)*.351-pi/2
            pt=np.array((256.+r(-15.,15.),498.))
            for k in range(5):
                a=t+r(-.141,.141)
                l=r(49.,72.)*(1.15-abs(j-3)*.093)
                tip=pt+np.array((cos(a),sin(a)))*l
                self.stem(pt,tip,3.1-k*.278)
                for sign in (-1,1):
                    self.leaf(*tip,a+sign*r(.45,1.15),r(42.,64.),r(17.,28.),2)
                if k>=2:petals.append(tip+np.array([r(-21,21),r(-29,13)]))
                pt=tip
        for tip in petals:
            for j in range(5):
                self.leaf(*tip,j*tau/5+r(-.09,.09),r(21.,39.),r(12.,19.),3)
            self.leaf(tip[0]-5.5,tip[1],0.,11.,5.,2)
    def fir(self):
        r=self.r
        start=np.array((255.,490.))
        self.stem(start,np.array([252.,57.]),6.71)
        sprays=[]
        for i in range(9):
            root=start-np.array([r(-7.,7.),i*42.])
            for d in (-1.,1.):
                a=-pi/2+d*r(.55,1.09)
                length=r(138.,221.)*(1-i*.067)
                end=root+np.array([cos(a),sin(a)])*length
                self.stem(root,end,2.76)
                sprays.append((root,a,length))
        sprays.append((np.array([254.,411.]),-pi/2,360.))
        self.rng.shuffle(sprays)
        for start,a,L in sprays:
            for k in range(round(L*.207)):
                along=r(.025,.99)
                tip=start+np.array([cos(a),sin(a)])*L*along
                for sign in (-1.,1.):
                    self.leaf(*tip,a+sign*r(.243,1.067),r(24.,64.),r(1.27,4.71),1)
    def willow(self):
        r=self.r
        for j in range(6):
            x=253.+r(-22.,22.)
            a=(j-2.5)*.183+r(-.056,.056)
            p=np.array([x,493.])
            b=r(-.5,.5)
            for k in range(13):
                dx=a*(1.34-k*.055)+.119*sin(k*.46+b)
                q=p+np.array([sin(dx),-cos(dx)])*r(22.5,35.6)
                self.stem(p,q,2.92-k*.141)
                for side in [-1.,1.]:
                    self.leaf(*q,dx-pi*.5+side*r(.18,.81),r(54.,108.),r(5.,12.))
                p=q
    def shrub(self):
        r=self.r
        for j in range(7):
            a=(j-3)*.379-pi/2
            p=np.array([251.+r(-7.,7.),489.])
            for k in range(6):
                q=p+np.array([cos(a+r(-.241,.245)),sin(a)])*r(26.,60.)
                self.stem(p,q,3.52-k*.191)
                self.leaf(*q,a+r(-.252,.252),r(51.,101.),r(19.,37.),2)
                for d in [-1.,1.]:
                    self.leaf(*q,a+d*r(.609,1.34),r(59.,96.),r(24.,43.),2)
                p=q
    def export(self):
        grid=self.cv
        grid[:5]=0;grid[-5:]=0;grid[:,:5]=0;grid[:,-5:]=0
        ij=distance_transform_edt(grid[...,3]<.5,return_distances=False,return_indices=True)
        grid[:,:,:3]=grid[ij[0],ij[1],:3]
        return np.rint(np.clip(grid,0,1)*255).astype('u1')
def botanical():
    array=np.zeros((1024,1024,4),'u1')
    for slot,key in enumerate(['blossom','fir','willow','shrub']):
        o=Folioles(811+slot*43)
        getattr(o,key)()
        i,j=divmod(slot,2)
        array[i*512:i*512+512,j*512:j*512+512]=o.export()
    return array

class Model:
    def __init__(self,seed,slot):
        self.wood=[]
        self.leaves=[]
        self.g=Random(seed)
        self.r=self.g.uniform
        self.slot=slot
    def jitter(self,a):
        return np.array([self.r(-a,a),self.r(-a,a),self.r(-a,a)])
    def stem(self,spine,radius,sides=6):
        plane=ortho(unit(spine[-1]-spine[0]))
        travel=0.
        phi=self.r(0,tau)
        for j,(pt,rad) in enumerate(zip(spine,radius)):
            axis=unit(spine[min(j+1,len(spine)-1)]-spine[max(j-1,0)])
            plane=unit(plane-axis*(axis@plane))
            other=np.cross(axis,plane)
            ring=[]
            if j:travel+=np.linalg.norm(pt-spine[j-1])
            for k in range(sides+1):
                theta=phi+tau*k/sides
                norm=cos(theta)*plane+sin(theta)*other
                scale=1.+.037*sin(theta*3.+travel*.65)+.041*cos(theta*5.-travel*.43)
                ring.append((*(pt+norm*rad*scale),*unit(norm+.013*axis),.62,.75,.44,1.,k/sides,travel))
            if j:
                for k in range(sides):
                    self.wood.extend([last[k],ring[k],ring[k+1],last[k],ring[k+1],last[k+1]])
            last=ring
    def blade(self,start,axis,length,width,normal,shade,bend=0.,twist=0.,segments=2):
        a=self.r(-pi,pi)
        row,col=divmod(self.slot,2)
        axis=unit(axis)
        side=unit(np.cross(axis,np.array([cos(a),self.r(-1,1),sin(a)])))
        front=np.cross(side,axis)
        phase=self.r(.05,.99)
        for j in range(segments+1):
            t=j/segments
            rot=twist*t
            sweep=side*cos(rot)+front*sin(rot)
            p=start+t*axis*length+UP*bend*sin(t*pi)+front*.064*length*sin(t*pi)
            v=[]
            for k in range(2):
                sign=k*2-1
                vertex=p+sweep*width*.5*sign
                n=unit(normal+front*.235+sweep*(sign*.149)+axis*(t-.33)*.28)
                v.append((*vertex,*n,shade*(.81+.19*t),phase,t,1.,(col+k)*.5,(row+1.-t)*.5))
            if j:self.leaves.extend([old[0],old[1],v[1],old[0],v[1],v[0]])
            old=v
    def base(self,height,thickness,curve=.09):
        r=self.r;direction=radial(r(0,tau));jitter=self.jitter
        def p(y):return UP*y+direction*(sin(y*.938)*curve+y*.016)
        ys=[-.28,.07,.29,.72,1.28]+list(np.linspace(1.74,height,13))
        rr=[thickness*x for x in (1.83,1.56,1.211,1.092,1.012)]+list(np.linspace(thickness*.966,.017,13))
        self.stem([p(v)for v in ys],rr,11)
        for i in range(7):
            d=radial(i*tau/7+r(-.139,.139))
            self.stem([p(.26)+d*thickness*.68,p(.086)+d*thickness*1.19,
                       -.052*UP+d*thickness*2.78],[thickness*.46,thickness*.316,thickness*.12],5)
        return p
    def fir(self):
        r=self.r
        height=10.43
        p=self.base(height,.207,.038)
        for j in range(15):
            y=1.18+.616*j
            for k in range(6):
                a=k*tau/6+j*2.37+r(-.251,.251)
                out=radial(a);side=np.cross(UP,out)
                L=r(.86,1.126)*(2.68*(1.-y/height)**.766+.019)
                tip=p(y)+out*L+UP*(r(-.24,.02)+(y/height)*.51)
                middle=(tip+p(y))*.5-UP*.174
                self.stem([p(y),middle,tip],[.054*(1.-j*.027),.031,.0043],5)
                for c in [-1.,1.]:
                    for t in [.23,.52,.82]:
                        start=(1.-t)*p(y)+t*tip-.122*UP
                        d=out*.74+UP*r(-.12,.27)+side*c*r(.3,.83)
                        f=min(1.,.394*L+.327)
                        self.blade(start,d,f*r(.861,1.476),f*r(.73,1.39),unit(out+.615*UP+side*c*.371),
                                   r(.54,.95)*(.75+.27*t),-.103,r(-.646,.71))
        for j in range(12):
            self.blade(p(9.48),radial(j*2.395)*.366+UP*.79,.985,.763,UP*.69+radial(j*2.39),.94)
    def willow(self):
        r=self.r
        p=self.base(6.95,.268,.21)
        for j in range(14):
            a=j*2.397+r(-.31,.31)
            out=radial(a)
            side=np.cross(UP,out)
            y=r(1.93,3.12)+j*.165
            length=r(2.21,3.71)*(1.-.025*max(0,j-8))
            start=p(y)
            crown=start+UP*r(1.89,3.12)+out*length*.458+self.jitter(.24)
            tip=start+out*length+UP*r(1.59,2.75)
            mid=(crown+tip)*.5+UP*.29+self.jitter(.142)
            self.stem([start,crown,mid,tip],[.122,.078,.044,.014],7)
            for k in range(7):
                t=.08+.905*k/6.
                here=crown*(1.-t)+tip*t+UP*.19*sin(pi*t)
                end=here+side*(1 if k%2 else -1)*r(.49,1.07)+out*r(.41,.77)
                elbow=(here+end)*.5+UP*r(.05,.497)
                self.stem([here,elbow,end],[.038,.023,.009],4)
                for m,anchor in enumerate((elbow,end)):
                    # Separate arching sections, with hair-thin winter leaders.
                    offset=side*r(-.341,.341)
                    fall=min(r(1.94,4.89),anchor[1]-.89)
                    a1=anchor+out*r(.26,.75)-UP*(fall*.185)+offset
                    a2=anchor+out*r(.38,.96)-UP*(fall*.62)+offset*.94
                    a3=a2-UP*(fall*.38)+self.jitter(.141)
                    if k%2==m:self.stem([anchor,a1,a2,a3],[.013,.009,.006,.0025],3)
                    shade=r(.64,1.)*(.71+t*.31)
                    self.blade(anchor-.15*UP,out*.39+UP*.78+self.jitter(.354),r(.81,1.51),1.42,unit(out+UP*.91),shade)
                    for step,(v,w)in enumerate(zip((anchor,a1,a2),(a1,a2,a3))):
                        self.blade(v,w-v,np.linalg.norm(w-v)+.304,r(.68,1.46),unit(out+.37*UP+offset),shade*(1.-step*.06),.0,r(-.53,.53))
    def shrub(self,gold):
        r=self.r
        count=47 if gold else 64
        rad=.532 if gold else .921
        h=.68 if gold else .989
        for j in range(count):
            k=j*2.39996
            d=radial(k)
            u=(j+.16)/count
            reach=(1.-u*u)**(.25 if gold else .52)
            q=h*u**(.647 if gold else .865)
            pos=UP*q+rad*reach*d
            L=r(.42,.69)*rad
            norm=unit(d*reach+UP*(u+.059))
            mid=pos-L*.718*norm
            if j%6==0:
                self.stem([UP*(-.05),mid,mid+norm*.14],[.028,.018,.005],4)
            self.blade(mid,norm+self.jitter(.488),L,L*r(.927,1.314),norm,
                       r(.608,.989)*(.725+.29*u),.052,r(-.325,.334),1)
            if j%2:self.blade(mid,norm+self.jitter(.757),L*.89,L*1.19,norm,r(.529,.924),segments=1)
    def young(self):
        r=self.r
        p=self.base(6.67,.102,.043)
        for i in range(11):
            a=i*2.39+r(-.3,.3)
            y=2.875+i*.298
            d=radial(a)
            tip=p(y)+d*(1.-.031*i)*r(.87,1.43)+UP*r(.945,1.938)
            middle=p(y)+(tip-p(y))*.37+self.jitter(.184)
            self.stem([p(y),middle,tip],[.031,.023,.008],5)
            for m in range(5):
                c=middle+(tip-middle)*(m*.249)
                f=unit(d+UP+self.jitter(1.16))
                v=c+f*.464
                self.stem([c,v],[.011,.005],4)
                for k in range(2):
                    self.blade(v,f+self.jitter(.61),r(.84,1.33),r(.51,.9),unit(f+UP*.26),r(.579,.99))

def library():
    for j,label in enumerate(['plane','plane_open','plane_tall']):
        x,y=avenue.tree(104+j*233)
        yield (label,0,np.asarray(x,'<f4'),np.asarray(y,'<f4'))
    # A lower cup-shaped silhouette with clustered spring flowers.
    a,b=avenue.tree(874)
    for ring in [a,b]:
        for j,pt in enumerate(ring):
            x,h,z=pt[:3]
            ring[j]=(x*.824,h*.736,z*.824,*pt[3:])
    a=np.asarray(a,'<f4');b=np.asarray(b,'<f4')
    for j in (10,11):
        uv=b[:,j].reshape(-1,6)
        uv-=np.floor(np.min(uv,axis=1,keepdims=True)*2.+.001)*.5
    yield 'cherry',1,a,b
    for idx,(name,k) in enumerate([('fir',2),('willow',3),('shrub',4),('gold',5),('young',6)]):
        model=Model(911+idx*43,max(0,min(3,k-1)))
        if k in (4,5):model.shrub(k==5)
        else:getattr(model,name)()
        yield name,k,np.asarray(model.wood,'<f4'),np.asarray(model.leaves,'<f4')

def views(models,atlas,leaves):
    # Produce the material masks with a small local rasteriser. A single
    # process is used, including on machines with many available cores.
    compiler=next((shutil.which(c) for c in ('c++','g++','clang++','cl') if shutil.which(c)),None)
    if not compiler:raise RuntimeError('An offline rebuild of forest views requires C++17')
    source=Path(__file__).with_name('forest_views.cpp')
    command=bytearray(atlas.tobytes())
    command.extend(leaves.tobytes())
    command.extend(struct.pack('<i',len(models)))
    meta=[]
    winter=len(models)
    for index,(key,k,trunk,leaf) in enumerate(models):
        data=np.concatenate([trunk,leaf],axis=0)
        low=np.min(data[:,1]);high=np.max(data[:,1])
        center=float((low+high)*.5)
        span=float(np.linalg.norm(data[:,:3]-[0.,center,0.],axis=1).max()*2.096)
        command.extend(struct.pack('<iiiff',k,len(trunk),len(leaf),center,span))
        command.extend(data.tobytes())
        skip=k in [2,4,5]
        meta.append(dict(name=key,family=k,tile=index,winter=index if skip else winter,
                         center=round(center,5),span=round(span,5),wood=len(trunk),leaves=len(leaf)))
        if not skip:winter+=1
    assert winter*17<=256
    with tempfile.TemporaryDirectory() as d:
        executable=Path(d)/('views.exe' if os.name=='nt' else 'views')
        if Path(compiler).stem.lower()=='cl':
            args=['/nologo','/O2','/std:c++17','/EHsc',source,'/Fe:'+str(executable)]
        else:
            args=['-O3','-std=c++17',source,'-o',executable]
        subprocess.run([compiler,*args],cwd=d,check=True)
        r=subprocess.run([executable],input=command,stdout=subprocess.PIPE,check=True)
    result=np.frombuffer(r.stdout,'u1').reshape(len(models),17,2,128,128,4)
    tiles=np.zeros((256,128,128,4),dtype='u1')
    for i,info in enumerate(meta):
        for slot,v in [('tile',1),('winter',0)]:
            if not v and info['winter']==i:continue
            k=info[slot]*17
            for j in range(17):
                frame=result[i,j,v]
                assert np.count_nonzero(frame[...,3])>22
                ids=distance_transform_edt(frame[...,3]<13,return_distances=False,return_indices=True)
                dst=tiles[k+j]
                dst[:,:,:3]=frame[ids[0],ids[1],:3]
                dst[:,:,3]=frame[:,:,3]
    atlas=tiles.reshape(16,16,128,128,4).transpose(0,2,1,3,4).reshape(2048,2048,4)
    return meta,atlas

def write(out,force=False):
    files=('woodland.bin','grove.json','botany.bin','canopy.bin')
    key=hashlib.sha256()
    for name in ['woodland.py','avenue.py','forest_views.cpp']:
        key.update(Path(__file__).with_name(name).read_bytes())
    key.update((out/'spray.bin').read_bytes())
    cache=ROOT/'.bake-cache';cache.mkdir(exist_ok=True)
    marker=cache/'plant-keys.json'
    if not force and not os.getenv('HITWH_FRESH') and marker.exists() and all((out/name).exists()for name in files):
        rec=json.loads(marker.read_text())
        if key.hexdigest()==rec.get('input') and all(hashlib.sha256((out/name).read_bytes()).hexdigest()==rec.get(name)for name in files):return
    tex=np.frombuffer(zlib.decompress((out/'spray.bin').read_bytes()),'u1').reshape(1024,1024,4)
    leaf=botanical()
    models=list(library())
    meta,atlas=views(models,tex,leaf)
    with (out/'woodland.bin').open('wb') as f:
        for info,(name,k,wood,green) in zip(meta,models):
            for metric,a in (('wood_points',wood),('leaf_points',green)):
                assert np.isfinite(a).all() and a.shape[1]==12 and len(a)%3==0
                raw=np.ascontiguousarray(a,dtype='<f4').view('V48').reshape(-1)
                _,take,inv=np.unique(raw,return_index=True,return_inverse=True)
                inv=inv.astype('<i4').reshape(-1)
                assert np.array_equal(raw[take][inv],raw)
                info[metric]=len(take)
                for i,j in [(0,3),(3,6),(6,10),(10,12)]:f.write(a[take,i:j].astype('<f4').tobytes())
                f.write(inv.tobytes())
    (out/'grove.json').write_text(json.dumps(meta,indent=1)+'\n')
    (out/'botany.bin').write_bytes(zlib.compress(leaf.tobytes(),4))
    (out/'canopy.bin').write_bytes(zlib.compress(atlas.tobytes(),4))
    rec={name:hashlib.sha256((out/name).read_bytes()).hexdigest()for name in files}
    rec['input']=key.hexdigest()
    marker.write_text(json.dumps(rec))
    print('Woodland: %d prototypes, %d views plus %d winter masks'%(len(meta),len(meta)*17,(15-len(meta))*17))
if __name__=='__main__':write(ROOT/'game/data',True)
