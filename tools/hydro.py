"""Water polygons, level differences, depth profiles and bridge centre lines.
The outlines follow the supplied photographs and the 2026 local map extract.
No lake soundings are available. Depths and low water levels are gameplay
parameters in metres. Keep every producer on these shared polygon IDs.
"""
import numpy as np
from shapely.geometry import Point,LineString,Polygon,box
from shapely.ops import unary_union
from shapely.geometry.polygon import orient
from shapely import distance,contains_xy,points
from geo import pts,roads
import songhai

SUN=107492615
MOON=142930345
WEST=657768304
SWAN=1262432761
STREAM='lilac_channel'
EAST='lilac_pool'
BOWL='west_bowl'
# Least-squares centre of the closed part of OSM footway 174342260.
_loop=np.array(roads[174342260].coords[1:-1])
_fit=np.linalg.lstsq(np.column_stack((2*_loop,np.ones(len(_loop)))),(_loop**2).sum(-1),rcond=None)[0]
CIRCLE=tuple(_fit[:2])
NAMES={SUN:'日湖',MOON:'月湖',WEST:'丁香园 · 西池',SWAN:'海棠园 · 天鹅湖',STREAM:'丁香园 · 南溪',EAST:'丁香园 · 北池',BOWL:'月湖西 · 圆池'}
# The two lobes on the central axis are on the same water plane. The five
# small park basins lie higher. The small stream remains mostly wadeable.
LEVELS={SUN:5.805,MOON:5.805,WEST:15.14,SWAN:14.108,STREAM:21.559,EAST:22.254,BOWL:8.543}
MAX_DEPTH={SUN:2.87,MOON:2.52,WEST:2.24,SWAN:2.13,STREAM:1.176,EAST:1.775,BOWL:1.258}
def soften(poly,rad=.59):
    return orient(poly.buffer(rad,quad_segs=4).buffer(-rad,quad_segs=4)
                  .buffer(-.36*rad,quad_segs=4).buffer(.36*rad,quad_segs=4).simplify(.042),1)
def p26(u,v):
    # Aerial 26 is facing west. Screen right is roughly geographic north.
    u-=500.;v-=286.
    return (-354.2+(v+.049*u)/9.92,-479.18+(-u+.049*v)/10.56)
def p23(u,v):
    # The elbow in OSM footway 657768303 independently fixes the eastern
    # rotunda and its path to the south. Image 22 looks along the long axis.
    u-=509.;v-=364.
    return (-126.439+(v+.033*u)/9.34,-480.949+(-u+.033*v)/9.34)

# Centre, full-grade radius/half-width, and whether the base is square.
LILAC_PAVILION=p23(509,364)
HAITANG_PAVILIONS=(p26(500,286),p26(721,334))
PAVILION_PADS=((LILAC_PAVILION,5.1,False),
               *((center,4.8,True) for center in HAITANG_PAVILIONS))

# Site photo 24 shows the water continuing north past OSM 1262432761.
# The eastward tail is a narrow watercourse crossing the lateral path in 26.
upper=Polygon([(-402.36,-444.0),(-409.4,-450.6),(-413.6,-465.4),(-415.3,-475.8),
        (-415.7,-488.5),(-414.,-500.35),(-411.,-506.3),(-407.,-509.3),
        (-401.61,-509.54),(-398.73,-508.07),(-395.66,-503.74),
        (-395.2,-496.04),(-396.77,-490.41),(-396.53,-484.14),
        (-394.21,-478.8),(-390.13,-473.),(-388.4,-466.41),
        (-389.33,-461.5),(-394.69,-456.34),(-397.,-449.02)])
channel26=Polygon([p26(*q)for q in [
        (63,599),(79,445),(91,342),(111,248),(150,121),(120,60),(125,-95),(269,-142),
        (374,-76),(258,1),(238,82),(195,134),(169,229),(140,351),(129,450),(108,586)]])
channel23=Polygon([p23(*q)for q in [
        (131,24),(158,32),(168,86),(165,123),(128,221),(108,281),(99,365),
        (116,404),(185,445),(223,507),(211,560),(169,580),(106,584),(76,557),
        (95,511),(69,472),(78,371),(82,284),(101,200),(140,115),(140,74)]])
north23=Polygon([p23(*q)for q in [
        (843,33),(895,1),(945,-23),(971,2),(989,57),(997,86),(948,109),
        (922,134),(886,114),(848,91),(831,64)]])
# The western end is covered by the two 2021 mapped bridge endpoints.
LAKES={
    SUN:soften(Polygon(pts(SUN)).buffer(0),1.166),MOON:soften(Polygon(pts(MOON)).buffer(0),1.115),
    WEST:soften(Polygon(pts(WEST)).buffer(0),1.092),
    SWAN:soften(Polygon(pts(SWAN)).union(upper).union(channel26).union(Point(-386.47,-478.24).buffer(7.042)),1.013),
    STREAM:soften(channel23,.457),EAST:soften(north23,.659),
    BOWL:orient(Point(*CIRCLE).buffer(7.431,quad_segs=18),1)}
