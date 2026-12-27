"""Site-specific outer skins from campus photos. All offsets in metres.

Wall tangents follow the oriented OSM polygon. No extra walk barriers or
signage. We use three-dimensional ribs and inexpensive panes on the deep
frame to avoid making thousands of boxes for identical small lights.
"""
from math import sin,cos,pi,atan2,hypot
from buildkit import box,cyl,quad,tri,beam,ground,sign,solid
from shapely.geometry.polygon import orient

WHITE='f3f1e9'
TEAL='254257'
STEEL='62717a'
RUBY='a45054'
CARMINE='934247'
PALE='cecac2'
GLASS=['244056','354a57','263e49','395664','2c505c']


class Wall:
    def __init__(self,a,b,x,z):
        self.x,self.z=a[0]-x,a[1]-z
        self.level=ground((a[0]+b[0])/2,(a[1]+b[1])/2)-ground(x,z)
        dx,dz=b[0]-a[0],b[1]-a[1]
        self.length=hypot(dx,dz)
        self.angle=atan2(dz,dx)
        self.dx,self.dz=dx/self.length,dz/self.length

    def pt(self,u,y,d):
        return self.x+self.dx*u+self.dz*d,y,self.z+self.dz*u-self.dx*d

    def slab(self,u,y,w,h,depth,color,q=.36,kind=0):
        box(*self.pt(u,y,q),w,h,depth,color,kind,self.angle)

    def face(self,u,y,w,h,color,q=.49,kind=0):
        a,b=u-w/2,u+w/2
        lo,hi=y-h/2,y+h/2
        quad(self.pt(b,lo,q),self.pt(a,lo,q),self.pt(a,hi,q),self.pt(b,hi,q),color,kind)

    def grid(self,a,b,y0,y1,n,m,light=False,q=.48):
        step,rise=(b-a)/n,(y1-y0)/m
        self.face((a+b)*.5,(y0+y1)*.5,b-a,y1-y0,STEEL,q)
        for j in range(n):
            u=a+step*(j+.5)
            for k in range(m):
                y=y0+rise*(k+.5)
                self.face(u,y,step-.082,rise-.089,GLASS[(k*3+j*7)%5],q+.039,1)
            if light:
                self.slab(u,y1+.08,step-.04,.18,.39,WHITE,q+.12)


def _frame(w,h,base=WHITE):
    w.slab(w.length*.5,(h-2.8)*.5,w.length+.09,h+2.9,.27,base,.219)
    w.slab(w.length*.5,h+.08,w.length+.44,.55,.85,base,.095)


def _activity(w,h,j):
    # Aerials 22,27,28. Thin red piers over the light spandrels; the
    # western courtyard is spanned at the roof, open at the street level.
    _frame(w,h,'e1d4c4')
    l=w.length
    n=round((l-3)/4.3)
    span=(l-3)/n
    for k in range(n):
        start=1.5+k*span
        for r in range(4):
            y=(r+.52)*h*.25
            w.grid(start,start+span,y-1.02,y+1.06,3,1)
    for k in range(n+1):
        w.slab(1.5+k*span,h*.5-.85,.89,h+1.98,.66,RUBY,.52)
    for u in (.85,l-.85):
        w.slab(u,h*.5-1,1.79,h+2.53,.65,CARMINE,.56)
    w.slab(l*.5,h-.19,l+.77,1.23,1.1,RUBY,.4)
    if j==0:
        # Upper, deep-red edge visible above the opening on the west.
        w.slab(.19,h-.35,1.32,1.49,59,RUBY,-29)
        w.slab(.17,h+.437,1.33,.13,59,WHITE,-29)
        for v in (23,45):
            w.slab(.22,h*.5-.7,1.21,h+1.54,1.22,RUBY,-v)


