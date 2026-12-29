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
    # Use the two open aisles of the H forecourt. The old centrelines
    # crossed the flag base and the parked cars. Move connecting points
    # together so that the four turn-offs still share their end nodes.
    targets.update({6160574909:(-32.8,42.1),1484764454:(50.6,42.1),
                    6160574910:(-32.8,63.4),6160574911:(50.6,63.4)})
    # The fitted N west corner left just 1.47 m to the nominal
    # 14 m road. A small seaward offset on this bend leaves a verge,
    # observed railing and access behind the building. Two inferred
    # points only; do not move N, the Tanhai junction or the source map.
    for point_id in (1232916203,1232916296):
        x,z=n[point_id]
        targets[point_id]=(x-3.5,z-.42)
    for i,g in list(roads.items()):
        p=[targets.get(k,n[k]) for k in w[i]['nodes']]
        if i==135176930:
            p=[(x,z-3.37 if 49<x<95 and -3<z<0 else z) for x,z in p]
            # In the north underpass, move the former grazing lane between
            # the two rows of supports. Retain the west end and the A turn.
            from rear_grade import ROAD
            p=p[:2]+[(-33.755,-52.746),(-29.75,-53.947),(-24.68,ROAD),(25.2,ROAD),
                     (31.917,ROAD+.291),(36.735,-52.852),(40.929,-50.357)]+p[3:]
            # Bend around the two terminal pavilions; preserve the underpass.
            a=p.index(targets[1484764454])
            p=p[:a]+[(68.,49.2),(61.,48.),(55.7,44.),*p[a:a+2],
                     (-39.,44.),(-44.7,48.),(-50.8,50.)]+p[a+2:]
        if i==110496029:
            p=p[:2]+[(-70.,66.3),(-58.,65.3),(-44.,63.4),*p[2:4],
                     (56.,63.8),(69.,66.4),(89.,68.9),p[-1]]
        if i==142940655:
            # The west stand is deeper than the GIS track. Curve the
            # driving surface around its outside without moving the track.
            p=p[:4]+[(-338.6,178.),(-338.,190.),(-334.,209.),(-329.,222.),
                     (-322.,234.),(-313.,244.),(-300.,255.),p[-1]]
        if i==142891311:
            # Leave the southern research colonnade and turn inside the
            # physical boundary instead of crossing the corner of its rim.
            p=p[:7]+[(280.8,397.),(280.2,402.4),(277.,406.5),(271.5,409.),
                     (95.8,409.)]+p[9:]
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
