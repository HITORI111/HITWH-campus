"""Stable B01–B84 views for the model ledger. Camera fit only.
Does not move the model, hide neighbours or modify field observations.
"""
from pathlib import Path
import json,argparse
from math import pi,sin,cos,atan2,radians,tan,degrees
from shapely.geometry import Point,LineString,Polygon
from shapely import STRtree
from scipy.spatial import ConvexHull,cKDTree
import numpy as np
from pack_scene import source, DATA
from sitecams import project,DOC
from field_guide import read_table
from buildkit import ground
# Directions of useful elevations in the scene grid (+Z = 0). These are
# viewing directions, not evidence that the habitual entry is on that wall.
FACE={1:0,2:28,3:26,4:0,5:-90,6:8,7:7,8:26,9:0,10:0,11:26,12:26,
       13:-17,14:26,15:-82,16:0,17:0,18:93,19:90,
       26:49,33:49,36:49,63:49,39:26,40:26,59:-90,60:90,61:90,62:90,
       64:116,65:-90,66:0,67:-90,68:0,69:0,70:90,71:180,72:0,73:0,
       74:0,75:-4,76:-90,77:0,78:0,79:-90,80:-20,81:-20,82:12,83:16,84:20}
# Optional preset for photogenic obliques or a known bare approach.
# (x, eye, z, target x, target y, target z, vertical fov)
MANUAL={
 'B75':(-378.122,14.184,-233.928,-403.,13.114,-235.47,55.),
 'B64':(-302.,43.41,-167.128,-386.45,18.66,-151.384,44.),
 'B05':(-320.64,28.621,-382.843,-284.357,25.243,-382.44,51.),
 'B62':(-289.46,36.097,-366.09,-343.518,24.636,-382.25,49.),
 'B61':(-286.85,39.05,-318.08,-354.234,24.891,-308.772,46.),
 'B13':(-179.314,54.284,-259.145,-208.803,26.443,-324.161,51.),
 'B71':(-555.24,56.573,-462.817,-593.36,24.091,-369.85,41.),
 'B76':(-308.43,22.664,-78.436,-269.,14.439,-84.5,47.),
 'B06':(64.234,81.,267.16,157.,29.,340.,43.),
 'B07':(256.,82.684,226.338,244.,23.,351.,42.),
 'B09':(.0,25.881,417.9,.0,11.909,390.,84.),
 'B20':(252.08,33.347,127.922,227.3,14.,93.,49.),
 'B24':(-220.744,31.444,418.91,-238.,16.,389.,65.),
 'B29':(-157.4,31.42,417.804,-166.,17.,389.,65.),
 'B73':(198.7,67.2,168.,205.,15.,236.,61.),
 'B81':(125.237,81.838,-371.362,174.619,67.221,-402.281,57.),
 'B83':(130.556,99.178,-526.227,186.,78.37,-566.,52.),
}
def view(key,P,Q,fov=41.):
    dx,dy,dz=np.array(P)-Q
    x,y,z=P
    return [key,*[round(float(v),6)for v in [x,z,atan2(dx,dz),atan2(-dy,np.hypot(dx,dz)),y-1.68,fov]]]

def fit(corners,c,angle,tilt,fov=41.):
    alpha=radians(angle);beta=-radians(tilt)
    ca,sa=cos(alpha),sin(alpha)
    cb,sb=cos(beta),sin(beta)
    look=np.array([-sa*cb,sb,-ca*cb])
    right=np.array([ca,0,-sa])
    up=np.cross(right,look)
    d=corners-c
    x,y,z=(np.einsum('ij,j->i',d,u) for u in (right,up,look))
    x0=(x.max()+x.min())/2.
    y0=(y.max()+y.min())/2.
    v=tan(radians(fov*.5))
    for _ in range(5):
        need=np.maximum(abs(x-x0)/(v*16/9*.852),abs(y-y0)/(v*.822))-z
        t=max(need.max(),9.75)
        xx=(x-x0)/np.maximum(t+z,.005)
        yy=(y-y0)/np.maximum(t+z,.005)
        x0+=(xx.min()+xx.max())*t*.41
        y0+=(yy.min()+yy.max())*t*.41
    aim=c+right*x0+up*y0
    p=aim-look*t
    return p,aim

