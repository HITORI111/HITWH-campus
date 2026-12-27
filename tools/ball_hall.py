"""B66. Two pale metal roof decks and the recessed centre at the
south elevation, from aerial 27 and frames 230.9 & 232.4.
"""
from architecture import *
ID=657768296
HIGH=17.397
LOW=13.241
BREAK=-162.
RUBY='b05161'
EDGE='ab4761'
GYM='b2cad6'

def _roof(o):
    for x0,x1,height in [(-200.35,BREAK,LOW),(BREAK,-121.04,HIGH)]:
        L=x1-x0
        mid=(x0+x1)*.5
        y=height+.126
        for s in [-1.,1.]:
            for k in range(26):
                a,b=x0+L*k/26,x0+L*(k+1)/26
                def p(x,r,d):return local(o,x,d,-600.343+s*r)
                c=[GYM,'b2c5da','afc9d5','b2c7d6'][k%4]
                q=(p(a,0,y+.314),p(a,22.055,y),p(b,22.055,y),p(b,0,y+.314))
                quad(*(q if s>0 else q[::-1]),c,28)
                beam(p(a,0,y+.326),p(a,22.076,y+.012),.033,'8ea8b5',4)
            box(*local(o,mid,y+.062,-600.343+s*22.079),L+.29,.61,.38,TRIM,12)
        box(*local(o,mid,y+.403,-600.343),L,.151,.138,'859eab',12)
        for x in [x0,x1]:
            box(*local(o,x,y+.111,-600.342),.25,.391,44.317,WHITE,12)
        box(*local(o,mid,y+.09,-600.351),L,.159,44.173,'86a2b4',12)
        solid(*local(o,mid,y,-600.351),L,.51,44.171)
    # The west-facing clerestory between roof levels (230.9 s) can be
    # seen through the open east gallery of the student activity centre.
    # Five dark lights interrupt the pale return below a deep overhang.
    box(*local(o,BREAK-.053,14.506,-600.27),.29,2.437,43.968,WHITE,17)
    box(*local(o,BREAK-.687,16.439,-600.27),1.687,2.322,44.688,RUBY,17)
    for i in range(5):
        z=-600.26+(i-2)*7.739
        width=[5.948,7.014,7.143,7.014,5.948][i]
        box(*local(o,BREAK-.225,14.53,z),.194,.994,width,IRON,37)
        for k in range(1,5):
            box(*local(o,BREAK-.338,14.533,z+(k/5-.5)*width),.037,1.004,.046,METAL,12)
    for y in (15.673,16.487,17.29):
        box(*local(o,BREAK-1.548,y,-600.27),.064,.052,44.792,'8c3647',12)
    for i in range(26):
        box(*local(o,BREAK-1.563,16.438,-620.998+1.662*i),.038,2.282,.041,'973e49',12)
    # Overlapping cap prevents a daylight line at the two corners.
    box(*local(o,BREAK-.759,17.659,-600.26),1.876,.154,44.796,TRIM,12)

def portals(f,low,high,o,detail):
    # The white infill is set behind two red returns. It is easy to
    # mistake the red slotted wing for a fully occupied four-storey wall.
    n=4
    width=high-low
    step=width/n
    c=(high+low)*.5
    if detail:
        for i in range(n):
            for row in range(3):
                f.window(low+(i+.5)*step,4.172+row*3.387,step*.609,1.941,.472,row,i,3,16,.134)
        return
    f.slab(c,5.397,width,16.19,.163,WHITE,.051,17)
    for r in range(3):
        for k in range(n):
            x=low+(k+.5)*step
            f.pane(x,4.172+r*3.387,step*.609,1.941,.17,GLASS[(k+r)%6],16)
    ground0=f.level
    panes(f,low,high,ground0,2.812,12,2,.232)
    doors(f,c,ground0+.198,6.029,3.084,6,.447)
    jamb(o,f,low+.372,6.464,.784,16.824,2.72,1.205,RUBY)
    jamb(o,f,high-.418,5.489,.836,14.328,2.71,1.204,RUBY)
    # The south view meets a deep return on the east. Four groups of
    # windows turn the corner; the header itself extends past the top.
    f.slab(c,15.994,width+.54,2.826,3.227,RUBY,1.368,17)
    f.slab(c,13.493,width-.182,2.012,.341,WHITE,.252,17)
    panes(f,low+.907,high-.922,13.003,14.279,4,1,.448)
    for side in (-1,1):
        u=c+side*(width*.5-.913)
        f.slab(u,7.381,.337,14.79,2.611,WHITE,1.251,17)
        for j in range(4):
            f.slab(u-.193*side,1.693+3.447*j,.071,2.040,1.927,GLASS[j],1.311,37)
            f.slab(u-.203*side,1.696+3.447*j,.088,2.042,.065,DARK,1.313,12)
    for j in range(3):f.slab(c,14.909+j*.879,width+.41,.052,.097,'8e3844',2.998,12)
    f.slab(c,ground0+3.496,7.171,.209,1.874,'526273',.91,12)
    f.slab(c,ground0+.068,7.314,.253,2.354,'c6b3a6',1.133,12)

