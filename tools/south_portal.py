"""South approach. Image 07 and 814528380 @ 00:00. The inherited 28.3 m
top width fixes the scale of the two-camera fit, not an observed dimension.
Local origin at (0, 6, 390). Glass is recessed between real masonry returns.
"""
from math import pi, cos, sin, hypot
from buildkit import box, quad, cyl, beam, solid, node
import lettering

Z=390.
CREST=13.24
DEPTH=5.666
WIDTH=28.30
PANEL=9.184
LINTEL=12.038
ARCH=9.611
WING=21.81
PARAPET=8.814
OUTER=13.28
INNER=6.703
PEAK=6.658
IVORY='f7f3e7'
CHALK='fffdf4'
WALL='e5c997'
GOLD='d5b581'
SAND='c6b8a6'
INK='303b42'
SLATE='56636a'

def _room(s):
    left,right=13.97,21.576
    center=(left+right)*.5
    span=right-left
    windows=(15.37,18.94)
    # The two apertures visible either side of each red board in image 07
    # are rectangular. Keep an air gap behind each jamb and sill.
    box(center*s,2.966,0,span,7.35,8.12,WALL)
    solid(center*s,3.494,0,span,8.321,9.414)
    for y,h,d,tone in [(.135,.396,9.416,SAND),(.396,.076,9.478,IVORY),
                       (5.188,1.42,9.326,WALL),(5.85,.174,9.492,GOLD),
                       (5.976,.103,9.53,IVORY),(6.91,1.795,9.248,WALL)]:
        box(center*s,y,0,span,h,d,tone)
    for edge in (1.,-1.):
        def slab(u,y,d,w,h,b,col,k=0):box(s*u,y,edge*d,w,h,b,col,k)
        for low,hi in [(-.207,2.338),(4.16,5.176)]:
            slab(center,(hi+low)*.5,4.318,span,hi-low,.591,WALL)
        for low,hi in [(left,windows[0]-.55),(windows[0]+.55,windows[1]-.55),(windows[1]+.55,right)]:
            slab((low+hi)*.5,3.249,4.318,hi-low,1.822,.591,WALL)
        for j,u in enumerate(windows):
            slab(u,3.255,4.118,1.105,1.818,.073,INK)
            for section in (-1.,1.):
                slab(u+.251*section,3.108,4.177,.458,1.316,.048,'254356' if j else '1b3946',16)
                slab(u+.486*section,3.243,4.202,.057,1.693,.11,SLATE)
                slab(u+.601*section,3.249,4.648,.098,1.932,.142,IVORY)
            slab(u,3.103,4.207,.046,1.364,.082,SLATE)
            slab(u,3.984,4.171,1.0,.23,.051,'2a485c',16)
            slab(u,3.806,4.197,1.089,.055,.091,SLATE)
            slab(u,2.323,4.453,1.413,.126,.823,IVORY)
            slab(u,4.18,4.63,1.305,.13,.214,IVORY)
        if edge==1:
            # Printed lines cannot be read at this distance. Retain the
            # plate and its metal rim without speculative text.
            slab(17.186,4.043,4.637,1.732,.646,.081,'c6ab65')
            slab(17.186,4.043,4.689,1.656,.569,.045,'96382d')
            if s<0:
                slab(17.157,4.647,4.661,1.754,.398,.083,'364c69')
                slab(14.38,2.982,4.658,.463,.915,.08,'243e6d')
    # Recessed roof with a return along three edges and a continuous cap.
    for y,h,w,d,color in [(7.559,.148,span+.131,9.521,GOLD),
                            (7.74,.255,span+.357,9.68,IVORY),
                            (7.898,.081,span,9.466,SLATE)]:
        box(center*s,y,0,w,h,d,color)
    for edge in (-1,1):
        box(center*s,8.337,edge*4.609,span,.883,.268,WALL)
        box((right-.10)*s,8.31,0,.254,.866,9.433,WALL)
        box(center*s,PARAPET-.056,edge*(DEPTH-.83-.207),2*(WING-center),.112,.414,IVORY)
    box((WING-.212)*s,PARAPET-.056,0,.424,.112,(DEPTH-.83)*2,IVORY)
    # The open covered link to the boundary (the foreground trees interrupt
    # its line in both views). Cap and inner curb meet the end pillar.
    a,b=(21.466,-.534),(45.20,10.4)
    slope=.4317
    cx,cz=(a[0]+b[0])/2,(a[1]+b[1])/2
    length=hypot(b[0]-a[0],b[1]-a[1])
    for h,up,depth,col in [(5.11,.488,3.111,WALL),(5.395,.116,3.304,IVORY),(5.497,.11,3.069,SAND),
                            (.166,.533,1.1,SAND)]:
        box(cx*s,h,cz,length+.11,up,depth,col,rot=slope*s)
    solid(cx*s,.183,cz,length+.03,.77,1.03,slope*s)
    for i in range(1,7):
        x=(a[0]+(b[0]-a[0])*i/6)*s
        z=a[1]+(b[1]-a[1])*i/6
        w=2.36 if i==6 else .667
        box(x,2.321,z,w,5.34,w,WALL,rot=slope*s)
        box(x,4.78,z,w+.272,.249,w+.253,IVORY,rot=slope*s)
        box(x,.417,z,w+.225,.862,w+.19,SAND,rot=slope*s)
        solid(x,2.387,z,w,5.4,w,slope*s)
        if i==6:box(x,5.556,z,2.686,.28,3.67,IVORY,rot=slope*s)
    # The garden wall stays continuous behind the open colonnade.
    x,z=cx+.469,cz-1.046
    box(x*s,2.348,z,length+.48,5.09,.277,WALL,rot=slope*s)
    solid(x*s,2.348,z,length+.48,5.09,.287,slope*s)

