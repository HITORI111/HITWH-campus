"""B19 exterior in campus metres. East = +X, south = +Z, cap = 2F landing.

The frame, suspended bay and drum refer to the east and southeast orbits
(233–237 s), the winter north view (156 s), and overhead views 04 and 32.
Depths, seams and roof equipment are estimates. Keep the five-level plan,
two light wells and the door datum from ning_facade.
"""
from math import cos, sin, pi, tau

from shapely.geometry import Point, box as rect
from shapely.geometry.polygon import orient

from architecture import GLASS as PANE_COLORS, local, panes, parapet, parts
from buildkit import beam, box, cyl, quad, sign, tri
from frontage5 import Skin
from roofs import faces

WHITE = 'f1f2ef'
STONE = 'c3c5bf'
JOINT = '949da0'
STEEL = '58666c'
DARK = '263539'
GLASS = '243d49'
SILL = 'd4d8d8'
TOP = 17.76
FRONT = -333.4
SOUTH = -559.
NORTH = -626.


def strip(f, a, b, lo, hi, lights, depth=.09, rows=1, glass=39, axes=None):
    """Continuous dark reveal with slender mullions and a pale drip edge."""
    mid = (a+b)/2
    f.recess(mid, (lo+hi)/2, b-a, hi-lo, depth-.02, depth+.22, STEEL)
    if axes is None:
        panes(f, a, b, lo, hi, lights, rows, depth, glass, DARK, .075)
    else:
        # A pier takes space out of the adjacent lights only. Rescaling
        # the entire ribbon would misalign its mullions with the next floor.
        assert len(axes)==lights-1 and rows==1
        edges = [a,*axes,b]
        f.panel(mid,(lo+hi)/2,b-a,hi-lo,DARK,depth-.016,12)
        for i,(left,right) in enumerate(zip(edges,edges[1:])):
            assert right-left > .45
            f.pane((left+right)/2,(lo+hi)/2,right-left-.075,hi-lo-.075,
                   depth,PANE_COLORS[i*4 % len(PANE_COLORS)],glass)
    f.slab(mid, lo-.06, b-a+.14, .12, .38, SILL, depth+.105, 12)
    f.face(mid, lo+(hi-lo)*.29, b-a, .054, STEEL, depth+.022, 12)


# Inferred elevations. Numbers are bay boundaries, not independent window
# widths. Keep a common mullion grid and change which bays share a reveal.
# Rows are 1F (lower ground), 2F, 3F, 4F, 5F (setback).
BANDS = {
    'south_end': (13, ((4, 8), (3, 10), (7,), (3, 7), (8,))),
    'north_end': (12, ((3, 9), (4,), (4, 7), (7,), (7,))),
    'return':    (16, ((3, 9, 13), (5, 13), (8, 13), (5, 8), (10,))),
    'annex':     (15, ((3, 8, 12), (6, 12), (3, 6), (), ())),
    'link':      (9,  ((3, 6), (3,), (6,), (3,), ())),
    'setback':   (20, ((), (), (), (), (5, 14))),
}


def bands(f, y, pitch, floor, family, start, end):
    """White piers interrupt a dark strip. The sill stays level across runs."""
    modules, cuts = BANDS[family]
    grid = (end-start)/modules
    lo, hi = ((1.14, 2.75) if floor==0 else
              (.82, min(3.56, pitch-.61)))
    boundaries = (0, *cuts[floor], modules)
    for left,right in zip(boundaries,boundaries[1:]):
        a = start + left*grid + (.49 if left else 0)
        b = start + right*grid - (.49 if right<modules else 0)
        assert 0 < a < b < f.length and b-a > 1.2
        axes = [start+k*grid for k in range(left+1,right)]
        strip(f,a,b,y+lo,y+hi,right-left,glass=37 if family=='link' else 39,axes=axes)
        if right < modules:
            f.slab(b+.49,y+pitch*.5,.93,pitch-.12,.32,WHITE,.137,17)


