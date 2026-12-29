"""M / G teaching wings from 358853967 at 03:42.38 and 03:45.52.
Measured features are kept distinct from estimated orthographic depths.
"""
from math import cos,sin,pi,tau
from shapely.geometry import Polygon
from geo import B,pts
from academic import M,G
from buildkit import box,beam,cyl,tri,quad,triangle,solid,ground
from facades import Wall
from architecture import layer,stair,doors,sign,METAL
from frontage5 import Skin
LIME='f3f0e7'; BUFF='ead5b5'; TRIM='e4d8be'; STONE='98928a'
BRONZE='525453'; RUST='a34243'
# Derived only for the extruded shells. The porch occupies the forward projection.
# The intermediate terrace of M visibly lies behind its two classroom wings.
M_AXIS=-258.65
G_AXIS=-166.98
HEIGHT={M:22.381,G:12.426}
def apply():
    m=pts(M)
    B[M]=Polygon(m[:10]+[(-268.56,36.83),(-268.55,29.628),
        (-265.05,29.628),(-262.11,32.463),(M_AXIS,33.09),(-255.19,32.523),
        (-252.25,29.717),(-248.67,29.721),(-248.67,37.0)]+m[16:])
    # The roof and portico in 09, 222.38 and 223.60 support a narrower
    # outer pair of wings, with daylight for the west stair. Preserve
    # every step of the intermediate recesses and the four central facets.
    def outer(x):
        u=x-M_AXIS
        return x-(1. if u>0 else -1.)*max(0.,abs(u)-10.)*.086
    B[M]=Polygon([(outer(x),z)for x,z in B[M].exterior.coords])
    # G has two continuous balcony end planes. The small stair-step in the
    # original west polygon obscured half of the balcony.
    g=pts(G)
    B[G]=Polygon([(-197.831,25.453),*reversed(g[11:20]),
        (-143.63,37.24),(-157.29,31.21),(-158.75,33.51),
        (-175.21,33.52),(-176.68,32.43),(-190.19,37.32)])
    assert B[M].is_valid and B[G].is_valid
def module(w,u,y,width,height,bars,color,depth=.32,toplight=True):
    """Structural head, four reveals, recessed gasket, glass, rails and stone sill."""
    p=w.pt
    a=u-width*.5; b=u+width*.5
    lo=y-height*.5;hi=y+height*.5
    q=.058
    # The reveal recedes 26 cm behind the outer render. Amber blinds and
    # the secondary reflection are projected only on the clear pane.
    for v,tone in [(a,'978f85'),(b,'b3ac9e')]:
        quad(p(v,lo,depth),p(v,hi,depth),p(v,hi,q),p(v,lo,q),tone)
    for h,tone in [(lo,'c6bba9'),(hi,'776d63')]:
        quad(p(a,h,depth),p(b,h,depth),p(b,h,q),p(a,h,q),tone)
    w.face(u,y,width+.013,height+.017,'212c2c',q)
    def f(x,t):return p(x,t,q+.023)
    i,j=a+.069,b-.069
    l,h=lo+.067,hi-.067
    triangle(f(i,l),f(j,l),f(j,h),color,16,(0,0),(1,0),(1,1))
    triangle(f(i,l),f(j,h),f(i,h),color,16,(0,0),(1,1),(0,1))
    for k in range(1,bars):
        x=a+width*k/bars
        w.slab(x,y,.067,height,.091,BRONZE,q+.062)
        w.face(x+.021,y,.013,height,'a3b4ac',q+.11)
    if toplight:w.slab(u,y+.136*height,width,.064,.086,BRONZE,q+.077)
    w.slab(u,lo-.058,width+.235,.117,depth+.101,LIME,(depth+.14)*.5)
    w.face(u,lo-.158,width+.162,.092,'918779',depth+.005)
    w.face(u,hi+.02,width+.042,.042,'867f75',depth+.012)

G_GLASS=('124837','123c35','1f543e','184a41','245138')
M_GLASS=('223940','233940','1c3136','1e3439','304142')
G_PLINTH='8e847b'
SASH='b6b4a9'
PLAIN='c8b79a'
MARBLE='bdb5a8'
DARK='27332b'
THRESH='18302f'
PANEL='3b5467'
CAP='776d63'

def _light(w,u,y,width,height,bars,col,detail,depth=.356,top=.151):
    # Keep the same glass type, aperture return and trim in both quality
    # levels. Only thin bars and joints switch off at a distance.
    q=depth-.237
    if not detail:
        w.recess(u,y,width,height,q-.013,depth,'a39c8f')
        w.panel(u,y,width+.03,height+.037,'212c2c',q-.019,12)
        w.pane(u,y,width-.107,height-.103,q,col,44 if col in G_GLASS else 16)
        w.slab(u,y-height*.5-.051,width+.177,.113,.304,LIME,depth-.06,12)
        w.panel(u,y+height*.5+.039,width+.09,.071,'867f75',depth+.01,12)
        w.panel(u,y+top*height,width,.065,BRONZE,q+.059,12)
        if bars%2==0:w.panel(u,y,.073,height,BRONZE,q+.058,12)
        return
    for n in range(1,bars):
        v=u+width*(n/bars-.5)
        w.slab(v,y,.061,height+.014,.106,BRONZE,q+.055,12)
        w.panel(v+.026,y,.012,height,'a3b4ac',q+.114,12)
    for s in (-1.,1.):
        w.slab(u+s*(width*.5+.039),y,.083,height+.22,.124,LIME,depth-.045,17)
    w.slab(u,y+top*height,width,.081,.092,BRONZE,q+.067,12)
    w.panel(u,y-height*.5-.154,width+.16,.051,'918779',depth+.061,12)

