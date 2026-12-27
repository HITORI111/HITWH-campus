"""Library interior. Two occupied floors and visible higher galleries.
X increases to the visitor's right (south), D points into the hall.
The roof centre and entrance are locked to bookhall.py coordinates.
"""
from .fixtures import *

D=29.522
F=4.964
R=11.57
W=45.71
B=30.50
SKY,BAFFLE,POLISH=16,17,18
NAVAL='325181'
ECRU='fbfaf6'
PEARL='dedfdc'
def ring(r,segments=64):
    return Polygon([(r*cos(i*tau/segments),D+r*sin(i*tau/segments))for i in range(segments)])

def edges(p):
    pts=list(p.coords)
    yield from zip(pts,pts[1:])

def envelope():
    oval=Polygon([(W*cos(i*tau/88),D+B*sin(i*tau/88))for i in range(88)])
    return oval.intersection(rect(-49.,0.,49.,62.))

def facade(m,base,level):
    H=F-.264
    for p,q in edges(base.exterior):
        w=hypot(p[0]-q[0],p[1]-q[1])
        x=(p[0]+q[0])/2;d=(p[1]+q[1])/2
        if d<.01 and level==0:
            m.rim(0,0,w,H)
            for s in (-1,1):
                for j in range(3):
                    window(m,s*(2.41+j*2.667),.102,2.392,.223,3.47,pi,False,2,False)
            continue
        a=atan2(q[1]-p[1],q[0]-p[0])
        if sin(a)*x-cos(a)*(d-D)>0:a+=pi
        with m.frame(x,d,0,a):
            m.b(0,0,H*.5,w+.035,.211,H,'e6e7e4',WALL,hit=True)
            if level==0 and (x>15 and 13.<d<46.):continue
            if w<.6:continue
            n=ceil(w/3.78)
            for i in range(n):
                window(m,w*((i+.5)/n-.5),-.108,w/n-.091,.42,3.429,0,False,2,False)
            m.b(0,-.193,.181,w+.01,.193,.277,'b1b8b7',STONE)
            m.b(0,-.207,H-.365,w+.048,.22,.484,'f5f4ee')
    for i in range(16):
        a=(i+.5)*tau/16
        x=22.57*cos(a);d=D+19.177*sin(a)
        if x>13.5 and level==0 or x< -17 and abs(d-D)<13.5:continue
        if abs(x)<6.17:continue
        m.cyl(x,d,H*.5,.343,H+.11,WHITE,WALL,16,True)
        m.cyl(x,d,.138,.377,.281,'9d9c96',ALU)
    for s in (-1,1):
        for j in range(2):
            x=s*(16.85+15.*j)
            low,hi=(10.,48.) if j else (5.,54.)
            for k in range(3):
                u=x+s*(2.44*k)
                m.b(u,(low+hi)/2,H-.162,.091,hi-low,.089,WHITE,LAMP)
    for iz in range(-9,10):
        z=2.93*iz+D
        for ix in range(-14,15):
            x=ix*2.939
            if (x/(W-1))**2+((z-D)/(B-1))**2>1 or hypot(x,z-D)<12.69:continue
            if x>14.62 and level==0 and abs(z-D)<11.:continue
            if abs(x)>20 and iz%2:continue
            m.cyl(x,z,H-.119,.129,.088,'92a3a7',ALU,10)
            m.cyl(x,z,H-.173,.106,.039,'effaff',LAMP,10)
    m.shot('doorway'+str(level+2),(.61,1.152,1.624),(.0,D,4.771 if level==0 else 2.42),65.)

