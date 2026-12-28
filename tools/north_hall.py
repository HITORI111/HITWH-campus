"""N楼, rebuilt around an open entry bay. Coordinates are in the map frame.

The OSM perimeter follows the TOP slab across the entrance. The public map
and physics need the ground footprint instead. Aerials 04/24/27/30/32 and
the user's correction identify the opening but do not survey its dimensions.
"""
from math import pi, sin, cos, hypot, atan2
from shapely.geometry import Polygon, Point, box as rect
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
from buildkit import B, names, node, box, cyl, tri, quad, solid, beam, ground
import roofs
from facades import Wall

ID = 174337608
from ning_approach import RISE,REFERENCE
H = 16.6 + RISE
CENTRE_Z = -592.50
WHITE, STONE, SHADE = 'f4f3eb', 'dadbd6', 'a4adb1'
DARK, BRONZE, SKY = '263d4c', '495761', '70939e'
# Deliberate open space: the main court, and a shallower colonnade to its north.
OPEN = unary_union([rect(-389,-605,-325,-580), rect(-346,-616,-325,-604)])
CANOPY = rect(-351,-606,-331.6,-579)
OCULUS = Point(-340.5,-592.5).buffer(3.54,resolution=12)
PIVOT = (-360.,CENTRE_Z)


def apply():
    """Idempotent. Call before baking the map, road masks and colliders."""
    if REFERENCE:
        from interiors import ning_facade
        return ning_facade.apply()
    p=B[ID].difference(OPEN)
    assert p.is_valid and p.geom_type=='Polygon' and not p.interiors
    # Keep the mapped round room connected via its existing neck.
    # Pull only points poking through the curved window skin inside.
    pts=[]
    for x,z in p.exterior.coords:
        a,b=x+386.48,z+653.91
        r=hypot(a,b)
        if 11.775<r<12.97:
            x,z=-386.48+11.71*a/r,-653.91+11.71*b/r
        pts.append((x,z))
    p=Polygon(pts)
    assert p.is_valid and not p.interiors
    B[ID]=orient(p.simplify(.35),1)
    names[ID]='N楼'


def _v(x,y,z):
    return (x-PIVOT[0],y,z-PIVOT[1])


def _block(x,y,z,w,h,d,colour,kind=0,rot=0,collision=False):
    box(*_v(x,y,z),w,h,d,colour,kind,rot)
    if collision:
        solid(*_v(x,y,z),w,h,d,rot)


def _shell(poly,low,high,surface,edge,soffit):
    """No rectangular collision hull over the court or roof opening."""
    faces=roofs.faces(poly)
    for face in faces:
        tri(*[_v(a,high,b) for a,b in reversed(face)],surface)
    for face in faces:
        tri(*[_v(a,low,b) for a,b in face],soffit)
    for ring in [poly.exterior,*poly.interiors]:
        for (a,b),(c,d) in zip(ring.coords,list(ring.coords)[1:]):
            quad(_v(c,low,d),_v(a,low,b),_v(a,high,b),_v(c,high,d),edge)
    return faces


def _edges(poly):
    for a,b in zip(poly.exterior.coords,list(poly.exterior.coords)[1:]):
        yield Wall(a,b,*PIVOT), (a[0]+b[0])*.5,(a[1]+b[1])*.5


def _eaves(w):
    l=w.length
    w.slab(l*.5,H+.26,l+.15,.64,.32,WHITE,-.053)
    w.slab(l*.5,H+.65,l+.25,.13,.6,SHADE,-.053)
    w.slab(l*.5,H-.22,l+.078,.49,.41,WHITE)
    w.slab(l*.5,-2.8,l+.06,6.22,.18,'899293',.015)


