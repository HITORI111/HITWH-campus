"""The lower Hope Road group. Distances in metres, +Z south.

Aerials 16, 18 and 21, snow-mov/09 and the left, existing-condition
photographs in survey/dorm-lifts.jpg. End walls keep the original stair
lights. No external lift, foundation or collision box on these buildings.
The outline and horizontal separation are in ridge_plan; trim dimensions,
bay widths behind trees and ground levels between the roads are estimates.
"""
from math import cos,sin,pi,hypot
from shapely.geometry import Polygon
from shapely.geometry.polygon import orient
from buildkit import solid,quad,beam,tri,ground,names
from frontage5 import Skin as Facade
from architecture import shell
import ridge_plan as rp

TWELVE,TIANYA=rp.TWELVE,rp.TIANYA
IDS=(TWELVE,TIANYA)
BUFF,WHITE,WALL='e8dfcc','f6f5eb','f0ecdd'
STONE,BRICK,SLATE='b49985','8b544a','354958'
TRIM,SHADE,RIM='e0ddd3','aea99d','b9b3a6'
BAYS={TWELVE:(18,16),TIANYA:(16,16,12)}
# Low link west door. The return facing the paved court at 12 is separate.
DOORS=rp.LOWER_DOORS

class Skin(Facade):
    """The uphill end is embedded. Set each basement sill against the
    highest point of the actual sloped pavement below that opening.
    """
    def __init__(self,o,j,corners):
        super().__init__(o,j,corners)
        self.origin=o['pos']

    def grade(self,u,width,out=.381):
        a,y,b=self.origin
        n=max(3,int(width/.35))
        def sample(at):
            x,_,z=self.pt(at,0.,out)
            return ground(a+x,b+z)-y
        return max(sample(u+width*(k/n-.5)) for k in range(n+1))

def base_height(i):
    # The south arcade is only one storey tall in aerial 16.
    return 3.71 if i==TIANYA else 7.42

def wings(i,p):
    """NW and SW ends are on the west-facing first edge of each wing."""
    v=list(orient(p.simplify(.35),1).exterior.coords)
    indices=([(2,3,4,5),(14,15,12,13)] if i==TWELVE else
             [(19,0,1,2),(15,16,5,6),(11,12,9,10)])
    pieces=[Polygon([v[k] for k in row]) for row in indices]
    assert all(g.is_valid and g.exterior.is_ccw and g.difference(p).area<.05 for g in pieces)
    return pieces

def _rim(f,c,y,w,h,front,tone=WHITE):
    """Continuous extrusion with a narrow shadow below the edge."""
    f.slab(c,y,w,h,.272,tone,front-.136,12)
    f.face(c,y-h/2-.033,w-.028,.055,SHADE,front-.039,12)

def _arc(f,u,y,r,h,d,tone,inset=.153,border=.11,n=10):
    # One curved head shared by the jamb, its return and the glass.
    # Keep a real reveal even at the very top of an arch.
    def pt(j,b,q):
        t=j*pi/n
        return f.pt(u+(r+b)*cos(t),y+(h+b)*sin(t),q)
    inner=d-inset
    for j in range(n):
        a,b=pt(j,0,inner),pt(j+1,0,inner)
        c,e=pt(j,0,d),pt(j+1,0,d)
        tri(f.pt(u,y,inner),b,a,tone,1)
        quad(c,e,b,a,'928c83',12)
        quad(c,e,pt(j+1,border,d),pt(j,border,d),WHITE,17)
    f.face(u,y+.019,2*r,.067,'53605f',inner+.052,12)