def stanchions(m,pts,col='294888',soft=False):
    for k,(x,d) in enumerate(pts):
        if k==0 or k<len(pts)-1 or pts[k]!=pts[0]:
            m.cyl(x,d,.046,.169,.074,STEEL,ALU)
            m.cyl(x,d,.48,.033,.901,SILVER,ALU,9)
            m.cyl(x,d,.913,.062,.087,BRASS,ALU,9)
        if k:
            p,q=pts[k-1],pts[k]
            if soft:
                for j in range(5):
                    def c(t):
                        return ((1-t)*p[0]+t*q[0],(1-t)*p[1]+t*q[1],.88-.176*sin(t*pi))
                    m.pipe(c(j*.2),c((j+1)*.2),.019,col,TEXTILE,5)
            else:
                m.pipe((*p,.88),(*q,.88),.026,col,TEXTILE,6)
            m.block((p[0]+x)/2,(p[1]+d)/2,.424,hypot(x-p[0],d-p[1]),.071,.849,atan2(d-p[1],x-p[0]))

def exhibit(m):
    # The reference shows a historical exhibition. Keep it a removable
    # component, with non-branded livery and a descriptive interaction.
    with m.frame(0,D):
        with m.group('exhibition'):
            m.cyl(0,0,.107,1.047,.216,'e6e5df',STONE,32)
            m.cyl(0,0,.264,.683,.118,GREEN,ALU,24)
            m.cyl(0,0,3.,.24,5.483,'eeeff0',ALU,32,r2=.211)
            for i in range(4):
                a=tau*(i+.5)/4
                with m.frame(.363*cos(a),.363*sin(a),0.,a):
                    m.cyl(0,0,.32,.128,.222,'394848',ALU,12,r2=.083)
                    m.cyl(0,0,1.369,.122,1.912,'f1f0ec',ALU,12)
                    m.cyl(0,0,2.422,.124,.221,'f3f1e8',ALU,12,r2=.031)
                    for y in [.515,2.11]:m.cyl(0,0,y,.124,.067,'abb7bd',ALU,12)
                    m.tri((.103,0,.431),(.384,0,.431),(.104,0,1.12),WHITE)
                    m.b(0,.0,.378,.655,.047,.082,'69807c',ALU)
            for y in [.67,1.95,2.61,3.43,4.85,5.25]:
                m.cyl(0,0,y,.242 if y<3.5 else .224,.054,'aeb7bc',ALU,24)
            m.cyl(0,0,5.69,.27,.786,WHITE,ALU,24)
            m.cyl(0,0,6.283,.271,.423,PEARL,ALU,24,r2=.052)
            m.cyl(0,0,6.613,.024,.288,STEEL,ALU,8)
            for j in range(4):
                with m.frame(a=pi*j*.5):
                    m.b(0,-.227,4.475,.187,.016,.129,'b52c34',LINEN)
                    m.label(0,-.247,3.707,'航\n天',.116,'3b4d6d',dist=13.)
            pts=[(2.075*cos(i*tau/12),2.075*sin(i*tau/12))for i in range(12)]
            stanchions(m,pts+[pts[0]],'8b2939',True)
            m.block(0,0,1.86,2.384,2.39,3.81)
            m.target('exhibit',0,-2.289,1.116,'exhibit','中庭展陈',data={'line':'火箭模型依据开馆时期影像复原，展陈可能已调整。'})
            for j in [-1,1]:
                pot(m,j*4.021,-8.106,1.387)
                pot(m,j*6.046,-6.493,1.061)
            m.shot('rocket',(-5.5,-7.518,1.637),(.121,.6,3.575),65)
            m.shot('atrium',(.0,-12.417,1.762),(.0,1.78,6.933),72)
            m.shot('roof',(.632,-4.21,1.662),(.239,0.,19.69),77)

