"""Reusable Xuezi furniture in the campus material palette, in indoor metres."""
from .fixtures import *

JADE='277379'
CLAY='aa584b'
BAMBOO='d4ac78'
GOLD='d8ad55'

def chair_set(m,tone):
    # Four gently curved backs around a shared double pedestal.
    wood=tone==BAMBOO
    m.b(0,0,.756,1.52,.83,.068,'dab882' if wood or tone==CLAY else 'e8e2d5',WOOD if wood or tone==CLAY else STONE)
    m.b(0,0,.707,1.49,.80,.035,INK,ALU)
    for sign in (-1,1):
        m.b(sign*.55,0,.359,.072,.094,.706,INK,ALU)
        m.b(sign*.55,0,.032,.083,.768,.063,INK,ALU)
        for u in (-.386,.386):
            with m.frame(u,sign*.719,0,pi if sign>0 else 0.):
                m.b(0,0,.447,.439,.416,.061,tone,WOOD if wood else LINEN)
                for side in [-1,1]:
                    for j in [-1,1]:
                        m.pipe((side*.198,j*.183,.015),(side*.173,j*.154,.429),.017,INK,ALU,6)
                    m.pipe((side*.184,-.147,.395),(side*.184,-.218,.857),.017,INK,ALU,6)
                for k in range(-2,3):
                    y=-.224+.006*k*k
                    m.b(k*.089,y,.782,.092,.032,.222-.009*k*k,tone,WOOD if wood else LINEN,.119*k)
    m.b(.0,.03,.861,.136,.131,.141,'b6afa0',ALU)
    m.b(.0,.03,.951,.087,.022,.057,WHITE,LINEN)

def place(m,x,d,tone=JADE,angle=0):
    m.instance('dining.set.'+tone,lambda v:chair_set(v,tone),x,d,a=angle)
    m.block(x,d,.436,1.545,1.906,.872,angle)
    with m.frame(x,d,0,angle):
        for side in (-1,1):
            for u in (-.386,.386):
                set_seat(m,u,side*.719,pi if side>0 else 0.)

def set_seat(m,x,d,a,offset=.509):
    # The forward offset anchors the tray on the tabletop, including booths.
    m.seating[m.level].append([*m.pos(x,d),-m.T[3]-a,-.474,offset])

def lantern(m):
    m.cyl(0,0,0,.105,.20,'ffdf9e',LAMP,12,r2=.078)
    for i in range(12):
        a=tau*i/12
        for h1,h2,r1,r2 in [(-.208,0,.137,.272),(0,.208,.272,.114)]:
            m.pipe((r1*cos(a),r1*sin(a),h1),(r2*cos(a+.37),r2*sin(a+.37),h2),.009,'9d663b',WOOD,4)
    for j in range(-2,3):
        r=.274-.067*abs(j)
        for k in range(12):
            t=tau*k/12
            m.pipe((r*cos(t),r*sin(t),j*.103),(r*cos(t+pi/6),r*sin(t+pi/6),j*.103),.008,'c48b4a',WOOD,4)

def pendant(m,x,d,y,top):
    m.pipe((x,d,y+.179),(x,d,top),.012,INK,ALU,5)
    m.instance('dining.bamboo',lantern,x,d,y)
    m.emission.append((m.level,LAMP,*m.pos(x,d)[:2],.65,.65,.0))

def booth(m,x,d):
    with m.frame(x,d):
        for s in [-1.,1.]:
            m.b(0,1.265*s,1.035,2.44,.119,2.07,WALNUT,WOOD,hit=True)
            for i in range(13):
                u=(i-6)*.186
                m.pipe((u,1.264*s,2.02),(u,0,2.818),.091,'885431',WOOD,6)
            m.b(0,.912*s,.281,2.26,.566,.562,'7c563d',WOOD,hit=True)
            m.b(0,.899*s,.54,2.286,.594,.111,'776255',TEXTILE)
            m.b(0,1.16*s,.906,2.25,.116,.728,'664d40',TEXTILE)
            for u in [-.416,.416]:set_seat(m,u,.896*s,pi if s>0 else 0.,.667)
        m.instance("dining.booth.table",lambda v:table(v,1.92,.826,BAMBOO,h=.79),0,0)
        m.block(0,0,.39,1.92,.826,.79)
        pendant(m,0,0,1.958,2.72)