def _crest(f,c,y,width,h,d):
    """Shallow white relief visible in both close views of the gables.
    The photograph resolves the silhouette but not the individual leaves.
    """
    def pt(t,v,z):return f.pt(c+width*t,y+h*v,d+z)
    for sign in (-1,1):
        for k in range(4):
            a=sign*(.011+.053*k)
            end=sign*(.085+.064*k)
            rise=.307-.054*k
            # Faceted relief rather than lines floating above the wall.
            root=pt(a,.231,.004)
            tip=pt(end,.23+rise*.56,.006)
            left=pt(a+sign*.019,.23+rise,.026)
            ridge=pt((a+end)*.5,.254+rise*.43,.096)
            tri(root,left,ridge,TRIM,12)
            tri(ridge,left,tip,WHITE,12)
            tri(root,ridge,tip,'c4c1b9',12)
    for t in (0,.038,-.038):
        lo=pt(t*.37,.22,.02)
        left=pt(t-.029,.4,.034)
        right=pt(t+.029,.4,.034)
        peak=pt(t*1.21,.7-abs(t)*4.9,.038)
        center=pt(t,.437,.137)
        for a,b in [(lo,left),(left,peak),(peak,right),(right,lo)]:
            tri(a,b,center,WHITE if t>=0 else TRIM,12)

def _gable(f,c,h,span,rise,front,back,crest=True):
    """Raised triangular screen, raking cornice and two short roof returns.

    The photographs show a flat walking roof behind each frame, with
    an open brace on its inner side, not a ridge down the entire wing.
    """
    a,b=c-span/2,c+span/2
    p=f.pt
    for q in (front,front-.305):
        tri(p(b,h,q),p(a,h,q),p(c,h+rise,q),WALL,17)
    tri(p(b-.65,h+.148,front+.018),p(a+.65,h+.148,front+.018),
        p(c,h+rise-.411,front+.018),WHITE,17)
    if crest:_crest(f,c,h,span,rise,front+.024)
    for end in (a,b):
        # Grey sloping returns carry the visible verge over the flat deck.
        m=(end+c)/2
        quad(p(end,h,front),p(c,h+rise,front),
             p(c,h+rise,back),p(end,h,back),'736f70',12)
        for k in range(1,7):
            x=end+(c-end)*k/7.
            y=h+rise*k/7.
            quad(p(x,y+.014,front),p(x,y+.014,back),
                 p(x+.037,y+.019,back),p(x+.037,y+.019,front),'868682',12)
        for y,q,r,col in ((.021,front+.029,.14,WHITE),(-.201,front+.094,.051,TRIM),
                          (.051,back,.117,WHITE)):
            beam(p(end,h+y,q),p(c,h+rise+y,q),r,col,5)
        beam(p(m,h+.061,back),p(m,h+rise*.5,back),.067,TRIM,5)
    _rim(f,c,h-.043,span+.45,.295,front+.17)
    # A solid at the screen, distinct from the sealed top of the wing.
    for k in (-1,0,1):
        height=rise*(.868 if not k else .337)
        solid(*p(c+k*span/3,h+height*.5,front-.119),span/3,height,.327,f.angle)

def _rail(f,a,b,h,q):
    if b-a<.35:return
    f.slab((a+b)/2,h+.58,b-a,.083,.109,'70736f',q,12)
    n=max(2,round((b-a)/.377))
    for k in range(n+1):
        f.slab(a+(b-a)*k/n,h+.307,.083,.56,.107,WHITE,q,12)

def _edge(f,h,low=False):
    # Narrow slate slope around a flat roof, open rail visible at corners.
    c,w,p=f.c,f.length,f.pt
    rise=.527 if low else .743
    _rim(f,c,h-.191,w+.196,.343,.47)
    _rim(f,c,h-.503,w+.123,.083,.382,TRIM)
    quad(p(w+.09,h,.253),p(-.09,h,.253),
         p(1.25,h+rise,-1.275),p(w-1.25,h+rise,-1.275),'686d72',12)
    quad(p(1.25,h+rise,-1.275),p(w-1.25,h+rise,-1.275),
         p(w-1.25,h-.015,-1.275),p(1.25,h-.015,-1.275),RIM,12)
    f.slab(c,h+rise,w-2.359,.113,.17,'8e908f',-1.257,12)
    solid(*p(c,h+rise*.483,-.43),w+.034,rise+.104,1.522,f.angle)