def _arch(center,span,peak,edge_y,front,spring,n=28):
    # The spring line is a roof slab, with an unbroken reveal below.
    def pt(j,z,h=None):
        t=j*2./n-1.
        return (center+span*t,peak-(peak-edge_y)*t*t if h is None else h,z)
    for j in range(n):
        for edge in (-1,1):
            z=front*edge
            a,b=pt(j,z),pt(j+1,z)
            face=(a,b,pt(j+1,z,spring),pt(j,z,spring))
            quad(*(face if edge>0 else face[::-1]),WALL)
            # Raised, splayed archivolt with a separate lower drip.
            for y0,y1,depth,tone in [(-.046,.043,.083,IVORY),(.05,.123,.055,CHALK),(.127,.185,.027,GOLD)]:
                def out(p,h):return (p[0],p[1]+h,p[2]+edge*depth)
                side=(out(a,y0),out(b,y0),out(b,y1),out(a,y1))
                quad(*(side if edge>0 else side[::-1]),tone)
        quad(pt(j,-front),pt(j+1,-front),pt(j+1,front),pt(j,front),SAND)
    for j in (0,n):
        quad(pt(j,-front),pt(j,front),pt(j,front,spring),pt(j,-front,spring),WALL)

def _arch_screen():
    # The central crest and two open leaves are stationary. The red event
    # banner in 07 changes in the other clip. No banner on an ordinary day.
    for j in range(32):
        def at(k,rise):
            u=(k-16)*.371
            return (u,6.14+rise*(1.-u*u/36.),3.61)
        for h in (0.,.22,1.163,1.35):
            beam(at(j,h),at(j+1,h),.052,INK,6)
        beam(at(j,.0),at(j,1.36),.038,INK,6)
        x,y,z=at(j,1.356)
        cyl(x,y+.095,z,.054,.219,INK,6,.006)
    for s in (-1,1):
        for x in (5.985,6.154):
            box(s*x,6.721,3.611,.113,1.45,.146,INK)
        for z in [-3.403,3.61]:
            box(5.754*s,2.11,z,.144,4.234,.16,INK)
        for h in (.48,2.937,3.392):
            box(5.754*s,h,.1,.141,.133,7.017,INK)
        for k in range(23):
            cyl(5.754*s,1.93,3.44-.302*k,.046,3.68,INK,6)
        # Two small guard booths and the striped mobile barriers.
        x=s*INNER
        box(x,1.35,.534,1.913,2.78,3.074,'aeb2af')
        box(x,1.926,.534,1.968,1.317,3.127,'384f63',37)
        box(x,2.831,.534,2.295,.287,3.398,IVORY)
        for dx in (-.96,0,.96):box(x+dx,1.93,2.117,.069,1.533,.091,IVORY)
        box(x,1.23,.534,2.131,.114,3.296,SAND)
        for j in range(3):box(x-.985*s,1.88,j*1.53-1.,.081,1.61,.083,IVORY)
        solid(x,1.415,.534,2.,2.873,3.119)
        for j in range(4):
            k=s*(6.653-.077*j)
            z=5.85+j*.773
            box(k,.10,z,.758,.197,.199,INK)
            for side in (-1,1):
                beam((k+side*.314,.084,z),(k+side*.045,1.189,z),.069,'e5b42b',6)
                beam((k+side*.245,.331,z),(k+side*.207,.514,z),.075,INK,6)
            if j:
                beam((k,.881,z),(k+s*.077,.881,z-.773),.067,'f1bb29',6)
                beam((k,.272,z),(k+s*.077,1.12,z-.773),.049,'eeb62b',6)
        solid(6.55*s,.626,7.0,.788,1.31,2.72)

