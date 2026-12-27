"""Central housing district. Pixel traces on the municipal plan, with the
2025-07-22 repair drawing as common local grid, and a separate file of
frontage dimensions. The relationship to OSM has several metres of error.
Keep the survey input immutable; do not silently snap a footprint to asphalt.
"""
import numpy as np
from math import sin,cos,pi,atan2
from shapely.geometry import Polygon,Point
from shapely.geometry.polygon import orient
from shapely.affinity import translate
from geo import B,pts,names
import seven
ORIGIN=(43,2524)
KEY={3:155225091,14:174336463,11:174336460,12:174336461,2:155225090,
     15:174336464,39:287830610,40:287830633,8:174335476,76:6302554}
# Positions in dorm-repair.jpg, all relative to ORIGIN.
# For B12 the plan loses the NW contour at the edge of the white overprint.
# We retain that wall from the base map and constrain the wing depth below.
TRACE={
  3:[(885.2,981.1),(886,1012.8),(781.5,1015.3),(780.7,983.6)],
  14:[(732.6,919),(733.7,954.1),(669.5,955.7),(669.5,961.2),(601.9,963),(601,929.4),(657,927.3),(656.9,921)],
  11:[(812.7,808.3),(813.3,844.7),(667.9,848.5),(667.1,812.1)],
  15:[(824.1,569.2),(856,589.5),(804.2,673.8),(771.8,655.1)],
  40:[(1084.1,748.6),(1144.4,747.7),(1144.7,776.8),(1084.4,777.7)],
  39:[(1078,801.4),(1145.3,799.8),(1147.4,899.4),(1058.4,901.3),(1057.9,869.8),(1087.2,869.2),(1087,860.4),(1079.3,860.4)],
  8:[(875.4,852.3),(915,851.4),(934.4,832.6),(933.5,797.3),(1030.9,795.2),(1033.3,901.9),
     (943.1,903.9),(943.2,908.8),(913.4,909.5),(913.2,896.4),(876.4,897.6)],
  2:[(864.9,1165.5),(747.9,1109.3),(767.1,1067.9),(863.7,1114.4),(862.2,1061.5),(905.5,1060.3),(906.5,1144.5)],
  76:[(533.6,1084.8),(573.6,1005.6),(721.1,1081.9),(681.8,1158.3)],
}
# The light well is much longer than the 38 m OSM cutout. Trace the OUTER
# rim of the paired dark lines, leaving the inner rim for the eaves.
SHAFT=[(558,1069),(575,1035.5),(695.4,1096),(678.7,1129.1)]
# Principal stairs and secondary steps. Locations describe the plan only,
# not which doors are accessible today.
STAIRS={3:((834,1015),(780,993)),14:((680,957),(601,950),(734,937)),
    11:((740,847),),2:((805,1086),),39:((1103,900),(1102,801)),8:((929,909),(951,797),(1015,795))}
def project(a,b):
    return np.asarray(seven.local((a+ORIGIN[0]-274)*1410./497.,(b+ORIGIN[1]-3130)*1410./497.))
def back(x,z):
    dx,dz=x-seven.REF[0],z-seven.REF[1]
    return np.asarray([274-ORIGIN[0]+532*497/1410+(dx*seven.c-dz*seven.s)*2.444,
                       3130-ORIGIN[1]+539*497/1410+(dx*seven.s+dz*seven.c)*2.444])
def shape(seq):
    return orient(Polygon([project(*v)for v in seq]),1)
def fitted():
    from shapely.affinity import rotate,scale
    trace={k:shape(seq) for k,seq in TRACE.items()}
    # For 4, the measured centre of the eastern lift aligns with an exposed
    # gable. Use the 6-floor gross area as a check, not a survey of net area.
    old=orient(Polygon(pts(KEY[12])),1)
    a=-.464
    origin=old.centroid
    rect=rotate(old,-a,origin,use_radians=True)
    slim=scale(rect,.981,.87,origin=origin)
    trace[12]=rotate(slim,a,origin,use_radians=True)
    # Keep the through-arcade aligned with the accessible approach on both
    # sides. Rotate the service court into its two projecting end frames.
    p=shape(SHAFT)
    # Match the Xuezi axis at the doors while retaining the measured aspect.
    mid=(-254.5727,-84.3039)
    def local(a,b):
        return mid[0]+a-.024*b,mid[1]+.024*a+b
    def ring(a,b):
        return [local(-a,b),local(-a,-b),local(a,-b),local(a,b)]
    def width(p):
        v=np.asarray(p.exterior.coords)
        return np.linalg.norm(np.diff(v,axis=0),axis=1).reshape(2,2).mean(axis=0)
    depth,length=width(trace[76])
    lower,slot=width(p)
    trace[76]=orient(Polygon(ring(length/2,depth/2),[ring(slot/2,lower/2)]),1)
    # The underside of the 6th hall's lift leaves a narrow opening here.
    # Keep B15 clear of that proposed return; do not join the buildings.
    trace[15]=translate(trace[15],.774,2.43)
    # Constrain the western end to the footway without widening the L-wing.
    trace[2]=translate(trace[2],1.697,-.627)
    return trace

