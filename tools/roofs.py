"""Constrained horizontal caps for the exact wall rings.

The Delaunay triangles of a point set are not the triangulation of the
polygon through these points. Join courtyard boundaries to the outer loop
with visible bridges and clip convex ears instead. Keep every wall vertex:
a cap boundary must match the walls edge-for-edge, not only by projected area.
"""
from collections import Counter
from math import hypot
from shapely.geometry import Polygon, LineString
from shapely.geometry.polygon import orient
from shapely.ops import unary_union


def _cross(a, b, c):
    return (b[0]-a[0])*(c[1]-a[1]) - (b[1]-a[1])*(c[0]-a[0])


def _bridge(p):
    loop=list(p.exterior.coords)[:-1]
    joins=[]
    for boundary in sorted(p.interiors, key=lambda r:r.bounds):
        hole=list(boundary.coords)[:-1]
        pairs=sorted((hypot(a[0]-b[0],a[1]-b[1]),i,j)
                     for i,a in enumerate(loop) for j,b in enumerate(hole))
        for _,i,j in pairs:
            segment=LineString([loop[i],hole[j]])
            if not p.covers(segment) or any(segment.crosses(v) for v in joins):
                continue
            if segment.intersection(p.boundary).equals(segment.boundary):
                joins.append(segment)
                loop=loop[:i+1]+hole[j:]+hole[:j+1]+loop[i:]
                break
        else:
            raise ValueError("no visible bridge to courtyard")
    return loop


def faces(poly):
    """Return counter-clockwise x,z triples. Refuse partial or invalid roofs."""
    if not poly.is_valid or poly.is_empty or poly.geom_type!='Polygon':
        raise ValueError("expected a valid building polygon")
    p=orient(poly,1)
    loop=_bridge(p)
    cap=[]
    # Clip the largest angle-quality candidate first to avoid sliver fans.
    while len(loop)>3:
        best=None
        for i,b in enumerate(loop):
            a,c=loop[i-1],loop[(i+1)%len(loop)]
            area=_cross(a,b,c)
            if area<=1e-7:
                continue
            quality=area/((c[0]-a[0])**2+(c[1]-a[1])**2)
            if best and quality<=best[0]:
                continue
            if any(v not in (a,b,c) and _cross(a,b,v)>=-1e-9 and
                   _cross(b,c,v)>=-1e-9 and _cross(c,a,v)>=-1e-9 for v in loop):
                continue
            best=(quality,i,(a,b,c))
        if not best:
            raise ValueError('invalid or degenerate roof contour')
        cap.append(best[2])
        del loop[best[1]]
    cap.append(tuple(loop))
    # Fail the bake at the problem building instead of silently saving a hole.
    if min(_cross(*f) for f in cap)<=1e-7:
        raise ValueError('degenerate roof triangle')
    edges=Counter((f[i-1],f[i]) for f in cap for i in range(3))
    expected=Counter((a,b) for ring in (p.exterior,*p.interiors)
                     for a,b in zip(ring.coords, list(ring.coords)[1:]))
    actual=Counter({(a,b):v-edges[b,a] for (a,b),v in edges.items() if v>edges[b,a]})
    if actual!=expected:
        raise ValueError('wall/roof boundary mismatch')
    if p.symmetric_difference(unary_union([Polygon(f) for f in cap])).area>1e-6:
        raise ValueError('roof does not cover wall footprint exactly')
    return cap
