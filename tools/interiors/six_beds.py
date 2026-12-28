"""Six-person room as described on site. Common writing desk on the left,
two upper beds above it, two connected pairs of bunks on the right.
"""
from .belongings import *
from .model import SILVER, INK, WOOD, ALU

START=.533
LEN=4.164
PITCH=LEN/6
RAIL='d2d8d4'
OAK='c99a68'

def left_desk(m):
    # One continuous slab, six work positions, no wardrobe dividing the desk.
    m.b(-.058,0,.755,.749,LEN,.057,OAK,19)
    scars(m)
    m.b(.291,0,.699,.036,LEN,.068,'a67343',19)
    m.b(-.417,0,1.234,.042,LEN,.901,'ad7a51',WOOD)
    for i in range(7):
        u=(i-3)*PITCH
        m.b(-.05,u,.364,.72,.036,.721,OAK,WOOD)
        m.b(-.318,u,1.231,.235,.035,.886,'c0915f',WOOD)
    for h in [1.072,1.396,1.67]:m.b(-.308,0,h,.231,LEN,.031,OAK,WOOD)
    for i in range(6):
        v=(i-2.5)*PITCH
        for d in (-.156,.156):
            m.b(.188,v+d,.662,.222,.292,.107,'b98252',WOOD)
            m.b(.306,v+d,.666,.029,.129,.019,SILVER,ALU)
        with m.frame(-.31,v,0,pi/2):
            books(m,-.291,-.004,1.088,6+i%6,i,True)
            books(m,-.194,-.007,1.412,8-i%4,i+1,True)
        with m.frame(.051,v,.784,pi/2):
            desk_things(m,(1,0,3,2,1,0)[i])

def double_frame(m,side):
    # Continuous rail at the join, with a ladder at the foot of each bed.
    a=-side*.448
    for edge in (-1,1):
        for j in (-1,0,1):
            m.b(edge*.445,j*2.048,1.071,.047,.059,2.136,RAIL,ALU)
            m.b(edge*.445,j*2.048,.022,.057,.071,.045,INK,ALU)
    for j in (0,1):
        c=(j-.5)*2.048
        with m.frame(0,c):
            for h in ([1.744] if side<0 else [.416,1.744]):
                m.b(0,0,h,.943,2.039,.098,'bb9161',WOOD)
                m.b(a,0,h,.055,2.044,.117,RAIL,ALU)
                quilt(m,0,0,h+.049,j+(3 if h<1 else 0)+(1 if side<0 else 0))
            for y in [1.80,2.185]:
                m.pipe((a,-.988,y),(a,.471,y),.023,RAIL,ALU)
            for v in (-.973,-.62,-.271,.081,.454):
                m.b(a,v,1.994,.033,.037,.411,RAIL,ALU)
            ladder=.728 if side<0 else .514
            for v in (.539,.931):
                m.b(-side*ladder,v,.998,.049,.047,1.983,RAIL,ALU)
                m.b(-side*(ladder+.448)/2,v,1.756,ladder-.406,.045,.05,RAIL,ALU)
            for k in range(6):
                m.b(-side*ladder,.735,.185+k*.286,.094,.398,.034,STEEL,ALU)
            if side>0:
                m.b(0,-.98,.959,.862,.046,1.025,'c7a278',WOOD)
                m.b(0,.02,.197,.839,1.874,.295,'bca682',WOOD)
                m.b(a*.945,.053,.201,.065,.304,.032,DARK,ALU)
            m.b(0,-.986,2.164,.913,.054,.056,RAIL,ALU)
    if side>0:
        curtain(m,0,-1.967,.58,.815,1.092,'7a99aa')

