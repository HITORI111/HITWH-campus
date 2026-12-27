"""Two building wings in B71: photo 31 looking south and 24 looking
west. Structural wings supplied by elevations.innovation. The short ends
have a triangular surround over three slots. Accessory details are estimates.
"""
from architecture import *
from quarters_detail import pipe
from shapely.geometry import Polygon
from shapely.geometry.polygon import orient
ID=1226893268
SNOW='f2f0e9';PALE='d6d9d6';BAND='b6bbc0';SILL='cacece'
def arch(f,x,y,w,r,q):
    for j in range(18):
        def p(k,d,rim):
            t=pi*k/18.
            return f.pt(x+(w*.5+rim)*cos(t),y+(r+rim)*sin(t),d)
        quad(p(j,q,.0),p(j+1,q,.0),p(j+1,q,.221),p(j,q,.221),'aaa59a',17)
        beam(p(j,q+.034,.098),p(j+1,q+.034,.098),.056,SNOW,6)

def doorway(o):
    f=sides(o)[0];c=f.c
    # The blue canopy is underslung; no free-standing wall on the stairs.
    f.slab(c,3.342,7.717,.161,1.381,'264352',2.977,37)
    f.slab(c,3.215,7.727,.233,.134,'21525b',3.677,12)
    for j in range(11):
        x=c+(j-5)*.637
        f.slab(x,3.457,.063,.123,2.854,'57787b',1.938,12)
    doors(f,c,.527,5.823,2.753,6,.622)
    f.slab(c,6.707,11.788,1.014,1.561,'bcb4a5',.847,17)
    for s in (-1,1):
        u=c+s*4.524
        f.slab(u,3.391,1.301,7.001,1.458,'c2bcae',.766,17)
        f.slab(u,.42,1.461,1.075,1.814,'9f9992',.807,12)
        for j in range(10):f.slab(u,1.114+.461*j,1.32,.039,.036,'9e9687',1.508,12)
    for j in range(7):
        if j==3:continue
        x=f.length*(j+.5)/7
        arch(f,x,3.708,4.279,1.983,.757)
        f.slab(x,.213,4.66,.491,.714,'b4b2a7',.44,12)

def crown(f,H,high):
    # Recessed roof well with shallow arched centre and projecting head.
    w=f.length*.452
    y=H+1.19
    c=f.c
    q=.214
    f.slab(c,y,w,2.562,.582,SNOW,q,17)
    f.slab(c,y+1.33,w+.231,.197,.676,WHITE,q,17)
    def pt(a,d,z):return f.pt(c+(a-9)*.714,H+2.42+(1.771 if high else .51)*(.5+.5*cos((a-9)*pi/9))+d,z)
    for k in range(18):
        for depth in (.481,-.141):
            quad(f.pt(c+(k-9)*.714,H+2.374,depth),pt(k,0.,depth),
                  pt(k+1,.0,depth),f.pt(c+(k-8)*.714,H+2.374,depth),SNOW,17)
        quad(pt(k,0.,.488),pt(k,0.,-.14),pt(k+1,0.,-.14),pt(k+1,0.,.488),WHITE,17)
        beam(pt(k,.054,.584),pt(k+1,.054,.584),.111,TRIM,6)
        beam(pt(k,-.216,.513),pt(k+1,-.216,.513),.062,BAND,6)
    for s in (-1,1):
        f.slab(c+s*w*.5,y,.317,2.611,12.442,PALE,-5.818,17)
    f.slab(c,y,w+.396,2.617,.372,PALE,-11.949,17)
    f.slab(c,H+.233,w,.365,12.53,'707373',-5.896,12)
    f.slab(c,H+.46,w-.45,.167,12.14,'888985',-5.896,12)
    for j in range(25):f.slab(c+(j-12)*(w-.56)/25,H+.554,.054,.047,11.936,'666f70',-5.889,12)
