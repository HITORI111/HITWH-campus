"""Dorm 6 and dorm 7. World axes are horizontal X, Z in campus metres.

Do not import buildkit at module level. The terrain generator calls
shape_terrain before its geometry functions are available.
"""
from math import sin, cos, pi, atan2, hypot
import numpy as np
from shapely.geometry import Point, Polygon, LineString, box as rect
from shapely.geometry.polygon import orient
from shapely.ops import unary_union

SIX=174336462
SEVEN=636443696
# Centre of the long northern wall after local projection, OSM 174336462.
CX,CZ=-199.6128019313034,-330.38788170787484
ANG=.29320823049368143
C,S=cos(ANG),sin(ANG)
COVER=4.56
DEPTH=14.59
MID=DEPTH*.5
NECK=4.36
HALF=2.46
ROOM=3.19
GAP=2.08
PIT=9.26
SIX_THRESHOLD=17.76
ICE='ede9df'
SLATE='495760'
TEAL='315264'
FRAME='6c797d'
SHADE='9ea4a3'
MASON='b6ada0'
TERRACOTTA='874b3f'


def plan(u,v):
    """U goes east along dorm 6, V through the glazed lobby from the road to the yard."""
    return CX+C*u-S*v,CZ+S*u+C*v


def footprint(a,b,c,d):
    return Polygon([plan(u,v) for u,v in [(a,b),(c,b),(c,d),(a,d)]])


def shape_terrain(h,x,z):
    """Flat thresholds, a smooth cut into the existing west slope, no level jump.

    In-place on the bake's actual height array. Works on meshgrids and
    broadcastable vectors. Keep the through road clear of the terrain edits.
    """
    X,Z=np.broadcast_arrays(x,z)
    def ease(t):
        p=np.clip(t,0.,1.)
        return p*p*(3.-2.*p)
    # The bridge and the planted side court share one shallow graded pad.
    sel=(X>-303)&(X<-113)&(Z>-371)&(Z<-249)
    dx=X[sel]-CX
    dz=Z[sel]-CZ
    u,v=C*dx+S*dz,-S*dx+C*dz
    q=np.maximum(np.abs(u)-62,np.maximum(-v-6,v-18))
    q=np.minimum(q,np.maximum(np.abs(u)-27,np.maximum(12-v,v-39)))
    blend=(1-ease(q/12))*ease((v+13)/6)
    # A gentle longitudinal grade, level where the arch meets the paving.
    pad=SIX_THRESHOLD + np.sign(u)*np.maximum(np.abs(u)-5,0.)*.021
    h[sel]+=blend*(pad-h[sel])
    return h