def _ribbon(w,rows,north=False):
    length=w.length
    if length<4:
        return
    # The eaves and projecting band below each ribbon are visible in 24.
    pitch=H/rows
    count=max(2,round((length-2)/1.72))
    for j in range(rows):
        y=(j+.52)*pitch
        w.grid(1.03,length-1.03,y-1.22,y+1.1,count,1,q=.09)
        w.slab(length*.5,y-1.42,length-1.28,.32,.76,WHITE,.32)
        w.slab(length*.5,y+.89,length-1.95,.067,.109,BRONZE,.17)
        w.slab(length*.5,y+1.2,length-1.79,.17,.3,SHADE,.11)
    # Break bands into groups, matching the structural piers and recesses.
    if length>17:
        bays=max(1,round((length-2)/13))
        for k in range(1,bays):
            w.slab(1+(length-2)*k/bays,H*.5,1.12,H,1.18,WHITE,.59)



def _east_frame():
    """A continuous tiled U surround, with paired slots only on the
    southern pier. Avoid extending the end panel over the inset bay.
    """
    x=-332.646
    z0,z1=-626.01,-557.72
    bottom,top=H-2.581,H+.595
    mid=(z0+z1)*.5
    _block(x-1.427,(top+bottom)*.5,mid,2.894,top-bottom,z1-z0,WHITE,17,collision=True)
    _block(x-1.427,top+.058,mid,3.07,.137,z1-z0+.04,STONE,12)
    for a,b in [(z0,-619.41),(-568.51,z1)]:
        _block(x-.711,(bottom-2.383)/2,(a+b)*.5,1.478,bottom+2.391,b-a,WHITE,17,collision=True)
        for j in range(17):
            h=bottom-1.034*(j+1)
            _block(x+.027,h,(a+b)/2,.023,.027,b-a,'a4adb1',12)
        for j in range(1,round((b-a)/3.027)):
            z=a+(b-a)*j/round((b-a)/3.027)
            _block(x+.028,(bottom-2.13)*.5,z,.023,bottom+2.13,.026,'a4adb1',12)
    for j in range(3):
        _block(x+.027,bottom+(top-bottom)*j/3,mid,.03,.028,z1-z0,'a4adb1',12)
    for k in range(24):
        _block(x+.028,(top+bottom)*.5,z0+(z1-z0)*k/24,.032,top-bottom,.028,'a4adb1',12)
    # The slots run over the tiled panel and stay continuous across a joint.
    for j in range(4):
        for t in (1.592,2.903):
            h=t+4.053*j
            _block(x+.064,h,-564.407,.121,.351,3.214,BRONZE,12)
            _block(x+.145,h,-564.407,.048,.264,3.136,DARK,37)
            _block(x+.151,h-.193,-564.407,.188,.046,3.266,SHADE,12)
    # Slim full-height joint around the turn to the garden elevation.
    _block(-338.966,7.831,-557.13,1.288,19.316,.524,DARK,37)
    _block(-335.38,7.88,-557.264,5.817,20.106,.61,WHITE,17)
    for j in range(18):
        _block(-335.38,15.156-1.034*j,-556.951,5.796,.029,.035,SHADE,12)
    _block(-335.378,7.851,-556.956,.028,20.032,.026,SHADE,12)

def _conference():
    # The hanging box (233.16 and 234.96 s) is not a row of horizontal
    # ribbons. A lower glass wall sits behind its deep jambs and balcony.
    from ning_details import lattice
    edge,back=-331.426,-333.432
    u,v=-581.314,-571.705
    mid=(u+v)*.5
    width=v-u
    for y,h in [(4.248,1.085),(12.487,2.074)]:
        _block(edge-2.241,y,mid,4.498,h,width+.121,WHITE,17,collision=True)
    for z in (u+.235,v-.235):
        _block(edge-2.211,8.554,z,4.478,9.719,.581,WHITE,17)
    _block(-335.17,2.246,-579.518,.648,3.173,.638,STONE,17,collision=True)
    screen=Wall((back,u+.424),(back,v-.424),*PIVOT)
    lattice(screen,.027,screen.length-.027,4.765,11.608,9,4,.102)
    # Balcony rail in front of the glass, recessed from the white rim.
    for j in range(11):
        _block(edge-.146,5.142,u+.534+j*(width-1.068)/10,.048,.868,.044,BRONZE,12)
    for y in (4.917,5.113,5.31,5.506):_block(edge-.143,y,mid,.068,.053,width-.892,BRONZE,12)
    _block(edge-.176,13.529,mid,.44,.073,width+.026,STONE,12)
    # The tower sits forward of a recessed vertical strip of glass.
    strip=Wall((-333.445,-580.86),(-333.445,-568.331),*PIVOT)
    lattice(strip,.22,11.13,13.151,15.319,8,1,.146)
    for row in range(4):
        low=1.084+row*4.035
        lattice(strip,9.133,12.411,low,low+2.817,2,2,.147)
        strip.slab(10.831,low+3.213,3.543,.889,.714,WHITE,.303,17)

