"""Small architectural model compiler.
Author in (right, inward, up) metres. Placements are right-handed, as in
Blender. Pack positions as (right, up, -inward) for Godot. No camera images.
"""
import json,struct,zlib
from pathlib import Path
from collections import defaultdict
from contextlib import contextmanager
from functools import lru_cache
from math import sin,cos,atan2,hypot,tau,pi,ceil
import numpy as np
from scipy.ndimage import gaussian_filter
from shapely.geometry import Polygon,Point,LineString,box as rect
from shapely.ops import unary_union
from roofs import faces as slab_faces
from PIL import Image,ImageDraw

WALL,FLOOR,WOOD,ALU,LINEN,LAMP,PANE,GLASS,CEIL,STONE,SLAT,TEXTILE,BATH,BLACK,DIFFUSE,STRIPE=range(16)
IVORY='edece5';PLASTER='e8e8df';TRIM='f7f4eb';TILE='d2d0c3';ASH='918f86'
INK='29343b';GREY='69747b';SILVER='abb3b6';STEEL='727f85';OAK='bd8c57'
PALE='debf91';WALNUT='755037';GREEN='25544b';NAVY='224860';TEAL='27686b'
WINE='8b3135';BRASS='c4a271';DARK='24292b';WHITE='fffef6';ICE='dff3fa'
BLUE='4177a3';RUST='ae6040';BEIGE='d4c6ae';LIT='fff7df'
SIZE=512
@lru_cache(None)
def rgba(c,kind):
    return tuple(bytes.fromhex(c))+(kind,)
def rot(p,x,d,a):
    return (x+p[0]*cos(a)-p[1]*sin(a),d+p[0]*sin(a)+p[1]*cos(a))
def center(pts):
    return [(sum(p[i] for p in pts)/len(pts))for i in range(2)]

