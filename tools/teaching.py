"""M / G teaching wings from 358853967 at 03:42.38 and 03:45.52.
Measured features are kept distinct from estimated orthographic depths.
"""
from math import cos,sin,pi,tau
from shapely.geometry import Polygon
from geo import B,pts
from academic import M,G
from buildkit import box,beam,cyl,tri,quad,triangle,solid,ground
from facades import Wall,_solar
LIME='f3f0e7'; BUFF='ead5b5'; TRIM='e4d8be'; STONE='98928a'
BRONZE='525453'; RUST='902637'
# Derived only for the extruded shells. The porch occupies the forward projection.
# The intermediate terrace of M visibly lies behind its two classroom wings.
M_AXIS=-258.65
G_AXIS=-166.98
HEIGHT={M:19.75,G:11.35}
def apply():
    m=pts(M)
    B[M]=Polygon(m[:10]+[(-268.56,36.83),(-268.55,31.47),
        (-265.05,31.47),(-262.11,32.63),(M_AXIS,33.09),(-255.19,32.69),
        (-252.25,31.55),(-248.67,31.56),(-248.67,37.0)]+m[16:])
    g=pts(G)
    B[G]=Polygon(g[:2]+[(-190.36,37.49),(-176.68,32.43),(-175.21,33.52),
        (-171.23,33.67),(-162.73,33.67),(-158.75,33.51),(-157.29,31.21),
        (-143.48,37.4)]+g[10:])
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
def arcade_wall(w,start,h,count,kind,front=False,foot=0):
    # The masonry spans the spaces between apertures. Shadow-casting
    # chamfers, glazing and sill surfaces are separated along wall normals.
    L=w.length
    n=4 if kind==M else 2
    R=(h-start)/n
    step=L/count
    if front and kind==G:step=(L-.26)/count
    depth=.35
    for k in range(count):
        u=L*.5+step*(k+.5-count*.5)
        ww=step*(.631 if kind==M else .573)
        if not front:ww=min(ww,2.65)
        for j in range(n):
            y0=start+R*j; y1=y0+R
            mid=y0+R*(.47 if kind==G else .507)
            wh=R*(.626 if kind==G else .55)
            if not front and L<5.25:ww,wh=1.1,1.27
            for a,b in [(y0,mid-wh/2),(mid+wh/2,y1)]:
                w.face(u,(a+b)/2,step+.005,b-a,BUFF,depth,17)
            for sign in (-1,1):
                w.face(u+sign*(ww+step)*.25,mid,(step-ww)/2+.004,wh,BUFF,depth,17)
            glass=(['223940','233940','1c3136','1e3439','304142'] if kind==M else
                   ['124837','123c35','1f543e','184a41','245138'])[(j*2+k)%5]
            module(w,u,mid,ww,wh,4 if kind==M else 2,glass,depth)
            if kind==G and front:
                if j==0:w.face(u,y1-.11,ww,.71,'d59d82',depth+.032,17)
                if j==1:
                    for m in range(11):
                        phi=m*pi/10
                        beam(w.pt(u,mid+wh/2+.15,depth+.032),
                             w.pt(u+ww*.5*cos(phi),mid+wh/2+.15+.645*sin(phi),depth+.032),.018,'c0ab93',4)
    if front:
        for j in range(count+1):
            u=L*.5+step*(j-count/2)
            if kind==M:
                w.slab(u,h*.596,.791,h*.729,.398,LIME,.451)
                for m in range(5):
                    w.slab(u+(m-2)*.142,h*.591,.047,h*.678,.055,TRIM,.658)
                for y,wide,rise in [(h*.236,1.03,.18),(h*.262,.96,.145),(h-.97,1.07,.21),(h-.68,1.23,.27)]:
                    w.slab(u,y,wide,rise,.55,LIME,.467)
            else:
                for y,ww,hh in [(h-1.51,.445,3.34),(h+.158,.753,.35),(h-3.47,.681,.451),(h*.431,.72,.456)]:
                    w.slab(u,y,ww,hh,.455,LIME,.45)
                for m in (-1,0,1):
                    w.slab(u+m*.19,h*.391,.091,.434,.268,TRIM,.601)
    # Rusticated foundation above the forecourt, coursed from individual stones.
    if front:
        for j in range(3):
            n=max(2,round(L/.84))
            for k in range(n):
                w.slab((k+.5)*L/n,(j+.5)*.223,L/n-.028,.205,.099,
                       ('8e847b','b1a392','a49288','bab2a5')[(j+3*k)%4],.38,12)
    w.slab(L/2,h+.07,L+.123,.248,.74,LIME,.211)
    w.slab(L/2,h-.27,L+.14,.137,.61,TRIM,.189)
    if front and kind==M:
        for j in range(round(L/.941)):w.slab(.41+j*.939,h-.44,.28,.22,.446,TRIM,.395)

