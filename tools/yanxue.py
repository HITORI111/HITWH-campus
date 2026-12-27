"""Yanxue west forecourt and north entrance. Local X east, Z south in metres.

Two views of the same 2021 flight constrain stair shape and the green island.
See docs/yanxue.md and tools/yanxue_audit.py for the image controls. Retain
the mapped road centrelines when placing cars. Do not import buildkit here:
relief.refine invokes the height pass before the geometry writer is ready.
"""
from math import pi,cos,sin,hypot,atan2,ceil
import numpy as np
from shapely.geometry import Polygon,LineString,Point,box as rect
from geo import pts

WEST=174335473
EAST=174335474
Z0=348.68
WX=128.33
NX=153.1
NZ=309.06
HIGH=8.
NSTEP=16
RISE=.14
LOW=HIGH-NSTEP*RISE
RUN=7.0
CENTER=7.12
OUTER=20.30
NORTH_RISE=1.08
NORTH_STEPS=8
NORTH_RUN=3.33
STONE='d9cbb4'
BAND='b6a895'
CHALK='eee8dc'
PORCELAIN='f7f4ec'
REVEAL='7a7471'
GLASS='203446'
IRON='59717a'

def toe(v):
    return 86.32+.0095*v*v

def north_edge(v):
    return 295.14+.021*v*v

def _ease(v):
    a=np.clip(v,0.,1.)
    return a*a*(3.-2.*a)

def shape_terrain(h,x,z):
    xx,zz=np.broadcast_arrays(x,z)
    sel=(xx>60)&(xx<198)&(zz>275)&(zz<398)
    a,b=xx[sel],zz[sel]
    w=abs(b-Z0)
    # Two radiating flights divided by a planted slope. Side drives remain
    # open, rising over about 24 m instead of climbing the short treads.
    step=np.clip((a-toe(w))/RUN,0.,1.)
    drive=np.clip((a-89.)/24.,0.,1.)
    merge=_ease((w-OUTER+.36)/2.47)
    target=LOW+(HIGH-LOW)*(step*(1-merge)+drive*merge)
    area=_ease((a-60)/6.)*_ease((46.-w)/16.)*_ease((127.-a)/11.)
    values=h[sel]+area*(target-h[sel])
    # The separate north-facing porch sits well back from the mapped loop.
    u=abs(a-NX)
    stairs=np.clip((b-north_edge(u))/NORTH_RUN,0.,1.)
    blend=_ease((u-12.)/5.)
    apron=stairs*(1.-blend)+blend*_ease((b-290)/17)
    weight=_ease((b-281)/6.)*_ease((43.-u)/12)*_ease((315.-b)/6)
    h[sel]=values+weight*(HIGH-NORTH_RISE*(1.-apron)-values)
    return h

def _arc_panel(source,a,b,lo,hi,n=24):
    p=np.linspace(a,b,n+1)
    return Polygon([source(t,lo) for t in p]+[source(t,hi) for t in p[::-1]])

def _stone_rail(site,points,scale=1.):
    from buildkit import box,solid,beam,cyl
    line=LineString(points)
    count=max(1,round(line.length/(1.61*scale)))
    chain=[line.interpolate(k/count,normalized=True).coords[0] for k in range(count+1)]
    for j,(x,z) in enumerate(chain):
        p=site.q(x,z,.432*scale)
        thick=.21*scale if j not in (0,count) else .29*scale
        box(*p,thick,1.063*scale,thick,'d3ccbe',12)
        box(*site.q(x,z,.915*scale),thick+.06,.107*scale,thick+.06,CHALK,12)
        cyl(*site.q(x,z,1.01*scale),thick*.52,.12*scale,CHALK,8,.046*scale,12)
        if j==0:continue
        u,v=chain[j-1]
        yaw=atan2(z-v,x-u)
        dist=hypot(z-v,x-u)
        for rise,radius,tint in ((.124,.157,BAND),(.314,.064,CHALK),(.78,.089,PORCELAIN)):
            beam(site.q(x,z,rise*scale),site.q(u,v,rise*scale),radius*scale,tint,6)
        for t in (.18,.34,.50,.66,.82):
            q=site.q(x*t+u*(1-t),z*t+v*(1-t),.517*scale)
            box(*q,.083*scale,.505*scale,.099*scale,STONE,12,yaw)
        y=(p[1]+site.q(u,v,.432*scale)[1])*.5
        solid((u+x)*.5-site.x,y,(v+z)*.5-site.z,dist+.094,1.448*scale,.253*scale,yaw)

