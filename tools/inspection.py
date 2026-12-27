"""Stable B01–B85 views for the model ledger. Camera fit only.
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
       74:0,75:-4,76:-90,77:0,78:0,79:-90,80:-20,81:-20,82:12,83:16,84:20,85:15}
# Optional preset for photogenic obliques or a known bare approach.
# (x, eye, z, target x, target y, target z, vertical fov)
MANUAL={
 'B08':(-172.2, 40.85, -155.3, -181.8, 19.2, -208.2, 46),
 'B79':(-100.687, 26.94, 157.03, -88, 16.22, 150, 50),
 'B74':(205.4, 33.5, 188.23, 231.5, 13, 218.7, 49),
 'B56':(213, 36, -37.5, 228, 15.2, -38.3, 44),
 'B54':(-365, 32.1, 34.8, -344.5, 10.8, -4.1, 40),
 'B52':(193, 27.3, -59.36, 213.6, 14.4, -52.4, 50),
 'B75':(-377, 32, -250, -399, 12, -235.6, 54),
 'B64':(-306.5,42.346,-180.73,-355.54,13.938,-167.7,49.),
 'B05':(-344, 42, -389, -268, 24, -384, 49),
 'B62':(-303, 51.8, -375.2, -354.5, 23.7, -382, 60),
 'B61':(-298.3, 50, -311.8, -361, 23, -306, 52),
 'B13':(-190, 74, -223, -208.64, 26.7, -324, 51),
 'B71':(-555.24,56.573,-462.817,-593.36,24.091,-369.85,41.),
 'B76':(-319, 33, -76.38, -259, 14.76, -83.74, 47),
 'B06':(36.,84.,241.,150.,22.,348.,48.),
 'B07':(277.,93.,243.,229.,13.,336.,47.),
 'B09':(.0,25.881,417.9,.0,11.909,390.,84.),
 'B20':(252.08,33.347,127.922,227.3,14.,93.,49.),
 'B24':(-239, 48, 420, -238.72, 16.5, 388, 68),
 'B29':(-173, 42, 420, -167, 16.2, 389, 68),
 'B70':(-47.087,48.11,-82.341,-19.711,25.899,-128.116,48.),
 'B73':(198.7,67.2,168.,205.,15.,236.,61.),
 'B69':(-15.,78.,-376.,68.,40.,-393.,46.),
 'B81':(104, 95, -367, 175, 63, -398, 49),
 'B83':(129, 112, -496, 186.1, 78, -566, 47),
 'B84':(120.,115.,-544.,162.,76.,-624.,48.),
 'B85':(205.676,34.278,64.054,231.2,16.596,38.49,43.),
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
    visit_area=Polygon(m['walkable']).buffer(-1.16)
    # A camera may see the target while the player capsule would touch
    # another roof behind it. Reject that point during the view search,
    # allowing a different offset or a steeper viewing angle to win.
    limits=[]
    for uid in m['ids']:
        obj=data[uid]
        limits.append(obj['pos'][1]+obj.get('roofline',obj.get('cap_y',obj.get('height_m',18)))+3.8)
    def approach(p):
        at=Point(p[0],p[2])
        if not visit_area.covers(at):return False
        for u in spatial.query(at,predicate='dwithin',distance=1.623):
            if p[1]-1.68<limits[u]:return False
        return True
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
                if r['grade'] and not approach(p):continue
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

