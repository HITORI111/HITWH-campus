"""Exterior work at the three B06 entrances and B07 forecourt.

Call after yanxue.build. It continues to own the existing west and
north approaches, road masks, parking and stair graphics.
"""
from math import sin,cos,pi,atan2,hypot
import numpy as np
from shapely.geometry import Point,LineString,Polygon,box as rect
from shapely.ops import unary_union
from architecture import B,ground,box,quad,solid,cyl
from north_sites import Site
from yanxue import STONE,CHALK,REVEAL,BAND,HIGH
import research_plan as rp

def _pavers(ways,paint):
    roads=unary_union([line.buffer(.5*w+.097)for w,line in ways if w>=6.])
    walls=unary_union([B[rp.WEST],B[rp.EAST]])
    def patch(p,mat):
        assert p.is_valid
        p=p.difference(roads).difference(walls)
        if p.area>.001:paint(p,mat)
    return patch

def _steps(site):
    # Architectural treads over the smooth terrain profile, just as on
    # the north and west sides. No sawtooth collision beneath the player.
    count=52
    h=rp.HALF
    base=HIGH-site.y
    for k in range(count):
        u=-h+2.*h*k/count
        v=-h+2.*h*(k+1)/count
        if abs((u+v)*.5)<rp.DIVIDER:continue
        for j in range(rp.STAIRS):
            floor=base+(j+1)*rp.STEP+.036
            a,b=j*rp.DEPTH/rp.STAIRS,(j+1)*rp.DEPTH/rp.STAIRS
            def pt(x,d,y=.0):
                px,pz=rp.to_south(x,d)
                return (px-site.x,floor+y,pz-site.z)
            def slab(u1,u2,v1,v2,y1,y2,t):
                quad(pt(u1,v1,y1),pt(u2,v1,y1),pt(u2,v2,y2),pt(u1,v2,y2),t,12)
            tone=(STONE,'d3c4af','dfd2bc','d7c7ad','d9cbbb')[(k+3*j)%5]
            slab(u,v,a,a+.057,.0,.0,CHALK)
            slab(u,v,a+.057,b+.002,.0,-.002,tone)
            slab(u,v,a,a,-.182,-.039,BAND)
            slab(u,v,a,a,-.039,.0,REVEAL)
            if not k%3:slab(u,u+.015,a+.057,b,.005,.002,REVEAL)
        if k%4==0:
            slab(u,u+.017,b,b+1.096,-.005,-.006,BAND)
    for s in (-1.,1.):
        u=s*(rp.HALF+.172)
        for j in range(rp.STAIRS):
            x,z=rp.to_south(u,(j+.5)*rp.DEPTH/rp.STAIRS)
            y=base+(j+1)*rp.STEP+.017
            box(x-site.x,y,z-site.z,.379,.441,.438,STONE,12,atan2(rp.S,rp.C))
            box(x-site.x,y+.242,z-site.z,.413,.071,.449,CHALK,12,atan2(rp.S,rp.C))
            solid(x-site.x,y,z-site.z,.39,.576,.437,atan2(rp.S,rp.C))

def _shrubs(site,patch,a,b,width,h,index):
    from parterres import _surfaces
    line=LineString([a,b])
    patch(line.buffer(width*.5+.087),0)
    _surfaces(line,width,h,site.rec['pos'],lambda p:np.full(len(p),width*.54+.093),index)
    x,z=(a[0]+b[0])*.5,(a[1]+b[1])*.5
    solid(*site.q(x,z,h*.437),line.length,h*.918,width*.927,atan2(b[1]-a[1],b[0]-a[0]))

