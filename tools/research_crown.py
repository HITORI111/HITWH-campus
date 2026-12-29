"""The roof lantern of B06. Dimensions from the paired western views.

Keep the existing 'dome' host, material family and building ownership.
The two galleries, clerestory and roof are independent volumes so the
columns have room to cast shadows in front of the inner glazed walls.
"""
from math import pi, sin, cos, tau, hypot
from architecture import layer,box,beam,quad,tri,cyl,node
from facades import Wall
from research_plan import AXIS,HALL
from landmarks import WHITE,IVORY,SLATE,RIM,INK,HAZE,GLASS

# Heights are measured from the same eight-metre level as the west porch.
LOWER=HALL+.182
MIDDLE=37.36
UPPER=43.54
LEDGE=47.468
SPRING=48.409
RADIUS=15.581
RISE=15.851
NORTH_SOUTH=25.56
COUNT=(28,24,24)

def p(angle,r,h):return sin(angle)*r,h,cos(angle)*r

def face(o,index,n,r):
    # A local wall from right to left presents its outward face, leaving
    # a physical recessed aperture between the render and window frame.
    def edge(delta):
        a=(index+delta)*tau/n
        return AXIS[0]+r*sin(a),AXIS[1]+r*cos(a)
    return Wall(edge(.5),edge(-.5),o['pos'][0],o['pos'][2])

def frieze(y,r,h,c):
    cyl(0.,y,0.,r,h,c,72,kind=12)

def grille(f,u,y,width,high,d,detail):
    if not detail:
        f.slab(u,y,width+.081,high+.068,.197,HAZE,d+.033,12)
        f.face(u,y,width,high,SLATE,d+.143,12)
        return
    for j in range(5):
        f.face(u,y+(j-2)*high*.178,width-.064,.06,RIM,d+.154,12)
    for s in (-1.,1.):
        f.slab(u+s*(width*.5-.037),y,.073,high,.094,IVORY,d+.176,12)

def plant_rooms(o,detail):
    # The raised north and south rooms partly mask the bottom gallery.
    # Their outside faces have lower vents, not repeated classroom bays.
    for s in (-1.,1.):
        z=s*NORTH_SOUTH
        q=12.921
        if not detail:
            upper=37.359
            box(.0,.5*(HALL+upper),z,26.901,upper-HALL+.117,q,IVORY,17)
            box(.0,upper-.178,z,27.068,.462,q+.214,WHITE,17)
            box(.0,upper+.079,z,27.173,.142,q+.316,HAZE,12)
            for v in (-1.,1.):
                box(.0,upper+.251,z+v*(q*.5-.044),26.851,.253,.184,IVORY,17)
                box(v*13.349,upper+.251,z,.173,.253,q,IVORY,17)
                box(v*12.133,33.995,z+q*.5*s,2.447,6.398,.632,IVORY,17)
            box(-.16,upper+.421,z,3.061,.537,1.793,HAZE,12)
            box(-.16,upper+.707,z,3.141,.132,1.92,SLATE,12)
        outer=z+q*.5*s
        a=(AXIS[0]+13.45*s,AXIS[1]+outer)
        b=(AXIS[0]-13.45*s,AXIS[1]+outer)
        f=Wall(a,b,*AXIS)
        for j in range(7):
            u=f.length*.5+3.231*(j-3)
            grille(f,u,31.973,1.867 if j not in (0,6)else 1.22,1.162,.067,detail)
        if not detail:
            for j in range(1,7):
                u=f.length*.5+3.231*(j-3.5)
                f.slab(u,33.646,.339,5.603,.573,WHITE,.212,17)
            f.slab(f.length*.5,36.294,20.263,.671,.633,WHITE,.247,17)
            for d in (-1.,1.):
                g=Wall((AXIS[0]+d*14.26,AXIS[1]+z-d*q*.5),
                       (AXIS[0]+d*14.26,AXIS[1]+z+d*q*.5),*AXIS)
                for edge in (1.131,q-1.28):
                    g.slab(edge,33.861,.428,5.796,.327,WHITE,.043,17)
                grille(g,q*.5,31.85,1.219,1.049,.087,False)