def _stair_end(f,h,low,short=False):
    """Broad cream fields with a SINGLE narrow stair window per level.
    The high cornice stops at the middle return, with a small railing at
    either side. Snow frame 09 shows the uninterrupted six-storey stack.
    """
    w,c=f.length,f.c
    course=low*.5
    _edge(f,h,short)
    g=1.99 if short else 3.625
    span=.726*w
    _gable(f,c,h,span,g,.68,-1.82,not short)
    for a,b in ((.25,c-span/2-.03),(c+span/2+.03,w-.25)):_rail(f,a,b,h,.029)
    f.face(c,(h+course)/2,w,h-course,BUFF,.043,17)
    stack=.27*w if not short else .36*w
    f.slab(c,(h+course)/2,stack,h-course,.247,TRIM,.142,17)
    for sign in (-1,1):
        # Centre pilasters, gable returns and outer corner piers.
        for off,wide,depth in [(stack*.5-.347,.707,.489),(.345*w,.876,.481),
                                (.469*w,.645,.378)]:
            if short and off==.345*w:continue
            u=c+sign*off
            f.slab(u,(h+course)/2,wide,h-course,.195,WHITE,depth-.101,17)
            f.slab(u,(h+course)/2,wide+.108,h-course,depth-.172,TRIM,(depth-.149)/2,17)
            if not short:
                _rim(f,u,h-.412,wide+.26,.145,depth+.088)
                _rim(f,u,course+.147,wide+.19,.233,depth+.049)
        if not short:
            _rim(f,c+sign*.422*w,h-course,.19*w,.245,.597)
            _rim(f,c+sign*.422*w,h-course-.196,.182*w,.093,.498,TRIM)
    # Level 1 has a recessed stair landing behind the lower stone piers.
    for j in range(1,2 if short else 6):
        top=j==(1 if short else 5)
        clear=1.456 if top else 2.074
        y=course*(j+.547)-(.287 if top else 0)
        width=1.65 if short else 1.515
        f.window(c,y,width,clear,.479,j,1,2,16,depth=.177)
        if top:_arc(f,c,y+clear*.5,width*.5,.693,.481,'2d3f4e',.172,.118)
        else:_rim(f,c,y-clear*.5-.098,width+.246,.122,.539)
    for sign in (-1,1):
        # Rusticated base, uninterrupted joints only on the blind returns.
        a=2.827
        width=w*.5-a
        u=c+sign*(a+width*.5)
        f.slab(u,(course-1.2)*.5,width,course+1.2,.327,BRICK,.137,17)
        for j in range(7):
            f.face(u,.187+j*.499,width,.041,'633e38',.309,12)
        f.face(u,.197,width,.375,'716b67',.322,12)
    _rim(f,c,course,w+.241,.296,.489)
    f.face(c,1.132,5.698,4.956,'683e38',.043,12)
    grade=f.grade(c,4.84)
    landing=f.grade(c,4.5,1.246)
    steps=f.j==0 and grade<.6
    sill=max(grade+.275,landing+.47 if steps else .394)
    f.window(c,(3.272+sill)*.5,4.82,3.272-sill,.212,0,0,5,19,depth=.079)
    for k in (-1,1):
        f.slab(c+k*2.33,1.217,.225,4.5,.372,STONE,.133,17)
    if steps:
        rise=(sill-landing-.054)/3.
        for k in range(3):
            h=landing+rise*(k+1)
            f.slab(c,h-.47,4.55,.94,.374,'a3a099',1.047-k*.34,12)
        # These are side staircase lights. Keep a single named western
        # entrance. A support under the inset keeps the low risers solid.
        solid(*f.pt(c,landing-.239,.714),4.56,.478+rise*2.,1.044,f.angle)
        for sign in (-1,1):
            a=c+sign*1.916
            rail=[]
            for d,k in ((.398,3),(1.131,1)):
                y=landing+rise*k
                beam(f.pt(a,y,d),f.pt(a,y+.77,d),.026,'858b87',5)
                rail.append(f.pt(a,y+.77,d))
            beam(*rail,.037,'a8aeaa',5)

def _machine(f,u,y,q):
    # Brackets, face grille and two side-by-side condenser pans are
    # distinct from the operable window. Only the court side shows stacks.
    for j in (-1,1):
        height=y+j*.475
        f.slab(u,height,.797,.713,.429,'b7b9ae',q+.216,12)
        f.face(u+.058,height,.557,.522,'858e89',q+.436,12)
        for k in (-2,-1,0,1,2):
            f.face(u+.056,height+k*.1,.529,.027,'b7b6a9',q+.456,12)
    f.slab(u,y-.879,.91,.083,.56,'777c7c',q+.25,12)