def _cornice(w,h,m,near):
    length=w.length;c=w.c
    # Deep shadow channel and a capped parapet. Separate the fascia from
    # the roof membrane so there is a real recess on the roof-facing side.
    if not near:
        w.slab(c,-.688,length+.061,1.794,.154,STONE,.062,12)
        w.slab(c,h-.421,length+.167,.667,.402,LIME,.16,17)
        w.slab(c,h-.131,length+.287,.174,.593,LIME,.249,12)
        w.slab(c,h+.202,length+.136,.434,.273,CAP,-.022,12)
        w.slab(c,h+.44,length+.219,.09,.334,TRIM if m else STONE,.0,12)
        if m:
            w.slab(c,h-.788,length+.128,.111,.361,TRIM,.11,12)
            w.slab(c,h-2.103,length+.11,.165,.323,TRIM,.129,12)
            w.slab(c,4.534,length+.123,.166,.281,LIME,.21,12)
    else:
        for q in (h-.946,h-1.062):
            w.slab(c,q,length+.143,.055,.214,PLAIN,.156,12)
        if m and length>5.1:
            n=max(6,round(length/.949))
            for j in range(n):
                w.slab((j+.5)*length/n,h-.714,.246,.176,.331,TRIM,.29,12)
        if not m and length>2.5:
            # Flights show regular square-ended interruptions in the
            # dark roof edge, aligned with the wall pilasters.
            n=max(1,round(length/3.71))
            for k in range(n):
                w.slab((k+.5)*length/n,.964*h,.528,.668,.241,LIME,.107,17)

def _stonework(w,height,detail):
    # The plinth is taller under G. Running joints break at the corners.
    if not detail:
        w.slab(w.c,height*.35-.263,w.length+.128,height+.879,.322,STONE,.148,12)
        w.slab(w.c,height,w.length+.129,.127,.421,LIME,.15,12)
        return
    n=max(2,round(w.length/.963));step=w.length/n
    rows=4 if height>1. else 3
    colors=('8e847b','b1a392','a49288','bab2a5')
    for j in range(rows):
        offset=-.5 if j%2 else 0.
        for k in range(n+(j%2)):
            a=max(.0,(k+offset)*step);b=min(w.length,(k+offset+1.)*step)
            w.panel((a+b)*.5,height*(j+.5)/rows,b-a-.026,height/rows-.021,colors[(k+j*3)%4],.317,12)

def _m_wing(w,h,detail):
    L=w.length
    _stonework(w,.824,detail)
    # Four slim orders. Side returns are broad and wall-like, with three
    # openings on each floor, never a ribbon across the full facade.
    step=L*.255
    for k in range(3):
        u=w.c+(k-1)*step
        for j,r in enumerate((.132,.347,.574,.802)):
            _light(w,u,h*r,step*(.646 if j==0 else .613),h*(.132 if not j else .129),4,
                   M_GLASS[(k+2*j)%5],detail,.38,.088)
            if detail:
                w.slab(u,r*h+h*.067+.067,.329,.194,.157,LIME,.389,12)
                # White lug sills and a narrow drip line across one
                # group only. The end wings keep their shorter slots.
                bottom=r*h-h*(.066 if not j else .0645)
                w.slab(u,bottom-.133,step*.679,.057,.387,'aa9482',.266,12)
                for side in (-1,1):
                    w.slab(u+side*step*.237,bottom-.187,.137,.249,.247,LIME,.31,17)
    for j in range(4):
        u=w.c+(j-1.5)*step
        top=h-2.297
        if not detail:
            w.slab(u,(top+4.66)*.5,.782,top-4.63,.425,LIME,.404,17)
            for y,b,rise in [(4.732,1.013,.275),(4.987,.954,.156),
                             (top-.53,.946,.241),(top-.29,1.066,.187),(top-.118,1.25,.213)]:
                w.slab(u,y,b,rise,.534,LIME,.438,17)
        else:
            for k in range(5):
                w.slab(u+(k-2)*.134,(top+4.521)*.5,.031,top-5.812,.059,TRIM,.644,12)
            core=(top+4.66)*.5
            for r in (-.192,.192):
                w.panel(u+r,core,.027,top-5.872,'fff5df',.665,17)
    if detail:
        for r in (.229,.463,.691):
            w.panel(w.c,r*h,L,.029,'c6ad8a',.091,12)
    return 3