def apron():
    # Low, nested return walls between the circular gallery and the two
    # lateral stair heads. Both are visible below the windows at 228.58.
    for s in (-1.,1.):
        box(.0,HALL+.12,24.82*s,29.942,.377,15.407,HAZE,12)
        box(.0,HALL+.307,24.82*s,28.911,.157,14.79,WHITE,12)
        for end in (-1.,1.):
            x=13.612*end
            box(x,34.082,24.906*s,1.123,6.712,11.81,IVORY,17)
            box(x,36.947,24.906*s,1.428,.354,12.136,WHITE,12)
            box(x,37.294,24.906*s,1.417,.351,12.137,HAZE,12)
            box(x,37.563,24.906*s,1.558,.183,12.346,WHITE,12)
            # Rain heads and folded edge segments at the roof turn.
            for v in (20.884,29.381):
                box(end*14.167,33.914,v*s,.196,5.853,.224,HAZE,12)
                box(end*14.233,36.63,v*s,.238,.204,.383,WHITE,12)
            box(end*14.181,31.056,24.964*s,.797,.581,11.797,IVORY,17)
        # The transverse deck runs into the true radial base. This keeps
        # the upper block legible as part of the building from a side view.
        box(s*21.113,HALL+.106,0.,8.927,.219,32.432,HAZE,12)
        box(s*21.113,HALL+.25,0.,8.577,.105,31.845,IVORY,12)
        for end in (-1.,1.):
            box(s*21.012,HALL+.391,end*15.758,8.672,.294,.221,WHITE,12)
        box(s*25.421,HALL+.34,.0,.172,.416,32.303,WHITE,12)

def balcony(o,level,details):
    n=COUNT[level]
    lower,upper,body,column,balustrade=[
        (LOWER,MIDDLE,16.829,21.626,21.847),
        (MIDDLE,UPPER,13.929,17.948,18.182),
        (UPPER,LEDGE,16.273,16.391,16.461)][level]
    slot=level==2
    if not details:
        for y,r,h,tint in [(LOWER+.008,22.493,.537,IVORY),(LOWER+.29,22.538,.137,WHITE),
                          (MIDDLE-.376,22.34,.483,IVORY),(MIDDLE-.108,22.574,.143,WHITE),
                          (MIDDLE+.037,22.393,.142,HAZE)] if level==0 else (
                [(MIDDLE+.174,18.321,.247,IVORY),(UPPER-.754,18.71,.648,IVORY),
                 (UPPER-.341,19.188,.205,WHITE),(UPPER-.201,19.055,.124,HAZE),
                 (UPPER+.005,19.253,.292,IVORY)] if level==1 else [
                 (UPPER+.284,16.981,.379,IVORY),(LEDGE-.116,16.836,.402,WHITE),
                 (LEDGE+.158,16.914,.184,HAZE),(LEDGE+.37,16.831,.216,WHITE),
                 (SPRING-.188,15.911,.476,IVORY)]):
            frieze(y,r,h,tint)
    start=lower+(.934 if slot else .718)
    stop=upper-(.747 if slot else 1.252)
    for j in range(n):
        f=face(o,j,n,body)
        span=f.length*(.824 if slot else .618 if level else .712)
        mid=f.length*.5
        # Deep openings in the inner wall. Its underside and two returns
        # continue to the glass, leaving the full gallery clear out to the
        # separate upright. Reuse the original glazing, masonry and trim.
        depth=.548 if slot else .986
        back=-depth
        height=stop-start
        if not details:
            for a,b in ((lower,start),(stop,upper)):
                f.slab(mid,(a+b)*.5,f.length+.08,b-a,depth+.146,IVORY,.066-depth*.5,17)
            f.face(mid,.5*(stop+start),span+.127,height+.117,SLATE,back-.023,12)
            f.face(mid,.5*(stop+start),span-.053,height-.047,'263742',back,19)
            cheek=(f.length-span)*.5
            for s in (-1.,1.):
                f.slab(mid+s*(span+cheek)*.5,.5*(stop+start),cheek+.037,
                       height+.022,depth+.196,IVORY,-depth*.5,17)
                f.slab(mid+s*(span*.5+.08),.5*(stop+start),.169,height+.079,.27,WHITE,.178,17)
            f.slab(mid,start-.108,span+.528,.216,.618,HAZE,.22,12)
            f.slab(mid,stop+.066,span+.36,.132,.488,WHITE,.216,12)
            f.slab(mid,.5*(stop+start),.097,height+.061,.162,SLATE,back+.086,12)
            f.slab(mid,stop-.484,span,.111,.127,SLATE,back+.099,12)
        else:
            for s in (-1,1):
                f.face(mid+s*span*.311,.5*(stop+start),.043,height,HAZE,back+.099,12)
                f.slab(mid+s*span*.521,start+.163,.069,.309,.507,RIM,.122,12)
        a=(j+.5)*tau/n
        if not slot and not details:
            cx,_,cz=p(a,column,0.)
            height=upper-lower
            r=.497 if level else .541
            if level:
                cyl(cx,.5*(lower+upper)-.159,cz,r,height-.513,IVORY,13,r*.918,17)
            else:
                box(cx,.5*(lower+upper),cz,1.071,height-.32,1.038,IVORY,17,-a)
            for y,scale,h,tint in [(lower+.432,1.321,.296,WHITE),(lower+.684,1.121,.224,HAZE),
                                (upper-1.057,1.109,.16,IVORY),(upper-.918,1.143,.128,WHITE),
                                (upper-.765,1.297,.188,IVORY)]:
                box(cx,y,cz,2.*r*scale,h,2.*r*scale,tint,12,-a)
        elif slot and not details:
            f.slab(.0,(lower+upper)*.5,.691,upper-lower-.42,.613,IVORY,.27,17)
        if slot:continue
        g=face(o,j,n,balustrade)
        if not details:
            g.slab(g.length*.5,lower+1.115,g.length+.107,.137,.231,WHITE,.011,12)
            g.slab(g.length*.5,lower+.392,g.length+.111,.126,.183,IVORY,.0,12)
        else:
            g.slab(g.length*.5,lower+.307,
                   g.length,.093,.216,'8e8274',.08,12)
            for k in range(7):
                u=(k+.5)*g.length/7
                g.slab(u,lower+.769,.104,.675,.104,WHITE,.003,17)
                g.slab(u,lower+.589,.172,.164,.159,IVORY,.003,17)