def trough(m):
    m.b(0,0,.786,2.86,.364,.326,'464e47',ALU)
    m.b(0,0,.955,2.773,.31,.037,'5b4434',WOOD)
    for side in (-1,1):
        for t in (-1,1):m.b(1.214*side,.138*t,.338,.045,.043,.676,DARK,ALU)
    for i in range(49):
        x=(i-24)*.055
        for j in range(4):
            a=i*1.72+j*1.57
            z=1.17+.119*cos(a*1.54)
            s=sin(a);c=cos(a)
            m.quad((x,0,.94),(x+.088*c-.047*s,.089*s+.036*c,z-.084),
                (x+.17*c,.17*s,z),(x+.088*c+.047*s,.089*s-.036*c,z-.084),
                ('4b733e','6a8a4d','305c42','87a454')[(i+j)%4],LINEN)

def divider(m,x,d):
    m.instance('dining.greenery',trough,x,d)
    m.block(x,d,.53,2.86,.37,1.06)

def dish(m,x,d,y,tone,side):
    m.cyl(x,d,y+.036,.094,.069,WHITE,LINEN,12,r2=.119)
    m.cyl(x,d,y+.073,.105,.009,tone,LINEN,12)
    for i in range(11):
        r=.024+.057*(i%4)/3
        m.cyl(x+cos(i*2.41)*r,d+sin(i*2.41)*r,y+.084,.027,.045,
              tone if i%3 else side,LINEN,6,r2=.018)

def dinner(m,tint='b65c25'):
    # All dining seats share this one place setting. The rice, stir-fry,
    # porcelain rim and chopsticks are viewed at arm's length.
    m.b(0,0,.014,.581,.364,.026,tint,LINEN)
    for s in [-1,1]:
        m.b(.283*s,0,.031,.019,.359,.022,tint,LINEN)
        m.b(0,.173*s,.031,.556,.019,.022,tint,LINEN)
        m.pipe((.233+s*.012,-.143,.045),(.22+s*.008,.152,.048),.006,WALNUT,WOOD,8,r2=.003)
    with m.frame(-.132,0,.031):
        m.cyl(0,0,.008,.062,.016,'ddd5bb',LINEN,24)
        m.cyl(0,0,.055,.064,.082,'faf6ea',LINEN,28,r2=.115)
        m.cyl(0,0,.079,.103,.012,'497388',LINEN,28,r2=.11)
        m.cyl(0,0,.097,.115,.009,WHITE,LINEN,28)
        for k in range(7):
            r=.105*cos(k*pi/14)
            m.cyl(0,0,.103+k*.008,r,.009,'faf3de',LINEN,24,r2=.105*cos((k+1)*pi/14))
        for k in range(136):
            r=.097*(k/136)**.5
            x,d=r*cos(2.4*k),r*sin(2.4*k)
            m.b(x,d,.156-.048*(r/.1)**2,.011,.004,.006,'fffaf0' if k%3 else 'e8e0cb',LINEN,k*2.4)
    for side in [-1,1]:
        with m.frame(.086,side*.081,.03):
            m.cyl(0,0,.022,.067,.044,'e8e1d5',LINEN,24,r2=.086)
            m.cyl(0,0,.043,.077,.005,'8a4b27' if side<0 else '668538',LINEN,22)
            for k in range(36):
                a=k*2.4
                r=.058*(k/36)**.5
                x,d=r*cos(a),r*sin(a)
                h=.062+.015*cos(k*.72)-r*.12
                if k%5==0:
                    m.cyl(x,d,h,.018,.014,'df8632',LINEN,8)
                elif side>0:
                    for j in [-1,1]:
                        m.tri((x-.021,d-.008,h),(x+.016,d+.022,h+.019),
                              (x-.016*j,d+.014*j,h+.016),['458141','659d38','365f25'][k%3],LINEN)
                else:
                    m.cyl(x,d,h,.016,.023,['934626','bf6232','794227'][k%3],LINEN,7,r2=.012)
            m.b(.147,0,.008,.036,.014,.016,'834127',WOOD)