def service(m):
    # Shallow arc subdivided into stations. Visitor faces the desk along +d.
    with m.frame(10.9,9.231,0.,-.94):
        m.zone('desk','D1 总服务台',-6.1,-4.41,6.1,3.571,'lobby')
        m.b(0,3.723,2.068,8.84,.314,4.162,'f0eeec',WALL,hit=True)
        m.b(0,3.25,.471,8.73,.751,.942,'e1e0de',LINEN,hit=True)
        for j in [-1,1]:
            window(m,j*5.743,3.541,2.561,.126,3.989,heat=False)
            pot(m,3.34*j,.161,.561)
        m.sign(0,3.491,2.498,'总 服 务 台     /     D 1',4.165,.54,NAVY,size=.254)
        for i in range(-11,12):
            a=i*.042
            with m.frame(12.13*sin(a),12.13*(1-cos(a)),0.,a):
                m.b(0,0,.51,.547,1.,1.016,'e6e4de',STONE,hit=True)
                m.b(0,0,.968,.551,1.129,.129,'fffef8',STONE)
                m.b(0,-.495,.102,.551,.052,.114,'a4a8a3',ALU)
                if i%7==0:
                    display(m,0,.024,1.043,.604,'263f52',pi)
                    m.cyl(0,-1.182,.064,.222,.069,STEEL,ALU)
                    m.cyl(0,-1.182,.332,.043,.57,SILVER,ALU)
                    m.cyl(0,-1.182,.64,.21,.083,'25313b',LINEN,16)
                    m.block(0,-1.182,.346,.421,.437,.705)
        for u in [-4.79,-1.936,1.936,4.79]:stanchions(m,[(u,-.817),(u,-3.5)])
        m.target('service',0,-.649,1.15,'service','总服务台',reach=2.987,data={'line':'二层有报告厅与工具书区。沿中庭玻璃楼梯上三层可借阅自然科学图书。'})
        m.shot('service',(.226,-5.89,1.538),(0,.0,1.403),58)
    # A bank of catalogue PCs along the north (left) wall.
    with m.frame(-20.88,27.756,0,pi*.5):
        m.wall((-8.,.59),(8.,.59),F-.224)
        m.b(0,0,.74,11.84,.736,.059,TRIM,ALU)
        m.block(0,0,.393,11.89,.74,.817)
        for i in range(10):
            u=(i-4.5)*1.17
            m.b(u-.556,0,.364,.056,.635,.729,SILVER,ALU)
            m.b(u-.39,.016,.354,.218,.49,.497,INK,ALU)
            m.b(u-.39,.01,.087,.297,.526,.082,IVORY,ALU)
            m.b(u-.39,-.237,.396,.131,.021,.109,GREY,ALU)
            display(m,u+.076,.084,.788,.61,'233d49')
        m.sign(0,.462,2.176,'书 目 查 询    /    OPAC',3.675,.569,NAVY,size=.241)
        m.target('all-books',-.249,-.486,1.17,'catalog','书目检索终端',data={'line':'自然科学图书在三层。外文书在 C1，教师文库在 C2。'})
        m.shot('pc',(-5.053,-2.843,1.5),(.553,.2,1.217),64)

def shaft(m):
    with m.frame(10.935,D):
        m.block(0,0,9.891,3.201,3.682,19.812)
        for side in range(4):
            with m.frame(a=pi*.5*side):
                for j in [-1,1]:
                    m.b(1.701*j,-1.693,9.867,.204,.202,19.723,'b8c6c8',ALU)
                    m.b(1.111*j,-1.593,9.81,.111,.108,19.689,'617783',ALU)
                    m.b(.43*j,-1.593,9.81,.072,.089,19.694,'273f4a',ALU)
                m.b(0,-1.423,9.846,3.2,.121,19.691,'476270',ALU)
                for k in range(8):
                    m.b(0,-1.741,k*F*.5+.098,3.32,.123,.128,SILVER,ALU)
                    m.b(0,-1.714,k*F*.5+1.287,.085,.143,2.42,'d6dfe1',ALU)
                    m.b(0,-1.636,k*F*.5+1.287,3.295,.047,2.37,'95cad7',GLASS)
                    if k in (0,3,6):
                        m.b(0,-1.516,k*F*.5+1.29,2.661,.171,2.421,'729599',ALU)
                        for s in [-1,1]:
                            m.b(s*.59,-1.605,k*F*.5+1.29,1.157,.057,2.246,'4f707b',ALU)
        rail(m,(-1.951,-1.967),(-1.951,1.967),0.,glass=True)
        for s in (-1.,1.):
            rail(m,(-1.951,1.967*s),(.94,1.967*s),.0,glass=True)
            bench(m,5.386,5.82*s,4.53,pi*.5,'555e62')