def furnish(m,key,w):
    half=w*.5-.586
    mid=START+LEN*.5
    m.sections[-1].update(occupants=6,upper=4,lower=2,stools=6,worktop=LEN)
    for side in (-1,1):
        m.instance('six.frames.'+str(side),lambda b:double_frame(b,side),side*half,mid)
        m.block(side*half,mid,1.052,1.062,LEN,2.109)
        for z in [-.289,1.759]:
            m.block(side*(half-(.728 if side<0 else .514)),mid+z,1.,.137,.452,1.968)
    m.instance('six.worktop',left_desk,-half,mid)
    for i in range(6):
        # Tuck the seats under the edge, clear of both ladders and the aisle.
        x=-half+.416+.031*sin(i*3.62)
        d=START+(i+.5)*PITCH
        m.instance('six.stool',stool,x,d,0,.047*cos(i))
        m.block(x,d,.229,.356,.356,.454)
    return -half,START+PITCH*.5

def scars(m):
    # Bare wood and dark notches on the front edge of a continuous slab.
    for j in range(37):
        v=1.945*sin(314.31*j+.473)
        extent=.011+.025*(.5+.5*cos(j*5.77))
        tone='946236' if j%3 else 'c9975a'
        m.tri((.318,v-extent,.782),(.319,v,.731+.026*abs(sin(j))),(.318,v+extent,.777),tone,LINEN)
        m.tri((.318,v-extent,.784),(.297+.014*cos(j),v,.785),(.318,v+extent,.784),tone,LINEN)
    for j in range(6):
        v=PITCH*(j-2.5)
        m.b(-.37,v,1.574,.015,.286,.19,'b0a180',LINEN)
        m.b(-.358,v,1.577,.013,.253,.155,'dbcea4',LINEN)
        for line in range(3):m.b(-.349,v-.021,1.602-line*.024,.009,.137,.009,'826f56',LINEN)

def old_room(m,w,l,seed):
    # Radiator riser, reused notice sheets, sockets and patched plaster.
    x=-w*.5+.207
    for u in [x,x+.098]:
        m.cyl(u,l-.221,1.565,.034,3.129,'a99f7a',ALU,9)
        for h in (.212,.867,2.62,2.951):m.cyl(u,l-.221,h,.047,.059,'725340',ALU,8)
    m.b(x+.122,l-.216,.371,.313,.051,.064,STEEL,ALU)
    for s in [-1,1]:
        with m.frame(s*(w*.5-.101),l-.641,0,-s*pi/2):
            for j in range(3):
                u=.209*(j-1)
                m.b(u,-.012,1.571+.022*cos(j+seed),.154,.016,.234,['e3d6ad','bed0c6','dbc599'][j],LINEN)
                m.b(u,-.026,1.684+.022*cos(j+seed),.058,.009,.049,'b89b62',LINEN)
                for line in range(5):m.b(u,-.024,1.612-line*.022,.109,.005,.005,'666958',LINEN)
        m.b(s*(w*.5-.099),l*.5,2.77,.063,l-.131,.073,'b9af94',ALU)
        m.b(s*(w*.5-.114),l*.5,2.697,.031,l-.118,.026,'777568',ALU)
        m.b(s*(w*.5-.115),l-.934,2.754,.069,.178,.173,'c8bb98',ALU)
        for h in (.293,1.114):
            u=s*(w*.5-.411)
            for j in range(3):
                t=u+.105*cos(j+seed)
                y=h+.107*sin(3*j+seed)
                for i in range(14):
                    def p(k):
                        a=k*pi/7
                        r=.085+.029*sin(7*k+j)+.038*cos(3*k+j)
                        return t+r*cos(a),l-.103-j*.002,y+.578*r*sin(a)
                    m.tri((t,l-.103-j*.002,y),p(i),p(i+1),'8d816d' if j==1 else 'aa9a7d',LINEN)
    # Small items are behind the bed footprint or on existing shelves.
    for j in range(3):
        u=.17+j*.164
        m.cyl(u,l-.354,.986,.036,.124,['d8b76f','8aaba1','a47669'][j],LINEN,8)
        m.cyl(u,l-.354,1.062,.026,.034,'e6dfc9',ALU,7)