def _tower(x,z,h,is_g):
    # Central ventilated drum on M and the taller octagonal tower with
    # circular apertures visible on G. These are not additional storeys.
    count=12 if not is_g else 8
    r=4.34 if is_g else 4.64
    height=6.47 if is_g else 2.89
    cyl(x,h+height/2,z,r,height,BUFF,count)
    for yy,dh in [(0,.34),(height*.52,.225),(height,.435)]:
        cyl(x,h+yy,z,r+.15,dh,LIME,count)
    for k in range(count):
        a=(k+.5)*tau/count
        nx,nz=cos(a),sin(a)
        def p(u,v,d):
            return x+nx*d+nz*u,h+v,z+nz*d-nx*u
        q=r*cos(pi/count)
        if is_g:
            for j in range(28):
                def point(k,rr):
                    b=k*tau/28
                    return p(rr*cos(b),4.79+rr*sin(b),q+.042)
                tri(p(0,4.79,q+.04),point(j,.982),point(j+1,.982),'123f32',1)
                quad(point(j,.982),point(j+1,.982),point(j+1,1.065),point(j,1.065),LIME)
            beam(p(-.98,4.79,q+.063),p(.98,4.79,q+.063),.042,'6c7261',5)
            beam(p(0,3.81,q+.063),p(0,5.77,q+.063),.042,'6c7261',5)
        else:
            box(*p(0,1.43,q+.01),1.52,1.694,.144,'253030',1,pi/2-a)
    top=h+height+.22
    rise=6.14 if is_g else 3.63
    def pt(k,j):
        t=j/16
        radius=r*(1.-t**(1.62 if is_g else 2.))**.55
        return x+radius*cos(k*tau/36),top+rise*t,z+radius*sin(k*tau/36)
    for k in range(36):
        for j in range(16):
            quad(pt(k,j),pt(k,j+1),pt(k+1,j+1),pt(k+1,j),RUST)
            if k%3==0:beam(pt(k,j),pt(k,j+1),.021,'7c2339',4)
    cyl(x,top+rise+.23,z,.232,.626,'8e3435',9,.085)
    cyl(x,top+rise+2.37,z,.053,4.64,'8b8e91',8)