def roof(m):
    high=4*F
    m.slab(ring(19.859).difference(ring(10.284)),high,IVORY,WALL,False)
    def v(a,r,drop=0.):
        return r*cos(a),D+r*sin(a),high+.247+.686*(1.-(r/10.284)**2)-drop
    for i in range(72):
        a=i*tau/72;b=(i+1)*tau/72
        for j in range(7):
            inner=10.284*j/7.;outer=10.284*(j+1)/7.
            m.quad(v(a,inner),v(a,outer),v(b,outer),v(b,inner),'ffffff',SKY)
            if not i%3:
                m.pipe(v(a,inner,.16),v(a,outer,.16),.111 if not i%6 else .076,'c6cdd0',ALU,6)
            if j>0 and i%3:
                m.pipe(v(a,inner,.042),v(a,outer,.042),.017,SILVER,ALU,4)
            m.pipe(v(a,outer,.079),v(b,outer,.079),.041,'b9c5c7',ALU,5)
        for r in (1.2,4.3,10.29):
            m.pipe(v(a,r,.287),v(b,r,.287),.119 if r<7 else .201,'b8c4ca',ALU,6)
            if r<7 and i%3==0:m.pipe(v(a,r,.293),v(a,r+.14,.085),.053,SILVER,ALU)
    m.cyl(0,D,high+.587,.498,.343,'bccaca',ALU,24)
    m.cyl(0,D,high+.414,.414,.092,WHITE,LAMP,24)

def stairway(m):
    # Long straight runs, a central pause under the two upper returns.
    x=-13.637;w=3.323
    start=D-7.13;run=5.64
    for deck in range(3):
        is_real=deck==0
        y=deck*F
        direction=1
        a=0. if direction>0 else pi
        with m.frame(x,D-7.13*direction,y,a):
            if is_real:m.zone('atrium-stair','中庭楼梯',-w/2,.0,w/2,14.26,'stair')
            for i in range(2):
                u=i*(run+2.98)
                low=i*F*.5
                for j in range(16):
                    z=u+run*(j+.5)/16
                    ht=low+(j+.5)*F/32
                    m.b(0,z,ht-.161,w,run/16+.002,.327,'e9e8e3',STONE)
                    m.b(0,z-run/32+.019,ht+.0051,w-.041,.033,.012,'9b9b98',ALU)
                if is_real:m.pad(0,u+run*.5,low+F*.25,w,run+.01,F*.5/run)
                for s in [-1,1]:
                    edge=s*w*.498
                    m.quad((edge,u,low-.443),(edge,u+run,low+F*.5-.443),
                        (edge,u+run,low+F*.5+.021),(edge,u,low+.021),WHITE,STONE)
                    rail(m,(edge,u),(edge,u+run),low,low+F*.5,STEEL,True,is_real)
                for ht in (.441,):
                    m.quad((-w*.5,u,low-ht),(-w*.5,u+run,low+F*.5-ht),(w*.5,u+run,low+F*.5-ht),
                           (w*.5,u,low-ht),WHITE,STONE)
            m.floor(-w*.5,run,w*.5,run+2.98,F*.5,PEARL,STONE,.441,is_real)
            for s in [-1.,1.]:
                rail(m,(s*w*.5,run),(s*w*.5,run+2.98),F*.5,glass=True,block=is_real)
    # Occupied space under the first run. Keep the high landing open.
    for j in range(10):
        r=(j+.5)*.531+.424
        h=max(.063,(r-.288)/run*F*.5-.441)
        m.block(x,start+r,h*.5,w-.069,.535,h,shade=False)
    m.shot('staircase',(-4.416,35.674,1.593),(-13.47,28.35,5.067),63.)
    m.shot('landing',(-13.615,D,4.15),(.0,D,3.88),85.)