def generate(ids=None,reverse=False):
    q=json.loads((DATA/'world.json').read_text())
    m=q['map'];data={o['id']:o for o in q['nodes']}
    mesh=np.memmap(DATA/'geometry.bin','<f4','r')
    shapes=[Polygon(a).buffer(.497)for a in m['buildings']]
    spatial=STRtree(shapes)
    treedata=np.array([[x,z,y+(12.6 if k=='pine' else 10.73)*scale] for k in ('pine','willow','tree','blossom') for x,y,z,scale,angle in q['instances'][k]])
    trees=cKDTree(treedata[:,:2])
    hulls={};height=[]
    for k,i in enumerate(m['ids']):
        b=data[i]
        v=source(mesh,b)[:,:3]+b['pos']
        v=v[v[:,1]>=b['pos'][1]-2.65]
        hulls[i]=v[ConvexHull(v).vertices]
        height.append(float(v[:,1].max()))
    out={}
    for r in read_table():
        no=int(r['num']);uid=r['id']
        if ids and no not in ids:continue
        host=data[uid]
        X,Y,Z=host['pos']
        j=m['ids'].index(uid)
        poly=shapes[j]; target=np.array(poly.centroid.coords[0])
        if no in FACE:angle=FACE[no]
        else:
            edges=np.array(poly.minimum_rotated_rectangle.exterior.coords)
            matrix=np.diff(edges,axis=0)
            s=matrix[np.linalg.norm(matrix,axis=1).argmax()]
            angle=degrees(atan2(-s[1],s[0]))
            if abs(angle)>90:angle+=180
        if reverse:angle+=180.
        h=height[j]-Y
        corners=hulls[uid]
        cen=np.array([target[0],Y+h*.471,target[1]])
        key='B'+r['num']+('_back' if reverse else '')
        def covered(p,offset):
            # Check a low, a mid and an upper sightline at five positions
            # across the nearer half of the block, including nearby foliage.
            pos=p[::2]
            norm=pos-target
            d=np.linalg.norm(norm)
            norm/=d
            side=np.array([-norm[1],norm[0]])
            width=np.ptp(np.einsum('ij,j->i',corners[:,::2],side))
            count=0.
            for t in (0.,-.295,.295,-.137,.137):
                a=target+t*width*side
                sight=LineString([pos,a])
                k=poly.intersection(sight)
                if k.is_empty:continue
                length=Point(pos).distance(k)
                if length<3.:return 50.
                ratio=length/np.linalg.norm(pos-a)
                b=pos+(a-pos)*ratio
                look=LineString([pos,b])
                minheight=Y
                for other in spatial.query(look,predicate='intersects'):
                    if other==j:continue
                    f=max(.016,1.-Point(b).distance(shapes[other].intersection(look))/length)
                    minheight=max(minheight,p[1]+(height[other]+.31-p[1])/f)
                count+=min(2.,(minheight-Y)/max(3.,h))
                interp=np.linspace(.02,1.,max(3,int(length/1.54)))
                mid=pos+(b-pos)*interp[:,None]
                dist,n=trees.query(mid)
                near=(dist<3.36)&(p[1]+(Y+.509*h-p[1])*interp<treedata[n,2])
                foot=(dist<2.675)&(p[1]+(Y+.173*h-p[1])*interp<treedata[n,2])
                if near.any():count+=.54
                if foot.any():count+=.255
            return count
        fov=38. if h>27 else 43.
        best=None
        for offset in (-22.,23.,-13.,12.,-34.,35.,-48.,47.,-63.,62.,-82.,82.,172.,197.):
            for pitch in [17.,24.,31.,39.,47.,54.]:
                cost=.136*abs(pitch-22.)+.06*abs(abs(offset)-21.)
                if best and best[0]<=cost:continue
                p,aim=fit(corners,cen,angle+offset,pitch,fov)
                if not (-784<p[0]<385 and -1082<p[2]<487):continue
                if p[1]<ground(p[0],p[2])+2.91:continue
                risk=covered(p,offset)
                cost+=risk*4.8
                if best is None or cost<best[0]:
                    best=cost,view(key,p,aim,fov),risk
        if key in MANUAL:
            v=MANUAL[key]
            best=(0,view(key,v[:3],v[3:6],v[6]),0.)
        assert best is not None,(no,uid)
        _,cam,risk=best
        out[key]=dict(camera=cam,label=r['label'],id=uid,occlusion=round(float(risk),2))
    return out

if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--ids',type=int,nargs='+')
    cli.add_argument('--reverse',action='store_true')
    cli.add_argument('--output',type=Path,default=DOC/'buildings.json')
    a=cli.parse_args()
    views=generate(a.ids,a.reverse)
    a.output.write_text(json.dumps(views,ensure_ascii=False,indent=1)+'\n')
    print('Views',len(views),'review closest sight lines', {k:v['occlusion']for k,v in views.items()if v['occlusion']>.264})