def _stairs(site,edge,start,end,flights,rise,depth,segments):
    """Each course has level cut slabs, a separate nose and a dark drip edge."""
    from buildkit import quad
    for j in range(flights):
        y=HIGH-(flights-1-j)*rise-site.y+.031
        a,b=depth*j/flights,depth*(j+1)/flights
        for k in range(segments):
            u=start+(end-start)*k/segments
            v=start+(end-start)*(k+1)/segments
            def p(s,d,offset=0.):
                x,z=edge(s,d)
                return x-site.x,y+offset,z-site.z
            def layer(d,e,h,i,tint):
                quad(p(u,d,h),p(u,e,i),p(v,e,i),p(v,d,h),tint,12)
            tint=(STONE,'d3c4af','dfd2bc','d7c7ad','d9cbbb')[(k*5+j*3+k)%5]
            layer(a,a+.061,.002,.002,CHALK)
            layer(a+.061,b+.0003,.002,0.,tint)
            layer(a,a,-.036,-.23,'b0a38f')
            layer(a,a,-.035,.002,'817669')
            if k:
                quad(p(u,a+.061,.004),p(u,b,.002),p(u+.012,b,.002),p(u+.012,a+.061,.004),REVEAL,12)

def _west(place,paint):
    from north_sites import Site
    from buildkit import box,quad,solid
    from geo import B,roads
    site=Site('yanxue-west','研学楼 · 西侧阶梯广场',109,Z0,place,paint)
    site.rec.update(category='research_court',rise_m=HIGH-LOW,treads=NSTEP,source='358853967 03:48, 05:38, 05:40; photos 08, 37')
    # This is the actual space between the three edges. No enclosing box.
    wing=B[WEST]
    open_space=Polygon([(83,320.6),(102,317.4),(130,325.3),(130,371.6),
                        (95.7,380.88),(85.2,379.6),(81,371),(80.7,326)]).difference(wing)
    paint(open_space,2)
    def edge(v,d):return toe(v)+d,Z0+v
    # An asphalt parking strip adjoins an always-open 7 m service road.
    paint(rect(61.8,323.2,85.93,371.2),2)
    paint(rect(60.3,323.2,61.8,367.15),17)
    paint(roads[142891308].buffer(3.5),2)
    paint(roads[142891311].intersection(rect(64,296,98,398)).buffer(3.5),2)
    # Pale floor above the turning circle, with a light, framed edge.
    park=_arc_panel(edge,-OUTER,OUTER,0,52).intersection(open_space)
    paint(park,15)
    paint(park.boundary.buffer(.213).intersection(park),3)
    for side in (-1,1):
        def q(u,v,d=0):return edge(side*u,v+d)
        # Three-dimensional steps are integral with the two side landings.
        _stairs(site,edge,side*CENTER,side*OUTER,NSTEP,RISE,RUN,14)
        # The outer drive runs under both rails. It stays open at the top.
        lane=Polygon([q(20.28,-.14),(116.44,Z0+side*14.37),
                      (116.44,Z0+side*19.81),(90.12,Z0+side*28.4)])
        paint(lane.intersection(open_space),17)
        cuts=[q(OUTER,0),q(OUTER,RUN),(116.4,Z0+side*14.37)]
        _stone_rail(site,cuts)
        # Narrow planted bank following the return wall.
        bank=Polygon([(96.2,Z0+side*27.61),(118.91,Z0+side*21.13),
                      (118.91,Z0+side*19.3),(95.7,Z0+side*25.62)])
        paint(bank,13)
        for j in range(24):
            frac=j/23.
            x,z=96.2+frac*22.4,Z0+side*(26.86-6.53*frac)
            if wing.distance(Point(x,z))>1:
                place('bush',x,z,.77+.066*sin(j),j*.48)
        for mark in (0,1):
            x,z=(92.91+2.18*mark,Z0+side*27.22)
            if wing.distance(Point(x,z))>3.2:
                site.bike_row(x,z-.94,3,0,True)
        # Ground lights at the ends of the rails, not street light poles.
        x,z=cuts[-1]
        box(*site.q(x,z,.36),.41,.73,.51,BAND,12)
        box(*site.q(x,z,.78),.34,.155,.40,'ffdea0',2)
    # One sloped island, illuminated sill at the head, three guarded edges.
    bed=_arc_panel(edge,-CENTER,CENTER,0,RUN)
    paint(bed,13)
    site.rec['center_bed']=list(bed.exterior.coords)
    for side in (-1,1):
        _stone_rail(site,[edge(side*CENTER,0),edge(side*CENTER,RUN)])
    _stone_rail(site,[edge(v,RUN) for v in np.linspace(-CENTER,CENTER,17)])
    for j in range(32):
        u=-CENTER+j*2*CENTER/32
        v=-CENTER+(j+1)*2*CENTER/32
        x,z=edge((u+v)/2,0)
        yaw=atan2(v-u,toe(v)-toe(u))
        box(*site.q(x,z,.121),.485,.311,.289,'ada490',12,yaw)
        if j%4==0:solid(*site.q(x,z,.2),1.94,.58,.29,yaw)
    # Draw a dense, slightly broken sod surface with low, closely spaced
    # rows inside the rail. Deliberately no guessed wording on the top panel.
    for i in range(14):
        for j in range(33):
            u,v=(j-16)*.411,.304+i*.479
            x,z=edge(u,v)
            tone=('607a2e','698737','658334','6b8133')[(i*3+j*7+i*j)%4]
            box(*site.q(x,z,.031),.55,.309+.043*sin(i+j),.45,tone,4)
    for j in range(4):
        for i in range(10):
            x,z=edge((j-1.5)*1.53+.026*cos(i),1.61+i*.414)
            place('bush',x,z,.476+.041*sin(i),i*.76)
    for j in (-1,1):
        box(*site.q(*edge(j*3.31,RUN-.061),.92),.428,1.36,.22,'d4cdb9',12)
    # Preserve the central aisle of the mapped vehicular link, even if
    # historic car counts differ between the day and night shots.
    for x,parked in [(64.55,{0,1,2,4,7,9,10,11,14}),
                     (69.86,{0,2,5,6,8,10,12,13})]:
        site.bays(x,326.55,15,0,parked,2.61)
        for j in range(15):
            s=1 if x<67 else -1
            box(*site.q(x+s*2.073,326.55+j*2.61,.052),.135,.108,1.282,'8e8a7c',12)
    site.report()