def tiers(m,outer,void):
    # Three open balcony bands over 2F. The two upper rings are scenery.
    for level in range(1,4):
        h=F*level
        is_walk=level==1
        if is_walk:m.level=1
        shell=outer if level<=2 else ring(18.872)
        m.slab(shell.difference(void),h,PEARL if is_walk else WHITE,POLISH,is_walk)
        m.slab(shell.difference(void),h-.264,NAVAL,BAFFLE,False)
        for p,q in edges(void.exterior):
            x,d=center((p,q))
            st_side=x< -11.96 and D-7.14<=d<=D+7.14
            gap=st_side and abs(d-(D+7.13))<.035
            l=hypot(q[0]-p[0],q[1]-p[1]);a=atan2(q[1]-p[1],q[0]-p[0])
            if l<.001:continue
            if gap:
                rail(m,(-11.976,d),(max(q[0],p[0]),d),h,glass=True,block=is_walk)
                continue
            m.b(x,d,h-.274,l+.025,.214,.623,'f4f4f0',WALL,a)
            rail(m,p,q,h,glass=True,block=is_walk)
            if is_walk and abs(x)<8.7 and not st_side and l>.73 and abs(x)>1.37 and d>D:
                with m.frame(x,d,h-.69,atan2(-x,d-D)):
                    m.b(0,0,-.865,.947,.058,1.674,'e8d9b5',LINEN)
                    m.b(0,-.045,-.887,.825,.024,1.514,'fff9e9',LINEN)
                    for j,t in enumerate('山海书香'):
                        m.label(.047,-.065,-.371-j*.302,t,.209,'715138',dist=19.)
        for i in range(48):
            if is_walk and i in [22,23,24,25,26,47,0,1]:continue
            a=tau*i/48
            x=13.877*cos(a);d=D+13.877*sin(a)
            if i in (5,13,19,29,35,43):
                m.cyl(x,d,h-F*.5,.287,F,'ebedeb',WALL,16,hit=level<3)
            if not is_walk:
                u=17.93*cos(a);v=D+17.93*sin(a)
                with m.frame(u,v,h,a+pi*.5):
                    m.b(0,0,F*.5,2.423,.34,F+.145,'e7e5df',WALL)
                    m.b(0,.181,1.41,1.992,.137,2.821,'72898f' if i%4 else 'bba98e',ALU)
                    m.b(0,.241,1.43,.077,.031,2.876,IVORY,ALU)
                    for k in [-1,1]:
                        m.b(.461*k,.275,1.44,.872,.036,2.629,'547080' if i%4 else '8a7f70',ALU)
        if level==2:
            # Book spines seen behind the higher balustrade. No reachable
            # rooms or walk surfaces are advertised above the reading floor.
            for i in range(56):
                if i%7 in (0,6) or i in (27,28,29):continue
                a=i*tau/56.
                with m.frame(15.788*cos(a),D+15.788*sin(a),h,a-pi/2):
                    m.b(0,0,1.23,1.728,.421,2.452,'d9d6c8',WALL)
                    for j in range(6):
                        for k in range(9):
                            c=('c8b798','695351','8a9184','758589','d1d1be','9a887e','777b62')[(i*37+j*3+k*25)%7]
                            m.b((k-4)*.182,-.217,.273+.396*j,.181,.051,.311-.019*(k%2),c,LINEN)
        if level>1:
            for i in range(40):
                x=15.504*cos(i*tau/40);d=D+15.504*sin(i*tau/40)
                m.cyl(x,d,h-.464,.13,.052,LIT,LAMP,8)