def west_end(f,y,pitch,floor,south):
    """A narrow fixed light stack towards the recess between the two wings."""
    edge = f.length-3.47 if south else 3.47
    start,end = (1.38,edge-3.12) if south else (edge+3.12,f.length-1.38)
    bands(f,y,pitch,floor,'south_end' if south else 'north_end',start,end)
    # Repeat the east tower's slit motif on one wing, the north wall's
    # vertical glazing on the other. Neither implies a new door or stair.
    if south:
        for z in (-1.24,0,1.24):
            f.recess(edge+z,y+pitch*.51,.54,2.62,.046,.18,STEEL)
            f.face(edge+z,y+pitch*.51,.53,2.61,DARK,.058,12)
            f.face(edge+z,y+pitch*.58,.53,.055,JOINT,.081,12)
        f.slab(edge-2.42,y+pitch/2,.29,pitch,.63,WHITE,.29,17)
    else:
        panes(f,edge-1.51,edge+1.51,y+.03,y+pitch-.03,3,2,.11,37,DARK,.075)
        for u in (-1.72,1.72):
            f.slab(edge+u,y+pitch/2,.42,pitch,.73,WHITE,.32,17)
        f.face(edge,y+.16,3.04,.29,STEEL,.15,12)
    # Tie the three classroom floors together with a projecting white frame.
    if floor>0:
        for side in (start-.35,end+.35):
            f.slab(side,y+pitch/2,.46,pitch,.78,WHITE,.37,17)
        if floor in (1,3):
            f.slab((start+end)/2,y+(.38 if floor==1 else pitch-.27),
                   end-start+.28,.41,.78,WHITE,.37,17)


def court_windows(f,y,pitch,end_wall):
    """Horizontal gallery glazing at the ends, punched lights on the sides.

    Aerial 04 shows small openings on the long elevations; retain groups
    of these rather than copying the west wing's long strips into the well.
    """
    if end_wall:
        step = (f.length-1.68)/12
        for a,b in ((0,4),(4,9),(9,12)):
            strip(f,.84+a*step+.23,.84+b*step-.23,y+.53,y+pitch-.58,b-a,glass=37)
            if a:
                # Stop beneath the slab. The piers must not project through
                # the roof into the parapet opening.
                f.slab(.84+a*step,y+pitch/2-.08,.46,pitch-.16,.52,WHITE,.22,17)
        return
    wide = f.length>30
    groups = (1,1,1,2,1,1,2,1,1,1) if wide else (1,1,2,1,1,2)
    step = (f.length-1.36)/sum(groups)
    u = .68
    for count in groups:
        span = step*count
        strip(f,u+.39,u+span-.39,y+.94,y+pitch-.84,2*count,glass=37 if count==2 else 39)
        u += span


def returns(o, plate, bottom, height, levels, annex=False):
    """Finish secondary walls, keeping the same axes across plate changes."""
    polygon = orient(plate,1)
    pitch = height/levels
    first = 0 if bottom<o['cap_y'] else 4 if bottom>o['cap_y'] else 1
    for inside,ring in enumerate([polygon.exterior,*polygon.interiors]):
        points = list(ring.coords)
        for (x,z),(u,v) in zip(points,points[1:]):
            if min(x,u)>=-345 or z==v==SOUTH:
                continue  # portal and garden side have dedicated elevations
            if z==v==NORTH:
                # The photographed ribbon stops at X=-440. Finish its west
                # return, leaving the contact wall of the annex unglazed.
                if annex or min(x,u)>=-440:
                    continue
                u = -440.
            if min(z,v)<-639 and min(x,u)>-414:
                continue  # faceted drum
            f = Skin(o,0,[(x,z),(u,v)])
            if f.length<.68:
                continue
            if annex or first==4 or (first==1 and min(x,u)<-440):
                parapet(f,bottom+height,top=.21)
            if f.length<3.6:
                continue
            for row in range(levels):
                floor = first+row
                y = bottom+row*pitch
                if inside:
                    court_windows(f,y,pitch,x==u)
                elif x==u and x in (-468,-457):
                    west_end(f,y,pitch,floor,x==-468)
                elif f.length<12:
                    # On short recessed walls the change of plane itself
                    # provides the break, not another row of square windows.
                    strip(f,.86,f.length-.86,y+.87,y+pitch-.66,
                          max(2,round((f.length-1.72)/1.6)),glass=37)
                else:
                    if floor==4 and f.length>36:
                        family = 'setback'
                    elif f.length<25:
                        family = 'link'
                    elif annex or min(z,v)<=-631:
                        family = 'annex'
                    else:
                        family = 'return'
                    bands(f,y,pitch,floor,family,1.28,f.length-1.28)