def building_six(poly):
    """The upper storeys form one closed shell. Only the two lateral piers
    and wings extend to ground level. Never add a full-footprint ground hull.
    """
    from buildkit import node, ground, tri, quad, triangle, solid, box, beam
    import entries,roofs
    x,z=poly.centroid.coords[0]
    ref=ground(x,z)
    p=orient(poly.simplify(.35),1)
    o=node(SIX,'六公寓',x,z)
    soffit=SIX_THRESHOLD+COVER-ref
    h=soffit+5*3.14
    portal=unary_union([footprint(-HALF,-.74,HALF,16.11),
                        footprint(-ROOM,NECK,ROOM,DEPTH-NECK)])
    o.update(evidence='OSM 174336462 + user correction, dimensions estimated',
             levels=6,height_source='estimate',fidelity='glazed through lobby',
             base_y=soffit,cap_y=h,passage=list(portal.exterior.coords)[:-1])
    def layer(q,lo,hi,levels,base):
        caps=roofs.faces(q)
        for face in caps:tri(*[(u-x,hi,v-z) for u,v in reversed(face)],'938d83')
        for face in caps:tri(*[(u-x,lo,v-z) for u,v in face],'d4cbbc')
        for edge,((a,b),(e,f)) in enumerate(zip(q.exterior.coords,list(q.exterior.coords)[1:])):
            l=hypot(e-a,f-b)
            cells=max(1,round(l/3.27))
            c0='c7bdae' if base else 'eaddc4'
            # The courtyard uses a real framed wall above the through path.
            k=0 if base or l<3.1 else (17 if edge in (0,10) else 6)
            v0=(e-x,lo,f-z);v1=(a-x,lo,b-z)
            v2=(a-x,hi,b-z);v3=(e-x,hi,f-z)
            triangle(v0,v1,v2,c0,k,(0,0),(cells,0),(cells,levels))
            triangle(v0,v2,v3,c0,k,(0,0),(cells,levels),(0,levels))
        return [[(u-x,v-z) for u,v in face] for face in caps]
    o['roof_triangles']=layer(p,soffit,h,5,False)
    o['shell_count']=len(o['verts'])
    wings=p.difference(portal)
    assert wings.geom_type=='MultiPolygon' and len(wings.geoms)==2
    low=min(ground(*q) for q in p.exterior.coords)-ref-2.8
    o['ground_sections']=[]
    o['ground_base']=low
    for part in wings.geoms:
        piece=orient(part,1)
        o['ground_sections'].append(layer(piece,low,soffit,1,True))
        for (a,b),(e,f) in zip(piece.exterior.coords,list(piece.exterior.coords)[1:]):
            l=hypot(e-a,f-b)
            ang=atan2(f-b,e-a)
            u,v=(a+e)*.5-x,(b+f)*.5-z
            solid(u,.5*(low+soffit),v,l+.025,soffit-low,.31,ang)
            box(u,-.49,v,l,.98,.47,'866b5a',0,ang)
            if l<18:continue
            # Ground-floor window bands stop at the portal's reveals.
            n=max(1,round(l/3.27))
            for k in range(n):
                frac=(k+.5)/n
                xx=a+(e-a)*frac;zz=b+(f-b)*frac
                if abs((xx-CX)*C+(zz-CZ)*S)<5.59:continue
                y0=ground(xx,zz)-ref+1.86
                ux=xx-x+.127*sin(ang);vz=zz-z-.127*cos(ang)
                box(ux,y0,vz,1.82,1.86,.232,TEAL,1,ang)
                box(ux,y0-.96,vz,2.15,.166,.459,ICE,0,ang)
                box(ux+.116*sin(ang),y0+.4,vz-.116*cos(ang),1.83,.074,.074,FRAME,0,ang)
    for (a,b),(e,f) in zip(p.exterior.coords,list(p.exterior.coords)[1:]):
        l=hypot(e-a,f-b)
        u,v=(a+e)*.5-x,(b+f)*.5-z
        ang=atan2(f-b,e-a)
        for y0,hh,w0,clr in [(h+.29,.68,.42,ICE),(h+.67,.1,.57,SHADE),
                             (h-.23,.31,.76,ICE),(soffit+.08,.35,.67,ICE)]:
            box(u,y0,v,l+.12,hh,w0,clr,0,ang)
        if l<=35:continue
        n=round(l/3.27)
        for j in range(n):
            xx=a+(e-a)*(j+.5)/n-x
            zz=b+(f-b)*(j+.5)/n-z
            for k in range(5):
                y0=soffit+(k+.135)*3.14
                box(xx,y0,zz,l/n*.715,.127,.654,'d3cdbf',0,ang)
            if j%5==2:
                xx=a+(e-a)*(j+1)/n-x
                zz=b+(f-b)*(j+1)/n-z
                box(xx,h-7.82,zz,.37,15.7,.68,ICE,0,ang)
    def loc(u,y,v):
        xx,zz=plan(u,v)
        return xx-x,SIX_THRESHOLD+y-ref,zz-z
    _lobby(o,loc)
    # The municipal plan shows the rounded junction at the west return.
    # Keep the narrow wrapped face above the entrance and clear of the road.
    wx,wz=plan(-66.08,8.64)
    from buildkit import cyl
    offset=ground(wx,wz)-ref
    hh=h-offset
    cyl(wx-x,offset+hh*.5-.6,wz-z,8.71,hh+1.2,'eee1ce',40)
    solid(wx-x,offset+hh*.5-.55,wz-z,12.26,hh+1.1,12.26,ANG)
    for k in range(6):
        yc=offset+hh*(k+.46)/6
        for j in range(14):
            angle=ANG+2.75+j*.174
            ax,az=cos(angle),sin(angle)
            box(wx-x+8.719*ax,yc,wz-z+8.719*az,.18,hh/6*.56,1.13,TEAL,1,angle)
            box(wx-x+8.83*ax,yc+.33,wz-z+8.83*az,.067,.066,1.19,FRAME,rot=angle)
        cyl(wx-x,offset+hh*(k+1)/6,wz-z,8.96,.28,ICE,40)
    cyl(wx-x,h+.28,wz-z,8.8,.39,'988c7c',40)
    entries.decorate(o,SIX,p,x,z,h,6)
    return o


