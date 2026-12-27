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
        v0,v1=-622.37,-578.274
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
    f.slab(c,15.365,width+.54,4.084,2.939,RUBY,1.266,17)
    for j in range(4):f.slab(c,14.414+j*.795,width+.41,.052,.097,'8e3844',2.771,12)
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
            panes(f,u0,u1,f.level-1.04,.364,20,1,.154)
            f.slab(center,6.91,u1-u0,12.895,1.924,RUBY,1.078,17)
            for h in (.577,13.278):f.slab(center,h,u1-u0+.278,.263,2.056,EDGE,1.074,17)
        for k in range(18):
            u=X(2.89+k*2.041)
            if detail:
                f.recess(u,7.13,.971,9.674,2.099,2.359,'80414a')
                for n in range(4):f.slab(u,3.334+n*2.3,.809,.067,.133,IRON,2.163,12)
            else:
                panes(f,u-.492,u+.492,2.306,11.98,1,4,2.091,16)
                for h in [3.928,6.112]:f.panel(u,h,.951,1.084,STONE,2.133,17)
        if not detail:
            f.slab(X(57.593),15.516,41.613,3.812,.91,RUBY,.306,17)
            for y in range(4):
                f.slab(X(58.057),14.122+y*.877,41.06,.051,.074,'8e3747',.804,12)
            for i in range(38):
                f.slab(X(38.433+i*1.054),15.512,.047,3.642,.075,'993944',.807,12)
        for k in range(8 if j==3 else 12):
            u=X(59.788+k*2.257 if j==3 else 45.371+k*2.695)
            if not detail:
                f.panel(u,7.22,1.075,12.524,'e6dbd4',.18,17)
                f.pane(u,15.01,1.097,1.825,.808,GLASS[(k+1)%6],16)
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
    # The west edge looks toward the activity centre, with a strip of
    # short lights at the ridge and a recessed ground-floor connector.
    if not detail:
        panes(f,.57,f.length-.57,-.47,3.,17,2,.117)
        for k in range(22):
            f.pane(1.31+k*(f.length-2.617)/21,11.097,1.148,1.176,.141,GLASS[k%6],16)
    else:
        for k in range(22):
            f.recess(1.31+k*(f.length-2.617)/21,11.097,1.148,1.176,.162,.38,'7d4741')
def build():
    p=B[ID].simplify(.35)
    upper=p.intersection(rect(BREAK,-640,-90,-555))
    o=body(ID,HIGH,4,'Aerial 27, 28 / 358853967 232.4',RUBY,BLUE,(LOW,upper))
    o.update(wing_roofs=[LOW,HIGH],south_slots=[18,4,8],east_inset=[4,6,4])
    for f in sides(o):elevation(o,f,False)
    _roof(o)
    return o

def detail(o):
    rec=layer(o,'球馆 · 两段金属屋顶、侧端白色嵌墙',5)
    for f in sides(o):elevation(o,f,True)
    rec.update(walls=[0,1,2,3],bays=[22,30,14,30])
    return rec