def _long(f,h,low,count,inside,west_at_start,short=False):
    """Paired openings around a raised four-bay middle projection.

    Side-to-side spacing is fitted to the unobstructed snow frame. The
    unseen north walls continue the same order without copying AC stacks.
    """
    w,c=f.length,f.c
    bay=(w-.934)/count
    step=low*.5
    _edge(f,h,short)
    _rim(f,c,low-.017,w+.104,.154,.39)
    if short:return
    _rim(f,c,h-step-.022,w+.126,.24,.56)
    _rim(f,c,h-step-.211,w+.086,.076,.477,TRIM)
    _gable(f,c,h,bay*4.19,3.37,.907,-1.687)
    # Central projection has its own reveal depth. No pane sits behind
    # opaque cladding, including the two lower rows at the courtyard.
    f.slab(c,(h+low)/2,bay*4+.219,h-low,.338,WALL,.152,17)
    for k in range(count+1):
        u=.467+k*bay
        middle=abs(k-count/2)==2
        if not (middle or k in (0,count) or k%2==0):continue
        depth=.801 if middle else .59 if abs(k-count/2)<2 else .365
        width=.648 if middle else .38 if k in (0,count) else .276
        f.slab(u,(h+low)*.5,width,h-low,depth,WHITE,depth*.48,17)
        if middle:
            _rim(f,u,h-step,width+.22,.25,.948)
            _rim(f,u,h-.38,width+.15,.235,.934)
            f.slab(u,(h+low)*.5,width+.208,h-low,.444,TRIM,.207,17)
    for k in range(count):
        mid=abs(k+.5-count*.5)<2
        q=.609 if mid else .281
        u=.467+(k+.5)*bay
        # The exterior condenser stacks are *beside* the glass.
        bank=inside and ((k if west_at_start else count-1-k)%2==0)
        if bank:u+=.298 if west_at_start else -.298
        for j in range(2,6):
            arch=j==5
            width=min(2.07,bay*(.437 if arch else .531))
            ht=1.236 if arch else 1.932
            y=step*(j+.53)-(.386 if arch else .0)
            f.window(u,y,width,ht,q,j,k,2 if arch else 3,16,depth=.172)
            if arch:_arc(f,u,y+ht/2,width*.5,.638,q+.019,'354753',.179,.083,8)
            if bank:
                off=(-1.279 if west_at_start else 1.279)
                _machine(f,u+off,y-.236,q-.034)
    # Short dark gutter outlets keep the unbroken roof-edge silhouette.
    for u in (1.74,w-1.74):f.slab(u,h+.463,.333,.197,1.277,RIM,-.617,12)

def _skirt(f,a,b,height,blind=False,count=0):
    """Blockwork on the lowest storey. The insert positions remain
    forward of the mortar lines, so they cannot disappear through brick.
    """
    if b-a<.15:return
    w=b-a;c=(a+b)*.5
    f.slab(c,(height-1.21)*.5,w,height+1.21,.149,BRICK,.051,17)
    for j in range(7):
        f.face(c,.258+.482*j,w,.041,'67413c',.128,12)
    f.face(c,.113,w,.424,'716864',.142,12)
    if blind or not count:return
    pitch=w/count
    for k in range(count):
        u=a+(k+.5)*pitch
        size=min(pitch*.676,2.344)
        bottom=max(.696,f.grade(u,size)+.286)
        if bottom<2.62:
            f.window(u,(2.972+bottom)*.5,size,2.972-bottom,.359,0,k,3,19,depth=.161)
        f.slab(u-pitch/2,1.42,.347,4.39,.358,'9d6456',.194,17)
    f.slab(b-.138,1.42,.287,4.39,.358,'9d6456',.194,17)

def _row(f,a,b,row,count,level,q=.285):
    if b-a<.72 or count<1:return
    pitch=(b-a)/count
    for k in range(count):
        u=a+(k+.5)*pitch
        width=min(2.06,.556*pitch)
        f.window(u,(row+.53)*level,width,1.976,q,row,k,3,16,depth=.153)
        if k%2==0:
            f.slab(a+k*pitch,level*1.5,.237,level,.193,WHITE,q-.055,17)