def _lobby(o,loc):
    """Local, metre-scale fit. Through access and glass are documented.
    The interior finishes, clearances and sliding action are provisional.
    Moving glass is instantiated by Godot in the building's local frame.
    """
    from buildkit import box,solid,sign
    dark='334650'
    trim='d6d2c6'
    def part(u,y,v,w,h,d,tone,k=12,block=False):
        pos=loc(u,y,v)
        box(*pos,w,h,d,tone,k,ANG)
        if block:solid(*pos,w,h,d,ANG)
    # A continuous ceiling across a narrower entrance and a square lobby.
    part(0,3.97,MID,6.37,1.32,DEPTH,'dedbd0',17,True)
    for side in (-1,1):
        for a,b,t in ((0.,NECK,HALF),(NECK,DEPTH-NECK,ROOM),(DEPTH-NECK,DEPTH,HALF)):
            v=(a+b)*.5
            part(side*(t-.16),1.665,v,.087,3.33,b-a,'e2dbcd',17)
            part(side*(t-.223),.159,v,.062,.326,b-a,'797469')
            part(side*(t-.22),.99,v,.052,.075,b-a,'b7a992')
            part(side*(t-.216),3.191,v,.105,.152,b-a,'f0eee6')
            # Vertical joints on the lower stone facing.
            n=round((b-a)/.84)
            for k in range(n):
                part(side*(t-.207),.626,a+(k+.5)*(b-a)/n,.035,.62,(b-a)/n-.014,'c6b9a5',17)
        # The lobby is wider than the two doorways. A deep interior reveal
        # and glazed screen distinguish it without guessing internal rooms.
        for i in range(4):
            v=MID+(i-1.5)*1.048
            part(side*(ROOM-.241),1.819,v,.075,1.604,1.03,dark)
            part(side*(ROOM-.286),1.82,v,.036,1.483,.954,'43606a',16)
            part(side*(ROOM-.316),2.195,v,.038,.054,1.029,FRAME)
        part(side*(ROOM-.322),1.026,MID,.209,.073,4.351,ICE)
        part(side*(ROOM-.33),2.701,MID,.267,.127,4.513,trim)
        for v in (NECK,DEPTH-NECK):
            part(side*(HALF-.157),1.65,v,.198,3.352,.417,'b6aa95',17)
    for v in (1.683,3.564,5.43,MID,DEPTH-5.43,DEPTH-3.564,DEPTH-1.683):
        for s in (-1,1):
            part(s*1.13,3.275,v,.684,.071,.292,'958e7f')
            part(s*1.13,3.229,v,.61,.024,.218,'ffedcc',2)
    # Fixed sidelights, narrower through opening and a glazed transom.
    # Back plates are on the *outside* of the moving leaf track.
    doors=[]
    for outward in (-1,1):
        edge=0. if outward<0 else DEPTH
        v=edge-outward*.83
        doors.append(list(loc(0.,0.,v)))
        part(0,3.862,edge,6.816,1.019,1.536,'d5caba',17)
        part(0,4.218,edge+.929*outward,7.96,.237,1.371,ICE,17)
        part(0,4.036,edge+.937*outward,7.572,.143,1.236,'9b9b94')
        part(0,3.72,edge+outward*.799,3.452,.614,.149,'324c55')
        sign('六 公 寓',*loc(0,3.716,edge+outward*.887),.367,'fff3d4',ANG if outward>0 else ANG+pi)
        for side in (-1,1):
            # Recess the glazing between two shallow masonry returns.
            part(side*3.211,1.635,edge,1.804,3.485,.482,'c5bcae',17,True)
            part(side*3.211,.211,edge,1.848,.458,.584,'807b73')
            part(side*2.441,1.919,edge,.286,3.833,.893,ICE,17)
            for j in range(5):
                part(side*3.205,.731+j*.554,edge+outward*.245,1.218,.013,.027,'9e9486')
            for u in (1.082,2.117):
                part(side*u,1.662,v+.139*outward,.085,3.327,.131,dark)
            # Fixed pane and a threshold guard extending into the wall.
            start=GAP*.5+.045
            end=HALF-.163
            part(side*(start+end)*.5,1.182,v+.133*outward,end-start,2.36,.053,'365263',16,True)
            part(side*1.626,1.132,v+.14*outward,1.067,.073,.086,'d4dacb')
            part(side*1.628,.071,v+.14*outward,1.102,.142,.093,FRAME)
        part(0,2.443,v,4.372,.152,.328,dark,12,True)
        part(0,2.562,v,4.381,.084,.313,trim)
        for j in (-1.5,-.5,.5,1.5):
            part(j*1.078,2.938,v+.05*outward,1.071,.677,.087,'395964',37)
            part(j*1.078-.526,2.938,v+.05*outward,.062,.711,.107,dark)
        part(0,3.297,v,4.412,.085,.243,dark)
    o['vestibule']=dict(doors=doors,yaw=ANG,opening=GAP,height=2.351,
                         basis='glass doors and through lobby confirmed; subdivision and action inferred')