def conference(m):
    # Seating total from the library. Aisle and window side from rear photo.
    W,L=14.9,21.49
    with m.frame(26.626,D-L/2):
        m.zone('auditorium','C 区报告厅',-W/2,0,W/2,L)
        m.wall((-W/2,0),(W/2,0),F-.352,'b1774d')
        m.wall((-W/2,L),(W/2,L),F-.352,'b1774d')
        m.wall((-W/2,0),(-W/2,L),F-.352,'b1774d',[(2.024,1.95,2.309)])
        m.door('audience',-W/2,2.024,'报告厅',1.95,2.309,-pi/2)
        m.wall((W/2,0),(W/2,L),F-.352,'b1774d')
        for s in (-1.,1.):
            for j in range(10):
                if s<0 and j<2:continue
                with m.frame(s*(W/2-.135),(j+.5)*L/10,0,-s*pi/2):
                    m.b(0,0,2.261,L/10-.024,.149,4.492,'b27441',WOOD)
                    for h in [.817,2.694,4.11]:m.b(0,-.09,h,L/10,.021,.016,'634d3e',ALU)
                    if s>0 and j in (2,4,6,8):window(m,0,-.126,1.828,1.192,2.946,heat=False)
        m.b(0,L*.5,F-.486,W,L,.12,'ddd1c0',CEIL)
        for j in range(9):
            u=(j+.5)*L/9
            m.b(0,u,F-.762,W,.288,.577,'663f2e',WOOD)
            for s in (-1.,1.):panel(m,s*3.06,u+.864,F-.573,.5,3.77)
        m.b(0,L-.18,2.42,5.73,.122,2.595,DARK,ALU)
        m.b(0,L-.256,2.42,5.514,.058,2.403,'abe1ee',DIFFUSE)
        m.label(0,L-.316,2.553,'山 海 讲 堂',.401,'234a53')
        m.b(0,L-.306,1.551,5.497,.044,.111,'276781',ALU)
        m.b(0,L-1.677,.105,11.659,3.21,.214,'ac713c',WOOD)
        m.b(0,L-3.358,.065,11.851,.239,.126,'97724f',WOOD)
        m.pad(0,L-1.67,.213,11.654,3.21)
        m.pad(0,L-3.358,.112,11.847,.251)
        m.b(3.692,L-1.788,.781,1.435,.776,1.094,'794339',WOOD,hit=True)
        m.b(3.692,L-1.788,1.343,1.512,.845,.091,'673e34',WOOD)
        m.target('hall.screen',3.681,L-2.195,1.392,'lecture','报告厅放映台',
                data=dict(screen=m.pos(0,L-.352,2.42),width=5.553,height=2.441))
        for k in range(12):
            d=3.813+1.043*k
            for s in [-1.,1.]:
                m.block(s*3.529,d,.492,5.028,.713,1.003)
                for j in range(7):seat(m,(1.395+j*.715)*s,d,0,'473444',1,False)
        m.sections[-1]['seats']=168
        m.shot('report',(.146,.761,1.613),(.1,L,1.863),63)