def _base(f,i,j,low):
    # End walls already run down to grade. The narrow setbacks should
    # not receive an extra row of a different pitch on the same surface.
    if j in ((2,4,12,14) if i==TWELVE else (1,5,9,11,15,19)):return
    w=f.length;c=f.c;step=low*.5
    _rim(f,c,step,w+.163,.227,.445)
    if i==TIANYA and j in (7,13):
        if j==13:_arcade(f,low)
        else:_skirt(f,0,w,step,False,5)
        return
    _rim(f,c,low-.021,w+.153,.234,.427)
    # West-facing central entrance and the small east-facing court return.
    if j==DOORS[i][0]:
        center=w*DOORS[i][1]
        for a,b in ((0.,center-4.145),(center+4.145,w)):
            _skirt(f,a,b,step,blind=True)
            _row(f,a,b,1,3,step)
        return
    if i==TWELVE and j==8:return
    if w<4.62:
        _skirt(f,0,w,step,blind=True)
        return
    count=max(1,round((w-.52)/3.36))
    if i==TWELVE:
        count={3:18,5:15,11:13,13:16}.get(j,count)
    else:
        count={0:16,2:13,4:13,6:12,8:9,10:12}.get(j,count)
    if i==TIANYA and j==10:
        # Low southern annex. The aerials show a recessed opening with
        # columns below the upper row, facing the lane toward 12.
        _skirt(f,0,w*.206,step,False,2)
        _skirt(f,w*.794,w,step,False,2)
        _porch(f,w*.206,w*.794,step,.77,5)
        _row(f,.38,w-.38,1,count,step)
        return
    _skirt(f,0,w,step,False,count)
    _row(f,.367,w-.367,1,count,step)

def _porch(f,a,b,h,q,n):
    span=(b-a)/n
    f.slab((a+b)*.5,h-.175,b-a+.374,.325,q+.31,WHITE,q*.5,12)
    f.face((a+b)*.5,h*.41,b-a,h*1.222,'403937',.042,17)
    for k in range(n+1):
        u=a+k*span
        f.slab(u,h*.42,.46,h*1.16,.534,WALL,q,17)
        _rim(f,u,h-.362,.631,.192,q+.365)
        f.slab(u,f.grade(u,.58,q)+.317,.58,.898,.654,RIM,q,12)
        solid(*f.pt(u,h*.42,q),.471,h*1.16,.548,f.angle)
        if k<n:
            bottom=max(.039,f.grade(u+span*.5,span-.541)+.226)
            top=h*.862
            if bottom<top-.29:
                f.window(u+span*.5,(top+bottom)*.5,span-.541,top-bottom,.207,0,k,4,19,.119)
    solid(*f.pt((a+b)*.5,h-.169,q*.5),b-a,.316,q+.33,f.angle)

def _arcade(f,low):
    """One-storey arched gallery, connected along the front of Tianya.

    The rear wall follows the narrowed link in ridge_plan. The clear
    walkway is roughly 3.4 m, between five masonry piers and this wall.
    """
    step=low*.5
    w,c=f.length,f.c
    _skirt(f,0,w,step,False,5)
    q=3.844
    f.slab(c,step+.188,w+.224,.481,q+.347,TRIM,q/2,12)
    _rim(f,c,step+.342,w+.376,.238,q+.378)
    _rim(f,c,step+.104,w+.28,.186,q+.28,BRICK)
    solid(*f.pt(c,step+.188,q*.5),w+.224,.474,q+.347,f.angle)
    n=4
    pitch=(w-.47)/n
    for k in range(n+1):
        u=.235+pitch*k
        f.slab(u,1.473,.61,4.468,.628,BRICK,q,17)
        solid(*f.pt(u,1.473,q),.624,4.468,.628,f.angle)
        for h in (.308,2.847,3.861):
            _rim(f,u,h,.811,.199,q+.411,WALL if h!=.308 else STONE)
        if k==n:continue
        a=u+.28
        b=u+pitch-.28
        for r in range(12):
            def point(j,d):
                t=j/12
                return f.pt(a+(b-a)*t,2.927+.579*sin(pi*t),d)
            def top(j,d):return f.pt(a+(b-a)*j/12,step+.048,d)
            for d in (q+.291,q-.291):
                quad(point(r,d),point(r+1,d),top(r+1,d),top(r,d),BRICK,17)
            quad(point(r,q+.291),point(r+1,q+.291),
                 point(r+1,q-.291),point(r,q-.291),'69463e',12)
    _rail(f,.187,w-.187,step+.514,q-.115)