def _alcove():
    # Looking through the three circular piers, the suspended floors on
    # the right turn back individually; the upper two are only half-length.
    from ning_details import lattice
    for z in (-604.62,-608.83,-613.072):
        cyl(*_v(-333.947,8.09,z),.526,15.64,'dadbd6',24,kind=17)
        solid(*_v(-333.947,8.09,z),.966,15.665,.971)
        cyl(*_v(-333.947,1.061,z),.544,.349,'a4adb1',24,kind=12)
    # Side walls and the actual occupied room remain behind the gallery,
    # not directly behind the three visible columns.
    _block(-343.694,8.179,-610.17,5.291,15.107,11.781,WHITE,17,collision=True)
    _block(-338.192,2.055,-611.192,6.162,4.186,13.924,'303e47',12,collision=True)
    lattice(Wall((-335.043,-618.211),(-335.043,-604.191),*PIVOT),.0,14.,.891,4.277,9,2,.109)
    for row,(z0,z1) in enumerate([(-618.922,-603.836),(-619.44,-612.431),(-619.44,-612.431)]):
        h=4.899+row*4.134
        mid=(z0+z1)*.5
        depth=z1-z0
        _block(-339.69,h-.356,mid,9.969,.706,depth,WHITE,17,collision=True)
        _block(-339.655,h+.033,mid,9.896,.09,depth,'848a8b',12)
        if row<2:
            for k in range(1+round(depth/1.28)):
                z=z0+.07+k*(depth-.14)/round(depth/1.28)
                _block(-334.844,h+.57,z,.041,1.069,.046,BRONZE,12)
            for y in (.14,1.09):
                _block(-334.842,h+y,mid,.058,.056,depth,BRONZE,12)
                _block(-337.604,h+y,z1-.119,5.521,.055,.053,BRONZE,12)
            _block(-334.912,h+.614,mid,.035,.877,depth-.174,'3b4954',37)
    # Only a narrow slice of the rooms is visible beyond those terraces.
    for row in range(3):
        f=Wall((-340.97,-616.193),(-340.97,-612.053),*PIVOT)
        a=4.93+row*4.104
        lattice(f,.19,4.08,a,a+min(3.491,15.48-a),3,2,.103)
    _block(-340.127,9.767,-617.741,9.274,11.161,3.637,WHITE,17,collision=True)
    _block(-340.194,16.474,-610.961,13.021,2.791,11.361,WHITE,17,collision=True)