def _m_end(w,h,detail):
    j=w.j
    if j in (9,17,28,36):
        # The four end stair cores in the side-on G footage show seven
        # single landing lights, not seven floors of full classroom bays.
        side=j in (17,36)
        u=w.length-1.238 if side else 1.238
        for k in range(7):_light(w,u,h*(.114+.124*k),.982,.891,1,DARK,detail,.283,.355)
        if detail:
            for k in range(1,8):
                w.panel(w.c,h*.117*k,w.length,.024,PLAIN,.063,12)
            for off in (-.113,.113):
                w.slab(u+off,h-2.254,.031,.364,.084,TRIM,.164,12)
        return 1
    if j in (10,16,29,35):
        if not detail:
            for k in range(4):w.slab(w.c,h*(.2+.2*k),w.length,.024,.092,PLAIN,.041,12)
        return 0
    if j in (11,15,30,34):
        u=w.c
        for k in range(4):
            _light(w,u,h*(.131+.224*k),2.159,2.196,3,M_GLASS[(j+k)%5],detail,.326,.117)
        return 1
    if j in (13,32):
        for k in range(4):_light(w,w.c,h*(.126+.227*k),2.369,2.236,3,DARK,detail)
        return 1
    if w.length<4.:return 0
    n=max(1,round((w.length-1.42)/5.122))
    for j0 in range(n):
        u=.665+(j0+.5)*(w.length-1.33)/n
        for r in range(4):
            _light(w,u,h*(.129+.222*r),min(3.42,(w.length-1.33)*.637/n),2.464,3,
                   M_GLASS[(r+2*j0)%5],detail,.317,.121)
    return n

def _m_core(w,h,detail):
    length=w.length
    if w.j in (21,22,23,24):
        for k,y in enumerate((7.886,13.361,18.64)):
            _light(w,w.c,y,length*.69,4.229,3,'152429',detail,.433,.093)
            if detail:
                for j in (-1,1):w.slab(w.c,y+j*.964,length*.676,.047,.092,BRONZE,.262,12)
        # Three white mullion piers run through two floors of the bow.
        if not detail and w.j in (22,23,24):
            w.slab(.0,15.78,.622,10.957,.563,LIME,.392,17)
            for y,span,hh in [(10.56,.75,.889),(11.101,.806,.169),(20.962,.801,.218)]:
                w.slab(.0,y,span,hh,.79,LIME,.394,17)
        return 1
    if w.j in (20,25):
        for k,y in enumerate((7.958,13.246,18.502)):
            _light(w,w.c,y,1.836,2.938,2,'243433',detail,.341)
            if k and not detail:
                w.slab(w.c,y-1.463,length,.213,1.737,TRIM,.85,12)
                for s in (-1.,1.):w.slab(w.c+s*length*.417,y-1.795,.223,.429,.656,LIME,.597,17)
            if k and detail:
                w.slab(w.c,y-.456,length,.065,.071,BRONZE,1.605,12)
                for j in range(10):
                    w.slab((j+.5)*length/10,y-.89,.028,.931,.049,BRONZE,1.602,12)
        return 1
    if w.j in (19,26):
        # A deep side return with one leaf at each landing. Leave
        # the exposed column line separated from the back wall.
        for k,y in enumerate((7.913,13.191,18.447)):
            u=length-1.691 if w.j==19 else 1.691
            _light(w,u,y,2.157,2.314,2,'243433',detail,.417)
        if detail:
            for offset in (.361,w.length-.367):
                w.slab(offset,11.278,.101,21.394,.131,TRIM,.191,12)
        return 1
    return _m_end(w,h,detail)


def _g_wing(w,h,detail,front):
    _stonework(w,1.085,detail)
    n=4 if front else max(1,round(w.length/3.984))
    step=(w.length-.336)/n
    for k in range(n):
        u=.168+(k+.5)*step
        width=min(2.45,.573*step)
        for j,mid in enumerate((h*.252,h*.661)):
            _light(w,u,mid,width,h*(.225 if j==1 else .213),2,G_GLASS[(k+j*2)%5],
                   detail,.337,.116)
        if not detail:
            w.slab(u,h*.453,width,.155*h,.183,'e0ac98',.081,17)
            # The upper green transom is particularly clear in 224.13.
            # It has a separate sill, with slimmer wing lights above.
            for floor in (.252,.661):
                low=h*(floor-.106)
                w.slab(u,low-.137,width+.167,.051,.347,'967765',.215,12)
                w.panel(u,low-.025,width+.263,.052,'fff1d3',.401,12)
        elif front:
            # Incised fans over the upper lights are relief in the
            # plaster, not another row of arched glass.
            foot=h*.797
            for j in range(11):
                t=pi*j/10.
                beam(w.pt(u,foot,.074),w.pt(u+width*.48*cos(t),foot+.688*sin(t),.07),.014,'c0ab93',4)
            for j in range(10):
                def pt(k):
                    t=pi*k/10.
                    return w.pt(u+width*.489*cos(t),foot+.704*sin(t),.072)
                beam(pt(j),pt(j+1),.023,'c0ab93',4)
    for j in range(n+1):
        x=.168+j*step
        if not detail:
            for y,width,rise,depth in [(.791,.476,.342,.218),(.59,.764,.052,.372),
                                       (.426,.627,.039,.342),(.972,.569,.13,.38)]:
                w.slab(x,h*y,width,h*rise,depth,LIME,depth*.5+.093,17)
            for y,size,d in [(h+.326,.735,.217),(h+.623,.556,.422),(h+.884,.634,.115)]:
                w.slab(x,y,size,d,size,LIME,.154,17)
        else:
            for group in (.388,.545):
                for k in (-1,0,1):
                    w.slab(x+k*.171,h*group,.103,.401,.371,TRIM,.24,17)
            for s in (-1.,1.):
                w.panel(x+.168*s,h*.823,.032,h*.266,'ddd5be',.324,12)
    return n