def portal(o,cap):
    """The long white frame reaches both stair towers. Its centre is open."""
    _,_,z0 = o['pos']
    door = o['entrance_xyz'][0]
    assert abs(z0-(NORTH+SOUTH)/2)<1e-6
    front = Skin(o,0,[(FRONT,NORTH),(FRONT,SOUTH)])
    def block(x1,x2,z1,z2,y1,y2,tone=WHITE,kind=17):
        box(*local(o,(x1+x2)/2,cap+(y1+y2)/2,z0+(z1+z2)/2),
            x2-x1,y2-y1,z2-z1,tone,kind)

    # True circular opening through the canopy with a raised metal rim.
    cx = door+3.7
    # Close the 2 m returns alongside the projecting entrance wall.
    roof = rect(-345,-33.5,FRONT,33.5).difference(rect(-346,-15.5,door,15.5))
    roof = roof.difference(Point(cx,0).buffer(3.42,quad_segs=12))
    def point(u,v,h):
        return local(o,u,cap+h,z0+v)
    assert len(roof.interiors)==1 and not roof.covers(Point(cx,0))
    for pts in faces(roof):
        tri(*[point(u,v,TOP) for u,v in pts[::-1]],'e4e8e9',12)
        tri(*[point(u,v,14.95) for u,v in pts],SILL,12)
    for ring in (roof.exterior,*roof.interiors):
        for (x,z),(u,v) in zip(ring.coords,list(ring.coords)[1:]):
            quad(point(x,z,14.95),point(u,v,14.95),point(u,v,TOP),point(x,z,TOP),WHITE,17)
    hoop(o,cx,z0,cap+TOP,3.42,.22,.79,48)
    for i in range(-10,11):
        a = door if abs(i)>2 else cx+3.69
        block(a,FRONT-.05,i*1.46-.014,i*1.46+.014,TOP,TOP+.025,JOINT,12)

    # South tower with four paired slit windows, and the narrower north jamb.
    for a,b in ((23.25,33.5),(-33.5,-27.45)):
        block(-345.01,FRONT,a,b,-5.15,14.95)
        side = Skin(o,0,[(FRONT,SOUTH),(-345,SOUTH)] if a>0 else
                    [(-345,NORTH),(FRONT,NORTH)])
        for i in range(1,5):
            side.face(i*side.length/5,cap+8.,.039,19.5,JOINT,.022,12)
        for j in range(1,14):
            side.face(side.c,cap+TOP-j*1.405,side.length,.042,JOINT,.024,12)
        for j in range(2,14):
            y = cap+TOP-j*1.405
            front.face(front.c+(a+b)/2,y,b-a,.041,JOINT,.014,12)
    for row in range(4):
        for offset in (0,1.28):
            y = cap+1.75+row*3.95+offset
            front.face(front.c+26.65,y,3.38,.42,STEEL,.036,12)
            front.face(front.c+26.65,y,3.22,.316,'192930',.047,12)
    # Recessed vertical joint at the junction with the original south wing.
    block(-345.52,-344.91,33.5,33.68,-2.4,TOP,STEEL,12)
    block(-344.91,-343.62,33.5,33.78,-2.4,TOP,SILL,17)
    front.face(front.c,cap+TOP-1.405,67,.046,JOINT,.017,12)
    for j in range(1,24):
        u = 67*j/24
        h = TOP if u < 6 or u > 57 else TOP-14.95
        front.face(u,cap+TOP-h/2,.035,h,JOINT,.016,12)

    # Recessed lobby. Leave the live pair of doors and the name plate clear.
    lobby = Skin(o,0,[(door,z0-11.1),(door,z0+11.1)])
    for a,b in ((0,9.87),(12.33,22.2)):
        panes(lobby,a,b,cap+.1,cap+14.96,7,6,.118,37,STEEL,.058)
    panes(lobby,9.87,12.33,cap+2.6,cap+14.96,2,5,.118,37,STEEL,.055)
    for i in range(8):
        for side in (-1,1):
            u = side*(1.23+9.87*i/7)
            lobby.slab(lobby.c+u,cap+7.47,.095,14.94,.135,STEEL,.188,12)
    for i in range(1,6):
        h = 2.59 if i==1 else 14.96*i/6
        lobby.slab(lobby.c,cap+h,22.2,.108,.159,STEEL,.185,12)
    for h in (4.55,9.1,13.65):
        lobby.face(lobby.c,cap+h,22.2,.32,'52636a',.149,12)
        lobby.slab(lobby.c,cap+h-.18,22.2,.086,.251,'85959a',.231,12)
    for u in (2.82,5.64,16.56,19.38):
        lobby.slab(u,cap+7.5,.14,14.95,.21,'96a6aa',.261,12)
    # Keep all trim behind the moving leaves or outside their clear width.
    for side in (-1,1):
        z = 1.285*side
        block(door+.18,door+.32,z-.051,z+.051,0,2.65,STEEL,12)
    block(door+.08,door+.28,-1.26,1.26,2.54,2.65,DARK,12)
    sign('宁学楼',door-o['pos'][0]+.339,cap+2.907,-4.376,.416,'fff2cc',-pi/2)
    block(door+.17,door+.304,-5.28,-3.472,2.48,3.31,'42342d',12)

    # Cantilevered bay on the left, open below. Inner and outer
    # faces are deliberately different, as in the oblique east view.
    lip = FRONT+1.65
    block(door,lip,11.35,21.38,3.24,4.31)
    block(door,lip,11.35,21.38,11.15,13.46)
    for a in (11.35,20.78):
        block(door,lip,a,a+.6,4.31,11.15)
    bay = Skin(o,0,[(lip,z0+11.35),(lip,z0+21.38)])
    strip(bay,.59,9.44,cap+4.31,cap+11.15,9,-1.46,3)
    block(door,lip-1.5,11.95,20.78,4.31,11.15,DARK,12)
    for u in (.72,2.58,4.52,6.46,8.34,9.28):
        bay.slab(u,cap+7.73,.089,6.78,.152,STEEL,-1.34,12)
    bay.slab(bay.c,cap+4.37,8.86,.122,1.52,STONE,-.74,12)
    bay.face(bay.c,cap+12.24,10.,.041,JOINT,.03,12)
    for z in (11.35,21.38):
        side = Skin(o,0,[(door,z0+z),(lip,z0+z)] if z==11.35 else [(lip,z0+z),(door,z0+z)])
        for i in range(6):
            for y in (6.01,9.42):
                side.face(.91+i*1.79,cap+y,.53,2.25,DARK,.026,12)
    for y in (4.55,9.1,13.65):
        block(-345,FRONT-.38,21.38,23.25,y-.45,y)
    cyl(*point(-336.5,12.12,1.24),.36,4.,WHITE,16,kind=17)

    # The perforated screen is set behind the three round columns.
    block(door,-337.5,-18.63,-11.,3.68,14.96)
    pier = Skin(o,0,[(-337.5,z0-18.63),(-337.5,z0-11)])
    for i in range(4):
        for j in range(3):
            pier.face(1.03+i*1.83,cap+6.64+1.91*j,.51,.51,DARK,.016,12)
    for z in (-12.46,-16.67,-20.88):
        cyl(*point(FRONT-.81,z,6.81),.53,16.35,'dad8cf',20,kind=17)
    for a,b in ((-27.45,-18.63),(15.5,23.25)):
        back = Skin(o,0,[(-344.99,z0+a),(-344.99,z0+b)])
        for j in range(4):
            y = cap+4.55*j
            panes(back,0,b-a,y+.12,y+3.61,6,1,.095,39)
    # The right gallery is open at the front. The rail and underside
    # make the depth visible from the steps.
    for h in (4.55,9.10):
        for k in range(6):
            block(-335.84,-335.76,-27.3+k*1.67,-27.24+k*1.67,h,h+.94,STEEL,12)
        block(-335.84,-335.76,-27.4,-18.66,h+.94,h+1.02,STEEL,12)
        block(-335.84,-335.76,-27.4,-18.66,h+.47,h+.52,STEEL,12)
    for y in (4.55,9.10,13.65):
        block(-345,-335.7,-27.45,-18.63,y-.76,y)
        block(-344.94,-335.67,-27.45,-18.63,y,y+.09,STEEL,12)


