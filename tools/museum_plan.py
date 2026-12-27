"""B70 roof plan, from the user's nearly vertical winter recording.

Coordinates are in the game's unrotated building frame. The old OSM centre
is retained. The upper shell, columns and ground-level exclusion areas
are different; the centre of the courtyard remains open all the way up.
"""
from math import sin,cos,pi
from shapely.geometry import Polygon,box as rect
from shapely.ops import unary_union
from shapely import affinity
X,Z=-19.,-129.
LEFT=.719;RIGHT=12.419
NORTH=-21.2;SOUTH=21.081
WEST=-5.569;ELBOW=-10.24
CX=-9.413;CZ=-.209
RI=6.13;RO=10.571
TX=1.034;TZ=11.372;TR=4.103
HATCH=-.43
EAVE=9.827
ARCH=4.733
GALLERY=9.327
TREAD=1.319
TOWER=rect(TX-TR,TZ-TR,TX+TR,TZ+TR)
END=rect(.718,20.604,12.458,26.267)
ROOM=rect(LEFT,NORTH,RIGHT,SOUTH)
HALL=unary_union([ROOM,rect(WEST,NORTH,LEFT+.14,ELBOW),rect(-4.76,-6.16,LEFT+.03,-.374)])
FORE=rect(RIGHT-.11,HATCH-5.24,RIGHT+4.39,HATCH+5.24)
def point(a,r):return (CX+r*sin(a),CZ+r*cos(a))
ANGLES=[pi+k*pi/72. for k in range(73)]
OUTER=Polygon([point(t,RO)for t in ANGLES]+[(1.473,CZ+RO),(1.473,CZ-RO)])
INNER=Polygon([point(t,RI)for t in ANGLES]+[(1.474,CZ+RI),(1.474,CZ-RI)])
U=OUTER.difference(INNER)
# The building map includes the approximate perimeter of the gallery.
# At street level the interior is accessible, except for the enclosed rooms.
BODY=unary_union([HALL,TOWER])
OUTLINE=unary_union([OUTER,HALL,TOWER,END,FORE])
def global_point(u,v):return [X+u,Z+v]
def ring(p):return [global_point(u,v) for u,v in p.exterior.coords[:-1]]
def apply(registry):
    registry[657768326]=affinity.translate(OUTLINE,X,Z)
    assert OUTLINE.is_valid and OUTLINE.geom_type=='Polygon'
def openings(o):
    o['thresholds']=[]
    for p,cap in [(OUTER,ARCH-.066),(END,4.61),(FORE,8.091)]:
        area=p.difference(BODY)
        for v in getattr(area,'geoms',[area]):
            if v.geom_type=='Polygon' and v.area>.02:
                o['thresholds'].append(dict(outline=ring(v),ceiling=cap))
    room=INNER.difference(BODY)
    o['court']=ring(room)
    o['gallery']=dict(center=global_point(CX,CZ),radii=[RI,RO],spring=ARCH,deck=GALLERY,
        tower=global_point(TX,TZ),width=2*TR,
        sources=['aerial 15','winter flight 10.07 s','814528380 at 81 s','358853967 at 50.60 s'])
    o['entrances']=[dict(pos=global_point(RIGHT,HATCH),normal=[1,0],family='road',confirmed=True,
        source='orientation confirmed on site; lateral offset from winter top view')]
