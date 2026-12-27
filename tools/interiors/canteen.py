"""Xuezi 1F. Main hall anchored to the central entrance across Dorm 9.
The wooden seating bay, counters, sample food and relative spans are estimates.
"""
from .fixtures import *
GOLD='f3bc30'
H=4.078
SIDE=-17.35
D=54.175
SAGE='336e66'
def dining_set(m):
    # Four moulded shells on paired common feet, not four school chairs.
    m.b(0,0,.755,1.413,.804,.071,'f3f2ed',LINEN)
    m.b(0,0,.693,1.274,.711,.083,'393936',ALU)
    for j in [-1.,1.]:
        m.b(j*.54,0,.183,.105,1.697,.118,INK,ALU)
        m.b(j*.54,0,.407,.107,.173,.546,INK,ALU)
        for s in [-1.,1.]:
            with m.frame(j*.352,s*.657,0,pi if s>0 else 0):
                m.b(j*s*(-.074),0,.226,.103,.124,.427,'363c3f',ALU)
                m.b(0,0,.404,.397,.251,.091,INK,ALU)
                profile=[(.226,.451),(.19,.473),(-.131,.441),(-.186,.474),(-.232,.54),(-.237,.658),(-.27,.855),(-.251,.872)]
                for i in range(len(profile)-1):
                    a,b=profile[i:i+2]
                    for k in range(-2,2):
                        def v(n,pt):
                            return n*.117,pt[0]+(.052*(n/2)**2 if i>3 else .0),pt[1]+(.029*(n/2)**2 if i<=3 else .0)
                        m.quad(v(k,a),v(k+1,a),v(k+1,b),v(k,b),GOLD,LINEN)
                    for side in [-2,2]:
                        p,q=v(side,a),v(side,b)
                        m.pipe(p,q,.016,'deb231',LINEN,4)
                m.pipe((-.228,-.207,.871),(.228,-.207,.871),.016,'ffdb67',LINEN,6)
def tray(m,key,x,d,a=0):
    with m.frame(x,d,.799,a),m.group('fx.'+key):
        m.b(0,0,.021,.491,.304,.041,'8d999b',ALU)
        for x0,d0,w,l,c in [(-.121,0,.201,.237,'fffae8'),(.112,.069,.185,.103,'9b5934'),(.112,-.07,.182,.102,'598035')]:
            m.b(x0,d0,.049,w,l,.024,'abb6b9',ALU)
            for k in range(6):
                m.cyl(x0+w*.264*cos(k*2.4),d0+l*.231*sin(k*2.4),.077,.047,.051,c,LINEN,6,r2=.033)
        for j in range(2):m.b(.296+.025*j,.0,.015,.013,.304,.013,WALNUT,WOOD,.041)
def places(m):
    for row in range(12):
        d=9.242+row*3.49
        for j,u in enumerate((-14.47,-12.566,-10.672,-7.023,-5.127,-3.231)):
            m.instance('yellow.seats',dining_set,u,d)
            m.block(u,d,.406,1.428,1.889,.813)
            key='seat.%02d.%d'%(row,j+1)
            m.target(key,u,d-.581,1.01,'dine','用餐位',reach=1.889)
            if row%3==0 and j%2==0:
                m.b(u-.518,d,.877,.146,.171,.178,'bc8056',WOOD)
                m.b(u-.518,d,.982,.087,.086,.108,WHITE,LINEN)
            tray(m,key,u+.086,d-.124)
    m.shot('seats',(-8.487,6.382,1.542),(-.624,27.611,1.614),66)
    m.shot('near-tables',(-7.982,12.982,1.549),(.216,20.191,1.492),61)
    m.shot('tables',(-1.494,29.07,1.456),(-11.425,23.418,1.093),64)
    m.zone('dining','一层正厅',-17.27,5.97,-1.1,51.517,'lobby')