# Local cube corners, right-handed faces, normals derive from vertex positions.
CORNERS=(((0,0,0),(1,0,0),(1,1,0),(0,1,0)),((0,0,1),(1,0,1),(1,1,1),(0,1,1)))
FACES=((0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))
class Model:
    def __init__(self,key,title,floors,entry_width=2.24,entry_height=2.47,confidence='fit'):
        self.key=key;self.title=title
        self.T=(0.,0.,0.,0.)
        self.level=0
        self.groups={}
        self.key0='structure'
        self.geom=self.groups.setdefault(self.key0,[])
        self.hit=[];self.support=[];self.labels=[];self.doors=[];self.items=[]
        self.sections=[];self.preview=[];self.checks=[];self.land=[];self.shades=[];self.faces=[]
        self.floors=floors
        self.entry=[entry_width,entry_height]
        self.confidence=confidence
        self.ids=set()
        self.placements={}
        self.order=[]
        self.prototype=False
        self.emission=[]
        self.glazing=[]
        self.feet={}
        self.ground_contacts=defaultdict(list)
        self.seating=[[] for _ in floors]
        self.lifts=[]
        self.partition={}
        self.shading={}
    def pos(self,x,d,h=0.):
        u,v,z,a=self.T
        return (u+x*cos(a)-d*sin(a),v+x*sin(a)+d*cos(a),z+h)
    @contextmanager
    def frame(self,x=0,d=0,y=0,a=0):
        old=self.T
        self.T=(*self.pos(x,d,y),old[3]+a)
        try:yield self
        finally:self.T=old
    @contextmanager
    def group(self,key):
        old=self.key0;self.key0=key
        self.geom=self.groups.setdefault(key,[])
        try:yield self
        finally:self.key0=old;self.geom=self.groups[old]
    def instance(self,key,make,x,d,y=0,a=0):
        if key not in self.placements:
            self.placements[key]=[]
            prev=self.T;self.T=(0,0,0,0);self.prototype=True
            with self.group(key):make(self)
            self.T=prev;self.prototype=False
        position=self.pos(x,d,y)
        angle=self.T[3]+a
        self.partition.setdefault(key,{}).setdefault(self.key0,[]).append([*position,angle])
        for u,v,w,l,turn in self.feet.get(key,()):
            px,pd=rot((u,v),*position[:2],angle)
            self.ground_contacts[self.level].append((px,pd,w,l,angle+turn))

    def foot(self,x,d,w,l):
        # Placed only when the furniture prototype is instanced. Contact
        # marks do not add collision shapes or visible geometry.
        if self.prototype:
            self.feet.setdefault(self.key0,[]).append((*self.pos(x,d)[:2],w,l,self.T[3]))
        else:
            self.ground_contacts[self.level].append((*self.pos(x,d)[:2],w,l,self.T[3]))

    def face(self,pts,c,k=WALL):
        self.geom.append((pts,rgba(c,k)))
    def tri(self,a,b,c,col,k=WALL):
        self.face([self.pos(*v)for v in (a,b,c)],col,k)
    def quad(self,a,b,c,d,col,k=WALL):
        self.face([self.pos(*v)for v in (a,b,c,d)],col,k)
    def block(self,x,d,y,w,l,h,a=0,shade=True):
        assert min(w,l,h)>.0001 and not self.prototype
        v=[*self.pos(x,d,y),w,l,h,self.T[3]+a]
        self.hit.append(v)
        if shade:self.shades.append((self.level,v))
    def b(self,x,d,y,w,l,h,c=IVORY,k=WALL,a=0,hit=False):
        if min(w,l,h)<.0001:return
        u,v,z=self.pos(x,d,y);r=self.T[3]+a
        if not self.prototype and ((k==PANE and h>.45) or (k==LAMP and max(w,l)>.21)):
            self.emission.append((self.level,k,u,v,w,l,r))
        cx,sy=cos(r),sin(r)
        xy=[(u+i*cx-j*sy,v+i*sy+j*cx)for i,j in
            ((-w*.5,-l*.5),(w*.5,-l*.5),(w*.5,l*.5),(-w*.5,l*.5))]
        p=[(X,Y,z+zz)for zz in (-h*.5,h*.5)for X,Y in xy]
        tone=rgba(c,k)
        for indices in FACES:self.geom.append(([p[i] for i in indices],tone))
        if hit:self.block(x,d,y,w,l,h,a)
    def pipe(self,p,q,r,c=STEEL,k=ALU,n=8,r2=None,caps=(True,True)):
        # Omit a cap only where the tube ends inside a solid fitting.
        x,d,h=p;dx,dd,dh=(q[j]-p[j] for j in range(3))
        L=hypot(dx,dd,dh);ll=hypot(dx,dd)
        if L<.001:return
        a=(-dd/ll,dx/ll,0) if ll>.0001 else (1.,0.,0.)
        b=(-dh*a[1]/L,dh*a[0]/L,(dx*a[1]-dd*a[0])/L)
        m,n0=self.pos(*p),self.pos(*q)
        lo=[];hi=[]
        for i in range(n):
            v=[a[j]*cos(i*tau/n)+b[j]*sin(i*tau/n)for j in range(3)]
            lo.append(self.pos(*(p[j]+v[j]*r for j in range(3))))
            hi.append(self.pos(*(q[j]+v[j]*(r if r2 is None else r2)for j in range(3))))
        for i in range(n):
            self.face([lo[i-1],lo[i],hi[i],hi[i-1]],c,k)
            if caps[0]:self.face([m,lo[i],lo[i-1]],c,k)
            if caps[1]:self.face([n0,hi[i-1],hi[i]],c,k)
    def cyl(self,x,d,y,r,h,c=IVORY,k=WALL,n=14,hit=False,r2=None):
        self.pipe((x,d,y-h/2),(x,d,y+h/2),r,c,k,n,r2)
        if hit:self.block(x,d,y,1.8*r,1.8*r,h)
    def label(self,x,d,y,text,size=.17,c=IVORY,a=0,dist=24.):
        assert not self.prototype
        self.labels.append([*self.pos(x,d,y),self.T[3]+a,text,size,c,dist,self.key0])
    def sign(self,x,d,y,text,w,h=.43,col=TEAL,a=0,size=.183):
        with self.frame(x,d,y,a):
            self.b(0,0,0,w,.055,h,col,ALU)
            self.b(-w*.5+.055,-.037,0,.036,.017,h*.73,BRASS,ALU)
            self.label(.03,-.038,0,text,min(size,(w-.18)/max(1,len(text))),WHITE)
    def unique(self,k):
        assert k not in self.ids and k and k.isascii(),(self.key,k)
        self.ids.add(k)
    def door(self,id,x,d,label,w=1.38,height=2.24,a=0,style='oak',locked=False):
        self.unique(id)
        self.doors.append(dict(id=id,p=self.pos(x,d,.0),angle=a+self.T[3],width=w,height=height,
                               level=self.level,title=label,style=style,locked=locked))
        with self.frame(x,d,0,a):
            c=STEEL if style=='glass' else WALNUT if style=='oak' else INK
            for s in (-1,1):
                self.b(s*(w/2+.04),0,height/2,.092,.287,height+.023,c,ALU)
            self.b(0,0,height+.041,w+.162,.296,.096,c,ALU)
            self.b(0,0,.008,w,.229,.015,STEEL,ALU)
            if label:
                self.sign(0,-.161,height+.311,label,max(1.23,min(w+1.29,.193*len(label)+.38)),.353,NAVY if not locked else GREY,size=.168)
    def target(self,id,x,d,y,kind,title,a=0,reach=2.35,data=None):
        self.unique(id)
        self.items.append(dict(id=id,p=self.pos(x,d,y),angle=a+self.T[3],level=self.level,
                               kind=kind,title=title,reach=reach,data=data or {}))
    def zone(self,code,title,x1,d1,x2,d2,kind='room'):
        self.unique('zone.'+code)
        ring=[self.pos(x,d)[:2]for x,d in ((x1,d1),(x2,d1),(x2,d2),(x1,d2))]
        self.sections.append(dict(id=code,title=title,poly=ring,level=self.level,kind=kind))
    def shot(self,id,p,q,fov=61.):
        self.preview.append([id,self.pos(*p),self.pos(*q),fov])
    def check(self,name,points):
        self.checks.append([name,self.level,[self.pos(*p)[:2]for p in points]])
    def wall(self,p,q,H=3.65,tone=PLASTER,openings=(),width=.18,base=.0,trim=True):
        x,d=p;L=hypot(q[0]-x,q[1]-d)
        with self.frame(x,d,base,atan2(q[1]-d,q[0]-x)):
            last=0.
            for u,w,h in sorted(openings)+[(L,.0,0.)]:
                a,b=u-w*.5,u+w*.5
                assert a>=last-.002 and b<=L+.002,(self.key,p,q,a,b,last)
                if a>last+.003:
                    self.b((last+a)/2,0,H/2,a-last,width,H,tone,WALL,hit=True)
                    if trim:
                        self.b((last+a)/2,0,.073,a-last,width+.044,.146,'717671',STONE)
                        self.b((last+a)/2,0,H-.086,a-last,width+.036,.067,IVORY)
                if w and h<H-.002:self.b(u,0,(h+H)/2,w,width,H-h,tone,WALL,hit=True)
                last=b
    def pad(self,x,d,y,w,l,slope=0.,a=0):
        self.support.append([*self.pos(x,d,y),w,l,slope,self.T[3]+a,self.level])
    def floor(self,x1,d1,x2,d2,y=.0,tone=TILE,k=FLOOR,slab=.153,walk=True):
        assert x1<x2 and d1<d2
        w,l=x2-x1,d2-d1;u,v=x1+w/2,d1+l/2
        self.b(u,v,y-slab/2,w,l,slab,tone,k)
        if walk:self.pad(u,v,y,w+.002,l+.002)
        if walk and y==0:self.land.append([self.level,[self.pos(x,d)[:2] for x,d in [(x1,d1),(x2,d1),(x2,d2),(x1,d2)]]])
    def slab(self,polygon,y,tone=TILE,k=FLOOR,walk=True):
        # Raised lecture platforms and irregular/curved floor rings.
        for p in getattr(polygon,'geoms',[polygon]):
            for pts in slab_faces(p):
                if walk:self.faces.extend(self.pos(x,d,y)for x,d in pts)
                self.tri(*[(x,d,y) for x,d in pts],tone,k)
                # An acoustic ceiling is seen from below. Do not identify
                # it by absolute height or by the normal of a table/floor.
                self.tri(*[(x,d,y-.17)for x,d in pts[::-1]],tone,CEIL if k==CEIL else WALL)
            for ring in [p.exterior,*p.interiors]:
                for u,v in zip(ring.coords,list(ring.coords)[1:]):
                    self.quad((*u,y-.17),(*v,y-.17),(*v,y),(*u,y),tone,STONE)
            if walk:
                self.land.append([self.level,[self.pos(x,d)[:2] for x,d in list(p.exterior.coords)[:-1]]])
                for ring in p.interiors:
                    self.land.append([self.level,[self.pos(x,d)[:2]for x,d in list(ring.coords)[:-1]],'void'])
    def ceiling(self,x1,d1,x2,d2,h,c='eeeae1',k=CEIL):
        self.b((x1+x2)/2,(d1+d2)/2,h+.065,x2-x1,d2-d1,.13,c,k)
    def rim(self,x,d,w,h,normal=0,c=PLASTER):
        with self.frame(x,d,0,normal):
            self.wall((-w*.5,0),(w*.5,0),h,c,[(w*.5,*self.entry)])
            # Interior-facing vestibule, centred on the exterior portal.
            self.sign(0,.14,self.entry[1]+.27,'安 全 出 口   EXIT',1.76,.31,'24705b',pi,.139)
            for s in [-1,1]:
                self.b(s*(self.entry[0]*.5+.072),0,self.entry[1]*.5,.145,.292,self.entry[1],SILVER,ALU)
            self.b(0,0,self.entry[1]+.04,self.entry[0]+.22,.311,.113,STEEL,ALU)
    def shadow(self,x,d,w,l,a=0):
        self.shades.append((self.level,[*self.pos(x,d,.16),w,l,.26,a+self.T[3]]))
    def lighting(self):
        pts=np.array([p[:2] for p in self.support]+[v[:2]for v in self.hit])
        lo=np.floor(pts.min(0)-5);size=np.ceil(pts.max(0)+5-lo)
        maps=[]
        for index,(_label,y) in enumerate(self.floors):
            im=Image.new('L',(SIZE,SIZE));draw=ImageDraw.Draw(im)
            for floor,(x,d,h,w,l,t,a) in self.shades:
                if floor!=index or h-t*.5>y+2.61:continue
                value=242 if t>=2.27 else 174 if t>.5 else 116
                margin=.044
                rects=[rot((i*(w*.5+margin),j*(l*.5+margin)),x,d,a)for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
                screen=(np.asarray(rects)-lo)*SIZE/size
                draw.polygon([tuple(v)for v in screen],fill=value)
            img=np.array(im).astype('f')
            sigma=SIZE/size[::-1]
            m=gaussian_filter(img,.155*sigma)*.48+gaussian_filter(img,.57*sigma)*.31+gaussian_filter(img,1.45*sigma)*.21
            # Resolve short, local shadows separately from broad furniture
            # proxies, which often cover an entire row with one rectangle.
            if self.ground_contacts[index]:
                marks=Image.new('L',(SIZE,SIZE))
                pen=ImageDraw.Draw(marks)
                for x,d,w,l,a in self.ground_contacts[index]:
                    corners=[rot((i*(w*.5+.044),j*(l*.5+.041)),x,d,a)
                             for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
                    pen.polygon([tuple(v) for v in (np.asarray(corners)-lo)*SIZE/size],fill=255)
                feet=gaussian_filter(np.array(marks,dtype='f'),.086*sigma)
                m+=feet*.48
            layers=[m]
            for light,s1,s2 in [(LAMP,.76,1.92),(PANE,1.23,3.21)]:
                light_img=Image.new('L',(SIZE,SIZE))
                paint=ImageDraw.Draw(light_img)
                for floor,k,x,d,w,l,a in self.emission:
                    if k!=light or index!=floor:continue
                    margin=.35 if light==LAMP else .51
                    verts=[rot((i*(w*.5+margin),j*(l*.5+margin)),x,d,a)for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
                    paint.polygon([tuple(v)for v in (np.asarray(verts)-lo)*SIZE/size],fill=255)
                raw=np.array(light_img,dtype='f')
                distribution=gaussian_filter(raw,s1*sigma)*1.1+gaussian_filter(raw,s2*sigma)*1.45
                if light==PANE:
                    # Approximate diffuse spill from each authored window.
                    # Window-local -depth points into the room. The short
                    # oblique footprint follows the width and sill height,
                    # never an arbitrary grid or the viewer's position.
                    spill=Image.new('L',(SIZE,SIZE))
                    pen=ImageDraw.Draw(spill)
                    for floor,x,d,low,width,height,a in self.glazing:
                        if floor!=index:continue
                        start=max(.16,(low-y)*.82)
                        end=min(4.6,start+height*1.17)
                        if start>=end:continue
                        corners=[rot((u*width+.33*t,-t),x,d,a)
                                 for u,t in ((-.46,start),(.46,start),(.46,end),(-.46,end))]
                        pen.polygon([tuple(v) for v in (np.asarray(corners)-lo)*SIZE/size],fill=255)
                    distribution+=.61*gaussian_filter(np.array(spill,dtype='f'),.125*sigma)
                layers.append(distribution)
            maps.append(np.clip(np.stack(layers,axis=-1),0,255).astype('u1'))
        return np.concatenate(maps),[float(x)for x in [*lo,*size]]
    @staticmethod
    def packet(stream,data):
        raw=zlib.compress(data,5);a=stream.tell();stream.write(raw)
        return [a,len(raw),len(data)]
    def meshes(self,stream):
        def geometry(tri):
            p=np.array([v[0]for v in tri],dtype='<f4')
            colors=np.array([v[1]for v in tri],dtype='u1')
            p=p[:,:,[0,2,1]];p[:,:,2]*=-1
            n=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
            lens=np.linalg.norm(n,axis=1)
            mask=lens>.0000008
            normals=n[mask]/lens[mask,None]
            colors=colors[mask]
            p=p[mask]
            n=len(p)
            v=p.reshape(-1,3)
            norm=normals.repeat(3,axis=0)
            if key in self.shading:
                self.shading[key](p,norm,colors)
            col=colors.repeat(3,axis=0).astype('<f4')*(1./255.)
            assert np.isfinite(v).all() and np.isfinite(norm).all()
            return [n*3,*self.packet(stream,v.tobytes()+norm.tobytes()+col.tobytes())]
        parts=[]
        for key,polys in self.groups.items():
            if not polys:continue
            triangles=[];glass=[]
            for p,c in polys:
                bucket=glass if c[3]==GLASS else triangles
                bucket.append((p[:3],c))
                if len(p)==4:bucket.append(([p[0],p[2],p[3]],c))
            for data,trans in ((triangles,False),(glass,True)):
                if not data:continue
                # Limit each decompression/upload spike on the Air. Split only
                # large static parts, never an instance or a moving door.
                for start in range(0,len(data),6200):
                    parts.append(dict(name=key,glass=trans,buffer=geometry(data[start:start+6200]),
                                      sections=self.partition.get(key,{})))
        return parts
    def write(self,stream):
        parts=self.meshes(stream)
        ao,box=self.lighting()
        return dict(name=self.title,floors=self.floors,entry=self.entry,confidence=self.confidence,
                    parts=parts,occlusion=self.packet(stream,ao.tobytes()),bounds=box,
                    faces=self.faces,walls=self.hit,support=self.support,labels=self.labels,doors=self.doors,
                    items=self.items,areas=self.sections,plan=self.land,views=self.preview,
                    seats=self.seating if any(self.seating) else [],lifts=self.lifts,
                    paths=self.checks)