def build(order,pillar):
    rec=node('gate','南校门',0,Z)
    rec.update(front_panel=[PANEL,LINTEL],view_contacts='814528380/000.jpg · 航拍 07',
               peak=[ARCH,PEAK],top_width=WIDTH,wing_return=WING)
    for s in (-1.,1.):
        _room(s)
        for e in (-1.,1.):
            for x in (INNER,OUTER):
                order(x*s,e*(DEPTH-1.3),.041,6.16,.484,IVORY)
                solid(x*s,3.,e*(DEPTH-1.30),1.243,8.,1.243)
                box(x*s,6.391,e*(DEPTH-1.3),1.631,.556,1.608,IVORY)
        # The lateral arches run all the way from street to campus.
        _arch(s*9.994,3.115,PEAK,5.386,DEPTH-1.11,7.213,22)
        for h,r,w,d,c in [(6.98,.294,8.482,10.451,IVORY),(7.206,.149,8.694,10.681,CHALK),
                          (7.396,.184,8.458,10.38,'ebddc8'),(9.745,4.521,7.673,9.754,WALL)]:
            box(s*9.962,h,0,w,r,d,c)
        for e in (-1.,1.):
            for dx in (-1.42,0.,1.42):
                x=s*(9.889+dx)
                # Two inset fields per bay and a raised cream fillet.
                for yc,h in [(9.228,2.544),(11.307,.926)]:
                    box(x,yc,e*4.899,.861,h,.118,IVORY)
                    box(x,yc,e*4.968,.643,h-.178,.092,'e2c99c')
                    for d in (-1,1):
                        box(x+d*.356,yc,e*5.031,.044,h-.057,.067,CHALK)
                    box(x,yc-h*.5+.059,e*5.024,.773,.117,.074,CHALK)
            for x in (6.31,13.223):pillar(s*x,e*4.982,7.451,4.611,.364,CHALK,14)
    box(0,11.031,0,27.373,2.133,9.747,WALL)
    _arch(0.,6.199,ARCH,7.126,4.883,10.068)
    for e in (-1,1):
        # Width relative to the cornice is ~0.325 in both views.
        box(0,11.223,e*5.068,PANEL,LINTEL*2-22.446,.462,CHALK)
        box(0,10.374,e*5.18,PANEL+.113,.099,.356,IVORY)
        for j in (-1,1):box(j*(PANEL-.054)*.5,11.199,e*5.313,.108,1.659,.063,'e4dcd0')
    lettering.build(0.,11.233,5.302,8.185,1.067,.055,'534436','392f27')
    for y,w,d,h,tone in [(12.088,27.493,10.,.217,IVORY),(12.317,27.77,10.36,.245,GOLD),
                          (12.492,28.249,11.021,.201,IVORY),(12.649,28.014,10.909,.117,'dfc9a0')]:
        box(0,y,0,w,h,d,tone)
    # Recessed deck and four uninterrupted copings, including rear returns.
    box(0,12.728,0,27.19, .121,10.903,'a3a29a')
    for j in range(-5,6):box(j*2.332,12.793,0,.055,.019,10.327,'838681')
    for side in (-1,1):
        box(0,12.933,side*5.37,27.762,.53,.422,IVORY)
        box(0,CREST-.081,side*(DEPTH-.277),WIDTH,.162,.554,CHALK)
        box(13.672*side,12.926,0,.456,.541,10.886,IVORY)
        box((WIDTH/2-.274)*side,CREST-.081,0,.548,.162,DEPTH*2,CHALK)
    _arch_screen()
    return rec