def end(f,base,H,near,details):
    L=f.length;c=f.c
    sl=(H-base)/6.
    if not details:
        # The face into the dorm court is legible as a mostly bare wall
        # with three axes. Horizontal slit and white rim at the crown.
        for s in (-1,1):
            f.slab(c+s*L*.279,(H+base)*.5,.446,H-base,.728,SNOW,.376,17)
        parapet(f,H,WHITE,.097,.742)
        f.slab(c,H-sl-.113,L+.321,.465,.873,WHITE,.297,17)
        for s in (-1.,1.):
            def p(t):return f.pt(c+s*t*L*.265,H-sl+1.684-1.737*t,.729)
            beam(p(0),p(1),.241,'dedcd3',5)
            beam(f.pt(c,.0,.571),f.pt(c,H,.571),.069,'d6d0ca',4)
        f.slab(c,H-sl-1.634,L*.577,3.227,.294,SNOW,.165,17)
        f.slab(c,base+.103,L+.134,.543,.827,'c6c5bf',.334,17)
        for i in (0,1):
            x=.613 if i else L-.629
            pipe(f,x,base,H,.493)
    for k in range(3):
        u=c+(k-1)*L*.132
        for r in range(6):
            y=base+(r+.511)*sl
            width=1.286 if r==5 else 1.653
            if details:
                f.window(u,y,width,2.446,.697,r,k,2,16,.251)
            else:
                f.pane(u,y,width,2.443,.365,GLASS[(k+r)%6],16)
                f.slab(u,y-1.327,width+.341,.19,.461,SILL,.348,12)
    return 3

def upper(o,wing,side,detail=None):
    pts=list(orient(wing,1).exterior.coords)
    H=o['roofline'];base=o['cap_y']
    for j in range(4):
        f=Skin(o,j,pts)
        length=f.length
        if length<39.:
            n=end(f,base,H,j==1,detail is not None)
            if detail is not None:
                detail['walls'].append(j+4*side);detail['bays'].append(n)
            continue
        front=j==0
        accent=front and side==0
        n=7 if side==0 else 9
        pitch=(length-1.087)/n; dy=(H-base)/6.
        if not detail:
            for y,w,d in [(H-.126,.64,.762),(H-dy,.432,.795),(base+.138,.481,.683)]:
                f.slab(f.c,y,length+.316,w,d,WHITE,.384,17)
            parapet(f,H,WHITE,.088,.641)
            if accent:crown(f,H,True)
            if front and side==1:
                f.slab(f.c,H+.814,length*.439,1.751,.624,SNOW,.318,17)
                f.slab(f.c,H+1.736,length*.44,.113,.744,SILL,.306,12)
            for t in (0.,1.):
                u=.33+(length-.66)*t
                f.slab(u,(H+base)/2,.768,H-base+.329,.477,TRIM,.318,17)
        for k in range(n):
            x=.543+pitch*(k+.5)
            inner=accent and k==n//2
            ncol=5 if inner else 4
            clear=pitch*(.848 if inner else .806)
            if not detail:
                for b in range(ncol+1):
                    u=x+clear*(b/ncol-.5)
                    width=.352 if b in (0,ncol) else .245
                    f.slab(u,(H-dy+base)*.5,width,H-dy-base,.553,'f2f1ea',.287,17)
                if inner:
                    for s in (-1,1):
                        u=x+s*(pitch*.5+.117)
                        f.slab(u,(H+base)/2,1.073,H-base+.42,1.161,SNOW,.542,17)
                        for y in (base+.427,H-.217):
                            f.slab(u,y,1.216,.763,1.363,WHITE,.639,12)
            for row in range(6):
                for col in range(ncol):
                    x0=x+clear*((col+.5)/ncol-.5)
                    y=base+dy*(row+.491)
                    w=(clear/ncol)*(.747 if row==5 else .816)
                    h=2.147 if row==5 else 2.351
                    if detail:
                        # Individual reveals, one upper transom for each bay.
                        f.recess(x0,y,w,h,.181,.397,'a0a8aa')
                        f.panel(x0,y+.513,w,.067,'bbc4c2',.268,12)
                        for s in (-1,1):f.panel(x0+s*w/2,y,.049,h,'c5c7c7',.406,12)
                        f.panel(x0,y-h/2-.16,w+.063,.042,'a0a49f',.442,12)
                    else:
                        f.pane(x0,y,w,h,.216,GLASS[(row+col+k*3)%6],16)
                        f.slab(x0,y-.532*h,w+.113,.115,.378,'d8d8ce',.222,12)
        if detail:
            detail['walls'].append(j+4*side)
            detail['bays'].append(n)
def skin(o):
    rec=layer(o,'创新创业园 · 北面拱洞、中央五联窗、错层窗套')
    x,y,z=o['pos']
    for side,section in enumerate(o['upper_tiers']):
        wing=unary_union([Polygon([(u+x,v+z) for u,v in face])for face in section['roof_triangles']])
        # Restore the ring start used in the original long-wing construction.
        pts=np.asarray(wing.exterior.coords)[:-1]
        index=np.argmin(np.sum(pts,axis=1))
        p=Polygon(np.roll(pts,-index,axis=0))
        upper(o,p,side,rec)
    return rec

