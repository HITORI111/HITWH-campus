"""M north court between Mingxue and the student services building.

The location and single approach from the Gongxue side are field reports.
Aerial 09 and the 222–225 s flight predate the present lot or hide it
behind the canopy. Its rows, grade, colours and occupancy are estimates.
All coordinates in game metres, Z south. No second drive onto Xuezi.
"""
from math import cos, sin, pi
import numpy as np
from shapely.geometry import box as rect, LineString, Point
from geo import roads

EAST, WEST = -223.5, -290.5
NORTH, SOUTH = -49.25, -22.65
MID = (NORTH+SOUTH)*.5
CENTRE = (EAST+WEST)*.5
PITCH = 2.70
BAYS = 9
RADIUS = 6.20
LOT = rect(-297.65,-60.12,-216.55,-11.78)
APPROACH = roads[142930358]
JOIN = APPROACH.intersection(LineString([(-217,MID),(-207,MID)])).x
INLET = LineString([(JOIN,MID),(WEST,MID)])


def _circuit():
    corners=[(EAST-RADIUS,NORTH+RADIUS),(EAST-RADIUS,SOUTH-RADIUS),
             (WEST+RADIUS,SOUTH-RADIUS),(WEST+RADIUS,NORTH+RADIUS)]
    points=[]
    for i,(x,z) in enumerate(corners):
        for a in np.linspace((i-1)*pi/2,i*pi/2,10):
            points.append((x+RADIUS*cos(a),z+RADIUS*sin(a)))
    return LineString(points+[points[0]])


CIRCUIT = _circuit()
DRIVES = (('m_entry',6.6,INLET),('m_loop',6.2,CIRCUIT))


def grade(h):
    # Keep the two original thresholds. The old M pad had a sharp
    # shoulder immediately behind the north wing. Spread the level
    # difference across the entire court, including the rounded turns.
    from scipy.interpolate import PchipInterpolator
    z,x=np.ogrid[-67:-5,-302:-211]
    view=h[-67+1100:-5+1100,-302+800:-211+800]
    def ramp(t):
        t=np.clip(t,0.,1.)
        return t*t*(3.-2.*t)
    target=PchipInterpolator([6,10,16,23,29,36,43,49,56,62,66,67],
                              [6.92,6.96,7.24,7.72,8.06,8.56,8.97,9.34,9.74,10.14,10.29,10.29])(-z)
    target=target+.0024*(x-CENTRE)
    blend=ramp((x+302.)/7.)*ramp((-x-215.5)/10.5)*ramp((-z-7.)/5.)*ramp((z+66.)/5.)
    view+=blend*(target-view)


def _beds(site):
    # Planting flanks both banks. The walk to the service
    # arcade passes beside them without entering the turning space.
    from buildkit import solid,box
    for z in (NORTH-6.6,NORTH+6.6,SOUTH-6.6,SOUTH+6.6):
        for x in (WEST-5.3,EAST+5.3):
            site.paint(Point(x,z).buffer(1.48),0)
            site.tree(x,z,.76,False)
            for k in range(6):
                a=k*pi/3
                site.place('bush',x+.98*cos(a),z+.98*sin(a),.45+.08*(k%2),a)
    # The west walk has no vehicular continuation. A planted edge
    # gives it a visible end, interrupted by a pedestrian link.
    for z in (-47.,-24.9):
        for j in range(15):
            site.place('bush',-296.24,z+j-7,.77+.079*cos(j),j)
        for k in range(5):
            m=z+(k-2)*3.
            for s in (-1,1):
                box(*site.q(-296.24+s*.67,m,.02),.15,.258,3.017,'b9b3a6',12)
            solid(*site.q(-296.24,m,.31),1.37,.752,3.01)
    for x in (WEST-4.32,EAST+5.27):
        for z in (NORTH-1.34,SOUTH+1.34):
            site.place('avenue_light',x,z,.85,pi if x<CENTRE else 0.)


def build(place,paint):
    from buildkit import box
    from north_sites import Site
    site=Site('m_rear_parking','明学楼北侧停车场',CENTRE,MID,place,paint)
    site.rec.update(category='teaching_court',
                    source='Campus report: lot between M and student services, entrance from G side',
                    layout='Estimated rows and occupancy', entry=[JOIN,MID],
                    aisle_ids=[key for key,_,_ in DRIVES])
    footprint=LOT.buffer(-2.).buffer(2.)
    paint(footprint.buffer(1.31),17)
    paint(footprint,14)
    paint(CIRCUIT.buffer(3.92),2)
    paint(INLET.buffer(4.07),2)
    # Flared mouth meets the existing service street but stops short
    # of the pedestrian side. Real grade, no raised road collider.
    for z in (MID-2.2,MID+2.2):
        paint(LineString([(JOIN,z),(EAST,z)]).buffer(2.86),2)
    paint(rect(-301.87,MID-1.66,-294.2,MID+1.66),17)
    paint(rect(CENTRE-2.,-66.2,CENTRE+2.,-7.73),17)
    for z in (NORTH,MID,SOUTH):
        paint(rect(CENTRE-2.06,z-3.98,CENTRE+2.06,z+3.98),2)
        for j in range(7):
            a=z-.5*6.5+j
            paint(rect(CENTRE-1.51,a,CENTRE+1.51,a+.43),6)
    _beds(site)
    fills=({0,1,3,4,7},{0,2,3,5,7,8},{0,1,2,5,7},{2,4,5,6,8},
           {1,2,4,6,7,8},{1,3,6,7},{0,2,4,7},{0,1,2,5,6})
    centres=[]
    for row,z in enumerate([NORTH-6.6,NORTH+6.6,SOUTH-6.6,SOUTH+6.6]):
        for half in range(2):
            start=CENTRE+3.56 if half else CENTRE-3.56-(BAYS-1)*PITCH
            site.bays(start,z,BAYS,-pi*.5,fills[row*2+half],PITCH)
            for j in range(BAYS):
                x=start+j*PITCH
                centres.append([x,z,j in fills[row*2+half]])
                end=z+(1.83 if row%2 else -1.83)
                # Each wheel stop is local to the surface. It is lower
                # than the test car's sill and stays inside the marked bay.
                box(*site.q(x,end,.052),1.63,.109,.144,'646962',12)
                for side in (-1,1):
                    box(*site.q(x+side*.55,end,.114),.239,.016,.149,'ebbd58',20)
    site.rec['spaces']=centres
    for j in range(5):
        x=JOIN-4.5-j*1.98
        site.outline(LineString([(x,MID),(x-1.159,MID)]),.105,'e1bd69')
    # Keep this check here as explicit dimensions may change without
    # an accompanying change in the parking or road generator.
    for x,z,_ in centres:
        slot=rect(x-PITCH*.5,z-2.56,x+PITCH*.5,z+2.56)
        assert all(line.distance(slot)>width*.5 for _,width,line in DRIVES)
    site.report()