def _gym(w,h,j):
    # Aerial 27. Taller eastern box, red screen with narrow vertical slots,
    # white end-wall panel and stepped seam on its pale blue metal roof.
    l=w.length
    _frame(w,h,RUBY)
    n=round((l-3.6)/3.19)
    span=(l-3.6)/n
    if j==2:
        w.slab(l/2,h/2,l*.54,h-.1,.13,WHITE,.39)
    for k in range(n):
        u=1.8+(k+.5)*span
        wide=j==2 and abs(u-l*.5)<l*.245
        width=span*(.76 if wide else .48)
        for r in range(4):
            y=(r+.56)*h*.25
            w.face(u,y,width,2.38,GLASS[(k+r)%5],.54,1)
            w.face(u,y+.54,width,.104,STEEL,.58)
            w.face(u,y,.09,2.41,STEEL,.58)
            if r and not wide:
                w.face(u,y-1.88,width,1.33,'c2b3a6',.53)
    if j==2:
        w.slab(l/2,h+1.54,l+.76,2.88,41,RUBY,-20)
        w.slab(l/2,h+3.07,l+.9,.29,41.29,'a5c8d6',-20)
        for k in range(20):
            w.slab(l/2,h+3.24,l+.96,.065,.095,'7892ac',-.42-k*2.05)
        for k in range(17):
            w.slab(.53+k*(l-1)/16,h+1.65,.078,2.51,.084,'844546',.54)


def _lecture(x,z,h):
    # Circular roof deck at the northeast end of the footprint in #32.
    dx,dz=-384.47-x,-654-z
    cyl(dx,h+.57,dz,11.83,.93,WHITE,48)
    cyl(dx,h+1.11,dz,11.33,.31,'75abc4',48)
    cyl(dx,h+1.36,dz,9.79,.27,PALE,48)
    for j in range(48):
        a=j*pi/24
        b=a+pi/24
        def r(t,y,rad):return dx+sin(t)*rad,y,dz+cos(t)*rad
        beam(r(a,h+2.24,10.02),r(b,h+2.24,10.02),.075,STEEL,5)
        beam(r(a,h+1.1,10.02),r(a,h+2.24,10.02),.054,STEEL,5)
        if cos(a)<.55:
            quad(r(a,2,11.38),r(b,2,11.38),r(b,h-.67,11.38),r(a,h-.67,11.38),'c98f68' if j%2 else WHITE)
            if j%2:
                quad(r(a,3.8,11.48),r(b,3.8,11.48),r(b,h-1.2,11.48),r(a,h-1.2,11.48),TEAL,1)


def _ning(w,h,j):
    # 04,24,32. Long ribbon windows and the portico facing the library.
    l=w.length
    _frame(w,h)
    if j==0:
        w.grid(.81,l-1.01,.17,h-.62,32,8)
        for u in (.81,l-2.12):
            w.slab(u,h*.5,4.47,h+.79,.7,WHITE,.64)
        for u in (12,16,20):
            w.slab(u,h*.47,1.16,h*.98,1.41,WHITE,1.59)
        w.slab(l*.5,h-.56,l+.46,2,4.03,WHITE,1.52)
        w.slab(l*.5,h+.3,l*.4,.77,21,'acc6ce',-6.92)
        cyl(*w.pt(l*.5,h+.83,-6.86),3.63,.39,'bad5e6',32)
        cyl(*w.pt(l*.5,h+1.08,-6.86),3.26,.21,'3c6987',32,kind=1)
        # Projecting window box to viewer's left, leaving central glazing.
        u=l-12.42
        for y in [3.93,11.44]:
            w.slab(u,y,10.65,.69,4.69,WHITE,1.93)
        for p in [u-5.01,u+5.01]:
            w.slab(p,7.67,.62,7.37,4.69,WHITE,1.93)
        w.grid(u-4.72,u+4.72,4.25,11.14,5,3,q=1.28)
        # Shallow bands cut into the white end walls.
        for y in [3.1,5.12,7.14,9.16,11.18]:
            w.slab(l-2.18,y,2.44,.087,.07,STEEL,1.01)
        for flank in (8.02,l-8.02):
            for r in (3.6,7.34,11.16):
                w.slab(flank,r,9.84,.76,1.16,WHITE,.87)
        return
    for r in range(4):
        y=h*(r+.51)/4
        w.grid(1.53,l-1.53,y-1.09,y+.97,round(l/1.78),1)
        w.slab(l*.5,y-1.28,l-2.54,.34,.84,WHITE,.48)
    for u in (l*.335,l*.68):
        w.slab(u,h*.5,1.37,h,1.21,WHITE,.64)


