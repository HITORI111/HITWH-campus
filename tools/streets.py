"""Road sections fitted to imagery; all widths are estimates, not surveyed."""
from buildkit import *
from shapely.geometry import box as rect
from shapely.ops import substring

DRIVE=110496025
WALK=142917707
MOTOR=9.0
PROMENADE=19.0
def at(id,z):
    path=roads[id]
    for (a,b),(c,d) in zip(path.coords,list(path.coords)[1:]):
        if min(b,d)<=z<=max(b,d) and d!=b:return a+(c-a)*(z-b)/(d-b)
    raise ValueError((id,z))
def strip(id,x1,x2,z1,z2):
    zs=np.linspace(z1,z2,round((z2-z1)/3)+2)
    return Polygon([(at(id,q)+x1,q) for q in zs]+[(at(id,q)+x2,q) for q in zs[::-1]])
def street(ways,paint,stroke):
    # East plaza continues up to Yuanyao Rd. Never paint the market on the vehicle centerline.
    paint(strip(DRIVE,-8.7,-4.5,-526,42),11)
    paint(strip(DRIVE,4.5,8.5,-519,-369),11)
    paint(strip(WALK,-PROMENADE/2,PROMENADE/2,-363.5,38),11)
    paint(strip(DRIVE,4.45,10,-362.8,39),11)
    # Ref 04:12 has white shoulders, one yellow centre, arrows and diamond markings.
    for side in (-1,1):
        paint(strip(DRIVE,side*3.6-.095,side*3.6+.095,-519,36),6)
    for z0,z1 in [(-512,-438),(-420,-370),(-355,-274),(-262,-232),(-216,-148),(-138,-88),(-72,38)]:
        paint(strip(DRIVE,-.135,.135,z0,z1),5)
    for z in [-516,-437,-422,-399.5,-371,-357.8,-275,-218,-78,39]:
        for j in range(10):
            x=at(DRIVE,z)-4.12+.85*j
            paint(rect(x,z-1.7,x+.55,z+1.7),6)
    for z in [-485,-301,-189,-90,10]:
        for direction in (1,-1):
            x=at(DRIVE,z)+direction*1.8
            stroke([(x,z+direction*2.1),(x,z-1.5*direction)],.28,6)
            paint(Polygon([(x-.58,z-1.22*direction),(x+.58,z-1.22*direction),(x,z-2.5*direction)]),6)
            paint(Polygon([(x-.59,z-9),(x,z-10),(x+.59,z-9),(x,z-8)]).boundary.buffer(.14),6)
    # Court side. Frame 04:06, red pavers, line of tree pits and green mesh fence.
    for id in (657768327,657768285):
        path=roads[id].intersection(rect(-128,74,139,244))
        for side in (-1,1):
            paint(path.offset_curve(side*5.6).buffer(1.95),12)
            paint(path.offset_curve(side*2.96).buffer(.14),6)
        paint(path.buffer(.145),5)

def street_props(place,paint):
    node('promenade','学子路步行街',0,0,'landmark')
    dy=ground(0,0)
    for side in [-1,1]:
        for z in range(-517,38,2):
            if any(abs(z-cross)<6 for cross in [-430,-364,-268,-227,-143,-84,42]):continue
            if side<0 and (-196<z<-164):continue
            # A sloped reveal and arris, following the exact street tangent.
            # Individual blocks match at both ends of every section.
            for j in (0,1):
                t=z+j-1
                def edge(u,h,d):
                    x=at(DRIVE,t+d)+side*u
                    return x,ground(x,t+d)-dy+h,t+d
                loft=[(4.45,-.12),(4.45,.067),(4.481,.093),(4.653,.093),(4.68,.062),(4.68,-.096)]
                for k,((u,h),(v,w)) in enumerate(zip(loft,loft[1:])):
                    quad(edge(u,h,.004),edge(u,h,.996),edge(v,w,.996),edge(v,w,.004),
                         ['949387','d4d1c5','bbb8ad' if t%5 else 'aaa99f','d4d1c5','9c9b94'][k],12)
                # Recessed gully, side rails and transverse cast-iron bars.
                if (t+side*7)%29==0:
                    x,y,b=edge(4.21,.012,.5)
                    box(x,y,b,.355,.036,.711,'3f4645',rot=.016)
                    for k in range(11):
                        box(x,y+.018,b-.32+.064*k,.345,.014,.032,'707475',rot=.016)
    for z in range(-514,37,7):
        if any(abs(z-cross)<5 for cross in [-430,-364,-268,-227,-143,-84,42]):continue
        offsets=[-5.74,5.88]
        if z>-363:offsets+=[at(WALK,z)-at(DRIVE,z)+6.55]
        for offset in offsets:
            if -407<z<-366 and offset>0:continue
            if -407<z<-357 and offset<0:continue
            if offset<0 and (-22<z<15 or -198<z<-163):continue
            x=at(DRIVE,z)+offset
            y=ground(x,z)-dy
            paint(rect(x-.69,z-.69,x+.69,z+.69),13)
            place('tree',x,z,1.17+.08*sin(z),z)
            for a in (-1,1):
                box(x+.65*a,y-.035,z,.095,.218,1.39,'c9c5b8',12)
                box(x,y-.035,z+.65*a,1.22,.218,.095,'c9c5b8',12)
            solid(x,y+1.5,z,.44,3.6,.44)
        if z%4==0 and not (-22<z<15 or -199<z<-151):
            if not -407<z<-357:place('avenue_light',at(DRIVE,z)-5.24,z+3.1,1,.016)
            if -363<z<0:
                x=at(DRIVE,z+3)+5.82
                place('curb_seat',x,z+3,1,-pi/2+.016)
                solid(x,ground(x,z+3)-dy+.212,z+3,.49,.463,1.806,.016)
    # Camera 04:06: tree wells interrupt both strips of brick, with the
    # same rhythm as the row of trunks. Fit their rims to the slope.
    for z in range(77,243,6):
        for road in (657768327,657768285):
            for dx in (-4.46,4.46):
                x=at(road,z)+dx
                paint(rect(x-.604,z-.608,x+.604,z+.608),13)
                for side in (-1,1):
                    h=ground(x+.58*side,z)-dy
                    box(x+.58*side,h-.037,z,.081,.14,1.24,'b2ab9f',12)
                    h=ground(x,z+.58*side)-dy
                    box(x,h-.037,z+.58*side,1.087,.14,.081,'b9afa7',12)
    # Green-roofed display cases at the market edge, visible in the 2026 recording at 00:26.
    for j in range(12):
        z=-351+j*3.9
        x=at(WALK,z)+8.64
        y=ground(x,z)-dy
        for step in (-1,1):box(x,y+1,z+1.86,.14,2.2,.11,'164b40')
        box(x,y+1.34,z,.21,1.41,3.77,'1c5848')
        box(x-.114,y+1.34,z,.04,1.18,3.58,'b96248' if j%3 else 'cfa36c')
        for k in [-1,0,1]:
            box(x-.148,y+1.29,z+k*.98,.042,.73,.79,'f6e4bf')
            box(x-.18,y+1.49,z+k*.98,.024,.088,.62,'904a37')
        box(x,y+2.12,z,.72,.14,3.86,'255846')
        solid(x,y+1,z,.23,2.13,3.79)