def _six(place,paint,path):
    from north_sites import Site
    from buildkit import solid,beam,box
    site=Site('six-court','六公寓 · 自行车与内院',CX,CZ,place,paint)
    site.rec['category']='dormitory'
    # Paving transitions onto the axis between the station and the courtyard.
    paint(footprint(-64,-7.8,63.5,.2),15)
    paint(footprint(-57,14.6,57,19.35),17)
    paint(footprint(-4.11,-8.58,4.11,18.16),15)
    for side in (-1,1):
        for a,b in ((-7.55,.1),(14.5,17.38)):
            path([plan(side*3.32,a),plan(side*3.32,b)],.31,17)
    paint(footprint(-2.267,.73,2.267,13.86),11)
    paint(footprint(-2.988,4.46,2.988,10.13),11)
    for a in (1.017,12.27):
        paint(footprint(-1.415,a,1.415,a+1.302),16)
    # Keep a broad approach to the single documented passage free.
    for j,u in enumerate((-39,-24,-13,13,24,39)):
        group=7 if j not in [0,5] else 9
        first=u-.903*(group-1)/2
        x,z=plan(first,-4.96)
        site.bike_row(x,z,group,ANG-pi*.5,electric=False)
        paint(footprint(first-.48,-6.24,first+(group-1)*.903+.48,-3.68),17)
        for k in range(group+1):
            d=first-.453+k*.903
            site.outline(LineString([plan(d,-6.24),plan(d,-3.78)]),.088)
        for k in range(0,group+1,2):
            a,b=plan(first-.41+k*.903,-3.81),plan(first+.46+k*.903,-3.81)
            for pt in (a,b):
                beam(site.q(*pt),site.q(*pt,.69),.044,FRAME,6)
            beam(site.q(*a,.69),site.q(*b,.69),.044,FRAME,6)
        x,z=plan(u,-3.81)
        solid(*site.q(x,z,.33),group*.903,.7,.103,ANG)
        if abs(u)>30:site.lamp(*plan(u+(.903*group*.5+1)*(1 if u<0 else -1),-5.42))
    # A paved court extending to the Xueyuan Road approach. No furnishings
    # in the actual line of passage, which also stays usable in reverse.
    paint(footprint(-23.45,16.5,23.45,39.28),16)
    paint(footprint(-21.78,17.84,21.78,37.68),15)
    paint(footprint(-19.6,20.06,19.6,35.47),17)
    for u in [-19.82,-13.21,-6.6,0,6.6,13.21,19.82]:
        path([plan(u,19.39),plan(u,36.08)],.275,15)
    for v in [20,25.18,30.35,35.52]:
        path([plan(-20.19,v),plan(20.19,v)],.275,15)
    for u in (-1,1):
        path([plan(u*3.37,17.04),plan(u*3.37,38.38)],.42,16)
    # One flush opening at the end of 学苑路, with square cheeks and
    # a single transition strip perpendicular to the approaching roadway.
    from geo import roads
    lane=roads[657768328]
    b,a=list(lane.coords)[-2:]
    d=hypot(b[0]-a[0],b[1]-a[1])
    e,g=(b[0]-a[0])/d,(b[1]-a[1])/d
    def strip(lo,hi,r):
        return Polygon([(a[0]+e*t-g*w,a[1]+g*t+e*w)
                        for t,w in [(lo,-r),(hi,-r),(hi,r),(lo,r)]])
    paint(strip(-1.5,12.,3.52),2)
    paint(strip(-1.5,1.,3.56),15)
    paint(strip(.81,1.15,3.55),9)
    # Keep the narrow line of the bike-lane apron out of the asphalt on
    # the road side. The setback follows the varying distance to 远遥路.
    road=roads[116521891]
    paint(road.buffer(3.5).intersection(footprint(-68,-19,66,-6.41)),2)
    for u in (-1,1):
        for v in (21.66,27.93,33.97):
            site.tree(*plan(u*20.22,v),size=.934)
            x,z=plan(u*18.45,v)
            place('bench',x,z,.916,ANG+u*pi/2)
            solid(*site.q(x,z,.43),1.91,.88,.581,ANG+u*pi/2)
        for v in (19.33,36.51):
            # The west foot of the last pair used to touch the approach lane.
            offset=11.75 if u<0 and v==36.51 else 14.92
            site.lamp(*plan(u*offset,v))
        # Low masonry walls with planting, on the outer margins only.
        for v in [24.66,31.03]:
            x,z=plan(u*20.27,v)
            site.part(x,z,.174,1.41,.504,3.73,MASON,ANG,True)
            site.part(x,z,.472,1.51,.095,3.84,ICE,ANG)
            for k in (-1,0,1):
                place('bush',*plan(u*20.27,v+k*1.17),1.05,.42*k)
        for d in [27.41,34.58,41.74,49.02]:
            site.tree(*plan(u*d,19.97),size=.769,pit=False)
    site.report()
    site.rec['plaza']=[list(q) for q in footprint(-23.45,16.5,23.45,39.28).exterior.coords[:-1]]