def _ocean(w,h,j):
    # 33: white slabs, top register and continuous horizontal slit.
    _frame(w,h)
    l=w.length
    for r in range(5):
        for k in range(12):
            u=l*(k+.5)/12
            y=(r+.52)*h/5
            if j==3 and r==3 and k>=4: continue
            w.grid(u-.89,u+.89,y-1.13,y+1.13,2,1)
    if j==3:
        w.grid(l/3,l,h*.638,h*.728,22,1)
        # Approach from the opening in the parking rows. Door position is inferred.
        threshold=l*.485
        w.slab(threshold,2.1,8.22,4.58,.48,'d3d5ce',.576)
        w.grid(threshold-3.62,threshold+3.62,.19,3.77,6,2,q=.88)
        for k in [-2,-1,0,1,2]:
            w.slab(threshold+k*1.21,1.94,.083,3.72,.095,WHITE,1.03)
        for k in [-1,1]:
            w.slab(threshold+k*.14,1.28,.048,.88,.07,WHITE,1.12)
        w.slab(threshold,3.86,8.79,.26,2.3,'4a5964',1.45)
        for k in range(8):w.slab(threshold-3.86+1.11*k,3.69,.38,.069,.16,'fff7ce',2.19,2)
        for k in range(4):w.slab(threshold,.1-.05*k,8.77,.34,1.21+.47*k,'c5c3b9',1.13+k*.215)
        solid(*w.pt(threshold,1.7,.66),7.67,3.78,.66,w.angle)
        u=l*.5
        w.slab(u,h+.39,16.12,.81,20,'989c9a',-22)
        for end in (-12,-32):
            tri(w.pt(u-8,h+.5,end),w.pt(u+8,h+.5,end),w.pt(u,h+3.35,end),'277b8c')
        for side in (-1,1):
            quad(w.pt(u+side*8,h+.5,-12),w.pt(u+side*8,h+.5,-32),
                 w.pt(u,h+3.35,-32),w.pt(u,h+3.35,-12),'308996')


def _steps(w,center,width,y,depth=2.8):
    for j in range(6):
        d=depth*(1-j/6)
        w.slab(center,y+.065*j-.42,width,.85,d,PALE,.5+d*.5)
        w.slab(center,y+.065*j,width+.04,.046,.16,WHITE,.46+d)
    for s in (-1,1):
        w.slab(center+s*(width/2+.48),y-.15,.96,1.42,depth+.12,'c4b9aa',.46+depth/2)
        w.slab(center+s*(width/2+.48),y+.74,.9,.54,depth-.11,'4f713d',.46+depth/2)


def _canteen(w,h,j):
    # Photograph 04:16–19 shows a bevel. The user identified the entrance
    # opposite Dorm 9. Only the straight central bay hosts doors.
    l=w.length
    if j in (7,8,9,10,11,12,13):
        _frame(w,h,'eee4cf')
        bays=10 if j==10 else max(3,round(l/1.39))
        w.grid(.32,l-.32,.12,h-.37,bays,8)
        for r in range(4):
            w.slab(l/2,h*(r+1)/4-.16,l+.25,.52,.86,WHITE,.55)
            w.slab(l/2,h*(r+1)/4-.43,l+.16,.065,.5,'a79c86',.56)
        for k in range(bays+1):
            w.slab(.32+k*(l-.64)/bays,h*.5,.075,h,.22,STEEL,.58)
        for d in [0.18,l-.18]:
            w.slab(d,h/2,.46,h,.55,WHITE,.45)
    if j==0:
        w.slab(l*.49,h+1.39,l*.65,2.72,16.64,'dcd0b7',-23.4)
        w.slab(l*.49,h+2.84,l*.67,.29,17.18,'85888a',-23.4)
        w.grid(12.51,l-11.94,h+.61,h+1.98,24,1,q=-14.9)


