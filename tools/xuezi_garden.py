"""The 学子园 formal garden beside the north residence group.

The 2025 dormitory repair drawing fixes the four-by-two lawn layout and the
three-way path split.  OSM footways remain the positional anchor because the
repair drawing is a planning sheet rather than a survey.  The parallel model
view only supplies the existence of a small pavilion and a central object;
their detailed form is deliberately kept simple and in the project's existing
low-poly vocabulary.
"""
from math import cos, sin, pi

from shapely.geometry import LineString, Point, Polygon

from buildkit import box, cyl, solid, node, beam, tri, quad
from garden_grade import PAVILION
from shapely.geometry import box as rect
from geo import pts, roads

PARK = Polygon(pts(657768288))
ROUTES = []

RIM = "aaa9a5"
PAVER = 17
MAIN = 12
EDGE = 9
GRASS = 0
STONE = "d2cec4"
WHITE = "e7e4d9"
BLUE = "415c73"
WOOD = "75513e"


def _paint_path(paint, line, width, material):
    """Draw a bordered path and register its centreline for navigation."""
    line = line.intersection(PARK)
    if line.is_empty:
        return
    paint(line.buffer(width * .5 + .12, join_style=2), EDGE)
    paint(line.buffer(width * .5, join_style=2), material)
    for segment in getattr(line, "geoms", [line]):
        if segment.length > .5:
            ROUTES.append((width, segment))


def hedges(draw):
    # Eight individual clipped edges, with small reveals on each cross-axis.
    # Open the paths and leave the approach to the pavilion unimpeded.
    across=roads[657768290]
    for i,(a,b) in enumerate([(-549.,-517.74),(-514.26,-479.93),(-474.,-444.77),(-441.24,-412.13)]):
        for j,d in [(0,-1.),(1,1.)]:
            def at(x,t):
                c=across.interpolate(across.project(Point(x,-311)))
                return x,c.y+d*t
            m=(a+b)*.5
            cside=33.92
            diag=[at(a,4.44),at(a+1.4,2.95),at(m-1.82,2.95),at(m-1.82,3.93),
                  at(m+1.82,3.93),at(m+1.82,2.95),at(b-1.4,2.95),at(b,4.44)]
            draw(LineString(diag),.825,.561)
            for x,k in ((a,1.),(b,-1.)):
                stop=27.2 if (i==1 and not j and k<0) else cside
                draw(LineString([at(x,4.39),at(x,16.6),at(x+k*.88,16.6),
                                 at(x+k*.88,19.),at(x,19.),at(x,stop)]),.77,.524)
            if not (i==1 and not j):
                draw(LineString([at(a,cside),at(m-1.56,cside)]),.723,.504)
                draw(LineString([at(m+1.56,cside),at(b,cside)]),.723,.504)
            else:draw(LineString([at(a,cside),at(-489.,cside)]),.723,.504)


def _formal_paths(paint):
    # OSM gives the endpoints of both principal footways.  The red cross is
    # the enlarged central route in the repair drawing; keep its intersections
    # tied to the existing road network instead of translating the whole park.
    ns = roads[657768289]
    ew = roads[657768290]
    _paint_path(paint, ns, 3.72, MAIN)
    _paint_path(paint, ew, 3.72, MAIN)

    # Three north-south divisions produce the documented four lawn bays.  The
    # two pale side paths are an evidence-informed reconstruction of the
    # secondary routes; their exact offsets remain adjustable.
    for x in (-516.0, -443.0):
        _paint_path(paint, LineString([(x, -350.6), (x, -273.2)]), 1.86, PAVER)

    # Retain the red transverse route and the little squares at the
    # cross walks shown on plate 26. Don't overlay it with a white strip.
    for x in (-516.,-477.,-443.):
        c=ew.interpolate(ew.project(Point(x,-311.)))
        for side in (-1.,1.):
            for dx in (-11.2,11.2):
                paint(rect(x+dx-1.13,c.y+side*2.03-.66,x+dx+1.13,c.y+side*2.03+.66),MAIN)
        patch=Point(c.x,c.y).buffer(3.66) if x==-477. else rect(c.x-2.7,c.y-2.83,c.x+2.7,c.y+2.83)
        paint(patch.buffer(.13),EDGE)
        paint(patch,MAIN)