def stalls(m):
    menus=['家常套餐','盖饭','面食','米线','小炒','水饺','汤粥','馄饨','早餐','主食']
    with m.frame(3.487,29.208,0,-pi/2):
        m.wall((-22.25,3.396),(22.25,3.396),H)
        m.b(.0,2.683,.467,44.421,1.142,.936,'bbbcbd',ALU)
        m.b(.0,2.686,.969,44.431,1.176,.084,SILVER,ALU)
        for i,label in enumerate(menus):
            with m.frame((4.5-i)*4.447):
                m.b(0,0,.473,4.446,1.232,.936,'b1b6b7',ALU,hit=True)
                m.b(0,-.614,.54,4.428,.034,.666,'d2d8d8',ALU)
                m.b(0,-.647,.122,4.448,.048,.207,'6a6f71',ALU)
                m.b(0,-.034,.973,4.445,1.363,.089,SILVER,ALU)
                m.b(0,-.119,.998,4.43,1.23,.047,'b8c1c5',ALU)
                m.b(0,.279,2.221,4.329,.061,1.516,'adc5c4',GLASS)
                m.b(0,.227,1.475,4.433,.068,.083,STEEL,ALU)
                m.b(0,.163,3.464,4.433,.422,1.213,'949ea2',ALU)
                m.b(0,-.136,3.143,4.421,.377,.618,'715c51' if i%2==0 else '7a6851',WOOD)
                for s in [-1.,1.]:
                    m.b(s*2.17,.26,1.97,.087,.14,2.13,SILVER,ALU)
                    m.b(s*1.856,-.113,2.096,.033,.063,2.106,SILVER,ALU)
                    m.b(s*1.856,-.353,1.541,.306,.167,.375,INK,ALU)
                    m.b(s*1.856,-.444,1.542,.256,.038,.207,'43858d',DIFFUSE)
                    m.b(s*1.856,-.462,1.461,.156,.025,.029,'87c4a1',LAMP)
                for j in range(5):
                    x=(j-2)*.656
                    m.b(x,-.162,1.025,.61,.753,.025,'667577',ALU)
                    m.b(x,-.163,1.033,.553,.707,.044,'cad0cb',ALU)
                    m.b(x,-.112,1.072,.143,.139,.049,'7e898c',ALU)
                    m.b(x,-.111,1.111,.119,.047,.018,'b4b9bc',ALU)
                    if j%2==0:
                        for k in range(4):m.cyl(x,2.491,1.042+.036*k,.187,.039,IVORY,LINEN)
                # The open slot under the glass, trays, stacked dishes,
                # working surface, payment pads and the kitchen behind it.
                m.b(0,3.231,2.179,4.431,.118,2.276,'dce0db',BATH)
                m.b(0,2.708,2.949,3.928,.932,.147,'a9b5b4',ALU)
                m.b(0,3.146,2.241,3.951,.126,.814,'637377',ALU)
                for j in range(22):
                    m.b((j-10.5)*.169,3.067,2.244,.063,.04,.711,'a6b3b3',ALU)
                m.b(0,2.226,2.899,3.959,.143,.326,'818b8d',ALU)
                for s in [-1,1]:
                    m.b(s*1.514,2.088,1.777,.674,.556,1.41,'839594',ALU)
                    m.b(s*1.514,1.789,1.684,.579,.05,.812,'354c55',ALU)
                    m.b(s*1.514,1.713,2.142,.483,.053,.045,SILVER,ALU)
                    m.b(s*1.514,1.734,2.318,.293,.04,.097,'527b73',DIFFUSE)
                    m.cyl(.586*s,2.259,1.157,.36,.336,'79898a',ALU,16)
                    m.cyl(.586*s,2.259,1.344,.359,.071,'bac5c2',ALU,16,r2=.281)
                    m.b(.586*s,2.259,1.417,.201,.082,.071,'303e41',ALU)
                    for k in range(4):m.b(1.32*s,-.649,.294+k*.114,.815,.048,.028,'7e8d8d',ALU)
                if i%2:
                    m.b(.0,.23,2.236,1.827,.053,.57,'f3ede1',LINEN)
                    m.label(0,.181,2.28,label,.179,NAVY,dist=8)
                    m.b(.0,.147,2.073,1.317,.038,.025,'8c4d34',LINEN)
                m.sign(0,-.377,3.154,'%02d   /   '%(i+1)+label,2.716,.495,SAGE if i%2 else '8d4c37',size=.21)
                m.b(0,.301,2.769,4.403,.455,.047,'909ca2',ALU)
                m.b(0,.21,2.716,3.913,.171,.033,LIT,LAMP)
                m.target('window.'+str(i+1),.0,-.779,1.301,'meal',str(i+1)+' 号窗口',data={'menu':label})
        m.shot('queue',(20.,-2.644,1.613),(-3.,-1.209,1.455),62)
        m.shot('counter',(-12.3,-3.154,1.582),(-10.545,.22,1.737),68)
    m.zone('windows','供餐窗口',-1.02,6.97,3.44,51.201,'hall')