def _south(patch,place,paint):
    site=Site('yanxue-south','研学楼 · 南侧弧廊与扇形台阶',rp.SX,399.5,place,paint)
    site.rec.update(category='research_court',rise_m=rp.STAIRS*rp.STEP,treads=rp.STAIRS,
        source='358853967 343.8, 348.5, 349.82; admissions 007.5; rise estimated')
    # Keep footway clearance between the lowest step and the inner ring road.
    patch(Polygon([(129.7,387.),(135.975,385.8),(169.786,386.02),(174.11,392.68),
                   (172.138,399.583),(165.021,402.881),(163.451,405.127),
                   (138.541,405.121),(137.598,403.075),(129.607,398.321)]),17)
    u=np.linspace(-rp.HALF-.533,rp.HALF+.533,50)
    flap=Polygon([rp.to_south(k,-.767) for k in u]+[rp.to_south(k,15.181) for k in u[::-1]])
    patch(flap,15)
    _steps(site)
    # Night frame 343.8 shows two stair runs and rails around the short
    # central divider. Its contents are indistinct. Keep a low planted bed
    # and no sign. Keep the pedestrian strip between the cars and steps.
    from yanxue import _stone_rail
    half=rp.DIVIDER
    plate=Polygon([rp.to_south(u,v)for u,v in [(-half,0.),(half,0.),(half,rp.DEPTH),(-half,rp.DEPTH)]])
    patch(plate,13)
    site.rec['divider']=list(plate.exterior.coords)[:-1]
    for s in (-1,1):
        _stone_rail(site,[rp.to_south(s*half,.0),rp.to_south(s*half,rp.DEPTH)],.888)
    _stone_rail(site,[rp.to_south(-half,rp.DEPTH),rp.to_south(half,rp.DEPTH)],.888)
    for v in range(8):
        for u in range(6):
            x,z=rp.to_south((u-2.5)*.475,.255+v*.459)
            box(*site.q(x,z,.048),.54,.276+.036*sin(2.*u+v),.566,'618637',4)
    # Three car noses on the west side, then a pair of cars parallel to
    # the side wall. No implied official stall count or traffic rule.
    patch(Polygon([(129.71,397.912),(134.015,397.721),(139.27,399.221),
                   (139.291,404.451),(129.941,403.891)]),14)
    site.bays(131.617,400.964,3,-pi*.5+.138,{0,1,2},2.626)
    patch(Polygon([(168.054,396.46),(180.91,396.864),(181.233,399.634),
                   (173.266,400.163),(168.121,399.773)]),14)
    for name,x,z,a in [('porcelain',171.304,398.084,-.059),('steel',177.752,398.36,.074)]:
        place('northcar_'+name,x,z,1.,a)
        solid(*site.q(x,z,.729),4.41,1.53,1.876,a)
        site.cars+=1
    # A frame of mature trees, preserving the actual approach to the doors.
    for j,points in enumerate([((109.15,398.32),(128.113,393.616)),
                               ((174.188,393.287),(194.566,399.922))]):
        _shrubs(site,patch,*points,1.263,.874,j)
    for j,(x,z)in enumerate([(115.372,402.15),(122.414,399.183),(127.425,400.515),
                              (178.387,400.49),(185.297,399.759),(190.486,402.284)]):
        patch(Point(x,z).buffer(1.239),0)
        place('pine' if j%3 else 'tree',x,z,1.044+.085*sin(j*1.41),j*.89)
    site.report()

def _courts(patch,place,paint):
    # In 228.58 and 338.50 two short service bays are visible inside the
    # upper west court. Keep both diagonal lanes to the centre clear.
    site=Site('yanxue-returns','研学楼 · 门廊侧带与绿化',128.51,339.12,place,paint)
    site.rec.update(category='research_court',source='228.58, 230, 338.5 s')
    for x,z,a in [(121.44,330.873,1.88),(121.718,365.318,-1.93)]:
        place('northcar_porcelain',x,z,1.,a)
        solid(*site.q(x,z,.729),4.41,1.53,1.876,a)
        site.cars+=1
    # Preserve a continuous paved connection to the northern side of
    # the west court. Do not paint onto the curved vehicular link.
    patch(Polygon([(83.34,313.01),(87.79,304.834),(97.316,296.26),
                   (106.11,291.288),(111.116,291.245),(109.61,299.172),
                   (96.71,313.628),(93.232,317.593),(83.3,321.72)]),17)
    patch(Polygon([(98.73,294.633),(100.98,286.548),(110.494,282.729),
                   (126.611,282.315),(125.774,297.432),(111.04,300.782)]),17)
    # Round the lawn back to the ends of the northern facade and retain
    # only planting outside the measured toe and the lower parked strip.
    for j,coords in enumerate([((114.63,299.626),(129.644,302.963)),
                               ((177.78,303.774),(191.621,299.262)),
                               ((194.26,298.258),(205.244,293.94))]):
        _shrubs(site,patch,*coords,1.176,.818,j+1)
    for j,(x,z)in enumerate([(118.61,294.21),(185.981,293.661),(195.644,291.623),
                            (199.393,286.663),(207.031,287.518),(215.179,285.083)]):
        patch(Point(x,z).buffer(1.24),0)
        place('tree',x,z,.967+.067*sin(j),j*1.524)
    site.report()

