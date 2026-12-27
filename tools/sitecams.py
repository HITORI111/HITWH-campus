"""Perspective checks from manually matched points in the supplied material.
Coordinates x,y,z are game metres; image origin is upper left in the named
inspection size. Estimating optics from photographs does not measure a site.
"""
from pathlib import Path
from math import sin,cos,pi,radians,degrees,atan2,atan,tan,acos
import json,sys
import numpy as np
from scipy.optimize import least_squares
from shapely.geometry import Polygon,Point
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]
REF=ROOT/'references'
DATA=ROOT/'game/data'
DOC=ROOT/'docs/v6'
AERIAL='hitwh-aerial/photos/'
BIRD='campus-fieldwork/358853967/'
NORTH='campus-fieldwork/39456868193/'
GATE='campus-fieldwork/814528380/'
SNOW='campus-fieldwork/snow-mov/'
def image(k):
    if isinstance(k,int):return next((REF/AERIAL).glob('%02d.*'%k)).relative_to(REF).as_posix()
    return k
def project(q,width,height,pts,depth=False):
    x,y,z,a,b,f,r=q
    dx,dy,dz=(np.array(pts,dtype=float)-[x,y,z]).T
    u=dx*cos(a)-dz*sin(a)
    axis=-dx*sin(a)-dz*cos(a)
    v=dy*cos(b)-axis*sin(b)
    t=dy*sin(b)+axis*cos(b)
    coef=f*width/np.maximum(t,.001)
    xy=np.stack([width*.5+coef*(u*cos(r)+v*sin(r)),height*.5+coef*(u*sin(r)-v*cos(r))],axis=-1)
    if depth:return xy,t
    return xy
def unproject(q,width,height,uv,level):
    x,y,z,a,b,f,r=q
    u,v=np.asarray(uv,float).T
    u=(u-width*.5)/(f*width)
    v=(height*.5-v)/(f*width)
    u,v=u*cos(r)-v*sin(r),u*sin(r)+v*cos(r)
    d=cos(b)-v*sin(b)
    reach=(np.asarray(level)-y)/(sin(b)+v*cos(b))
    return np.stack([x+reach*(u*cos(a)-d*sin(a)),z+reach*(-u*sin(a)-d*cos(a))],axis=-1)
class Camera:
    def __init__(self,key,src,width,start,controls,ids=(),title='',conditions=None,links=None):
        self.key=key
        self.src=image(src)
        w,h=Image.open(REF/self.src).size
        self.w=width
        self.h=round(width*h/w)
        self.title=title or key
        self.controls=controls
        self.points=np.array([p[:3] for p in controls],float)
        self.observed=np.array([p[3:5] for p in controls],float)
        self.weight=np.array([p[5] if len(p)>5 else 1. for p in controls],float)
        self.ids=list(map(str,ids))
        self.initial=np.array([*start,0.] if len(start)==6 else start)
        self.links=links or {}
        self.conditions=conditions if conditions is not None else [(6,.0,.023),(5,start[5],.231)]
        self.fit()
    def xy(self,pts):return project(self.q,self.w,self.h,pts)
    def ground(self,uv,y):return unproject(self.q,self.w,self.h,uv,y)
    def fit(self):
        q=self.initial
        def objective(p):
            uv,t=project(p,self.w,self.h,self.points,True)
            dist=(uv-self.observed)*self.weight[:,None]*1080./self.w
            reg=[6.5*(p[i]-goal)/s for i,goal,s in self.conditions]
            return np.r_[dist.ravel(),reg,np.minimum(.0,t-1.)]
        r=least_squares(objective,q,loss='soft_l1',f_scale=6.5,
             bounds=([q[0]-480.,5.,q[2]-480.,q[3]-1.1,-pi*.5+.0001,.255,-.147],
                     [q[0]+480.,600.,q[2]+480.,q[3]+1.1,.651,1.911,.147]),max_nfev=900)
        self.q=r.x
        self.projected=self.xy(self.points)
        self.errors=np.linalg.norm(self.projected-self.observed,axis=1)
        self.p=np.percentile(self.errors,[50.,90.,100.])
        assert np.isfinite(self.q).all() and np.isfinite(self.errors).all()
    def shot(self,aspect=16/9):
        x,y,z,yaw,pitch,f,roll=self.q
        fy=degrees(2.*atan(.5/(f*aspect)))
        return [self.key,*[round(float(t),7) for t in [x,z,yaw,pitch,y-1.68,fy,roll]]]
    def data(self):
        return dict(key=self.key,source=self.src,title=self.title,ids=self.ids,size=[self.w,self.h],
                projection=self.q.round(8).tolist(),camera=self.shot(),controls=self.controls,
                computed=self.projected.round(2).tolist(),error=self.errors.round(2).tolist(),links=self.links)
    def report(self,detail=False):
        print('%-12s'%self.key,len(self.controls),np.round(self.q,3).tolist(),self.p.round(2).tolist())
        if detail:print(' observed -> model',np.rint(self.projected-self.observed).astype(int).tolist())
def shotset(records):
    if '--save'in sys.argv:
        loc=DOC/'tied'
        loc.mkdir(exist_ok=True,parents=True)
        for k in records:
            (loc/(k.key+'.json')).write_text(json.dumps(k.data(),ensure_ascii=False,indent=1)+'\n')
    for v in records:v.report('--verbose'in sys.argv)
    if '--output'in sys.argv:
        path=Path(sys.argv[sys.argv.index('--output')+1])
        path.write_text(json.dumps({v.key:v.data()for v in records},ensure_ascii=False,indent=1)+'\n')
