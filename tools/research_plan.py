"""Footprints and grades for B06 and B07. Only the local game grid is
adjusted. Keep the source rings untouched for the western camera solution.
Import this module before the geometry writer is initialised.
"""
from math import hypot
import numpy as np
from shapely.geometry import Polygon
from shapely.geometry.polygon import orient
from geo import B,pts

WEST,EAST=174335473,174335474
IDS={WEST,EAST}
# Relative to the 8 m court. There are seven visible registers on the
# main wings. The two stepped galleries above belong to the central crown.
HALL=30.761
BAR=29.946
MID=21.87
LINK=8.923
AXIS=(156.24,348.43)
OSM=pts(WEST)
# Raw edge numbers are used in the photo controls. Subdivide the arcs into
# chords: each segment has a whole number of bays. The offsets are local
# normal projections in metres, not GPS measurements.
BOWS={3:(.418,(4,3)),6:(1.016,(4,4,4)),21:(.818,(3,3)),
      39:(.746,(3,3)),47:(.698,(3,3))}
def west_segments():
    for j,(a,b)in enumerate(zip(OSM,OSM[1:])):
        if j not in BOWS:
            yield j,b,a,None
            continue
        sag,parts=BOWS[j]
        dx,dz=b[0]-a[0],b[1]-a[1]
        size=hypot(dx,dz)
        def bend(t):
            # Clockwise in the XZ footprint, away from the outside.
            d=sag*4.*t*(1.-t)/size
            return (a[0]+dx*t+dz*d,a[1]+dz*t-dx*d)
        k=0
        for n in parts:
            p0=a if not k else bend(k/sum(parts))
            k+=n
            yield j,(b if k==sum(parts)else bend(k/sum(parts))),p0,n
ENVELOPE=orient(Polygon([p for _,_,p,_ in west_segments()]),1)
# The loop in front of the south wing now runs south of its entrance.
# The terrace conforms to the central wall's bearing, not the raster axes.
SX,SZ=((a+b)*.5 for a,b in zip(OSM[17],OSM[18]))
DX=OSM[18][0]-OSM[17][0]
DZ=OSM[18][1]-OSM[17][1]
C,S=DX/hypot(DX,DZ),DZ/hypot(DX,DZ)
# Counting the repeated bright nosings on the oblique 343.8 s frame
# yields about eleven on the visible flight. Riser dimensions are fitted.
STAIRS=11
STEP=.119
DEPTH=3.764
HALF=14.483
DIVIDER=HALF*3./26.
def foot(u):return 14.01-.0219*u*u
def to_south(u,v=0.):
    d=foot(u)-v
    return (SX+C*u-S*d,SZ+S*u+C*d)
def south_grade(h,x,z):
    # A short fan landing only. The west and north grades and the service
    # lane remain unchanged. The outer 3.5 m are blended into the walk.
    sl=np.s_[1100+383:1100+406,800+130:800+175]
    xx=x[:,sl[1]]-SX
    zz=z[sl[0],:]-SZ
    u=xx*C+zz*S
    d=-xx*S+zz*C
    def ease(a):
        a=np.clip(a,0.,1.)
        return a*a*(3.-2.*a)
    m=(1-ease((np.abs(u)-HALF)/3.497))*ease((d+4.36)/3.265)
    h[sl]+=STEP*STAIRS*np.clip((foot(u)-d)/DEPTH,0.,1.)*m
    return h

# The eastern arm tapers towards the middle. Its extra ten metres in
# the old envelope covered most of the eastern apron. The arc and depth
# remain estimates: only the short ends are seen at useful resolution.
NORTH=[(235.31,300.73),(245.13,300.74),(247.75,297.97),(258.46,299.419)]
OUT_N=[NORTH[-1],(255.59,311.51),(253.185,324.851),(251.975,337.18)]
BACK=[OUT_N[-1],(257.776,338.61),(257.534,358.67),(251.90,359.53)]
OUT_S=[BACK[-1],(253.052,372.152),(255.271,384.64),(258.391,396.642)]
SOUTH=[OUT_S[-1],(247.54,400.91),(245.42,398.55),(235.24,399.31)]
IN_S=[SOUTH[-1],(231.441,387.953),(228.858,376.597),(227.491,365.24)]
IN_N=[(227.931,332.59),(229.156,322.863),(231.359,312.137),NORTH[0]]
# The connector uses the original edge of the main block and remains a
# separate solid. A glimpse of a white upper line in the distant aerial
# alone cannot establish a walk-through opening or bridge underneath.
E=pts(EAST)
def wall_x(z):
    a,b=OSM[29],OSM[32]
    return a[0]+(b[0]-a[0])*(z-a[1])/(b[1]-a[1])
MIDDLE=[IN_S[-1],E[15],E[14],E[13],E[12],
        (wall_x(E[11][1]),E[11][1]),(wall_x(E[10][1]),E[10][1]),
        E[9],E[8],E[7],E[6],IN_N[0]]
SECTIONS=[NORTH,OUT_N,BACK,OUT_S,SOUTH,IN_S,MIDDLE,IN_N]
CURVE=[p for row in SECTIONS[:-2] for p in row[:-1]]
CONNECT=[p for row in SECTIONS[-2:] for p in row[:-1]]
EAST_BASE=orient(Polygon(CURVE+CONNECT),1)
EAST_BAR=orient(Polygon(CURVE+[IN_S[-1]]+IN_N[:-1]),1)
EAST_MID=orient(Polygon(MIDDLE[:5]+MIDDLE[7:]),1)
def apply():
    B[WEST]=ENVELOPE
    B[EAST]=EAST_BASE
    assert all(p.is_valid for p in (ENVELOPE,EAST_BASE,EAST_BAR,EAST_MID))
    assert ENVELOPE.intersection(EAST_BASE).area<1.e-6
    # The nominal <6 mm offset to the old intermediate vertices vanishes
    # on the same simplification used for both physical shells.
    assert ENVELOPE.distance(EAST_BASE)<.01
    assert ENVELOPE.simplify(.35).distance(EAST_BASE.simplify(.35))<.001
    assert EAST_BAR.intersection(EAST_MID).area<1.e-6
    for upper in (EAST_BAR,EAST_MID):
        assert upper.difference(EAST_BASE.simplify(.35)).area<.01
