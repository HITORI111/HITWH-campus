"""Bake QA walks from the fitted floor plates. No motion shortcuts in Godot.
A route can only climb a known pair of flights with a shared landing.
"""
from math import sin,cos,hypot,pi
from shapely.geometry import Point,LineString
from shapely.ops import unary_union
from shapely import contains_xy,prepare
import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import cKDTree
from .model import rot

def flights(s):
    found={}
    for j,a in enumerate(s['levels'][:-1]):
        b=s['levels'][j+1]
        z0=a['z'];z1=b['z'];mid=(z0+z1)*.5
        halves=[[],[]]
        for r in s['ramps']:
            x,d,w,h,u,v,k,along,*angle=r
            if j!=k or not along:continue
            if abs(v-mid)<.03 and min(abs(u-z0),abs(u-z1))<.03:
                side=int(u>mid)
                point=lambda y:rot((0,y),x,d,angle[0] if angle else 0.)
                halves[side].append([point(-h*.5-.61),point(h*.5+.61)])
        for up in halves[0]:
            for down in halves[1]:
                gap=hypot(up[1][0]-down[1][0],up[1][1]-down[1][1])
                if gap<3.1:found.setdefault(j,[]).append(up+down[::-1])
    return found

class Deck:
    def __init__(self,poly):
        self.clear=poly.buffer(-.069,quad_segs=2)
        p=self.clear.buffer(-.055,quad_segs=2)
        prepare(self.clear);prepare(p)
        self.poly=p
        self.nav=None
    def connect(self):
        x0,y0,x1,y1=self.poly.bounds
        y,x=np.mgrid[y0:y1:.178,x0:x1:.178]
        active=contains_xy(self.poly,x,y)
        xy=np.column_stack((x[active],y[active]))
        points=np.full(x.shape,-1,dtype='i4')
        points[active]=np.arange(len(xy))
        edges=[]
        for j,i in [(0,1),(1,0),(1,1),(1,-1)]:
            end=np.roll(points,(j,i),(0,1))
            valid=active&(end!=-1)
            edges.append(np.column_stack((points[valid],end[valid])))
        edges=np.vstack(edges)
        costs=np.linalg.norm(xy[edges[:,0]]-xy[edges[:,1]],axis=1)
        self.nav=csr_matrix((costs,(edges[:,0],edges[:,1])),shape=(len(xy),len(xy)))
        self.index=cKDTree(xy)
        self.xy=xy
    def path(self,start,end):
        direct=lambda a,b:self.clear.covers(LineString([a,b]))
        if hypot(start[0]-end[0],start[1]-end[1])<.049:return []
        if direct(start,end):return [end]
        if self.nav is None:self.connect()
        dist,ids=self.index.query([start,end])
        if max(dist)>.396:return None
        a,b=ids
        if not direct(start,self.xy[a]) or not direct(self.xy[b],end):return None
        ds,back=dijkstra(self.nav,indices=int(a),directed=False,return_predecessors=True)
        if not np.isfinite(ds[b]):return None
        path=[end]
        while b!=a:
            path.append(self.xy[b].tolist())
            b=back[b]
        path.append(self.xy[a].tolist())
        here=start;route=[]
        while path:
            i=next((i for i,p in enumerate(path) if direct(here,p)),None)
            if i is None:return None
            here=path[i];route.append(here)
            path=path[:i]
        return route