def unit(m,var):
    # A module is a double sided bay. Colour, height, book block and
    # library labels vary; recessed shelves catch strips of shadow.
    import random
    rnd=random.Random(72+var)
    w=1.027
    m.b(0,0,1.185,.997,.055,2.276,'707877',ALU)
    for s in [-1,1]:
        m.b(s*.499,0,1.176,.037,.614,2.318,'d3d5cd',ALU)
        for j in range(7):
            m.b(s*.498,0,.128+.355*j,.059,.631,.038,'969e9d',ALU)
    for j in range(7):
        m.b(0,0,.128+.355*j,w,.635,.045,'d2d7cf',ALU)
    palette=('d1c497','d9ddd1','c5c1a8','7b8e7a','dbd0c5','c09b7b','d7d6d0','9b6445',
         '974d52','a7957b','c2ac74','889f9a','527192','cfc2b8','4d797b','e0e5d6','405460','658dbc')
    for sign in [-1,1]:
        with m.frame(a=pi if sign<0 else 0.):
            for shelf in range(6):
                x=-.471;y=.155+shelf*.355
                run=rnd.uniform(.34,.495)
                while x<run-.033:
                    width=rnd.uniform(.036,.093)
                    if x+width>.476:break
                    d=rnd.uniform(-.298,-.224)
                    h=rnd.uniform(.228,.323)
                    c=rnd.choice(palette)
                    # Three visible faces. Adjacent volumes share the core.
                    m.quad((x,d,y),(x+width-.003,d,y),(x+width-.003,d,y+h),(x,d,y+h),c,LINEN)
                    m.quad((x,d,y+h),(x+width,d,y+h),(x+width,-.041,y+h),(x,-.041,y+h),'e0d4bd',LINEN)
                    m.quad((x,d,y),(x,d,y+h),(x,-.055,y+h),(x,-.055,y),c,LINEN)
                    m.quad((x+width,d,y),(x+width,d,y+h),(x+width,-.055,y+h),(x+width,-.055,y),c,LINEN)
                    m.quad((x+.002,d-.001,y+.032),(x+width-.004,d-.001,y+.032),
                           (x+width-.004,d-.001,y+.068),(x+.002,d-.001,y+.068),'f7f2e8',LINEN)
                    if rnd.random()<.68:
                        m.quad((x+.012,d-.002,y+.113),(x+width-.014,d-.002,y+.113),
                            (x+width-.014,d-.002,y+h-.054),(x+.012,d-.002,y+h-.054),'e2ddc2' if c[0]<'a' else '746b64',LINEN)
                    x+=width
def bank(m,x,d,n,l,key,book,tag):
    # End faces on the cross aisle. Keep a clear 1.48+ m between rows.
    for j in range(n):
        u=x+j*2.43
        for k in range(l):
            v=(j*13+k*7)%5
            m.instance('bookcase'+str(v),lambda b:unit(b,v),u,d+(k+.5)*1.03,a=pi/2)
        m.block(u,d+l*.515,1.178,.66,l*1.036,2.367)
        m.b(u,d-.017,1.171,.586,.039,2.247,'bbc3c2',ALU)
        m.b(u,d-.056,1.853,.493,.045,.491,'f3f0e6',LINEN)
        m.b(u,d-.069,2.126,.517,.043,.159,TEAL,ALU)
        m.label(u,d-.095,1.903,tag+'\n%02d'%(j+1),.094,NAVY,dist=9)
        m.label(u,d-.102,2.133,'书 架',.065,WHITE,dist=9)
        m.b(u,d-0.044,.156,.574,.087,.118,STEEL,ALU)
    m.target(key,x-.301,d-.29,1.364,'book',tag+' 书架',data=dict(book=book))
    m.zone('zone-'+key,tag+' 书区',x-1.056,d-1.993,x+(n-1)*2.43+1.108,d+1.03*l+.59,'stack')
    m.shot(key,(x+1.195,d-2.371,1.652),(x+1.15,d+1.03*l,1.48),69)
def station(m,x,d):
    with m.frame(x,d):
        m.b(0,0,1.021,.731,.606,2.04,IVORY,ALU,hit=True)
        m.b(0,-.331,1.553,.591,.067,.493,INK,ALU)
        m.b(0,-.373,1.551,.511,.034,.4,'84b8bf',DIFFUSE)
        m.b(0,-.463,1.191,.756,.457,.083,STEEL,ALU)
        m.b(0,-.352,.953,.44,.153,.201,DARK,ALU)
        m.b(.919,0,.591,.977,.69,.925,'b9beb6',ALU,hit=True)
        m.b(.919,0,1.093,1.016,.742,.112,IVORY,ALU)
        m.label(.921,-.369,.586,'移动还书箱',.117,NAVY)
        m.label(0,-.332,1.942,'自助借还',.096,NAVY)
        for s in (-1,1):m.cyl(.921+s*.348,-.282,.094,.077,.165,INK,ALU)
        m.target('machine',.0,-.74,1.352,'return','自助借还机')