def build(place,paint,path_between):
    import seven
    _six(place,paint,path_between)
    seven.build(place,paint,path_between)


def verify():
    import blocks,entries
    from buildkit import B,nodes,ground,roads
    from shapely.affinity import rotate
    for k in (SIX,SEVEN):
        blocks.building(k,B[k])
    six,seven=nodes[-2:]
    items=[]
    def paint(p,k):
        assert p.is_valid and not p.is_empty
    def path(c,w,k):paint(LineString(c).buffer(w/2),k)
    build(lambda *args:items.append(args),paint,path)
    tests=nodes[-4:]
    obstacles=[]
    for obj in tests:
        v=np.array(obj['verts'])
        assert np.isfinite(v).all()
        x,y,z=obj['pos']
        for u,hh,f,width,height,d,angle in obj['solids']:
            p=rotate(rect(u+x-width/2,f+z-d/2,u+x+width/2,f+z+d/2),angle,use_radians=True)
            obstacles.append((obj['id'],p,hh+y-height/2,hh+y+height/2))
    for typ,x,z,*_ in items:
        assert all(not p.buffer(.42).contains(Point(x,z)) for p in B.values()),(typ,x,z)
    for i,rec in [(SIX,six),(SEVEN,seven)]:
        for slot,en in enumerate(rec['entrances']):
            x,z=en['pos'];a,b=en['normal']
            p=Point(x+13*a,z+13*b)
            close=[]
            for ident,shape,lo,hi in obstacles:
                if p.distance(shape)<.43:close.append((ident,shape.distance(p)))
            print(i,slot,tuple(round(v,3) for v in p.coords[0]),'view intrusion',close)
            assert not close
            if i==SEVEN:
                assert a>.87 and len(rec["entrances"])==1
                y=[ground(x+a*t,z+b*t) for t in np.arange(3.,26,.2)]
                print('drop',round(max(y)-min(y),2),'max grade',round(max(abs(np.diff(y)))/.2,3))
                assert max(y)-min(y)>2.22
                assert max(abs(np.diff(y)))/.2<.6
                route=LineString([(x+a*t,z+b*t) for t in [4.,(-327.5-x)/a]])
                for ident,shape,lo,hi in obstacles:
                    assert shape.distance(route)>.39,(ident,shape.centroid.wkt)
    for ident,p,lo,hi in obstacles:
        if lo<20.04 and hi>17.86:
            assert footprint(-.985,-8,.985,35).disjoint(p),(ident,p.centroid.wkt)
    raw=np.asarray(six['verts'])[:,:3]+six['pos']
    uv=np.column_stack([(raw[:,0]-CX)*C+(raw[:,2]-CZ)*S,raw[:,1],-(raw[:,0]-CX)*S+(raw[:,2]-CZ)*C])
    q=uv.reshape(-1,3,3)
    def clear(a,r,b):
        hit=((q.min(1)<[r,SIX_THRESHOLD+2.3,b]) & (q.max(1)>[-r,SIX_THRESHOLD+.03,a])).all(1)
        for triangle in q[hit]:
            assert not Polygon(triangle[:,[0,2]]).intersects(rect(-r,a,r,b)),triangle
    clear(-2.34,1.,17.5)
    clear(NECK+.29,2.688,DEPTH-NECK-.29)
    assert six['entrances'][0]['through_glass'] and len(six['vestibule']['doors'])==2
    print('Sixth: static clearance >=2 m by 2.30 m; central lobby >5.37 m wide, bikes',nodes[-2]['parked'])


if __name__=='__main__':
    verify()
