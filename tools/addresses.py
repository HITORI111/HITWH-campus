"""Local address corrections, relative to the measured map axes."""
from geo import *
from shapely.affinity import rotate
from shapely.geometry.polygon import orient
from shapely.geometry import box as rect
from junction import WING, RECESS, OPEN, END
DINING=174334433
DORM9=425467442
STATION=1226893270
CAINIAO='cainiao'
# Both sign and doorway use the centre and surface normal of the actual dorm entrance bay.
dorm=orient(B[DORM9].simplify(.35),1)
a,b=list(dorm.exterior.coords)[5:7]
angle=atan2(b[1]-a[1],b[0]-a[0])
tangent=cos(angle),sin(angle)
outward=sin(angle),-cos(angle)
def axis(d,side=0):
    return tuple((a[j]+b[j])/2+d*outward[j]+side*tangent[j] for j in (0,1))
def local_points(x,z,width,depth,angle):
    return rotate(rect(x-width*.5,z-depth*.5,x+width*.5,z+depth*.5),angle,use_radians=True)

# The kiosk order, angle and dimensions are configurable estimates, not new OSM attributes.
FRONT=(-184.8,-352.6,20.4,6.4,.28)
BACK=(-176.5,-365.7,18.8,7.8,.04)
def apply():
    boundary0=list(orient(Polygon(pts(DINING)).simplify(.35),1).exterior.coords)
    # Sightline is fixed by the Dorm 9 threshold, independently of the two wings.
    # Recess the central glass front, preserve an apron behind the road setback.
    from canteen_fit import PICK
    x,z,d,w=PICK[:4]
    B[DINING]=Polygon(boundary0[:7]+[
        axis(55,END),axis(WING,END),axis(WING,OPEN),
        axis(WING+RECESS,OPEN),axis(WING+RECESS,-OPEN),axis(WING,-OPEN),
        axis(WING,-9.29),axis(42.515,-10.47),
        (x+w+.215,z-.214),(x+.215,z-.214),(x+.215,z-d+.215),
        (-281.17,z-d+.215)]+boundary0[10:])
    B[STATION]=local_points(*FRONT)
    B[CAINIAO]=local_points(*BACK)
    names[STATION]='邮政 · 京东 · 饮品店'
    names[CAINIAO]='菜鸟驿站'
    assert all(B[i].is_valid for i in [DINING,STATION,CAINIAO])
    assert B[STATION].distance(B[CAINIAO])>2.5
