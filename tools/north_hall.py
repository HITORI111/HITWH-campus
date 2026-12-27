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
H = 16.6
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
    p=B[ID].difference(OPEN)
    assert p.is_valid and p.geom_type=='Polygon' and not p.interiors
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
        if north:
            for k in range(3,rows+1):
                w.slab(length*.5,k*pitch-1.47,length*.66,.33,1.9,WHITE,.8)


def _east():
    """White projecting portal, two-storey glass bay, and three slender piers."""
    # Blank end-wall returns with short horizontal reveals (photo 32).
    for z,side in [(-562.41,-1),(-620.81,1)]:
        _block(-333.07,7.26,z,.97,18.7,9.315 if side==-1 else 7.315,WHITE,collision=True)
        if z>-600.:
            for j in range(4):
                for h in (1.83,3.11):
                    _block(-332.555,h+j*3.68,z+side*1.681,.12,.357,3.054,'34414b',37)
        for j in range(10):
            _block(-332.56,j*1.616,z,.046,.037,6.31,'979391',12)
    # Side bay entirely outside the walkable aperture. Face east, hence +u is +Z.
    facade=Wall((-332.9,-580),(-332.9,-563.92),*PIVOT)
    facade.grid(.8,15.62,1,14.93,9,7,q=.173)
    for h in [3.93,8.06,12.22]:
        facade.slab(8.23,h,15.7,.45,.82,WHITE,.32)
    # Deeply framed cantilevered conference window on the left in #32.
    for h in [3.24,11.39]:
        _block(-331.94,h,-574.94,5.966,1.486,10.332,WHITE,collision=True)
    for z in [-579.59,-570.29]:
        _block(-331.94,7.29,z,5.981,8.68,1.034,WHITE)
    bay=Wall((-331.62,-579.395),(-331.62,-570.533),*PIVOT)
    bay.grid(.01,8.83,3.54,11.12,6,4,q=.23)
    bay.slab(4.43,7.44,8.96,.4,.55,STONE,.73)
    for k in range(9):
        bay.slab(.18+1.057*k,4.07,.048,1.04,.066,BRONZE,1.33)
    bay.slab(4.42,4.58,8.81,.058,.062,BRONZE,1.33)
    # Recessed north flank is also open at ground level. The floors above
    # step back to an inner line of glazing. No column spans the centre.
    for col in range(4):
        for row in range(3):
            _block(-345.6,4.738+row*1.692,-605.684-col*1.266,.18,.404,.399,'253641',37)
    for z in (-605.83,-610.29,-614.87):
        _block(-333.44,7.54,z,1.06,16.65,1.16,WHITE,collision=True)
        _block(-333.44,.425,z,1.37,.85,1.42,SHADE)
        _block(-333.44,14.44,z,1.43,.49,1.48,STONE)
    for h in [4.41,8.29,12.16]:
        _block(-340.82,h,-610.39,12.97,.557,11.4,WHITE,collision=True)
    _block(-339.18,9.68,-610.47,9.22,10.64,11.02,'344b5d',1,collision=True)
    side=Wall((-334.54,-616),(-334.54,-604.9),*PIVOT)
    side.grid(0,11.1,4.59,14.72,6,6,q=.042)
    # Continuous east frame. Only this overhead strip crosses the entry.
    _block(-333.7,15.61,-592,4.22,2.29,67.83,WHITE,collision=True)
    _block(-333.7,16.814,-592,4.37,.17,68.05,STONE)
    _block(-340.2,15.73,-610.73,13.22,2.06,10.86,WHITE,collision=True)


def _bridge():
    # Round skylight: genuine open hole above the covered walkway.
    slab=orient(CANOPY.difference(OCULUS),1)
    _shell(slab,14.87,16.64,'cfdee0',WHITE,'c1c5bd')
    # Break the white sheet roof into panels, clipping seams at the opening.
    from shapely.geometry import LineString
    for i in range(-9,10):
        z=CENTRE_Z+1.38*i
        line=LineString([(-350.93,z),(-335.96,z)]).difference(OCULUS.buffer(.14))
        for part in getattr(line,'geoms',[line]):
            if part.length<=0:continue
            _block(part.centroid.x,16.65,z,part.length,.029,.045,'95acb4')
    for k in range(48):
        def rim(j,r,h):return _v(-340.5+r*cos(j*pi/24),h,CENTRE_Z+r*sin(j*pi/24))
        quad(rim(k,3.5,16.98),rim(k+1,3.5,16.98),rim(k+1,3.77,16.98),rim(k,3.77,16.98),WHITE)
        quad(rim(k,3.5,14.9),rim(k+1,3.5,14.9),rim(k+1,3.5,16.98),rim(k,3.5,16.98),SHADE)
        quad(rim(k,3.77,16.62),rim(k,3.77,16.98),rim(k+1,3.77,16.98),rim(k+1,3.77,16.62),STONE)
    for j in range(48):
        def glass(k,d,h):return _v(-340.5+d*cos(k*pi/24),h,CENTRE_Z+d*sin(k*pi/24))
        quad(glass(j,3.719,16.951),glass(j+1,3.719,16.951),glass(j+1,3.719,17.854),glass(j,3.719,17.854),'384d61',37)
        beam(glass(j,3.719,17.907),glass(j+1,3.719,17.907),.063,'728495',6)
        if not j%2:beam(glass(j,3.764,17.843),glass(j,3.764,16.949),.046,SHADE,4)
    for z in [-582.47,-586.72,-598.28,-602.53]:
        _block(-342.67,14.75,z,15.15,.26,.42,'c5ccd0')
        for x in [-337.9,-346.6]:
            cyl(*_v(x,14.57,z),.22,.104,'fff1d1',10,kind=2)


def _court():
    # Recessed glazed cross-wing bounds the open court. The large recess
    # is not blocked by the old OSM facade or an invisible box.
    back=Wall((-389,-605),(-389,-580),*PIVOT)
    back.grid(.04,24.96,.28,16.25,18,8,q=.079)
    for h in [.25,4.14,8.29,12.42,16.42]:
        back.slab(12.5,h,24.91,.47,1.16,WHITE,.36)
    for k in range(4):back.slab(.46+k*8.01,H*.5,.68,H,.97,WHITE,.34)
    for z in [-583.28,-601.72]:
        for x in (-366.45,-379.66):
            _block(x,.22,z,8.7,.54,2.72,'b5b8b2',collision=True)
            _block(x,.501,z,8.35,.13,2.47,'71503c')


def build():
    apply()
    outer=B[ID]
    rec=node(ID,'N楼',*PIVOT)
    base=min(ground(x,z) for x,z in outer.exterior.coords)-ground(*PIVOT)-3.8
    import ning_details as form
    form.volume(rec,outer,base)
    for w,x,z in _edges(outer):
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
        if w.length>106 and -559.<z<-556.:
            form.south(rec,form.sides(rec)[8])
        elif not (east or rear or (z>-558.1 and x>-340.36)):
            _ribbon(w,4,z< -620)
    form.annex(rec)
    form.roof(rec)
    _east()
    _bridge()
    _court()
    form.portico(rec)
    return rec