def _rail(w,u,width,y,d,detail,posts):
    if not detail:
        w.slab(u,y+.98,width+.375,.146,.232,LIME,d,12)
        w.slab(u,y+.096,width+.314,.145,.207,LIME,d,12)
    for k in range(posts+1):
        if (k%2==1)!=detail:continue
        x=u-width*.5+width*k/posts
        cyl(*w.pt(x,y+.522,d),.049,.775,LIME,6)
        cyl(*w.pt(x,y+.343,d),.088,.293,LIME,6,.052)
        if detail:
            cyl(*w.pt(x,y+.741,d),.093,.098,TRIM,6)

def _pediment(w,c,y,width,rise,d,inner):
    # A closed, chamfered triangular return under a projecting cap.
    for u,back,col in [(width,d-.219,BUFF),(width,d,LIME),
                       (.821*width,d+.022,BUFF),(.49*width,d+.046,inner)]:
        a,b=w.pt(c-u*.5,y,back),w.pt(c+u*.5,y,back)
        tri(a,b,w.pt(c,y+rise*u/width,back),col,17)
    for s in (-1.,1.):
        end=c+s*width*.5
        quad(w.pt(end,y,d),w.pt(end,y,d-.237),w.pt(c,y+rise,d-.237),w.pt(c,y+rise,d),LIME,17)
        beam(w.pt(end,y,d+.048),w.pt(c,y+rise,d+.048),.126,LIME,6)
    w.slab(c,y,width+.316,.176,.478,LIME,d-.033,12)

def _g_gallery(w,h,detail,center):
    c=w.c
    if not center:_stonework(w,1.06,detail)
    # The two end elevations have no ground door. Each carries the
    # shallow balcony and pediment visible from the side in 224.13.
    width=7.672 if center else 7.338
    rail_h=5.344
    depth=2.136 if center else 1.695
    for s in (-1.,1.):
        if not center:
            _light(w,c+s*1.231,3.059,1.979,2.84,2,G_GLASS[0],detail)
        _light(w,c+s*1.612,7.835,2.085,3.829,3,G_GLASS[1],detail,.376,.094)
        if not detail:
            col=width*.482
            cyl(*w.pt(c+s*col,8.569,depth-.297),.229,5.959,LIME,13,.204)
            for y,radius,rise in [(5.496,.316,.31),(5.711,.291,.123),
                                  (10.968,.29,.169),(11.167,.369,.199)]:
                cyl(*w.pt(c+s*col,y,depth-.297),radius,rise,LIME,12)
            # Edge piers extend past the balustrade.
            w.slab(c+s*col,5.921,.476,1.254,.568,LIME,depth-.055,17)
            w.slab(c+s*col,6.562,.567,.124,.593,TRIM,depth-.054,12)
        elif not center:
            for k in range(4):
                w.slab(c+s*width*.456,5.941,.071,.78,.061,LIME,.46+k*.271,17)
            w.slab(c+s*width*.456,6.329,.163,.116,depth,LIME,depth*.5,12)
    if not detail:
        for y,height,span,dep,col in [(5.17,.391,width+.687,depth+.227,LIME),
                (5.402,.106,width+.803,depth+.317,TRIM),
                (10.871,.341,width+.837,depth+.316,LIME),
                (11.346,.63,width+.627,depth+.208,LIME),
                (11.725,.135,width+.958,depth+.465,TRIM)]:
            w.slab(c,y,span,height,dep,col,dep*.485,17)
        _pediment(w,c,11.881,width+1.056,1.422,depth+.38,LIME)
    _rail(w,c,width*.88,rail_h+.041,depth,detail,20)

def _round_end(w,u,y,r,gap,d,detail):
    if not detail:
        w.panel(u,y,r*2,gap*2,G_GLASS[0],d,44)
        for s in (-1.,1.):
            for j in range(14):
                def point(k,radius):
                    a=pi*k/14
                    return w.pt(u+radius*cos(a),y+s*(gap+radius*sin(a)),d+.018)
                tri(w.pt(u,y+s*(gap-.006),d),point(j,r),point(j+1,r),G_GLASS[2],44)
                quad(point(j,r),point(j+1,r),point(j+1,r+.117),point(j,r+.117),LIME,17)
            w.slab(u,y+s*gap,2*r+.406,.142,.222,TRIM,d+.062,12)
    else:
        w.slab(u,y,.056,(gap+r)*2,.048,BRONZE,d+.055,12)
        w.panel(u,y+.058,r*2,.079,BRONZE,d+.081,12)

def _g_face(w,h,detail):
    j=w.j
    if j in (10,14):return _g_wing(w,h,detail,True)
    if j in (0,8,1,7):return _g_wing(w,h,detail,False)
    if j in (9,15):
        _g_gallery(w,h,detail,False)
        return 2
    if j==12:
        _g_gallery(w,h,detail,True)
        for s in (-1.,1.):
            u=w.c+s*5.977
            if not detail:
                w.slab(u,8.372,3.931,6.718,.376,BUFF,.274,17)
                w.slab(u,.453,4.362,1.207,.497,STONE,.214,12)
                for a in (4.008,7.893):
                    w.slab(w.c+s*a,8.291,.462,7.631,.314,LIME,.589,17)
                for k in range(3):
                    w.slab(u+.967*(k-1),4.939,.477,.435,.374,'c5ab8e',.403,17)
            _light(w,u,2.894,1.934,3.163,2,G_GLASS[1],detail)
            _round_end(w,u,7.641,.772,.899,.572,detail)
        return 4
    if j in (11,13)or w.length<2.171:return 0
    if j==4:
        # The back in 050p6 is a plain stair wall with the small window
        # pairs at the edges. Keep the wide middle pier windowless.
        for u in (1.587,w.length-1.582):
            for r in range(2):_light(w,u,3.04+4.913*r,1.539,2.417,2,G_GLASS[4],detail)
        return 2
    n=2 if w.length>=6.4 else 1
    for k in range(n):
        u=(k+.5)*w.length/n
        for r in range(2):_light(w,u,3.101+4.891*r,1.882,2.817,2,G_GLASS[2],detail)
    return n