def apply():
    for k,p in fitted().items():
        assert p.is_valid and len(p.interiors)==(1 if k==76 else 0)
        B[KEY[k]]=p
    names[KEY[15]]='四、六公寓间窄楼'
    names[KEY[40]]='陶瓷实验室北侧小楼'


def terrain(h,x,z):
    """Partly bench pads at the two long grades. Keep a sloping plinth
    where the local ground runs downhill, not a flat rebuild of the hill."""
    from shapely import distance,points
    from geo import roads,t,w
    from shapely.ops import unary_union
    paths=[g for i,g in roads.items() if t(w[i]).get('highway') in ('service','unclassified','secondary')]
    road=unary_union([g for g in paths if g.intersects(Polygon([(-310,-310),(-83,-310),(-83,-60),(-310,-60)]))])
    for k,p in fitted().items():
        if k in (15,76):continue
        minx,minz,maxx,maxz=p.bounds
        mask=np.s_[1086+int(minz):1115+int(maxz),786+int(minx):815+int(maxx)]
        xx,zz=np.broadcast_arrays(x[:,mask[1]],z[mask[0],:])
        pt=points(xx,zz)
        d=distance(p,pt)
        def ease(q):
            a=np.clip(q,.0,1.)
            return a*a*(3.-2.*a)
        factor=ease((distance(road,pt)-4.9)/4.22)*(1.-ease((d-2.6)/9.7))
        datum=h[1100+round(p.centroid.y),800+round(p.centroid.x)]
        # Preserve part of the natural slope all the way to the wall.
        h[mask]+=factor*(datum-h[mask])*(.68 if k in (8,39)else .504)
    return h

def pavement(ways,paint):
    """Trace the visible paths on the repair plan. Small spurs link the
    base-map walk to the actual treads. Pavement edges stop at the asphalt.
    """
    from shapely.geometry import LineString
    from shapely.ops import unary_union
    tar=unary_union([p.buffer(width*.5) for width,p in ways if width>=6])
    def lane(coords,width,mat=17):
        line=LineString([project(*x)for x in coords])
        swath=line.buffer(width*.5,cap_style=2,join_style=2)
        paint(swath.difference(tar),mat)
    # House 2 has a walk on either side of the long wall. House 1 is
    # reached by the east link at its gable and by the rear of 5.
    for pts,d in [
      ([(555,966),(574,974),(606,979),(682,975),(727,973),(759,969)],3.37),
      ([(681,953),(682,977)],7.834), ([(592,972),(590,925),(599,912),(759,908)],2.478),
      ([(734,936),(758,935)],4.092), ([(831,1044),(833,1012)],6.962),
      ([(765,993),(786,993)],4.518), ([(772,1030),(787,1027),(920,1024),(934,1016)],2.714),
      ([(740,842),(741,875)],6.398), ([(651,868),(655,798),(660,786),(833,782),(844,785)],2.934),
      ([(664,793),(658,725),(704,723),(737,710)],2.864),
      ([(753,764),(816,762),(834,760),(852,769)],2.862),
      ([(817,737),(817,764)],5.811), ([(806,1088),(813,1067),(814,1046)],4.974),
      ([(701,1096),(760,1124)],4.968),
      ([(851,922),(879,934),(931,932),(1034,932),(1053,927),(1063,917),(1147,918),(1171,900)],3.084),
      ([(946,805),(945,779),(1101,778),(1101,808)],4.382),
      ([(1014,800),(1014,774)],4.011),
      ([(1106,896),(1107,920)],6.933),
      ([(1048,929),(1046,819),(1054,793),(1115,791),(1152,791),(1174,778)],3.377),
      ([(925,910),(925,941)],8.946),
      ([(755,678),(794,687),(821,657),(865,614)],2.153)
    ]:lane(pts,d)
    # A generous paved threshold at the dining room. The western triangle
    # and rear corner remain green rather than filling the whole yard.
    for pts,mat in [
        ([(863,847),(949,846),(950,918),(1036,919),(1039,937),(881,938),(866,926)],15),
        ([(665,956),(701,955),(704,977),(659,979)],3),
        ([(808,1012),(856,1011),(861,1034),(808,1037)],11),
        ([(733,842),(748,843),(753,879),(725,879)],11)]:
        q=Polygon([project(*p)for p in pts])
        paint(q.difference(tar),mat)
    # Keep the full entrance to the low shelter permeable.
    p=B[1226934978]
    paint(p.buffer(1.655,join_style=2),17)
    a,b=p.centroid.coords[0]
    trail=LineString([(a,b),(a+25,b+1.8),(a+51,b+1.33),(a+83,b+4.19)])
    paint(trail.buffer(1.258).difference(tar),17)