def _central_object():
    """Build the unverified central standing object as a simple landmark."""
    cx, cz = (-477.0, -310.9)
    rec = node("xuezi-garden", "学子园 · 八块草坪与十字主路", cx, cz, "landmark")
    rec.update(
        source="2025 dorm-repair plan; parallel view 26; OSM 657768288-290",
        geometry_status="four-by-two beds and paths fixed; central object form provisional",
        central_object="white standing landscape object, detail unverified",
        park_outline=list(PARK.exterior.coords),
    )
    # Low plinth and a faceted white marker retain the project's stone/ivory
    # palette without pretending that the reference identifies a sculpture.
    cyl(0, -.06, 0, 1.92, .22, "77756f", 12)
    cyl(0, .11, 0, 1.55, .12, STONE, 12)
    cyl(0, .88, 0, .52, 1.42, WHITE, 8, .31)
    solid(0, .76, 0, .88, 1.56, .88)
    box(0, 1.63, 0, .64, .16, .64, STONE, 12)


def _pavilion(paint):
    x,z=PAVILION
    assert PARK.buffer(-1.).contains(Point(x,z))
    # A continuous non-grass pad extends past the column feet. The short
    # spur reaches the main walk without cutting another grass cell in two.
    pad=rect(x-3.33,z-2.92,x+3.33,z+2.92)
    paint(pad.buffer(.22),EDGE)
    paint(pad,PAVER)
    _paint_path(paint,LineString([(x+2,z),(-476.3,z)]),1.86,MAIN)
    rec=node("xuezi-pavilion","学子园 · 北侧小亭",x,z,"landmark")
    rec.update(source="parallel view 26; fitted near the red dormitories",
               geometry_status="position approximate; no on-site dimensions")
    deck=.065
    rec['walk_surfaces']=[dict(center=[x,z],span=[5.74,4.74],y=rec['pos'][1]+deck,yaw=0.)]
    box(0,deck-.135,0,5.74,.27,4.74,STONE,12)
    for side in (-1.,1.):
        for other in (-1.,1.):
            a,b=side*2.18,other*1.73
            cyl(a,1.56+deck,b,.137,3.12,WOOD,14,.122)
            cyl(a,.182+deck,b,.22,.364,STONE,14)
            cyl(a,2.965+deck,b,.18,.16,WOOD,14)
            solid(a,1.535+deck,b,.31,3.15,.31)
            for dx,dz in [(-.69*side,0.),(0.,-.69*other)]:
                beam((a,2.535,b),(a+dx,3.088,b+dz),.058,'92634c',7)
        box(0,3.105,side*1.73,4.98,.199,.221,WOOD,12)
        box(side*2.18,3.105,0,.211,.202,4.22,WOOD,12)
    box(0,3.272,0,5.723,.14,4.72,'48596a',12)
    # Recessed soffit, shallow hipped roof and a short ridge.
    def pt(i,y):
        return [(2.985,y,2.48),(2.985,y,-2.48),(-2.985,y,-2.48),(-2.985,y,2.48)][i%4]
    for j in range(4):
        u=pt(j,3.314);v=pt(j+1,3.314)
        a=((.505 if u[0]>0 else -.505),4.256,0.)
        b=((.505 if v[0]>0 else -.505),4.256,0.)
        tri(u,v,a,BLUE,12)
        if a!=b:tri(a,v,b,BLUE,12)
        beam(u,v,.074,'294359',8)
        beam(u,a,.057,'537696',8)
        for k in range(1,14):
            def lerp(p,q):return tuple((m*(14-k)+n*k)/14 for m,n in zip(p,q))
            beam(lerp(u,v),lerp(a,b),.02,'587b96',5)
    beam((-.56,4.263,0.),(.56,4.263,0.),.079,BLUE,8)

def build(put, paint, path):
    """Add paths, restrained planting, and the two garden landmarks."""
    ROUTES.clear()
    _formal_paths(paint)
    # Scattered specimen trees, set back from the paths and low borders.
    for i,(ax,az) in enumerate([(-531,-321),(-522,-336),(-503,-329),(-491,-318),
                                (-459,-336),(-467,-322),(-418,-333),(-433,-320),
                                (-533,-285),(-527,-302),(-498,-296),(-486,-284),
                                (-468,-299),(-453,-279),(-438,-290),(-421,-300)]):
        put("tree",ax,az,.558+.137*(i%3),i*.932)
    _central_object()
    _pavilion(paint)