def _g_small_towers(w,h):
    # Four piers around each open bell niche. A semicircular soffit
    # bridges the opening; the back wall is separate from the front.
    for s in (-1.,1.):
        u=w.c+s*5.946
        for v in (-1.72,-.087):
            for side in (-1.,1.):
                x=u+side*.826
                w.slab(x,h+1.076,.402,2.279,.392,LIME,v,17)
                w.slab(x,h+2.161,.546,.228,.574,TRIM,v,12)
        for k in range(14):
            def p(j,upper,d):
                t=j*pi/14.
                return w.pt(u+.641*cos(t),h+(3.154 if upper else 2.107+.626*sin(t)),d)
            for v in (.141,-1.941):
                quad(p(k,0,v),p(k,1,v),p(k+1,1,v),p(k+1,0,v),BUFF,17)
            quad(p(k,0,.141),p(k+1,0,.141),p(k+1,0,-1.941),p(k,0,-1.941),STONE,12)
        for delta,sz,y,b in [(0.,2.183,2.714,.938),(.043,2.464,3.21,.193)]:
            # The lintel fills only the strip above the arch.
            if delta:
                w.slab(u,h+y,sz,b,sz,LIME,-.902,12)
            else:
                for side in (-1.,1.):w.slab(u+side*.837,h+y,.493,b,sz,BUFF,-.902,17)
        rim=[w.pt(u+p*1.174,h+3.311,-.901+q*1.174)
             for p,q in [(-1,-1),(1,-1),(1,1),(-1,1)]]
        top=w.pt(u,h+5.297,-.901)
        for j in range(4):
            tri(rim[j-1],top,rim[j],RUST,0)
            beam(rim[j],top,.032,'844337',5)
            beam(rim[j-1],rim[j],.043,'843634',5)
        cyl(*top,.101,.374,'8e3435',7,.042)

def _dish(x,z,y,radius,azimuth):
    # Shallow radial mesh, three legs and one feed. Both bowls are seen
    # against the lower octagonal tower in 225.52 and 050p54.
    ca,sa=cos(azimuth),sin(azimuth)
    def p(t,r):
        a=t*tau/20
        u=r*radius*cos(a)
        up=r*radius*sin(a)
        d=.174*r*r
        return (x+u*ca-(d-.452*up)*sa,y+.89*up+.442*d,z+u*sa+(d-.452*up)*ca)
    for j in range(20):
        tri((x,y,z),p(j,.6),p(j+1,.6),LIME,12)
        quad(p(j,.6),p(j,1.),p(j+1,1.),p(j+1,.6),LIME,12)
    center=(x-.574*sa,y+.292,z+.574*ca)
    for k in range(3):beam(center,p(k*20./3.,.84),.013,BRONZE,4)
    cyl(*center,.092,.182,BRONZE,7)
    beam((x,y-.091,z),(x,y-1.494,z),.056,BRONZE,6)
    box(x,y-1.346,z,.9,.244,.867,STONE,12)