def _back(patch,place,paint):
    # The small east forecourt is not part of the larger west staircase.
    # The access from Keyuan Ring Road and the exact bay counts are
    # estimates. Leave both ends of the facade and its centre accessible.
    site=Site('research-apron','研究院 · 侧院与科苑环路停车带',261.423,348.172,place,paint)
    site.rec.update(category='research_court',source='aerials 02, 03, 12 + layout guide; doors and parking provisional')
    patch(Polygon([(253.363,299.186),(266.188,298.73),(273.237,304.112),
                   (274.373,323.821),(275.533,341.912),(279.147,345.163),
                   (279.191,353.753),(275.845,357.193),(275.957,392.092),
                   (269.246,397.322),(254.907,397.355),(248.62,346.286)]),14)
    # A walk runs along the curve; the arrival pad is inset from the lane.
    side=LineString([*rp.OUT_N,*rp.BACK[1:],*rp.OUT_S[1:]])
    patch(side.buffer(3.179,join_style=2),17)
    patch(Polygon([(257.161,338.043),(264.45,337.838),(268.392,343.94),
                   (268.273,353.55),(264.448,359.47),(257.139,359.301)]),15)
    patch(rect(257.121,345.916,266.414,351.504),11)
    for i,poly in enumerate((rp.OUT_N,rp.OUT_S)):
        curb=LineString(poly)
        count=10
        pitch=2.779
        for j in range(count):
            t=(curb.length-pitch*(count-1))*.477+j*pitch
            a,b=curb.interpolate(t-.5),curb.interpolate(t+.5)
            qt=curb.interpolate(t)
            yaw=atan2(a.x-b.x,b.y-a.y)
            x,z=qt.x+6.07*cos(yaw),qt.y+6.07*sin(yaw)
            occupied=(j*3+i*2)%7 in (0,1,2,5)
            site.bays(x,z,1,yaw,{0} if occupied else set(),2.657)
            # Small wheel stops face the planted section, not the entry.
            site.part(x-1.883*cos(yaw),z-1.883*sin(yaw),.076,.187,.127,1.386,'8e8a7c',yaw)
    for j,(x,z)in enumerate([(261.833,303.421),(258.758,335.194),(259.326,362.342),
                              (261.884,393.48),(272.294,300.49),(272.59,396.456)]):
        patch(Point(x,z).buffer(1.211),0)
        site.tree(x,z,.776+.071*cos(j),False)
    for j,(x,z)in enumerate([(250.55,294.492),(241.341,295.351),(236.174,294.556),
                             (237.845,401.54),(254.018,402.194)]):
        patch(Point(x,z).buffer(1.321),0)
        place('bush',x,z,1.173+.186*sin(j),.812*j)
    # Two landscaped slots flank the low link. No direct shortcut through
    # its walls; entry paths approach from the outer loop on either side.
    for path in [
            [(226.522,281.02),(226.98,294.318),(226.934,311.224),(224.173,319.846),
             (216.381,325.094),(206.343,328.434),(199.21,330.187),(196.267,336.274),(195.576,342.916)],
            [(227.35,405.472),(227.618,391.78),(226.983,379.863),(221.842,372.09),
             (213.736,369.379),(205.953,367.313),(198.036,364.582),(194.84,360.216),(194.619,353.147)]]:
        patch(LineString(path).buffer(1.569,join_style=1),17)
    for j,(x,z)in enumerate([(191.27,338.36),(201.36,333.353),(211.48,322.492),
                             (218.11,321.123),(217.55,374.38),(201.73,362.063)]):
        # Offset the planting from the path axis and avoid clipping either wing.
        if min(B[rp.EAST].distance(Point(x,z)),B[rp.WEST].distance(Point(x,z)))>2.7:
            place('tree',x,z,.844+.117*sin(j*1.71),.546*j)
    site.rec['source_confidence']='provisional east forecourt, east end not seen at walking height'
    site.report()

def grounds(ways,paint,place):
    patch=_pavers(ways,paint)
    _south(patch,place,paint)
    _courts(patch,place,paint)
    _back(patch,place,paint)

def prune(instances):
    def blocked(x,z):
        return ((132.6<x<171.51 and 386.<z<405.3)
            or (139.31<x<166.27 and 296.<z<310.)
            or (248.<x<277.45 and 304.83<z<392.05
                and not (x<260.03 and (334.49<z<336. or 361.75<z<363.)))
            or (83.12<x<125.93 and 329.36<z<368.36))
    # The north planting beds stay on both flanks of the stairs, with
    # reduced crown height at the inside edge where it meets the steps.
    for p in instances.get('tree',()):
        x,z=p[0],p[2]
        if 126.<x<133. and 292.<z<301.:
            p[3]=min(p[3],.844-(x-126.)*.036)
        elif 173.6<x<181. and 292.<z<301.:
            p[3]=min(p[3],.656+(x-173.6)*.035)
    for name in ('tree','willow','blossom','goldleaf','pine','bush','lamp','avenue_light','bench'):
        if name in instances:
            if name in ('tree','willow','blossom','goldleaf','pine','bush'):
                instances[name]=[p for p in instances[name] if not (
                    130.32<p[0]<139.28 and 397.71<p[2]<404.81 or
                    168.03<p[0]<180.98 and 396.32<p[2]<399.98)]
            if name=='bush':
                # Preserve the existing stepped western green island and
                # the small groundcover group at the north gate.
                instances[name]=[v for v in instances[name] if not (blocked(v[0],v[2])
                    and (132.<v[0]<172. and v[2]>388 or v[0]>251.))]
            else:
                instances[name]=[v for v in instances[name] if not blocked(v[0],v[2])]