def canopy(o):
    # The roof is almost hemispherical. Average the normals in the local
    # ellipsoid frame so the edges read as panel seams instead of flat fins.
    n,m=80,24
    def point(i,j,d=0.):
        t=pi*j/(2*m)
        return p(tau*i/n,(RADIUS+d)*cos(t),SPRING+(RISE+d)*sin(t))
    start=len(o['verts'])
    # Aerial 228.58 shows warm grey bands and a lighter cap, rather
    # than the uniform stone finish on the colonnade.
    panels=('999b9e','abaeb5','b6b9bf','c4c6cb','caccd0','d2d2d3','d9d8d5','dcdbd7')
    for j in range(m):
        tint=panels[min((j+1)//3,len(panels)-1)]
        for i in range(n):
            a,b,c,d=point(i,j),point(i+1,j),point(i+1,j+1),point(i,j+1)
            tri(a,b,c,tint,42)
            if j+1<m:tri(a,c,d,tint,42)
    for k in range(start,len(o['verts'])):
        x,y,z,*attrs=o['verts'][k]
        u,v,w=x/RADIUS**2,(y-SPRING)/RISE**2,z/RADIUS**2
        l=hypot(u,v,w)
        o['verts'][k]=(x,y,z,u/l,v/l,w/l,*attrs[3:])
    # Narrow folded seams across the metal shell in the day flight.
    for j in (2.,5.,8.,11.,14.,17.,20.):
        for k in range(n):
            quad(point(k,j-.026,.033),point(k+1,j-.026,.033),point(k+1,j+.026,.033),
                 point(k,j+.026,.033),'95999d',12)
    for j in range(21):
        for i in range(0,n,4 if j<14 else 8):
            offset=2 if ((j+1)//3)%2 else 0
            k=i+offset
            quad(point(k-.017,j,.034),point(k+.017,j,.034),
                 point(k+.017,j+1,.034),point(k-.017,j+1,.034),'96999e',12)
    # Lapped flashing skirts the lantern at the foot of the metal roof.
    for y,r,h,c in [(SPRING-.163,16.013,.134,'786d5e'),
                    (SPRING-.024,15.992,.114,'d0c7b7'),
                    (SPRING+.114,15.667,.164,'858481')]:
        frieze(y,r,h,c)
    head=SPRING+RISE
    for y,r,h,tint in [(head,.903,.197,SLATE),(head+.14,1.217,.146,INK),
                       (head+.279,1.147,.172,SLATE),(head+3.417,1.181,.205,SLATE),
                       (head+3.597,1.346,.181,INK)]:
        cyl(0,y,0,r,h,tint,16,kind=12)
    for k in range(6):
        a=k*tau/6.
        cyl(*p(a,.913,head+1.817),.076,3.189,INK,7,kind=12)
    for j in range(7):
        a,b=j*pi/14,(j+1)*pi/14
        y=head+3.637+.562*(sin(a)+sin(b))
        cyl(0.,y,0.,1.216*cos(a),1.124*(sin(b)-sin(a)),SLATE,18,max(.017,1.216*cos(b)),12)
    cyl(0.,head+8.113,0.,.068,6.776,INK,8,.026,12)

def build():
    o=node('dome','研学楼穹顶',*AXIS)
    o['source']='paired west flights 338.50 and 340.50 s; galleries from north and south frames'
    o['gallery_radii']=[22.45,18.32,16.85]
    apron()
    for level in range(3):balcony(o,level,False)
    plant_rooms(o,False)
    canopy(o)
    detail=layer(o,'研学楼穹顶 · 栏杆和百叶')
    for k in range(3):
        balcony(o,k,True)
        detail['walls'].append(k)
        detail['bays'].append(COUNT[k])
    plant_rooms(o,True)
    return o