def _dorm(w,h,j,ident):
    # 24. From east to west, warm white, coral, dark red end walls.
    l=w.length
    tint={425467442:'f1e3c2',424022301:'ce7771',425467438:'ad4043'}[ident]
    if 13.7<l<20:
        _frame(w,h,tint)
        w.slab(l*.5,h*.5,l*.56,h,.14,WHITE,.377)
        for k in range(1,6):
            w.slab(l*.5,k*h/6,l,.145,.63,WHITE,.34)
    if l>31:
        for k in range(1,7):
            w.slab(l*.5,h*k/6,l+.18,.173,.57,WHITE,.12)
        w.slab(l*.5,h+.43,l+.24,.59,.5,'afa99f',0)
        for u in (1.05,l-1.05):
            w.slab(u,h*.5,2.1,h,.57,tint,.19)
    if ident==425467442 and j==5:
        _frame(w,h,'eee0c4')
        w.grid(3.38,l-3.38,4.1,h-.63,2,6)
        w.slab(l*.5,.43,l,1.78,.77,'918075',.23)
        w.grid(l*.5-1.86,l*.5+1.86,0,3.12,4,2,q=.65)
        for u in (l*.5-2.37,l*.5+2.37):w.slab(u,2,.69,4,1.17,WHITE,.63)
        w.slab(l*.5,3.77,5.86,.68,1.82,tint,.72)
        _steps(w,l*.5,6.67,w.level)
        w.slab(l*.5,4.39,4.26,.9,.16,'efe5cd',.69)
        sign("九 公 寓",*w.pt(l*.5,4.39,.812),.56,'673b2c',w.angle+pi)


def enhance(i,p,x,z,h):
    """Append details to the existing mesh at its own local pivot."""
    if i not in (657768297,657768296,174337608,17344858,174334433,425467442,424022301,425467438):
        return
    if i==174337608:_lecture(x,z,h)
    coords=list(orient(p.simplify(.35),1).exterior.coords)
    for j,(a,b) in enumerate(zip(coords,coords[1:])):
        w=Wall(a,b,x,z)
        if i==657768297 and j in (0,1,2,4,15):_activity(w,h,j)
        if i==657768296:_gym(w,h,j)
        if i==174337608 and j in (0,2,38):_ning(w,h,j)
        if i==17344858 and j in (0,3):_ocean(w,h,j)
        if i==174334433:_canteen(w,h,j)
        if i in (425467442,424022301,425467438):_dorm(w,h,j,i)

# Distinct roof families traced from aerials 02, 09, 16, 21 and 31. These
# anonymous OSM features remain unnamed, even with a known roof silhouette.
RED_HIPS = {288411832,288412264,288412330,288412132,288412172,288411958,
            288412043,288412232,288412257,287735569,287735363,287735597}
PHOTO_FRONTS = {657768297,657768296,174337608,17344858,174334433,
                 425467442,424022301,425467438}


def _hip(p,x,z,h):
    # Top surface folds down onto the underlying sealed slab. Roof edges
    # follow all four measured corners rather than a rectangular envelope.
    pts=list(p.exterior.coords)[:-1]
    if len(pts)!=4:
        return
    a,b,c,d=[(u-x,v-z) for u,v in pts]
    span=hypot(a[0]-b[0],a[1]-b[1])
    width=hypot(a[0]-d[0],a[1]-d[1])
    if width>span:
        a,b,c,d=b,c,d,a
        span,width=width,span
    low=h+.28
    high=low+min(2.12,width*.19)
    r=min(.27,width*.46/span)
    def mix(p,q,t):return tuple(a+(b-a)*t for a,b in zip(p,q))
    near,far=mix(a,d,.5),mix(b,c,.5)
    def lift(v,y):return (v[0],y,v[1])
    s,t=lift(mix(near,far,r),high),lift(mix(near,far,1-r),high)
    a,b,c,d=[lift(v,low) for v in (a,b,c,d)]
    quad(a,s,t,b,'bf6549')
    quad(c,t,s,d,'ce7756')
    tri(b,t,c,'aa513d')
    tri(d,s,a,'b35d48')
    beam(s,t,.103,'ea9a6e',6)
    for v,q in [(a,s),(d,s),(b,t),(c,t)]:beam(v,q,.085,'d48261',6)
    for u,v in [(a,b),(b,c),(c,d),(d,a)]:
        quad(u,v,(v[0],h-.09,v[2]),(u[0],h-.09,u[2]),'a9553c')
        beam(u,v,.115,'d48261',6)