def south_wing(o,cap):
    """The garden balcony runs above a deep, shaded horizontal opening."""
    f = Skin(o,0,[(-345,SOUTH),(-436,SOUTH)])
    for j in range(4):
        lo = cap+4.55*j+.63
        hi = lo+(2.58 if j==3 else 3.01)
        for a,b,n in ((30.2,36.9,4),(43.,66.4,13),(67.5,89.7,12)):
            strip(f,a,b,lo,hi,n)
            for k in range(1,n,3):
                f.slab(a+k*(b-a)/n,(lo+hi)/2,.114,hi-lo,.21,SILL,.216,12)
        strip(f,37.3,42.6,lo,hi,3)
        f.slab(39.95,lo-.37,5.67,.44,2.44,WHITE,1.18,17)
        if j:
            f.slab(39.95,lo+.19,5.67,.78,.17,WHITE,2.33,17)
            f.slab(39.95,lo+.62,5.75,.08,.23,STEEL,2.34,12)
        if j!=1:
            strip(f,1.64,29.,lo,hi,15,glass=37 if j==2 else 39)
    # The recess is open in front of the ribbon and bounded by deep returns.
    for u in (1.57,28.98):
        f.slab(u,cap+6.24,.49,5.01,5.34,WHITE,2.64,17)
    f.slab(15.27,cap+6.14,27.23,4.71,3.23,DARK,1.58,12)
    strip(f,1.8,28.75,cap+4.72,cap+7.22,15,3.28)
    for y,h in ((4.18,1.09),(7.95,1.47)):
        f.slab(15.27,cap+y,27.87,h,5.39,WHITE,2.66,17)
    f.slab(15.27,cap+8.71,27.94,.13,5.52,STONE,2.68,12)
    for u in (1.61,7.92,14.18,22.75,28.96):
        f.slab(u,cap+11.14,.56,4.94,2.68,WHITE,1.32,17)
    for j in range(16):
        f.slab(1.48+j*1.84,cap+9.29,.058,1.08,.075,STEEL,5.24,12)
    for y in (8.94,9.38,9.84):
        f.slab(15.28,cap+y,27.85,.061,.081,STEEL,5.24,12)
    f.slab(15.28,cap+13.51,27.88,.93,2.89,WHITE,1.42,17)
    f.slab(15.28,cap+17.03,27.88,1.47,.49,WHITE,.2,17)
    # High fins and an inset stair slot mark the western classroom block.
    for i in range(6):
        f.slab(72.4+2.82*i,cap+7.35,.43,18.19,1.08,WHITE,.59,17)
    for j in range(22):
        f.face(2.13+j*4.04,cap-2.31,3.62,1.43,GLASS,.08,39)