def _lantern(x,z,h,m):
    # M: short open lantern below a shallow dome. G: two different
    # stages, octagonal with arch heads then cylindrical with oculi.
    r=4.086 if m else 4.24
    if m:
        top=h+3.647
        for y,dh,span in [(h+.178,.596,r+.562),(top-.31,.244,r+.177),(top,.504,r+.215)]:
            cyl(x,y,z,span,dh,LIME,24)
        for k in range(8):
            a=tau*k/8
            cyl(x+3.434*cos(a),h+1.834,z+3.434*sin(a),.134,3.514,BUFF,9)
        for side in (-1.,1.):
            for arm in (-1,1):
                angle=side*pi/2+arm*.404
                q=x+r*sin(angle)
                b=z+r*cos(angle)
                beam((q,h+2.31,b),(q,h+5.687,b),.062,BRONZE,5)
                box(q+side*.217,h+4.523,b,.268,2.055,.671,SASH,12,angle)
                beam((q,h+2.778,b),(q-side*.81,h+3.511,b),.045,METAL,5)
    else:
        # Flat faces centered on the axes instead of the vertices.
        radius=5.262
        width=radius*cos(pi/8)
        def corner(i,y):
            a=(i-.5)*pi/4
            return x+radius*sin(a),h+y,z+radius*cos(a)
        for k in range(8):
            quad(corner(k,.0),corner(k+1,.0),corner(k+1,4.088),corner(k,4.088),BUFF,17)
            x1,_,z1=corner(k,.0)
            cyl(x1,h+1.571,z1,.121,3.184,TRIM,8)
            cyl(x1,h+2.856,z1,.207,.203,LIME,9)
            for height,depth,tint in [(3.041,.124,LIME),(4.121,.14,TRIM)]:
                beam(corner(k,height),corner(k+1,height),depth,tint,6)
            xx,_,zz=corner(k,.0)
            box(xx,h+3.62,zz,.314,.918,.241,LIME,17,(.5-k)*pi/4)
            # Arch windows only on the cardinal faces.
            if k%2:continue
            a=k*pi/4
            def pt(u,up,d):
                return (x+sin(a)*d+cos(a)*u,h+up,z+cos(a)*d-sin(a)*u)
            q=width+.035
            quad(pt(-.969,.0,q),pt(.969,.0,q),pt(.969,1.448,q),pt(-.969,1.448,q),G_GLASS[1],1)
            for j in range(14):
                def arc(n):return pt(.969*cos(pi*n/14),1.447+.968*sin(pi*n/14),q)
                tri(pt(0,1.447,q),arc(j),arc(j+1),G_GLASS[1],44)
            beam(pt(-.969,1.429,q+.043),pt(.969,1.429,q+.043),.039,BRONZE,5)
            beam(pt(0,.0,q+.043),pt(0,2.376,q+.043),.036,BRONZE,5)
        for k in range(8):
            tri(corner(k,4.122),corner(k+1,4.122),(x,h+4.122,z),LIME,12)
        top=h+7.719
        cyl(x,h+5.906,z,r,3.674,BUFF,40,kind=17)
        for k in range(4):
            a=k*pi/2.
            def lateral(u,y,depth):
                return (x+depth*sin(a)+u*cos(a),h+5.518+y,z+depth*cos(a)-u*sin(a))
            def window(j,radius,depth):
                b=j*tau/28
                return lateral(radius*cos(b),radius*sin(b),depth)
            # Lip and glass in distinct planes.
            for j in range(28):
                tri(lateral(.0,.0,r+.027),window(j,1.056,r+.031),window(j+1,1.056,r+.031),G_GLASS[1],44)
                quad(window(j,1.056,r+.054),window(j+1,1.056,r+.054),
                     window(j+1,1.144,r+.109),window(j,1.144,r+.109),TRIM,17)
            beam(lateral(-1.047,.0,r+.079),lateral(1.047,.0,r+.079),.038,BRONZE,6)
            beam(lateral(.0,-1.046,r+.079),lateral(.0,1.046,r+.079),.032,BRONZE,6)
        for y,span,d in [(top-.781,r+.118,.177),(top-.14,r+.069,.116),(top+.108,r+.379,.297)]:
            cyl(x,y,z,span,d,LIME,36)
    top+=.281
    rise=3.984 if m else 6.197
    def point(k,j):
        t=j/18
        radius=r*max(0.,1.-t**(2.012 if m else 1.571))**.518
        return x+radius*cos(k*tau/40),top+rise*t,z+radius*sin(k*tau/40)
    # Two profiles from 09 and 224.13: a pointed G crown, a short M
    # cupola. Narrow sheet joints follow the curvature of each shell.
    for k in range(40):
        for j in range(18):
            quad(point(k,j),point(k,j+1),point(k+1,j+1),point(k+1,j),RUST,0)
            if k%(5 if m else 4)==0:
                beam(point(k,j),point(k,j+1),.03,'86373c',5)
    for j in ([5,11,16] if m else [4,9,14,17]):
        for k in range(40):
            beam(point(k,j),point(k+1,j),.022,'8e363b',4)
    cyl(x,top+.104,z,r+.063,.237,RUST,40)
    cyl(x,top+rise+.179,z,.256,.576,'8e3435',11,.119)
    cyl(x,top+rise+.492,z,.161,.106,BRONZE,10)
    cyl(x,top+rise+2.689,z,.052,4.545,'8b8e91',8)
    cyl(x,top+rise+4.971,z,.107,.097,BRONZE,7)

def _racks(x,z,h,detail):
    # The large east-west field crosses the centre of M in 09 and the
    # admission flight. Split it at the recessed courts in the actual plan.
    layout=[(-282.52,4.318,19.326,10.813),(-233.312,3.679,18.112,10.106),
           (-282.596,29.712,20.231,10.946),(-235.339,29.966,20.929,10.583),
           (-261.092,3.716,13.48,15.681),(-260.942,17.397,36.879,10.956)]
    for wx,wz,span,deep in layout:
        n=round(span/1.741);m=round(deep/2.251)
        half=span/2
        for row in range(m):
            low=wz-z+deep*(.5-(row+.067)/m)
            high=wz-z+deep*(.5-(row+.927)/m)
            def p(u,v,q=.0):
                return wx-x+u,h+.346+.677*v+q,low+(high-low)*v
            if not detail:
                quad(p(-half,0.),p(half,0.),p(half,1.),p(-half,1.),PANEL,12)
                for v in (.0,.984):
                    box(wx-x,h+.308+v*.677,low+(high-low)*v,span+.058,.101,.094,BRONZE,12)
                for k in range(n+1):
                    a=span*(k/n-.5)
                    quad(p(a-.027,0.,.017),p(a+.027,0.,.017),p(a+.027,1.,.017),p(a-.027,1.,.017),'a1bfcb',12)
            else:
                for v in (0.,.5,.979):
                    quad(p(-half,v,.029),p(half,v,.029),p(half,v+.021,.029),p(-half,v+.021,.029),'95a8bc',12)
                for u in (-half+.456,0.,half-.456):
                    box(wx-x+u,h+.411,high+.218,.061,.898,.064,METAL,12)
                    beam((wx-x+u,h+.106,low-.167),p(u,.879),.031,BRONZE,5)
    if detail:return
    for side in (-1.,1.):
        for dist,v in [(23.114,35.624),(23.345,-1.897)]:
            px=M_AXIS+dist*side-x
            pz=v-z
            box(px,h+.591,pz,16.54,1.386,.468,BUFF,17)
            box(px,h+1.396,pz,16.871,.228,.72,LIME,12)
            for j in range(22):
                def point(q):return (px+3.117*cos(pi*q/22),h+1.441+2.219*sin(pi*q/22),pz)
                beam(point(j),point(j+1),.133,LIME,7)
            box(px,h+2.473,pz,.135,2.309,.143,LIME,17)
            for k in range(4):
                for tick in range(6):
                    box(px+(k-1.5)*3.641+(tick-2.5)*.381,h+.657,pz+.27,.162,.87,.161,'dbbc92',17)