def pans(m):
    for j,col in enumerate(('b96431','558243','d09737','8d4528')):
        with m.frame((j-1.5)*.589,0):
            m.b(0,0,0,.566,.676,.079,'818986',ALU)
            m.b(0,0,.037,.501,.613,.026,col,LINEN)
            for k in range(27):
                m.b(.094*(k%5-2),.098*(k//5-2.5),.072+.013*sin(k*j),.088,.104,.056,
                    col if k%4 else ('d4944a','81a355','ece4be','c27032')[j],LINEN,k*.74)
            m.pipe((.174,.144,.067),(.173,.389,.312),.012,SILVER,ALU,6)

def counter(m,key,x,d,label,number,angle=-pi/2,tone='e1b855'):
    with m.frame(x,d,0,angle):
        m.b(0,.205,.471,3.17,1.35,.942,'847771',STONE,hit=True)
        m.b(0,-.481,.148,3.174,.042,.143,'514439',WOOD)
        m.b(0,.179,.968,3.182,1.43,.094,'d4cdc1',STONE)
        m.b(0,.763,1.826,3.169,.087,1.728,'e5e2da',BATH)
        m.b(0,.103,1.947,3.111,.027,1.006,'89acaf',GLASS)
        for side in [-1,1]:
            m.b(side*1.544,.11,1.786,.064,.06,1.579,STEEL,ALU)
        m.b(0,.117,2.487,3.169,.155,.153,SILVER,ALU)
        m.b(0,.021,2.437,3.052,.049,.044,LIT,LAMP)
        m.b(0,.258,2.976,3.17,.832,.849,'d6c7af',STONE)
        m.b(0,-.179,2.914,3.124,.061,.588,tone,ALU)
        m.b(0,-.219,2.914,3.044,.023,.492,'fcf0d5',DIFFUSE)
        m.label(0,-.244,2.93,label,.238,'782f22',dist=19)
        m.b(0,.682,1.949,.459,.06,.442,WINE,LINEN)
        m.label(0,.636,1.95,str(number),.211,WHITE,dist=11)
        m.instance('dining.serving',pans,0,-.019,1.041)
        display(m,-1.265,-.372,1.021,.364,'225058')
        m.label(-1.265,-.407,1.346,'请刷卡',.063,'c4f9ef',dist=5)
        m.target(key,0,-.615,1.183,'meal',label+' · '+str(number)+' 号',reach=2.54,data={'menu':label})

def returns(m,key,x,d,a):
    with m.frame(x,d,0,a):
        m.b(0,0,.521,1.662,.692,.985,'899391',ALU,hit=True)
        m.b(0,0,1.024,1.73,.764,.089,SILVER,ALU)
        for s in (-1,1):
            m.b(s*.751,.319,1.428,.047,.052,.852,STEEL,ALU)
            for i in range(5):m.b(.339*s,0,1.088+i*.036,.593,.395,.027,'933428',LINEN)
        m.sign(0,.295,1.734,'餐盘回收',1.694,.363,GREEN,size=.18)
        m.target(key,0,-.412,1.28,'return_tray','餐盘回收台',reach=2.15)

def produce(m,bread):
    for j in range(4):
        with m.frame((j-1.5)*.601):
            m.b(0,0,.791,.581,.75,.088,'895531',WOOD)
            for v in range(4):
                for i in range(3):
                    c=('dda858','b07034','f2c679','c28049') if bread else ('b74732','e4af39','65923f','e88834')
                    m.cyl(.164*(i-1),.158*(v-1.5),.876,.077,.105,c[j],LINEN,8,r2=.058)
                    if bread:m.b(.164*(i-1),.158*(v-1.5),.932,.017,.089,.009,'f5da9f',WALL,.42)
                    else:m.b(.164*(i-1),.158*(v-1.5),.941,.014,.023,.025,GREEN,LINEN)