def _north(place,paint):
    from north_sites import Site
    from buildkit import box
    from geo import B,roads
    site=Site('yanxue-north','研学楼 · 北侧门前庭',NX,293,place,paint)
    site.rec.update(category='research_court',rise_m=NORTH_RISE,treads=NORTH_STEPS,source='358853967 03:50')
    region=Polygon([(106.3,282.61),(194.72,282.61),(192.14,299.5),(170.23,309.18),
                    (131.82,309.72),(107.91,303.74)]).difference(B[WEST])
    paint(region,17)
    def edge(v,d):return NX+v,north_edge(v)+d
    paint(_arc_panel(edge,-12.46,12.46,0,15.26).intersection(region),15)
    for side in (-1,1):
        _stairs(site,edge,side*2.14,side*12.44,NORTH_STEPS,NORTH_RISE,NORTH_RUN,10)
        _stone_rail(site,[edge(side*2.16,.0),edge(side*2.16,NORTH_RUN)],.9)
        _stone_rail(site,[edge(side*12.49,.0),edge(side*12.49,NORTH_RUN)],.9)
        small=Point(NX+side*23.73,297.55).buffer(6.84)
        paint(small,0)
        for k in range(3):
            place('tree',NX+side*(21.3+k*2.5),296.1+2.71*sin(k+side),.86+.093*cos(k),k)
        for k in range(17):
            a=2*pi*k/17
            place('bush',NX+side*23.73+5.54*cos(a),297.55+5.81*sin(a),.93,k*.88)
        site.bike_row(NX+side*12.29,294.31,5,-pi/2)
    smallbed=_arc_panel(edge,-2.15,2.15,.0,NORTH_RUN)
    paint(smallbed,13)
    _stone_rail(site,[edge(-2.16,NORTH_RUN),edge(2.16,NORTH_RUN)],.88)
    for j in range(10):
        for k in range(7):
            x,z=edge(-1.77+j*.394,.265+k*.466)
            box(*site.q(x,z,.045),.428,.249,.509,'618637',4)
    for x,occupied in [(138.72,{0,1,3}),(159.96,{0,1,2})]:
        site.bays(x,290.42,4,-pi/2,occupied,2.59)
    paint(roads[142891311].intersection(rect(106,273,194,283)).buffer(3.5),2)
    site.report()

