"""Main building north approach, common game grid. The model album and
field description constrain topology, not the as-built metres. The third-
storey landing, approach grade and stair counts are tunable independently.
"""
from math import sin,cos,pi
from shapely.geometry import LineString,Point,Polygon,box
import numpy as np

AXIS=9.54
WALL=-47.0
WIDTH=15.84
WEST=AXIS-WIDTH*.5
EAST=AXIS+WIDTH*.5
ROAD=-54.386
ROAD_Y=9.2
FOOT=-61.26
BRIM=-64.06
PLATFORM=-71.55
HALF=WIDTH*.5
DECK=16.916
LAND=DECK+.741
PARK=DECK+.569
BASE_RUN=1.995
BASE_TOP=-48.725
FLIGHT=BASE_TOP-BASE_RUN
PLAZA=-68.83
STAIR=1.92
PATH=[(AXIS,PLATFORM),(10.11,-82.06),(10.95,-99.82),(11.13,-112.29),(11.05,-121.28),(11.41,-134.),(11.96,-163.25)]
# The east branch curves back from the lower access road, then follows the
# orchard rim. Anchor it in the visible gap between the north wing and A.
SIDE=[(44.10,-48.43),(48.27,-53.44),(52.47,-60.37),
      (52.84,-66.41),(48.15,-71.04),(38.51,-73.57),(27.21,-72.91),(18.31,-71.79),(10.1,-71.83)]
SLOPE=LineString(SIDE)
SPUR=LineString([(11.11,-112.14),(21.75,-111.76),(36.89,-110.72),(52.21,-103.61),(68.19,-92.46)])
ARC=LineString([(9.5,-72.71),(22.84,-77.69),(34.52,-81.96),(37.5,-88.73),(34.02,-93.37),
                (27.14,-95.74),(18.02,-93.15),(10.46,-88.48)])
def grade(h,x,z):
    from shapely import points,distance,line_locate_point
    from scipy.interpolate import PchipInterpolator
    sl=np.s_[1100-124:1100-41,800-77:800+87]
    xx,zz=np.broadcast_arrays(x[:,sl[1]],z[sl[0],:])
    def ease(t):
        a=np.clip(t,0.,1.)
        return a*a*(3-2*a)
    off=np.abs(xx-AXIS)
    z0=-zz
    # A street cut into the slope with a masonry abutment over the centre
    # and earth banks on both sides. Do not drape the road onto the deck.
    extent=ease((z0-41.1)/6.2)*(1.-ease((z0-84.)/31.))*(1.-ease((off-44.)/23.))
    steep=1.-ease((off-HALF+.08)/8.73)
    t=ease((z0-60.34)/19.62)
    growth=ease((z0-74.28)/9.52)
    outside=ROAD_Y+.03*t+(PARK-ROAD_Y-.03)*t
    # The shoulder wall conceals this short grade where the bridge is seated.
    # The top of the abutment is flat to avoid a step along the deck edge.
    core=ROAD_Y+(DECK-ROAD_Y)*ease((z0-61.898)/2.087)
    core+=(PARK-DECK)*np.clip((z0+PLAZA)/STAIR,0.,1.)
    target=outside+(core-outside)*steep
    # Bench the route and retain a gentle rise into the original museum pad.
    target+=(17.0-PARK)*ease((z0-77.)/27.)*growth
    # Connect the two levels through the side garden independently of the stairs.
    pt=points(xx,zz)
    r=distance(SLOPE,pt)
    u=line_locate_point(SLOPE,pt)
    knots=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(np.array(SIDE),axis=0),axis=1))]
    profile=PchipInterpolator(knots,[9.20,9.28,10.43,11.751,12.969,14.768,16.536,17.461,PARK])
    ascent=profile(u)
    branch=(1.-ease((r-1.765)/6.11))*ease((xx-17.72)/7.97)
    target+=branch*(ascent-target)
    # Keep the crest bounded where it meets parallel paths. No step in the
    # originally level ring road or at A's northwest corner.
    h[sl]+=extent*(target-h[sl])
    return h

def pavers(paint,ways):
    from shapely.ops import unary_union
    paved=unary_union([line.buffer(w*.5)for w,line in ways if w>=6.])
    def slab(p,k):paint(p.difference(paved),k)
    # Width of the through lane, edge strips and walks remain independent.
    slab(box(-7.42,-61.38,27.,-46.91),11)
    slab(box(WEST-.92,-72.293,EAST+.92,FOOT-.22),11)
    slab(LineString(PATH).buffer(3.585,join_style=1,cap_style=2),3)
    for route,width in [(SLOPE,3.071),(SPUR,2.762),(ARC,2.432)]:
        slab(route.buffer(width*.5,join_style=1),17)
    slab(Polygon([(8.882,-67.55),(-1.47,-67.247),(-17.342,-69.043),(-30.41,-75.391),
                  (-40.66,-80.351),(-42.31,-82.93),(-29.839,-78.825),(-16.963,-72.416),(-1.488,-70.324),(8.656,-70.422)]),17)
    slab(box(-.336,-105.26,7.921,-90.44),15)
    # Repeated red inlays and perpendicular stone courses on the upper path.
    for j in range(18):
        z=-79.655-4.46*j
        x=10.112+(-82.06-z)*.026
        if -137<z< -127:continue
        for off in (-1.,1.):
            poly=LineString([(x-.849,z+off*.849),(x+.849,z-off*.849)])
            slab(poly.buffer(.144,cap_style=2),12)
    for j in range(4):
        z=-73.27-1.616*j
        slab(box(6.72,z,13.41,z+.249),17)
    # The carriageway continues east to A; stripes stay on the asphalt.
    for v in [-3.213,3.213]:
        line=LineString([(-30.,ROAD+v),(23.8,ROAD+v)])
        paint(line.buffer(.074),6)