def _parapet(w,h,trim):
    l=w.length
    # Inside and outside faces both matter when seen over the roof line.
    w.slab(l*.5,h+.376,l+.15,.62,.293,trim,-.024)
    w.slab(l*.5,h+.723,l+.21,.105,.378,'adb0ab',-.024)
    w.slab(l*.5,h+.044,l+.06,.074,.53,'736f67',-.425)


def _reveals(w,h,levels,pitch,ends=False):
    # Slim returns on the two lowest floors, moulded sills above. The grid
    # is exactly that used by the underlying facade material.
    l=w.length
    cells=max(1,round(l/pitch))
    step=l/cells
    dy=h/levels
    for k in range(cells):
        mid=(k+.5)*step
        half=step*.305
        for j in range(min(2,levels)):
            base,top=dy*(j+.16),dy*(j+.82)
            for side in (-1,1):
                u=mid+side*half
                a=w.pt(u,base,.194)
                b=w.pt(u,top,.194)
                c=w.pt(u,top,.01)
                d=w.pt(u,base,.01)
                quad(a,b,c,d,'9d9e98')
                u+=.055*side
                w.face(u,(base+top)/2,.115,top-base,'f8f4e8',.195)
            u0,u1=mid-half-.117,mid+half+.117
            # Two clean edge strips rather than a coplanar fake window.
            for yy,depth,tone in [(top,.203,'a5a9a4'), (base,.277,'d8dbd6')]:
                a,b=w.pt(u0,yy,depth),w.pt(u1,yy,depth)
                quad(a,b,w.pt(u1,yy,.008),w.pt(u0,yy,.008),tone)
                w.face(mid,yy+(.055 if yy==top else -.055),u1-u0,.114,'ebece6',depth+.004)
    if ends:
        for j in range(2,levels):
            w.slab(l/2,j*dy+.2,l,.159,.35,'f1ebe0',.097)


def _attic(w,h,dorm):
    # End gable, pilasters, arched lights and brick podium: snow MOV 08/09.
    l=w.length
    cen=l*.5
    w.slab(cen,1.34,l+.14,4.32,.53,'884e45',.032)
    for j in range(4):
        w.slab(cen,.4+j*.72,l+.05,.039,.06,'b98979',.305)
    g=min(12.35,l*.86)
    for du in (-g*.48,g*.48):
        w.slab(cen+du,h/2+1.39,.72,h-2.87,.67,WHITE,.147)
        w.slab(cen+du,3.55,1.18,.53,.76,'eee3cf',.191)
    a,b=w.pt(cen-g*.5,h+.36,.39),w.pt(cen+g*.5,h+.36,.39)
    c=w.pt(cen,h+2.96,.39)
    tri(b,a,c,WHITE)
    for v in [a,b]:beam(v,c,.187,'dfded9',6)
    w.slab(cen,h+.38,g+.73,.29,.86,WHITE,.28)
    cells=max(1,round(l/3.4))
    for k in range(cells):
        u=(k+.5)*l/cells
        for j in range(10):
            def q(t,rr):
                return w.pt(u+cos(t*pi/10)*rr,h-.86+sin(t*pi/10)*rr*.63,.098)
            tri(w.pt(u,h-.868,.099),q(j+1,.94),q(j,.94),TEAL,1)
            quad(q(j,.94),q(j+1,.94),q(j+1,1.09),q(j,1.09),WHITE)
    if dorm:
        # Gable above the west-facing entrance. The name is not legible.
        w.slab(cen,1.64,5.23,4.27,.63,'81413d',.47)
        w.grid(cen-1.68,cen+1.68,.19,3.09,4,2,q=.84)
        w.slab(cen,3.18,3.89,.166,.91,'a6635a',1.16)
        for t in range(14):
            def q(j,r):
                return w.pt(cen+r*cos(j*pi/14),3.22+r*.67*sin(j*pi/14),.829)
            tri(w.pt(cen,3.22,.829),q(t+1,1.59),q(t,1.59),TEAL,1)
            quad(q(t,1.59),q(t+1,1.59),q(t+1,1.84),q(t,1.84),'b77966')