def build(place,paint,path_between):
    _west(place,paint)
    _north(place,paint)

def _round_top(w,u,sill,cap,width,arch,q=.591):
    from buildkit import tri,quad
    pane=width/2
    w.grid(u-pane,u+pane,sill,cap,3,3,q=q)
    def p(k,h):
        a=pi*k/20
        return w.pt(u+(pane+h)*cos(a),cap+(arch+h)*sin(a),q+.04)
    for k in range(20):
        tri(w.pt(u,cap,q+.04),p(k,0),p(k+1,0),GLASS,1)
        quad(p(k,.0),p(k,.156),p(k+1,.156),p(k+1,0),PORCELAIN)
    for side in (-1,1):
        w.slab(u+side*(pane+.08),.5*(sill+cap),.15,cap-sill,.178,CHALK,q+.034)

def _porch(w,span,depth,apex,west):
    """The west porch has four freestanding round columns and clear central axis."""
    from buildkit import cyl,box,beam,quad,tri,solid
    u=w.length*.5
    def point(t,y,inset=0.):
        return w.pt(u+(span-inset)*sin(t),y,(depth-inset)*cos(t)+1.15)
    for j in range(52):
        a,b=pi*(j/52-.5),pi*((j+1)/52-.5)
        tri(w.pt(u,apex,.91),point(a,apex),point(b,apex),'c0b297',12)
        tri(w.pt(u,apex-1.08,.91),point(b,apex-1.08),point(a,apex-1.08),'c3b9ab')
        for bottom,top,offset,color in ((-1.08,-.95,-.079,PORCELAIN),(-.95,-.24,.0,'d5cbbf'),(-.24,-.17,-.061,BAND),(-.17,.04,-.12,PORCELAIN)):
            quad(point(a,apex+bottom,offset),point(b,apex+bottom,offset),
                 point(b,apex+top,offset),point(a,apex+top,offset),color)
    for t in ((-1.,-.342,.342,1.) if west else (-1.02,-.57,-.18,.18,.57,1.02)):
        height=apex-1.03
        shaft=point(t,height*.5,1.15)
        cy=shaft[1]
        for y0,y1,r,s,tint in [(-.16,.23,.92,.93,BAND),(.23,.41,.84,.78,CHALK),
                                 (.41,.53,.77,.68,PORCELAIN),(.53,height-.42,.65,.57,CHALK),
                                 (height-.42,height-.22,.64,.72,PORCELAIN),
                                 (height-.22,height,.81,.82,STONE)]:
            cyl(shaft[0],(y0+y1)*.5,shaft[2],r,y1-y0,tint,20,s)
        solid(*shaft,1.14,height,1.14,w.angle)
        solid(shaft[0],.23,shaft[2],1.51,.5,1.51,w.angle)
    for side in (-1,1):
        for j in range(2):
            pos=w.pt(u+side*(6+j*2.41),apex+.41,1.85)
            box(*pos,1.37,.84,.62,'aca69e',0,w.angle)
            face=w.pt(u+side*(6+j*2.41),apex+.415,2.166)
            box(*face,1.14,.624,.034,IRON,0,w.angle)
    for j in range(13):
        t=(j/12-.5)*2.66
        cyl(*point(t,apex-1.101,2.26),.144,.058,'f9deaf',10,kind=2)