def _portico(o,h,m,x,z,detail):
    ax=M_AXIS if m else G_AXIS
    cz=33.16 if m else 33.67
    f=Skin(o,0,[(ax+13.0,cz),(ax-13.,cz)])
    c=f.c
    width,door,front=(21.089,9.791,8.331) if m else (8.129,6.443,2.01)
    run=1.918 if m else 1.346
    grade=ground(ax,cz+.12)-o['pos'][1]
    toe=ground(ax,cz+front+run)-o['pos'][1]+.007
    y=grade+(.581 if m else .284)
    if not detail:
        # The support only follows the terrace and the stairs. The portal
        # itself has a physical door and no invisible full-width wall.
        stair(o,ax,cz+front+run,width+.637,run,y-toe,5 if m else 3,pi,MARBLE,front+.023,toe)
        f.slab(c,y+1.985,door+.636,4.145,.626,'42453b',.273,17)
        solid(*f.pt(c,y+1.811,.681),door+.354,3.947,.546,f.angle)
        doors(f,c,y+.015,door-.223,3.31 if m else 3.172,6,.873)
        for s in (-1.,1.):
            f.slab(c+s*(door*.5+.09),y+1.896,.315,3.918,.422,LIME,.782,17)
        # The small wall plaque outside the entrance is not the temporary
        # event banner visible in the 2021 frame.
        panel=c-door*.5-.526
        f.slab(panel,y+2.097,.675,.462,.168,DARK,.889,12)
        sign('M'if m else 'G',*f.pt(panel,y+2.079,1.005),.286,TRIM,0.)
    # Keep the canopy height and its physical opening. Glazed leaves
    # and the glazed upper hall are different parts of the composition.
    if detail:
        for n in range(6):
            t=c+(n-2.5)*(door-.223)/6.
            hand=t+(.267 if n%2==0 else -.267)
            for k in (.937,1.472):
                f.slab(hand,y+k,.036,.046,.139,'8f9190',.954,12)
            f.slab(hand,y+1.203,.041,.588,.047,'d6d8d7',1.017,12)
        if not m:
            for s in (-1,1):
                f.slab(c+3.719*s,y+4.311,.518,.418,1.759,BUFF,1.079,17)
                f.slab(c+3.719*s,y+4.554,.666,.137,1.923,TRIM,1.11,12)
            # Dark soffit inside the return under the G balcony.
            for u in (-2.168,0.,2.168):
                f.slab(c+u,4.938,.388,.057,.302,'ecdebd',1.671,22)
    if not m:return
    lift=.653
    # Sloping glazed side walls return to the deep recesses, so the
    # double doors are not a free-standing rectangle below the portico.
    for s in (-1.,1.):
        a=(ax+4.957*s,cz+.737)
        b=(ax+6.418*s,cz-3.157)
        side=Skin(o,0,[a,b] if s<0 else [b,a])
        _light(side,side.c,y+1.951,side.length-.337,3.54,3,THRESH,detail,.31,.198)
        if not detail:
            side.slab(side.c,y+2.303,side.length+.133,4.838,.249,PLAIN,-.085,17)
            solid(*side.pt(side.c,y+1.949,.03),side.length+.136,4.337,.226,side.angle)
            for u in (.048,side.length-.048):
                side.slab(u,y+2.242,.227,4.563,.477,LIME,.052,17)
    if not detail:
        f.slab(c,y+4.349,10.538,1.708,.933,BUFF,.265,17)
        for k in range(6):
            f.pane(c+(k-2.5)*1.588,y+3.771,1.503,.692,.815,DARK,16)
        for side in (-1,1):
            for col in (6.56,9.577):
                u=c+side*col
                f.slab(u,y+.426,1.231,.913,1.304,'a39b8f',7.175,12)
                f.slab(u,y+.967,1.34,.148,1.385,LIME,7.175,12)
                cyl(*f.pt(u,y+2.684+lift*.5,7.175),.439,3.678+lift,LIME,16,.354)
                for k in range(3):
                    f.slab(u,y+4.391+lift+.15*k,.858+.14*k,.172,.921+.151*k,LIME,7.175,17)
                solid(*f.pt(u,y+2.517+lift*.5,7.175),1.129,5.166+lift,1.21,f.angle)
            # Recess and rim over the portico are visible from above.
            f.slab(c+side*10.32,y+5.391+lift,.379,1.391,10.527,BUFF,2.826,17)
            f.slab(c+side*10.32,y+6.208+lift,.491,.347,10.657,LIME,2.869,12)
        for offset,extent,span,depth,d,t in [(4.879,.334,21.971,12.048,2.236,LIME),
              (5.206,.334,21.529,12.005,2.243,BUFF),(5.685,1.068,21.539,.444,7.948,BUFF),
              (6.283,.17,21.922,.705,7.972,LIME),(5.462,.179,20.287,11.249,1.893,'787777')]:
            f.slab(c,y+offset+lift,span,extent,depth,t,d,17)
        _pediment(f,c,y+6.292+lift,12.332,2.344,8.293,LIME)
        # Additional curved cornice over the four faceted courses.
        for a,b in [((-6.4,-3.46),(-3.528,-.614)),((-3.528,-.614),(0.,.15)),
                    ((0.,.15),(3.528,-.614)),((3.528,-.614),(6.4,-3.46))]:
            q=Wall((ax+a[0],cz+a[1]),(ax+b[0],cz+b[1]),x,z)
            # This order is reversed from a normal, outward-facing wall.
            q.slab(q.length*.5,h-.944,q.length+.198,1.764,.967,BUFF,-.013,17)
            q.slab(q.length*.5,h-.036,q.length+.218,.178,1.121,LIME,-.081,12)
            q.slab(q.length*.5,h-1.886,q.length+.121,.119,1.072,TRIM,-.042,12)
        for s in (-1,1):
            f.slab(c+s*7.136,h+1.191,.595,2.544,5.351,BUFF,-2.386,17)
            f.slab(c+s*7.136,h+2.541,.768,.176,5.63,TRIM,-2.281,12)
        f.slab(c,h+2.067,14.661,.754,5.597,LIME,-2.201,17)
        f.slab(c,h+1.817,14.899,.221,5.724,TRIM,-2.203,12)
        for j in range(5):
            f.slab(c+(j-2)*3.29,h+.932,.714,2.09,.791,BUFF,-.019,17)
        # Plain pierced top screen, no extra floor of windows.
        for j in range(4):
            f.slab(c+(j-1.5)*3.281,h+.949,2.504,1.622,.115,DARK,-.443,12)
    else:
        # A recessed soffit, with the beams carried at the same four
        # axes as the white columns in the photograph. No event tents.
        for us in (-9.577,-6.56,6.56,9.577):
            f.slab(c+us,y+4.626+lift,.39,.214,7.316,'e1d0b4',3.935,17)
            f.slab(c+us,y+4.499+lift,.454,.062,7.337,'fff6e1',3.933,12)
        for d in (1.489,3.914,6.919):
            f.slab(c,y+4.618+lift,20.347,.195,.309,'e0ceb5',d,17)
        for u in (-8.,-3.991,0.,3.991,8.):
            f.slab(c+u,y+4.656+lift,.39,.069,.316,'f5e1c2',5.438,22)
        for side in (-1,1):
            for col in (6.56,9.577):
                for rise,width,depth in ((.097,1.395,1.383),(.268,1.297,1.335),(.724,1.267,1.301)):
                    f.slab(c+side*col,y+rise,width,.069,depth,'847c75',7.175,12)
                x0,y0,z0=f.pt(c+side*col,y+.437,7.175)
                box(x0,y0,z0+.661,.824,.521,.053,TRIM,12)
                for t in range(10):
                    r=t*tau/10
                    beam((x0+.426*cos(r),y+1.173,z0+.426*sin(r)),
                         (x0+.353*cos(r),y+4.414+lift,z0+.353*sin(r)),.017,TRIM,4)
            u=c+side*9.605
            for z0 in (1.983,4.523):
                f.slab(u,y+6.093+lift,.079,.117,2.467,STONE,z0,12)