def _solar(x,z,y,width,depth):
    # Aligned panel racks on M楼 seen on both sides of the roof drum in #09.
    box(x,y+.46,z,width,.208,depth,'3b5467')
    for k in [-1,1]:
        box(x,y+.18,z+k*depth*.4,width,.42,.15,STEEL)
    for j in range(int(width/2)):
        xx=x-width/2+(j+.5)*width/int(width/2)
        box(xx,y+.57,z,.044,.074,depth+.041,'a1bfcb')
    for j in range(int(depth/1.9)):
        zz=z-depth/2+(j+.5)*depth/int(depth/1.9)
        box(x,y+.563,zz,width+.012,.055,.049,'95a8bc')


def _roof_detail(i,p,x,z,h):
    if i in (1301,1302):
        a=19*pi/180
        for k in (-1,1):
            box(k*10*cos(a),h+.93,k*10*sin(a),6.5,2.04,8.72,WHITE,rot=a)
            box(k*10*cos(a),h+2.02,k*10*sin(a),6.69,.17,8.89,'bcbdaf',rot=a)
        for j in range(5):
            n=pi*j/4
            u,v=-3.4*sin(a)+1.6*j*cos(a)-3*cos(a),3.4*cos(a)+1.6*j*sin(a)-3*sin(a)
            box(u,h+.38,v,1.39,.91,2.1,'919da3',rot=a)
IVORY_STONE='ede0ce'


def details(i,p,x,z,h,levels,trim,facade):
    """Second layer of anchored roof forms and architectural returns."""
    _roof_detail(i,p,x,z,h)
    if i in RED_HIPS:_hip(p,x,z,h)
    coords=list(p.exterior.coords)
    for j,(a,b) in enumerate(zip(coords,coords[1:])):
        w=Wall(a,b,x,z)
        length=w.length
        if length<2.8:continue
        if i not in RED_HIPS and i not in (657768296,657768297) and length>=4:
            _parapet(w,h,trim)
        if 1400<i<1500:
            if length>30:
                # #dorm14: individual slit bays continue above the roof coping.
                w.slab(length/2,h+2.92,length+.52,.7,.79,WHITE,.03)
                for k in range(1+round(length/2.05)):
                    w.slab(length*k/round(length/2.05),h+1.41,.53,2.99,1.04,WHITE)
            else:
                w.slab(length/2,h+1.41,length,2.99,.68,'edede7')
                for k in range(1,4):
                    w.slab(length*.61,h*k/4,length*.72,.073,.112,'b5bbbc',.061)
            continue
        if i in (657768305,657768306):
            if (i==657768305 and j in [12,14,17]) or (i==657768306 and j==0):
                _attic(w,h,False)
            elif length>21:
                w.slab(length/2,1.24,length,4.11,.56,'92564c',.014)
                w.slab(length/2,3.42,length,.32,.77,WHITE,.03)
                for k in range(1,round(length/3.4)):
                    u=length*k/round(length/3.4)
                    w.slab(u,3.93,.71,.69,.53,WHITE,.035)
            continue
        if i in PHOTO_FRONTS or facade!=6 or length<7:continue
        _reveals(w,h,levels,3.4,ends='公寓' in _name(i))
        if i in (174332835,174336170,174337191,174337032) and length>10:
            for j1 in range(round(length/3.4)+1):
                u=length*j1/round(length/3.4)
                w.slab(u,h*.52,.51,h+.28,.44,WHITE,.127)
        if i==1226893268:
            # #31: taller grey base, arched windows and strong white piers.
            w.slab(length*.5,2.83,length,7.19,.79,'7b7f83',.061)
            for k in range(round(length/7.8)):
                u=(k+.5)*length/round(length/7.8)
                w.grid(u-1.91,u+1.91,1.04,4.27,3,2,q=.56)
                for n in range(8):
                    def arc(j):
                        return w.pt(u+1.91*cos(pi*j/8),4.27+1.44*sin(pi*j/8),.59)
                    tri(w.pt(u,4.27,.59),arc(n+1),arc(n),TEAL,1)
            for k in range(round(length/3.4)+1):
                w.slab(k*length/round(length/3.4),h*.5+2.93,.51,h-6.32,.59,WHITE,.193)


def _name(i):
    from geo import names
    return names.get(i,'')