def _lobby(o,i,x,z,low,rear=False):
    """Arched lintel, upper fanlight and a single entrance on each visible
    frontage. Only the primary (west) entrance carries a name and waypoint.
    """
    from entries import Local,frame_at,top_planes,_doors
    j,t=(8,.5) if rear else DOORS[i]
    X,Z,r=frame_at(i,j,t)
    f=Local(X,Z,r,x,o['pos'][1],z)
    if not rear:
        o['entrances']=[dict(pos=[X,Z],normal=[-f.s,f.c],family='arch',wall=j,
                             confirmed=False,through=False,oriented_by_user=False,
                             control='aerial 16, snow-mov/09; centre and width estimated')]
    tone='895148' if i==TWELVE else '895249'
    width=7.99 if not rear else 9.91
    gap=4.18 if not rear else 4.46
    # Follow the *actual* landing grade. Both ends of the short flight
    # meet the walk support without a hump at the last riser.
    # A visitor stops about 1.68 m from the wall at the pull handle.
    # Give the body a level resting place there. With a 1.57 m landing
    # the capsule met the door before leaving the inclined support.
    step0=1.938
    travel=2.38 if i==TIANYA else 2.016
    run=step0+travel
    rise=1.435 if i==TIANYA else .611 if not rear else .436
    n=9 if i==TIANYA else 5 if not rear else 4
    bottom=ground(*f.plan(0,run))-(f.Y+f.y)
    sill=bottom+rise
    top=low+.83-f.y
    start=len(o['verts'])
    for k in range(n):
        h=sill-rise*k/n
        d=step0+travel*(k+.5)/n
        f.slab(0,h-.423,d,gap+1.79,.846,travel/n+.016,'acaca6',12)
        f.slab(0,h-.012,d+travel/(2*n)-.038,gap+1.829,.052,.087,'d9d6cb',12)
    f.slab(0,sill-.433,step0/2,gap+1.78,.866,step0+.019,'b7b6ae',12)
    top_planes(f,gap+1.765,start,sill,step0,run,rise)
    _doors(f,gap-.23,tone,sill,4)
    # Brick jambs and long returns flank the recessed glass door.
    f.slab(0,(top-1.16)*.5,.108,width,top+1.16,.271,tone,17)
    _w=width*.5
    for k in (-1,1):
        size=(width-gap)*.5
        u=k*(gap*.5+size*.5)
        f.slab(u,(top-1.0)/2,.759,size,top+1.0,1.261,tone,17,True)
        f.slab(k*(_w-.373),top*.481,.81,.648,top*1.066,1.738,'93564c',17)
        f.slab(k*(_w-.373),top-.147,.901,.864,.269,1.925,'a66b60',12)
        for j0 in range(12):
            f.slab(k*(_w-.373),.451+j0*.611,1.687,.654,.039,.026,'693e38',12)
        u=k*(gap/2+.435)
        f.slab(u,sill+.184,step0+.426,.41,.61,1.08,RIM,12)
        for a,b in ((step0+.066,sill),(run-.218,bottom+.063)):
            beam(f.p(u,b,a),f.p(u,b+.768,a),.031,'878e8a',6)
        beam(f.p(u,sill+.768,step0+.066),f.p(u,bottom+.831,run-.218),.055,'c9c9c2',6)
    # Semicircular double-height glazing set back in a deep stone arch.
    y=top-2.65
    a=sill+3.163
    rad=gap*.5
    f.slab(0,(y+a)*.5,.626,gap,y-a,.103,'264456',19)
    f.slab(0,(top+y)*.5,1.123,gap+.171,top-y,.512,tone,17)
    def edge(j,rr,q):
        t=j*pi/18
        return f.p(rr*cos(t),y+rr*.907*sin(t),q)
    for k in range(18):
        p,q=edge(k,rad,1.424),edge(k+1,rad,1.424)
        m,n0=edge(k,rad,1.702),edge(k+1,rad,1.702)
        tri(f.p(0,y,1.424),p,q,'294358',19)
        quad(p,m,n0,q,'6a3c36',12)
        quad(m,n0,edge(k+1,rad+.174,1.702),edge(k,rad+.174,1.702),'a77064',17)
    cap=rad*.907
    for k in range(-2,3):
        u=gap*k*.166
        b=y+cap*(1-(u/rad)**2)**.5
        f.slab(u,(a+b)/2,1.454,.079,b-a,.087,'354347',12)
    for e in (a+.26,y,y+.42):
        f.slab(0,e,1.481,gap-.094,.074,.102,'46575a',12)
    f.slab(0,y+cap,1.71,.361,.525,.227,'be8976',17)
    f.slab(0,top,.704,width+.385,.218,1.688,'9d6a5f',12)
    f.slab(0,top+.159,.699,width-.506,.131,1.528,'bb9f90',12)
    # A shallow stone canopy visible below the circular window.
    f.slab(0,a+.188,1.416,gap+1.23,.293,2.793,'7b4a40',17)
    f.slab(0,a+.38,1.421,gap+1.42,.107,2.857,'b69585',12)
    if not rear:
        if i==TWELVE:
            # Snow 09: pale nameplate above a narrow red strip. There
            # is no legible evidence for the content of the lower line.
            f.panel(0,a+.349,2.81,gap+.326,.554,.137,'ebe3d6')
            f.label(' '.join(names[i]),0,a+.344,2.942,.347,'6f392e')
            f.slab(0,a-.092,2.689,gap+.424,.326,.161,'3e2928',12)
            f.slab(0,a-.077,2.782,gap+.307,.188,.036,'a1272c',12)
            for s in (-1,1):
                u=s*(gap/2+.435)
                for k in range(n):
                    h=sill-rise*k/n
                    d=step0+travel*(k+.5)/n
                    f.slab(u,h-.263,d,.255,1.22,travel/n+.012,RIM,12)
                beam(f.p(u,sill+.333,step0),f.p(u,bottom+.456,run),.099,TRIM,6)
        else:
            f.panel(0,a+.241,2.81,gap+.741,.577,.141,'78483e')
            f.label(' '.join(names[i]),0,a+.249,2.942,.358,'f8edce')
        for k in (-1,1):f.slab(k*1.633,a+.031,2.33,.288,.081,.252,'ffe6bc',2)