def walk(s,floors,rooms):
    """Visit each level and representative furniture by foot. Return via stairs."""
    stair=flights(s)
    decks=[Deck(p)for p in floors]
    entry=s['entryLevel']
    pos=(0.,1.59)
    trace=[];visited=set()
    def explore(level,pos):
        if level in visited:return
        visited.add(level)
        trace.append(['floor',level])
        deck=decks[level]
        for room in rooms:
            if room['level']!=level:continue
            start=room['outer'];end=room['inner']
            route=deck.path(pos,start)
            if route is None:continue
            trace.extend(route)
            trace.extend([['door',room['id']],end,['zone',room['room']]])
            if 'podium' in room:
                aisle=deck.path(end,room['podium'])
                if aisle is not None:
                    trace.extend(aisle)
                    trace.extend([['use',room['room']+'.screen']]*2)
                    trace.extend(aisle[-2::-1] if len(aisle)>1 else [])
                    trace.append(end)
            trace.extend([start,['door',room['id']]])
            trace.extend(route[-2::-1] if len(route)>1 else [])
            trace.append(pos)
        if s['id']=='n' and level==1:
            # Follow the north corridor and its turning hall to the aisle of N229.
            route=deck.path(pos,[60.11,52.5])
            assert route
            trace.extend(route)
            trace.extend(route[-2::-1])
            trace.append(pos)
        if not any(r['level']==level for r in rooms):
            # Farthest reachable named public location, not a camera warp.
            targets=sorted(((v['x'],v['y'])for v in s['views']if v['level']==level and v['key']!='entry'),
                key=lambda p:-hypot(p[0]-pos[0],p[1]-pos[1]))
            for dest in targets:
                route=deck.path(pos,dest)
                if route and len(route)>0:
                    trace.extend(route)
                    trace.extend(route[-2::-1] if len(route)>1 else [])
                    trace.append(pos)
                    break
        for goal in (level-1,level+1):
            if not 0<=goal<len(decks) or goal in visited:continue
            for flight in stair.get(min(level,goal),[]):
                steps=flight if level<goal else flight[::-1]
                path=deck.path(pos,steps[0])
                if path is None or not decks[goal].clear.covers(Point(steps[-1])):continue
                # A centre stair at the linked dorms serves only the lower
                # hall. Choose a wing that continues above that split.
                if goal>level and goal<len(decks)-1 and stair.get(goal):
                    if not any(decks[goal].path(steps[-1],f[0]) is not None for f in stair[goal]):continue
                trace.extend(path)
                trace.extend(steps[1:])
                explore(goal,steps[-1])
                trace.extend(steps[2::-1])
                trace.append(['floor',level])
                trace.extend(path[-2::-1] if len(path)>1 else [])
                trace.append(pos)
                break
    explore(entry,pos)
    return trace

def classrooms(m,s,ground):
    """Use the clear span of the original threshold, not the wall centre.
    Walkable regions already exclude a player's radius at both doorposts.
    """
    zones=list(m.sections)
    rooms=[]
    for zone in zones:
        code=zone['id']
        title=zone['title']
        if not code.startswith(('M','G','N','B','H')) or not code[1:].isdigit():continue
        if code=='N229' or '报告厅前廊' in title:continue
        level=zone['level']
        p=ground[level]
        a,b,c,d=zone['poly']
        w=hypot(b[0]-a[0],b[1]-a[1]);length=hypot(c[0]-b[0],c[1]-b[1])
        if m.key=='n':
            if min(abs(abs(t[0])-22.) for t in (a,b))>2.3:continue
            delta=1 if abs(abs(a[0])-22.)<abs(abs(b[0])-22.) else -1
            left,right=(d,a) if delta>0 else (b,c)
        else:left,right=a,b
        side=LineString([left,right])
        doorways=side.intersection(p)
        gaps=[t for t in getattr(doorways,'geoms',[doorways]) if .88<t.length<1.39]
        if not gaps:continue
        if m.key=='n':
            gaps=[g for g in gaps if min(side.project(g.centroid),side.length-side.project(g.centroid))<2.]
        angle=np.arctan2(right[1]-left[1],right[0]-left[0])
        front=np.arctan2(b[1]-a[1],b[0]-a[0])
        z=m.floors[level][1]
        m.level=level
        for j,opening in enumerate(gaps):
            x,y=opening.centroid.coords[0]
            u=rot((0,-1.02),x,y,angle)
            v=rot((0,1.03),x,y,angle)
            if not p.covers(LineString([u,v])):continue
            tag=code+'.'+str(j+1)
            with m.frame(y=z):
                m.door(tag,x,y,'',opening.length+.407,2.29,angle,'oak' if m.key!='n' else 'blue')
            m.doors[-1]['title']=code
            rooms.append(dict(id=tag,room=code,level=level,outer=u,inner=v))
        if not rooms or rooms[-1]['room']!=code:continue
        with m.frame(a[0],a[1],z,front):
            middle=w*.5
            # A roll-down projection sheet just in front of the chalkboard.
            y=.33 if code!='G202' else .68
            for step in [2.38,2.76,2.95,3.15,3.46,1.98,1.56]:
                found=False
                for dx in [0.,-1.018,1.02,-1.47,1.47]:
                    target=m.pos(middle+dx,step)[:2]
                    if p.contains(Point(target)) and p.boundary.distance(Point(target))>.104:
                        rooms[-1]['podium']=target
                        found=True
                        break
                if found:break
            if not found:continue
            m.target(code+'.screen',middle,step-.551,1.154,'lecture',code+' · 讲台',a=pi,reach=2.66,
                data=dict(screen=m.pos(middle,y,2.126),width=min(w*.434,4.64),height=1.879,projection=True))
    return rooms