def studygroup(m,x,d,a,blue=False):
    with m.frame(x,d,0,a):
        width=2.187 if blue else 2.754
        m.instance('library-desks-'+str(blue),lambda b:table(b,width,1.18,'e2e6e5' if blue else 'd8ad74','47545b',.746),0,0)
        m.block(0,0,.472,width,2.063,1.052)
        if not blue:
            for s in [-1,1]:
                m.b((width*.5-.053)*s,0,1.056,.043,.064,.67,INK,ALU)
                m.b(.919*s,.0,.798,.142,.195,.125,'ad8356',WOOD)
                m.b(.919*s,-.098,.803,.073,.014,.059,INK,ALU)
            m.b(.0,0,.938,width-.162,.038,.329,'dde0ce',LINEN)
            m.b(0,0,1.419,width,.079,.083,INK,ALU)
            m.b(0,0,1.372,width-.092,.064,.031,WHITE,LAMP)
        for s in [-1,1]:
            for k in range(2 if blue else 3):
                x=(k-(.5 if blue else 1.))*(.886 if not blue else 1.05)
                seat(m,x,s*.837,pi if s>0 else 0,'286ea3' if blue else '593338',0,False)
        m.b(-.508,-.32,.765,.256,.32,.037,'406571',LINEN,.15)
def books(m):
    if m.level==0:
        bank(m,-36.02,20.551,6,7,'B2','《中国大百科全书》','工具书')
        bank(m,-36.02,31.279,6,7,'D2','《古代建筑史》','中华文化')
        for j in range(4):
            for s in [-1.,1.]:studygroup(m,-7.61+j*4.545,48.744+s*2.03,0,True)
        m.target('browse',1.37,45.438,1.05,'read','阅览桌')
    else:
        bank(m,-36.364,18.265,8,9,'S1','《自然科学概论》','自然科学')
        bank(m,-36.364,32.56,8,8,'S2','《天体物理导论》','物理')
        bank(m,18.786,18.326,7,8,'C1','《The Solar System》','外文')
        bank(m,18.786,32.8,7,8,'C2','《教师文集》','教师文库')
        station(m,-18.891,30.939)
        for s in [-1,1]:
            for j in range(5):
                d=21.86+j*3.96
                studygroup(m,s*39.536,d,0,s>0)
        for j in range(9):
            x=(j-4)*4.527
            for d in (8.221,48.16,52.375):
                if d>52. and abs(x)>14.58:continue
                studygroup(m,x,d,0,d==48.16)
        for j in range(5):
            for s in [-1.,1.]:
                studygroup(m,s*(9.07+(j-2)*3.07),4.096,pi*.5)
        m.zone('study','临窗阅览',-21.17,46.143,21.17,54.678,'study')
        for k,u,v in [('desks',-9.1,46.81),('read-west',-39.534,20.491),('read-east',39.534,20.481)]:
            m.target(k,u,v,1.076,'read','阅览桌')
        m.shot('desk-lights',(-20.177,50.197,1.683),(-4.29,51.565,1.083),63)
        m.shot('blue-tables',(37.361,17.21,1.655),(38.676,36.64,1.314),69)

def library():
    m=Model('lib','图书馆',[('2F',0.),('3F',F)],1.587,2.474)
    outer=envelope()
    void=ring(R).union(rect(-15.313,D-7.13,-8.88,D+7.13))
    m.slab(outer,.0,'c3c6cc',POLISH)
    facade(m,outer,0)
    exhibit(m)
    service(m)
    shaft(m)
    conference(m)
    books(m)
    stairway(m)
    tiers(m,outer,void)
    m.level=1
    with m.frame(y=F):
        facade(m,outer,1)
        books(m)
        m.shot('balcony',(-11.095,39.137,1.635),(.71,D,-1.268),78)
    roof(m)
    return m