def north_wing(o,cap):
    f = Skin(o,0,[(-440,NORTH),(-345,NORTH)])
    for j in range(4):
        y = cap+4.55*j
        strip(f,1.38,93.86,y+.77,y+(3.44 if j<3 else 3.12),51)
        for u in ((18.9,38.5,54.3,71.,87.2),(21.,35.,53.,76.1,86.1),
                  (21.,38.5,58.,73.1,88.8),(17.,38.5,58.,76.1,87.2))[j]:
            f.slab(u,y+2.,.95,3.96,.44,WHITE,.29,17)
    for u in (36.66,68.74):
        f.slab(u,cap+8.8,1.5,17.74,.54,WHITE,.29,17)
        f.face(u,cap+8.6,1.06,16.24,STEEL,.581,12)
    for j in range(32):
        f.face(1.6+j*2.95,cap-.98,2.66,1.18,DARK,.14,39)


def hoop(o,x,z,h,r,width,rise,n):
    """Hollow metal curb. Both the outside and the bore are visible."""
    def point(i,d,y):
        angle = tau*i/n
        return local(o,x+d*cos(angle),h+y,z+d*sin(angle))
    profile = [(r,0),(r,rise),(r+width,rise),(r+width,0)]
    for j,tone in enumerate((DARK,SILL,STEEL)):
        a,b = profile[j:j+2]
        for i in range(n):
            quad(point(i,*a),point(i+1,*a),point(i+1,*b),point(i,*b),tone,12)