for key,poly in LAKES.items():
    assert poly.geom_type=='Polygon' and poly.is_valid and not poly.interiors,(key,poly.wkt[:110])

# id, lake, centre line on dry land on both ends, width, visible finish.
BRIDGES=[
    ('swans',SWAN,[(-382.8,-460.),(-392.1,-440.92)],2.48,'red'),
    ('haitang',SWAN,[p26(76,315),p26(179,309)],2.544,'cedar'),
    ('lilac',WEST,list(roads[837836013].coords),2.965,'red'),
    ('lilac_south',STREAM,[p23(52,301),p23(146,294)],2.71,'stone-wood')]
FLOAT=(-405.39,-487.82)
def bridge_poly(a,b,width):
    return LineString([a,b]).buffer(width/2,cap_style=2)

def ease(t):
    a=np.clip(t,0.,1.)
    return a*a*(3-2*a)
def shape(h):
    """Cut each physical bed into the very same one-metre DEM the player
    samples. Sloping banks work both on foot and for future rigid objects.
    """
    for key,lake in LAKES.items():
        x0,z0,x1,z1=lake.bounds
        x0=int(np.floor(x0-13));z0=int(np.floor(z0-13))
        x1=int(np.ceil(x1+13));z1=int(np.ceil(z1+13))
        patch=h[z0+1100:z1+1101,x0+800:x1+801]
        z,x=np.mgrid[z0:z1+1,x0:x1+1]
        inside=contains_xy(lake,x,z)
        d=distance(lake.boundary,points(x,z))
        sd=np.where(inside,d,-d)
        # Hard cap follows an even course, easing into the previous garden
        # level outside the footpath. Preserve the centreline and gallery.
        shore=LEVELS[key]+.736
        rim=shore+.041*np.sin(x*.14+z*.058)+.019*np.cos(z*.29-x*.084)
        t=1.-ease((d-2.12)/(9.44 if key in (SUN,MOON) else 6.11))
        if key in (SUN,MOON):
            t*=ease((abs(x-3.)-5.612)/3.61)
            radius=np.hypot(x-songhai.CX,z-songhai.CZ)
            t*=ease((radius-35.)/7.)
        if key in (STREAM,EAST):
            t*=ease((-z-430.)/3.34)
        if key in (SWAN,WEST):
            t*=ease((-z-433.05)/3.05)
        if key==SWAN:
            # The east tip of photo 26 is close to the west pavement.
            # Preserve the full carriageway crown rather than extending
            # the riparian height into the traffic lane.
            carriage=distance(roads[110496025],points(x,z))
            t*=ease((carriage-4.92)/2.33)
        ground=patch+t*(rim-patch)
        # In the waters the first ~2.8m form a wading shelf. Beyond it,
        # variable relief sinks into the interior. The collar prevents light
        # leaking between the coping and the rendered triangulation.
        depth=MAX_DEPTH[key]
        steep=8.25 if key in (SUN,MOON) else 5.47
        modulation=.826+.119*np.sin(.145*x+.127*z)*np.sin(.251*z-.113*x)+.051*np.cos(x*.459)
        # A smooth transition through zero distance. Stopping a profile
        # abruptly at sd==0 left single dry triangles inside the coping.
        bed=LEVELS[key]-.392-(depth-.392)*modulation*ease((sd-1.75)/steep)
        fall=ease((sd+.264)/1.097)
        cut=rim+(bed-rim)*fall
        ground=np.where(sd>-.264,cut,ground)
        # Give the first meter of each bridge a level landing. Never fill
        # the water underneath just to make a second walkable plane.
        for label,i,ends,width,finish in BRIDGES:
            if i!=key:continue
            route=LineString(ends)
            dist=distance(route,points(x,z))
            amount=1.-ease((dist-width*.5-.33)/1.72)
            ground+=np.where(inside,0.,amount*(shore+.02-ground))
        patch[:]=ground

    # Keep the existing centre height and blend only the small bases into
    # the garden slope. The ungraded terrain used to emerge through the stone.
    for (cx,cz),radius,square in PAVILION_PADS:
        ix,iz=int(np.floor(cx)),int(np.floor(cz))
        u,v=cx-ix,cz-iz
        col,row=ix+800,iz+1100
        if u+v<=1.:
            datum=(1.-u-v)*h[row,col]+u*h[row,col+1]+v*h[row+1,col]
        else:
            datum=(u+v-1.)*h[row+1,col+1]+(1.-u)*h[row+1,col]+(1.-v)*h[row,col+1]
        reach=int(np.ceil(radius+4.2))+1
        dz,dx=np.mgrid[iz-reach:iz+reach+1,ix-reach:ix+reach+1]
        measure=np.maximum(abs(dx-cx),abs(dz-cz)) if square else np.hypot(dx-cx,dz-cz)
        weight=1.-ease((measure-radius)/4.2)
        patch=h[row-reach:row+reach+1,col-reach:col+reach+1]
        patch+=(datum-patch)*weight