def upper(o,i,p,x,z,base):
    slabs=wings(i,p)
    low=7.42
    height=low*3.
    o.update(roofline=height,fidelity='registered plan + observed western elevation; hidden returns estimated',
             evidence='survey/dorm-repair + survey/13-asbuilt + dorm-lifts left photos; aerial 16/18/21; snow-mov/09',
             height_source='aerial window count, storey heights estimated',
             upper_tiers=[],wing_levels=[6,6] if i==TWELVE else [6,6,2])
    for k,wing in enumerate(slabs):
        short=i==TIANYA and k==2
        hi=low+.526 if short else height
        shell(o,wing,base-.024,hi,WALL,'b0a99d')
        v=list(wing.exterior.coords)
        for j in range(4):
            f=Skin(o,j,v)
            if j in (0,2):
                _stair_end(f,hi,low,short)
            else:
                inside=(j==3 if k==0 else j==1 or i==TWELVE)
                _long(f,hi,low,BAYS[i][k],inside,j==1,short)
    v=list(p.exterior.coords)
    if i==TIANYA:
        link=Polygon([v[j] for j in (3,4,17,18)])
        shell(o,link,base-.024,low,WALL,'aaa398')
    for j in range(len(v)-1):
        _base(Skin(o,j,v),i,j,low)
    o['decor_end']=len(o['verts'])
    _lobby(o,i,x,z,low)
    if i==TWELVE:_lobby(o,i,x,z,low,True)