def auditorium(o,cap):
    """Use the actual N229 footprint, not the earlier four-storey centre."""
    x,z = o['lecture_centre']
    top = o['circular_height']
    # Narrow slots towards the library. A taller glazed arc faces the road.
    def edge(t):
        return x+13.14*cos(t),z+13.14*sin(t)

    for j in range(-14,10):
        a,b = j*tau/40,(j+1)*tau/40
        f = Skin(o,0,[edge(a),edge(b)])
        if -5 <= j < 6:
            panes(f,.01,f.length-.01,cap+.22,top-.62,2,2,.16,37,STEEL,.071)
            f.slab(f.c,cap+.21,f.length+.07,.72,.4,'8d6250',.21,12)
            f.slab(.02,cap+4.5,.115,8.43,.28,SILL,.30,12)
            for u in (0.,f.length):
                beam(f.pt(u,cap+7.46,.393),f.pt(f.c,top-.57,.393),.048,SILL,4)
            for y in (4.48,7.43):
                f.face(f.c,cap+y,f.length,.072,SILL,.37,12)
        elif j < -5:
            for u in (.54,1.53):
                f.face(u,cap+5.37,.52,4.92,DARK,.08,39)
                f.face(u,cap+5.82,.52,.065,STONE,.095,12)
            if j%2==0:
                f.face(f.c,cap+1.28,1.57,2.39,GLASS,.06,39)
        f.slab(f.c,top-.31,f.length+.12,.52,.61,SILL,.01,12)
    hoop(o,x,z,top,12.48,.51,.98,64)
    hoop(o,x,z,top+.88,12.35,.88,.19,64)
    for i in range(64):
        a = tau*i/64
        box(*local(o,x+13*cos(a),top+.43,z+13*sin(a)),.24,.87,.079,STONE,12,a)


def roofscape(o,cap):
    """Keep the wells open. Low equipment rooms sit on the two solid wings."""
    top = cap+TOP
    for z in (-569.6,-615.2):
        for u in range(13):
            box(*local(o,-349.-7.24*u,top+.028,z),.052,.058,20.97,'a8a395',12)
        box(*local(o,-368.6,top+1.19,z),9.62,2.38,4.88,WHITE,17)
        box(*local(o,-368.6,top+2.41,z),9.94,.19,5.17,STONE,12)
        box(*local(o,-363.77,top+.99,z-.65),.11,1.98,1.25,STEEL,12)
        for i in range(4):
            cyl(*local(o,-371.8+i*1.18,top+2.84,z+1.39),.11,.79,STEEL,8,kind=12)
    for z in (SOUTH,NORTH):
        # Interrupted capping with a narrow shadow joint, visible in obliques.
        box(*local(o,-389.9,top+.17,z),90.1,.46,.32,WHITE,17)
        box(*local(o,-389.9,top+.435,z),90.22,.084,.4,STONE,12)
        for j in range(8):
            box(*local(o,-350.3-j*11.25,top+.16,z),.18,.39,.41,JOINT,12)
    for z in (-614.7,-570.3):
        for dx in (0,4.21):
            box(*local(o,-365.91-dx,top+2.89,z),.12,.81,3.44,STEEL,12)
        box(*local(o,-368.,top+3.32,z),4.43,.107,3.59,SILL,12)
    # Short parapets over the solid link between the wells.
    for z in (-603.32,-581.68):
        box(*local(o,-401.1,top+.18,z),5.86,.39,.26,SILL,12)


def frontage(o,cap,base,main,crown,annex):
    assert abs(o['roofline']-cap-TOP)<1e-5 and len(crown.interiors)==2
    portal(o,cap)
    south_wing(o,cap)
    north_wing(o,cap)
    auditorium(o,cap)
    roofscape(o,cap)
    returns(o,base,cap-4.21,4.21,1)
    returns(o,main,cap,13.65,3)
    returns(o,crown,cap+13.65,4.11,1)
    for wing in parts(annex):
        returns(o,wing,cap,8.88,2,True)
    return o