def _walls(o,i,p,x,z,h,detail):
    m=i==M
    label='明学楼 · 立柱、楼梯侧窗和光伏排架' if m else '功学楼 · 阳台、拱顶石纹及檐下分格'
    rec=layer(o,label) if detail else None
    corners=list(p.exterior.coords)
    visible=[]
    for j in range(len(corners)-1):
        w=Skin(o,j,corners)
        _cornice(w,h,m,detail)
        if m:
            if j in (18,27):
                n=_m_wing(w,h,detail)
                visible.append(n)
            else:n=_m_core(w,h,detail)
        else:
            n=_g_face(w,h,detail)
            if j in (10,14):visible.append(n)
            if j==12 and not detail:_g_small_towers(w,h)
        if detail and n:
            rec['walls'].append(j)
            rec['bays'].append(n)
    if not detail:o['field_bays']=visible
    _portico(o,h,m,x,z,detail)
    if m:
        _racks(x,z,h,detail)
        if not detail:_lantern(M_AXIS-x,28.223-z,h,True)
    elif not detail:
        _lantern(G_AXIS-x,18.4-z,h,False)
        for u in (-1.,1.):_dish(G_AXIS-x+1.76*u,29.572-z,h+1.294,1.032 if u<0 else .887,-u*.445)

def build(rec,i,p,x,z,h):
    m=i==M
    cx,cz=(M_AXIS,33.16)if m else(G_AXIS,33.67)
    rec['evidence']='aerial 09; 358853967 03:42.38, 03:43.60, 03:44.13, 03:45.52; 814528380 00:50.54'
    rec['height_source']='storey count from field report, floor heights fitted to photographs'
    rec['fidelity']='articulated wings; side returns and tower dimensions estimated'
    rec['entrances']=[dict(pos=[cx,cz],normal=[0.,1.],family='teaching',oriented_by_user=True,confirmed=False)]
    _walls(rec,i,p,x,z,h,False)
    _walls(rec,i,p,x,z,h,True)