def overhead(m):
    for ix in range(4):
        x=.036-ix*6.467
        if ix==3:continue
        m.b(x,D/2,H-.163,.853,D,.327,IVORY,WALL)
        for j in range(7):
            d=7.497+j*6.98
            m.b(x,d,H*.5,.712,.769,H,'d7d3cb',BATH,hit=True)
            m.b(x,d,.221,.794,.833,.441,'895951',STONE)
            m.b(x,d,H-.52,.831,.906,.238,'beb9ac',STONE)
            m.b(x,d,H-.22,.944,1.021,.444,'e3dfd7',WALL)
            if ix==0:
                m.sign(x+.397,d,2.218,'排 队 取 餐',.722,.484,BLUE,pi/2,.096)
                m.b(x,d-.411,1.955,.523,.046,.764,'758e92',ALU)
                for k in range(4):m.b(x,d-.442,1.721+k*.089,.38,.016,.032,'cededf',LINEN)
    for j in range(8):
        d=.517+j*6.98
        m.b(-6.78,d,H-.202,21.04,.614,.411,IVORY)
        for side in (-1.,1.):
            for k in range(3):
                x=-3.221-6.459*k
                panel(m,x,d+.036+side*1.87,H,1.241,.507,pi/2)
                m.cyl(x+1.94,d+.05+side*2.491,H-.056,.111,.116,LIT,LAMP,9)
        panel(m,2.172,d+3.39,H,2.113,.46)
        if j<7:
            m.b(-6.539,d+3.416,H-.134,21.15,.337,.303,'e4e1d8')
            for k in range(3):
                m.b(-2.718-k*6.456,d+3.416,H-.302,1.711,.144,.051,WHITE,LAMP)
    for j in range(7):
        d=7.497+j*6.98
        for ix in range(3):m.b(.036-ix*6.467,d,.005,1.517,1.514,.01,'966f5c',STONE)