def _glass_entry(w,h,west):
    from buildkit import cyl,beam,box
    span=13.64 if west else 11.71
    base=10.01 if west else 9.63
    body=w.length
    mid=body*.5
    # Hide the generic opaque window shader beneath a recessed wall section.
    w.slab(mid,h*.5-.89,body+.16,h+1.94,.563,CHALK,.252)
    for y,b,d,tint in [(base-.64,.27,.89,BAND),(base-.37,.337,1.,CHALK),
                       (h-5.01,.196,.8,REVEAL),(h-4.8,.242,1.16,PORCELAIN),
                       (h-.21,.51,1.03,CHALK),(h+.049,.168,1.22,PORCELAIN)]:
        w.slab(mid,y,body+.21,b,d,tint,.43)
    panel=span*.584
    for k in (-1,0,1):
        pos=mid+panel*k
        width=panel*.685
        w.slab(pos,base*.453,panel-.17,base*.96,.23,IRON,.59)
        w.grid(pos-panel*.46,pos+panel*.46,.16,base-.67,4,4,q=.747)
        w.slab(pos,base*.473,.13,base*.941,.199,CHALK,.872)
        w.slab(pos,3.77,panel,.158,.191,IRON,.835)
        for d in (-1.,1.):
            beam(w.pt(pos+d*.274,.97,.98),w.pt(pos+d*.274,1.83,.98),.033,'d8ccae',7)
        w.grid(pos-width*.5,pos+width*.5,base+.18,h-5.06,5,14,q=.56)
        for j in range(4):
            y=base+2.61+j*(h-5.05-base)/4
            w.grid(pos-width*.31,pos+width*.31,y-.405,y+.396,4,1,q=.624)
        if west:
            _round_top(w,pos,h-4.53,h-3.61,width*.84,1.67,.65)
        else:w.grid(pos-width*.5,pos+width*.5,h-4.47,h-1.44,4,2,q=.644)
    for k in (-1.5,-.5,.5,1.5):
        for offset in (-.604,.604):
            p=mid+k*panel+offset
            start,end=base+.093,h-5.
            height=end-start
            cyl(*w.pt(p,start+height*.5,.983),.537,height,CHALK,18,.487)
            for v in (start+.24,end-.29):
                cyl(*w.pt(p,v,.983),.61,.42,PORCELAIN,18)
    if west:
        for side in (-1,1):
            pos=mid+side*17.16
            _round_top(w,pos,.11,5.51,4.019,2.11,.75)
            for u in (-1.595,1.595):
                for j in range(4):
                    y=base+2.41+j*(h-5.05-base)/4
                    w.grid(pos+u-.76,pos+u+.76,y-1.354,y+1.354,2,2,q=.584)
                    w.slab(pos+u,y-1.38,1.81,.126,.366,PORCELAIN,.66)
            w.grid(pos-2.,pos+2.,h-4.63,h-1.61,4,1,q=.66)
    _porch(w,span,14.65 if west else 9.38,base,west)

def _return(w,h,bays):
    """The stair-court sides have a two-course plinth, four window tiers and arched attic."""
    from buildkit import box
    pitch=w.length/bays
    w.slab(w.length/2,h*.5-1.27,w.length+.075,h+2.59,.554,CHALK,.233)
    w.slab(w.length/2,3.34,w.length+.03,11.97,.43,'c9c2b7',.315)
    for y,high,wid,tone in ((.41,.39,.53,BAND),(9.29,.45,.69,PORCELAIN),
                            (9.67,.168,.47,STONE),(h-5.14,.149,.65,BAND),
                            (h-4.83,.305,.69,CHALK),(h,.36,.69,PORCELAIN)):
        w.slab(w.length*.5,y,w.length+.14,high,wid,tone,.494)
    for j in range(bays):
        u=(j+.5)*pitch
        for y in (2.49,6.89):
            w.grid(u-.701,u+.701,y-1.11,y+1.11,2,2,q=.591)
        for k in range(4):
            y=12.18+k*4.63
            w.grid(u-.799,u+.799,y-1.344,y+1.344,2,2,q=.573)
            w.slab(u,y-1.417,1.91,.137,.42,CHALK,.627)
            if (k*5+j*7)%11==3:
                w.slab(u+.71,y-1.89,1.,.672,.411,'d0cec3',.791)
                w.face(u+.71,y-1.90,.809,.44,IRON,1.003)
        if j:
            w.slab(u-pitch/2,19.2,.446,18.54,.37,PORCELAIN,.664)
        _round_top(w,u,h-4.61,h-2.53,1.71,1.102,.553)

def fronts(o,p,x,z,h):
    """Attach the frontages to the building itself so demolition / transforms work."""
    from facades import Wall
    original=pts(WEST)
    def wall(a,b):return Wall(original[a],original[b],x,z)
    _glass_entry(wall(6,5),h,True)
    _glass_entry(wall(44,43),h,False)
    for a,b,n in [(5,4,5),(4,3,7),(7,6,11),(48,47,7),(40,39,7)]:
        _return(wall(a,b),h,n)
    o.update(fidelity='OSM + flight resection',entry_zones=[
        dict(pos=[WX,Z0],normal=[-1,0]),dict(pos=[NX,NZ],normal=[0,-1])])
