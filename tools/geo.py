from shapely.geometry import Polygon,Point,LineString,box
from shapely import make_valid
from shapely.ops import unary_union
import json, math
from pathlib import Path
from math import sin,cos,radians,atan2,pi,sqrt,hypot
ROOT=Path(__file__).resolve().parent.parent
a=json.load(open(ROOT/'sources/osm.json'))
theta=radians(26.0)
c,s=cos(theta),sin(theta)
def to_local(lon,lat):
 x,z=(lon-122.077975)*88400,(37.529013-lat)*111000
 return (x*c+z*s+14,z*c-x*s)
def gps(x,z):
 return (122.077975+((x-14)*c-z*s)/88400,37.529013-((x-14)*s+z*c)/111000)
n={o['id']:to_local(o['lon'],o['lat']) for o in a if o['type']=='node'}
w={o['id']:o for o in a if o['type']=='way'}
t=lambda o:o.get('tags',{})
def pts(i):return [n[v] for v in w[i]['nodes']]
boundary=Polygon(pts(1262432768)+pts(1262432767)[1:])
ws={i:o for i,o in w.items() if boundary.covers(Point(*[sum(k)/len(k) for k in zip(*pts(i))]))}
B={i:Polygon(pts(i)).buffer(0) for i,o in ws.items() if 'building' in t(o) and pts(i)[0]==pts(i)[-1]}
B[6302554]=Polygon(pts(424022195),[pts(424022196)])
B[17344858]=Polygon(pts(1226893267)+pts(1262432760)[1:])
names={i:t(w.get(i,{})).get('name','') for i in B}
names[17344858]='探海楼'
VARIANTS=json.loads((ROOT/'tools/site_variants.json').read_text())
# Omitted records are retained as source geometry. This affects every
# system, including generated wall collision, tree exclusion and chart.
OMITTED={int(i):B.pop(int(i)) for i,entry in VARIANTS.items() if not entry["include"]}
roads={i:LineString(pts(i)) for i,o in w.items() if 'highway' in t(o) and LineString(pts(i)).intersects(boundary)}
def pr(p):return list(map(round,p))

# Only the derived driving paths change. Keep pts(), the node table and
# the source OSM file untouched for registration / displacement checks.
def _fit_edges():
    # Intersections shared by 学苑支路, 槐云路 and the link along 五公寓.
    # Keep the paved WIDTH clear of both façades, not just the centreline.
    targets={1563921430:(-210.2,51.24),1563921045:(-210.25,-13.48),
             1563921125:(-213.45,-89.95),1850432817:(-146.4,-89.36),
             1563921058:(-213.55,-123.18)}
    for i,g in list(roads.items()):
        p=[targets.get(k,n[k]) for k in w[i]['nodes']]
        if i==657768308:
            # Project 5666105 adds a lift to the west gable. The old
            # 7 m access-lane envelope overlaps its nominal shaft by 1.21 m.
            # Hold both junctions fixed and ease around the new projection.
            for j,dx in ((1,-.54),(2,-1.41),(3,-2.674),(4,-1.47)):
                p[j]=(p[j][0]+dx,p[j][1])
        if i==135176930:
            p=[(x,z-3.37 if 49<x<95 and -3<z<0 else z) for x,z in p]
        if i==1226893279:
            p=[(x-1.18,z-.92) if -438<x<-432 and 38<z<43 else (x,z) for x,z in p]
            # Retain the surveyed endpoints, ease the tight corner away from A.
            a,b=p[-2:]
            p.insert(-1,(a[0]*.14+b[0]*.86-1.117,a[1]*.14+b[1]*.86-.971))
        if i==135176921:
            # A very small correction around the front corner at B48.
            # Keep the road width and both public path endpoints intact.
            ux,uz=p[1][0]-p[0][0],p[1][1]-p[0][1]
            a,b=p
            p=[a]+[(a[0]+t*ux-.239*q,a[1]+t*uz-.594*q)
                   for t,q in ((.13,.0),(.23,.28),(.395,1.),(.561,1.),(.762,.38),(.884,.0))]+[b]
        if i==1262432757:
            # End of an older road that now runs into the estimated 14A pad.
            from shapely.ops import substring
            g=LineString(p)
            p=list(substring(g,0,g.length-7.25).coords)
        if i==142917707:
            # Local 55 cm setback near Dorm 2. Leave the activity strip alone.
            p=p[:2]+[(g.interpolate(g.project(Point(-305,z))).x-d,z)
                      for z,d in [(-109,.46),(-157,.62),(-177,.19)]]+p[2:]
        roads[i]=LineString(p)
_fit_edges()