def _bridge():
    # Round skylight: genuine open hole above the covered walkway.
    slab=orient(CANOPY.difference(OCULUS),1)
    _shell(slab,RISE+14.87,RISE+16.64,'cfdee0',WHITE,'c1c5bd')
    # Break the white sheet roof into panels, clipping seams at the opening.
    from shapely.geometry import LineString
    for i in range(-9,10):
        z=CENTRE_Z+1.38*i
        line=LineString([(-350.93,z),(-335.96,z)]).difference(OCULUS.buffer(.14))
        for part in getattr(line,'geoms',[line]):
            if part.length<=0:continue
            _block(part.centroid.x,RISE+16.65,z,part.length,.029,.045,'95acb4')
    for k in range(48):
        def rim(j,r,h):return _v(-340.5+r*cos(j*pi/24),h,CENTRE_Z+r*sin(j*pi/24))
        quad(rim(k,3.5,RISE+16.98),rim(k+1,3.5,RISE+16.98),rim(k+1,3.77,RISE+16.98),rim(k,3.77,RISE+16.98),WHITE)
        quad(rim(k,3.5,RISE+14.9),rim(k+1,3.5,RISE+14.9),rim(k+1,3.5,RISE+16.98),rim(k,3.5,RISE+16.98),SHADE)
        quad(rim(k,3.77,RISE+16.62),rim(k,3.77,RISE+16.98),rim(k+1,3.77,RISE+16.98),rim(k+1,3.77,RISE+16.62),STONE)
    for j in range(48):
        def glass(k,d,h):return _v(-340.5+d*cos(k*pi/24),h,CENTRE_Z+d*sin(k*pi/24))
        quad(glass(j,3.719,RISE+16.951),glass(j+1,3.719,RISE+16.951),glass(j+1,3.719,RISE+17.854),glass(j,3.719,RISE+17.854),'384d61',37)
        beam(glass(j,3.719,RISE+17.907),glass(j+1,3.719,RISE+17.907),.063,'728495',6)
        if not j%2:beam(glass(j,3.764,RISE+17.843),glass(j,3.764,RISE+16.949),.046,SHADE,4)
    for z in [-582.47,-586.72,-598.28,-602.53]:
        _block(-342.67,RISE+14.75,z,15.15,.26,.42,'c5ccd0')
        for x in [-337.9,-346.6]:
            cyl(*_v(x,RISE+14.57,z),.22,.104,'fff1d1',10,kind=2)


def _court():
    # Recessed glazed cross-wing bounds the open court. The large recess
    # is not blocked by the old OSM facade or an invisible box.
    back=Wall((-389,-605),(-389,-580),*PIVOT)
    back.grid(.04,24.96,.28,H-.484,18,8,q=.079)
    for h in [.25,4.423,8.793,13.169,H-.147]:
        back.slab(12.5,h,24.91,.47,1.16,WHITE,.36)
    for k in range(4):back.slab(.46+k*8.01,H*.5,.68,H,.97,WHITE,.34)
    for z in [-583.28,-601.72]:
        for x in (-366.45,-379.66):
            _block(x,.22,z,8.7,.54,2.72,'b5b8b2',collision=True)
            _block(x,.501,z,8.35,.13,2.47,'71503c')


def build():
    if REFERENCE:
        from interiors import ning_facade
        return ning_facade.build()
    apply()
    outer=B[ID]
    rec=node(ID,'N楼',*PIVOT)
    base=min(ground(x,z) for x,z in outer.exterior.coords)-ground(*PIVOT)-3.8
    import ning_details as form
    form.volume(rec,outer,base)
    for j,(w,x,z) in enumerate(_edges(outer)):
        if z<-630.02:
            if w.length>3.88 and (x< -400. or z> -642.):
                f=Wall((w.x+PIVOT[0],w.z+PIVOT[1]),
                       (w.x+PIVOT[0]+w.dx*w.length,w.z+PIVOT[1]+w.dz*w.length),*PIVOT)
                for y in (2.312,5.87,9.11):
                    f.grid(.622,f.length-.622,y-.991,y+.981,max(2,round(f.length/1.88)),1,q=.145)
                f.slab(f.length*.5,11.116,f.length+.141,.517,.425,WHITE,.036)
            continue
        _eaves(w)
        east=x>-346 and -627<z< -556 and abs(w.dz)>.7
        rear=abs(x+389)<.01 and abs(z-CENTRE_Z)<2
        if j in (3,5):continue
        if w.length>55 and -628.<z<-624.:
            form.long_return(rec,form.sides(rec)[j])
        elif w.length>106 and -559.<z<-556.:
            form.south(rec,form.sides(rec)[j])
        elif not (east or rear or (z>-558.1 and x>-340.36)):
            _ribbon(w,4,z< -620)
    form.court_walls(rec)
    form.annex(rec)
    form.roof(rec)
    _east_frame()
    _conference()
    _alcove()
    _bridge()
    _court()
    form.portico(rec)
    return rec
