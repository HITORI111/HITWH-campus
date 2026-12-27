"""Stoop contacts for the red-roof houses and the paved area against B38.

Only the photographic side of the parking rows can be tied to the film.
Depth and occupancy are approximate. No imagined road is added to the map.
"""
from math import hypot
import numpy as np
from shapely.geometry import box as rect,Point,LineString
from shapely.ops import unary_union
from geo import B,roads

# The hillside relies on the actual existing footprints, independent of
# buildkit: elevation evaluation precedes creation of all the scene nodes.
HOUSES=(288411832,288411958,288412043,288412132,288412172,288412232,288412257,288412264,288412330)
ROW=(287735363,287735368,287735510,287735569,287735597,287735746,287735763,287735976)

def grade(h,x,z):
    """Restore wall-foot contact, not a single horizontal pad for the group.

    Stay on the source road cross sections. Retain the datum at each
    centroid; soften only the last few metres under and beside the walls.
    """
    from shapely import distance,points
    def weight(v):
        t=np.clip(v,0.,1.)
        return t*t*(3.-2.*t)
    for key in HOUSES+ROW:
        b=B[key]
        x0,z0,x1,z1=b.bounds
        sl=np.s_[1094+int(z0):1107+int(z1),794+int(x0):807+int(x1)]
        xx,zz=np.broadcast_arrays(x[:,sl[1]],z[sl[0],:])
        pts=points(xx,zz)
        u,v=b.centroid.coords[0]
        cx,cz=u+800,v+1100
        fx,fz=cx%1,cz%1
        a=h[int(cz):int(cz)+2,int(cx):int(cx)+2]
        level=(a[0,0]*(1-fx)+a[0,1]*fx)*(1.-fz)+(a[1,0]*(1.-fx)+a[1,1]*fx)*fz
        reach=weight((5.96-distance(b,pts))/4.51)
        for road in roads.values():
            if road.distance(b)<11.6:
                reach*=weight((distance(road,pts)-3.59)/2.635)
        h[sl]+=reach*(level-h[sl])

def build(place,paint,ways):
    from north_sites import Site
    site=Site('taoyuan-apron','桃苑 · 操场侧楼前停车带',-246.,335.,place,paint)
    site.rec.update(category='residential_forecourt',basis='39456868193 at 7.50 s and aerial 02, row locations fitted',
                    route_checks=[],rows=[])
    drive=unary_union([g.buffer(w*.5+.022)for w,g in ways if w>=6])
    walls=unary_union([B[k]for k in ROW+HOUSES])
    def patch(p,k):
        p=p.difference(walls).difference(drive)
        if not p.is_empty:paint(p,k)
    # South-facing salmon brick strip visible along the lower openings.
    for key in (287735976,287735763,287735363,287735569):
        x0,z0,x1,z1=B[key].bounds
        patch(rect(x0-.84,z1-.29,x1+.87,z1+3.86),9)
        patch(rect(x0-.63,z1-.27,x1+.56,z1+3.679),12)
    # Oblique video shows three slender divisions running towards B38.
    # End the bays before both transverse walks. Keep the connecting lane.
    apron=rect(-275.54,311.31,-214.16,359.85).buffer(-1.368).buffer(1.368)
    patch(apron.buffer(.236),9)
    patch(apron,14)
    patch(rect(-275.58,308.233,-200.18,312.261),17)
    patch(rect(-275.58,356.1,-213.74,359.81),17)
    patch(rect(-275.58,352.32,-268.42,364.39),14)
    patch(rect(-231.39,354.089,-224.46,364.46),14)
    patch(rect(-277.23,376.84,-135.16,382.385),17)
    for x in (-272.12,-200.452,-141.46):
        patch(rect(x-1.224,370.1,x+1.224,380.285),17)
    for x in (-264.65,-248.79,-232.92):
        bed=rect(x-1.36,316.34,x+1.36,350.55).buffer(-1.297).buffer(1.297)
        patch(bed.buffer(.167),9)
        patch(bed,0)
        for k in range(6):
            site.tree(x+.097*(-1)**k,318.31+k*6.04,.786+.032*(k%3),False)
    # These stripes and parked cars are game props. The aerial image
    # cannot identify exact painted stall numbers or parked vehicles.
    for x,occupied in ((-272.39,[2,4,6,7,9]),(-260.23,[1,3,7,8,10]),
                       (-244.41,[2,5,7,10]),(-228.46,[0,3,6,7]),(-216.97,[3,6,9])):
        site.bays(x,319.19,11,0,set(occupied),2.728)
        site.rec['rows'].append([x,319.19,11,2.728])
    # Parking recess at the eastern end of B29, between the wall and
    # existing drive. It is short, separate from the through footway.
    patch(rect(-137.45,378.55,-127.21,398.367),14)
    site.bays(-134.,384.81,4,0,{0,2,3},2.705)
    # Verify with both directions of the actual character controller.
    for a,b in [((-256.1,313.),(-256.1,356.8)),((-222.71,356.9),(-222.71,312.83)),
                ((-268.1,310.25),(-212.41,310.25)),((-264.76,378.58),(-147.,378.58))]:
        site.rec['route_checks'].append([a,b])
    site.report()