def build(rec,i,p,x,z,h):
    from buildkit import current
    is_m=i==M
    cx=M_AXIS if is_m else G_AXIS
    cz=33.16 if is_m else 33.67
    X=cx-x;Z=cz-z
    def pos(a,b,c):return X+a,b,Z+c
    def slab(a,b,c,w,r,d,col,block=False,k=0):
        box(*pos(a,b,c),w,r,d,col,k)
        if block:solid(*pos(a,b,c),w,r,d)
    def pediment(y,half,rise,d):
        for a,b,c,col in [(half,rise,d,BUFF),(.75*half,rise*.71,d+.033,LIME)]:
            tri(pos(-a,y,c),pos(a,y,c),pos(0,y+b,c),col)
        for side in (-1,1):beam(pos(side*half,y,d+.057),pos(0,y+rise,d+.057),.167,LIME,6)
        slab(0,y,d-.14,half*2+.46,.227,.65,LIME)
    corners=list(p.exterior.coords)
    visible=[]
    for a,b in zip(corners,corners[1:]):
        w=Wall(a,b,x,z)
        mid=((a[0]+b[0])/2,(a[1]+b[1])/2)
        length=w.length
        if length<2.6:continue
        if mid[1]>29. and abs(mid[0]-cx)<(10.14 if is_m else 9.91):
            if is_m and length>3. and abs(mid[0]-cx)<6.8 and abs(w.dx)>.59:
                # Four angled mullion bays, recessed on either side.
                for j in range(3):
                    y=7.13+4.76*j
                    module(w,length*.5,y,length*.735,3.945,3,'152429')
                for u in [0.,length]:w.slab(u,12.75,.328,13.28,.452,LIME,.28)
            elif is_m and length>3.:
                for j in range(3):
                    module(w,length*.5,6.95+4.72*j,1.938,2.35,2,'243433')
                    w.slab(length*.5,5.658+4.72*j,length,.249,1.05,TRIM,.408)
            continue
        front=(mid[1]>29 and length>11.71 and abs(w.dx)>.67)
        n=(3 if is_m else 4) if front else max(1,round(length/(4.8 if is_m else 4.32)))
        if front:visible.append(n)
        arcade_wall(w,.0,h,n,i,front)
    rec['field_bays']=visible
    rec['evidence']='358853967 03:42.38 / 03:45.52 + aerial09 + user'
    rec['entrances']=[dict(pos=[cx,cz],normal=[0.,1.],family='teaching',oriented_by_user=True,confirmed=False)]
    # No invented projecting name sign: the film shows a deep portico,
    # and the G entrance carried a temporary event banner.
    wid,front=(20.65,7.28) if is_m else (8.43,2.16)
    door=9.84 if is_m else 6.67
    slab(0,2.35,.175,door+.66,4.7,.58,'42453b',True)
    for j in range(6):
        a=(j-2.5)*door/6
        slab(a,2.266,.494,door/6-.055,3.366,.156,'18302f',False,1)
        slab(a,3.229,.588,door/6,.061,.091,'888d83')
        slab(a+door/12,2.314,.601,.053,3.356,.082,'b6b4a9')
        slab(a+(.366 if j%2 else -.366),1.794,.67,.049,.746,.062,'e7dbc3')
    slab(0,.233,front/2,wid+.48,.53,front,'bdb5a8',False,12)
    for j in range(4):
        v=front+.22+.352*j
        slab(0,.11-.122*j,v,wid+.69+.17*j,.729,.373,'b7ada0',False,12)
        slab(0,.462-.122*j,v+.150,wid+.71+.17*j,.036,.089,'e0d7c7',False,12)
    if is_m:
        for side in (-1,1):
            for col in (6.63,9.59):
                a=side*col
                slab(a,.874,6.19,1.23,.931,1.3,'a39b8f')
                slab(a,1.345,6.19,1.32,.115,1.36,LIME)
                cyl(*pos(a,3.084,6.19),.429,3.78,LIME,16,.332)
                for j in range(3):slab(a,4.641+.133*j,6.19,.837+.14*j,.165,.913+.155*j,LIME)
                solid(*pos(a,2.56,6.19),1.08,5.166,1.21)
            for a in (4.89,8.756):
                slab(side*a,5.695,3.41,.317,1.572,7.,TRIM)
        for y0,dh,w,d,col in [(5.062,.319,21.96,7.63,LIME),(5.751,1.064,21.55,7.346,BUFF),(6.35,.18,22.,7.664,LIME)]:
            slab(0,y0,2.96,w,dh,d+1.9,col)
        pediment(6.46,5.84,2.116,7.73)
        slab(0,h+.823,-1.83,15.2,1.986,4.34,BUFF)
        for j in range(4):slab((j-1.5)*3.413,h+.83,.409,2.361,1.316,.161,'27332b',False,1)
        slab(0,h+1.964,-1.7,15.62,.33,4.86,LIME)
        for x0,z0,l,d in [(-284,4,18,11),(-234,3,22,10),(-282,30,18,11),
                          (-235,30,21,10),(-261,5,14,14)]:
            _solar(x0-x,z0-z,h,l,d)
        for axis in (-24.,25.):
            slab(axis,h+.836,2.21,15.38,1.72,.468,BUFF)
            slab(axis,h+1.814,2.21,15.744,.228,.711,LIME)
            for j in range(21):
                def q(k):return pos(axis+3.176*cos(k*pi/21),h+1.756+2.028*sin(k*pi/21),2.21)
                beam(q(j),q(j+1),.152,LIME,7)
            slab(axis,h+2.763,2.21,.146,2.014,.219,LIME)
        _tower(X,26.-z,h,False)
    else:
        slab(0,5.382,1.01,8.884,.468,2.81,LIME)
        slab(0,11.095,.982,9.666,.425,2.87,LIME)
        for side in (-1,1):
            slab(side*1.667,7.865,.242,2.315,3.26,.194,'164738',False,1)
            for k in (-1,0,1):slab(side*1.667+k*.78,7.865,.373,.063,3.26,.088,BRONZE)
            slab(side*1.667,7.884,.379,2.315,.071,.091,BRONZE)
            for a in (3.99,7.99):
                slab(side*a,5.49,.127,.63,11.17,.598,LIME)
            # Narrow round-ended side windows, white stone archivolts.
            for y1 in (2.97,7.94):
                height=2.86 if y1<4 else 1.94
                slab(side*5.989,y1,.287,1.572,height,.189,'1c4b36',False,1)
                if y1>4:
                    for orient in (-1,1):
                        for j in range(18):
                            def pt(k,r):
                                return pos(side*5.989+r*cos(k*pi/18),y1+orient*(.969+r*sin(k*pi/18)),.389)
                            tri(pos(side*5.989,y1+orient*.961,.391),pt(j,.79),pt(j+1,.79),'184634',1)
                            quad(pt(j,.79),pt(j+1,.79),pt(j+1,.902),pt(j,.902),LIME)
            cyl(*pos(3.899*side,8.207,2.01),.256,5.4,LIME,14)
            for a in (-.75,.75):slab(5.98*side+a,h+1.321,-.643,.315,2.726,.46,LIME)
            slab(5.98*side,h+2.739,-.643,2.176,.231,1.824,LIME)
            cyl(*pos(side*5.98,h+3.725,-.643),1.57,1.89,'993044',4,.067)
        for j in range(20):cyl(*pos((j-9.5)*.378,6.046,2.139),.065,.986,LIME,6)
        slab(0,6.52,2.139,8.245,.113,.228,LIME)
        pediment(11.42,4.71,1.24,2.342)
        _tower(X,18.4-z,h,True)