def booths(m):
    # The windowed side room is based on a separately photographed fit-out.
    # Keep it independent so its floor assignment can be revised.
    m.wall((SIDE,7.41),(SIDE,D),H,'d7dad3',[(4.871,2.23,2.362),(41.82,2.23,2.362)])
    for i,d in enumerate([12.281,49.23]):
        m.door('side'+str(i),SIDE,d,'侧厅',2.23,2.362,pi/2,'glass')
    for s in (-1.,1.):
        m.wall((-27.711,7.41 if s<0 else D),(SIDE,7.41 if s<0 else D),H,'43758a')
    m.wall((-27.708,7.41),(-27.708,D),H)
    daylight(m,(-27.594,(7.41+D)/2),D-7.48,12,.243,3.426,pi/2,False)
    m.floor(-27.71,7.41,SIDE,D,tone='c9bda6')
    m.ceiling(-27.71,7.41,SIDE,D,H,'ebe6da')
    m.zone('side','临窗侧厅',-27.52,7.526,-17.61,D,'room')
    for i in range(9):
        d=10.182+i*5.06
        with m.frame(-25.233,d,0,pi/2):
            for sign in [-1.,1.]:
                for j in range(7):
                    u=sign*1.637
                    v=(j-3)*.112
                    m.b(u,v,1.091,.071,.061,2.18,OAK,WOOD)
                    m.pipe((u,v,2.142),(0,v,2.967),.057,OAK,WOOD,5)
                m.block(sign*1.639,0,1.064,.113,.8,2.126)
                m.b(sign*1.291,.0,.277,.539,1.593,.548,OAK,WOOD,hit=True)
                m.b(sign*1.305,.0,.572,.544,1.611,.095,'a18668',LINEN)
            desk(m,.0,0,1.436,.84,PALE,metal=WALNUT)
            m.target('booth'+str(i),0,-.615,1.04,'dine','临窗座位')
            tray(m,'booth'+str(i),.0,-.178)
            m.pipe((0,0,2.302),(0,0,3.971),.019,INK,ALU)
            m.cyl(0,0,2.27,.192,.249,'f8deaa',LAMP,12,r2=.074)
        if i in (0,8):continue
        with m.frame(-19.36,d):
            desk(m,.0,0,1.398,.814,'dab987',metal=OAK)
            for sign in [-1.,1.]:
                for u in [-.36,.36]:seat(m,u,.728*sign,pi if sign>0 else 0,PALE)
            m.cyl(0,0,2.776,.172,.381,LIT,LAMP,12)
            for j in range(10):
                a=tau*j/10
                m.pipe((.232*cos(a),.232*sin(a),2.614),(.13*cos(a),.13*sin(a),2.992),.014,OAK,WOOD,5)
            m.pipe((0,0,3.),(0,0,4.093),.013,DARK,ALU)
    for i in range(6):
        x=-26.337+i*1.398
        m.b(x,52.491,.588,1.38,.814,1.172,'55936b',LINEN,hit=True)
        for s in [-1,1]:
            for t in (0.,.494):
                m.b(x+.336*s,52.083,.327+t,.603,.038,.414,'357553',LINEN)
        m.b(x,52.43,1.209,1.391,.992,.085,PALE,WOOD)
    m.shot('window',(-21.851,10.686,1.578),(-25.067,21.385,1.533),69)
def canteen():
    m=Model('food','学子餐厅',[('1F',.0)],2.015,2.431)
    m.floor(SIDE,0,6.947,D,tone='d2c5ac')
    m.ceiling(SIDE,0,6.947,D,H,'eeece8')
    m.rim(0,0,12.4,H)
    m.wall((SIDE,0),(-6.2,0),H)
    m.wall((6.2,0),(6.947,0),H)
    m.wall((6.947,0),(6.947,D),H)
    m.wall((SIDE,0),(SIDE,7.41),H)
    m.wall((SIDE,D),(6.947,D),H,openings=[(10.47,1.768,2.32)])
    m.door('closed',SIDE+10.47,D,'上层暂未开放',1.768,2.32,locked=True)
    for sign in [-1,1]:
        daylight(m,(sign*3.669,.143),5.048,4,.143,2.618,pi,False)
    daylight(m,(-11.961,.139),9.016,3,.739,2.277,pi,False)
    m.sign(-6.511,5.019,3.142,'一 层 正 厅    /    供 餐 窗 口   →',4.13,.422,'835239',size=.198)
    for x in [-8.287,-4.762]:m.b(x,5.028,3.705,.041,.04,.805,STEEL,ALU)
    for x in [-10.445,2.832]:
        m.b(x,1.631,.546,2.55,1.062,1.103,'7e9998',ALU,hit=True)
        m.b(x,1.644,1.126,2.658,1.128,.115,SILVER,ALU)
        m.b(x,1.127,1.576,2.454,.054,.826,'b9c6bd',ALU)
        m.sign(x,1.213,1.693,'餐 盘 回 收',1.733,.354,SAGE,pi,.167)
        for j in range(3):m.b(x+.776*(j-1),1.582,1.192,.641,.781,.042,'49585a',ALU)
        m.target('return'+str(int(x)),x,2.293,1.268,'return_tray','餐盘回收台',pi)
    places(m)
    stalls(m)
    overhead(m)
    booths(m)
    m.shot('entrance',(-.328,1.169,1.716),(-2.546,17.21,1.384),64)
    return m