def elevation(o,f,detail):
    j=f.j
    if j in (1,3):
        # Both public views read from left to right on the south wall.
        def X(u):return f.length-u if j==3 else u
        def pair(a,b):return min(X(a),X(b)),max(X(a),X(b))
        low,high=pair(42.13,56.98)
        if j==3:portals(f,low,high,o,detail)
        u0,u1=pair(.04,42.41)
        center=(u0+u1)*.5
        if not detail:
            # A clear strip of recessed ground-floor glazing is visible
            # beneath the suspended western volume. The old screen was
            # almost flush to grade and hid those column feet.
            panes(f,u0,u1,f.level-.25,2.973,26,2,.154)
            piers=[.989+6.642*k for k in range(7)]
            if j==3:piers[2:3]=[11.409,17.011]
            for station in piers:
                x=X(station)
                jamb(o,f,x,1.224,.914,3.4,1.479,.723,WHITE)
                f.slab(x,.165,1.045,.487,1.518,STONE,.739,12)
            if j==3:
                x=X(14.21)
                doors(f,x,.382,4.47,2.404,4,.64)
                u,_,v=f.pt(x,0,3.57)
                stair(o,u+o['pos'][0],v+o['pos'][2],5.751,1.104,.362,3,
                      f.angle,'bcb5aa',1.866,.016)
                f.slab(x,2.914,5.924,.201,2.094,TRIM,1.172,12)
            f.slab(center,8.019,u1-u0,10.626,1.924,RUBY,1.078,17)
            for h in (2.791,13.278):f.slab(center,h,u1-u0+.278,.263,2.056,EDGE,1.074,17)
        for k in range(18):
            u=X(2.89+k*2.041)
            if detail:
                f.recess(u,8.144,.971,8.116,2.099,2.359,'80414a')
                for n in range(4):f.slab(u,5.027+n*2.022,.809,.067,.133,IRON,2.163,12)
            else:
                panes(f,u-.492,u+.492,4.091,12.208,1,4,2.091,16)
                f.panel(u,6.74,.951,1.183,STONE,2.133,17)
                f.slab(u,12.103,1.029,.357,.193,TRIM,2.198,12)
        if not detail:
            f.slab(X(58.308),16.021,41.613,2.794,.91,RUBY,.306,17)
            for y in range(3):
                f.slab(X(58.057),14.918+y*.877,41.06,.051,.074,'8e3747',.804,12)
            for i in range(38):
                f.slab(X(38.433+i*1.054),16.04,.047,2.724,.075,'993944',.807,12)
        for k in range(8 if j==3 else 12):
            u=X(59.788+k*2.257 if j==3 else 45.371+k*2.695)
            if not detail:
                f.panel(u,7.22,1.075,12.524,'e6dbd4',.18,17)
                f.pane(u,13.779,1.097,1.286,.808,GLASS[(k+1)%6],16)
                for n in range(4):
                    f.pane(u,2.002+n*3.228,1.066,2.178,.208,GLASS[(k+n)%6],16)
            else:
                for n in range(4):f.recess(u,2.002+n*3.228,1.081,2.176,.216,.486,'874c59')
        if not detail:
            if j==1:
                panes(f,38.452,43.613,.183,13.064,4,4,.131)
            f.slab(X(66.196),-.928,22.384,2.153,.316,'ad6870',.072,17)
        return
    if j==2:
        # White eastern inset is one continuous bay between two red wings.
        width=23.08
        if not detail:
            f.slab(f.c,6.414,width,16.653,.283,WHITE,.096,17)
            f.slab(f.c,15.836,f.length+.081,3.293,.394,RUBY,.159,17)
        for group in range(3):
            n=[4,6,4][group]
            a,b=[(1.297,f.c-width/2-1.306),(f.c-width*.5+.047,f.c+width*.5-.047),
                 (f.c+width*.5+1.366,f.length-1.3)][group]
            for k in range(n):
                u=a+(k+.5)*(b-a)/n
                span=2.321 if group==1 else 1.117
                if group!=1 and not detail:f.slab(u,7.176,span+.044,13.516,.103,STONE,.114,12)
                for r in range(4):
                    y=2.18+r*3.374
                    if detail:f.window(u,y,span,1.812,.519,r,k,2,16,.172)
                    else:f.pane(u,y,span,1.812,.269,GLASS[(k+r)%6],16)
                if not detail and group!=1:f.pane(u,15.043,span,1.311,.378,GLASS[1],16)
        return
    # On the west, 230.9 s shows the tall slit return facing the gallery.
    # The lower part is occluded, so follow the south wing's rhythm.
    if not detail:
        panes(f,.57,f.length-.57,-.47,2.832,17,2,.117)
        for j in range(7):
            jamb(o,f,.618+j*7.094,1.161,.846,3.211,1.636,.712,WHITE)
        f.slab(f.c,8.018,f.length+.15,10.528,1.943,RUBY,1.051,17)
        f.slab(f.c,2.891,f.length+.359,.362,2.124,EDGE,1.085,17)
        f.slab(f.c,13.279,f.length+.247,.237,2.121,EDGE,1.093,17)
        for k in range(22):
            u=1.887+k*(f.length-3.776)/21
            panes(f,u-.484,u+.484,4.082,12.205,1,4,2.173,16)
            f.panel(u,6.74,.947,1.183,STONE,2.217,17)
            f.slab(u,12.103,1.029,.357,.193,TRIM,2.253,12)
    else:
        for k in range(22):
            f.recess(1.887+k*(f.length-3.776)/21,8.143,.967,8.117,2.183,2.373,'7d4741')
def build():
    p=B[ID].simplify(.35)
    upper=p.intersection(rect(BREAK,-640,-90,-555))
    o=body(ID,HIGH,4,'Aerial 27, 28 / 358853967 232.4',RUBY,BLUE,(LOW,upper))
    o.update(clerestory=5,west_slots=22,wing_roofs=[LOW,HIGH],south_slots=[18,4,8],east_inset=[4,6,4])
    for f in sides(o):elevation(o,f,False)
    _roof(o)
    return o

def detail(o):
    rec=layer(o,'球馆 · 两段金属屋顶、侧端白色嵌墙',5)
    for f in sides(o):elevation(o,f,True)
    rec.update(walls=[0,1,2,3],bays=[22,30,14,30])
    return rec
