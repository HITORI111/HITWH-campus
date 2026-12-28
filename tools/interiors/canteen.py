"""Xuezi. Native, rebuildable version of the four-storey dining programme.

The doorway and B05 envelope remain campus anchors. Keep the paired incline
pitches and shared entrance axis of the reference, fitting the side rooms and
the rear stair to the narrower return of the existing game building.
"""
from .dining_furniture import *
from .dining_transit import RISE, START, END, EDGE, LANDING, SOUTH, escalators, lift_bank, register_lift

TITLES=['大厅与西餐区','大厅与饺子园','称重区与清真餐厅','自选餐厅与团圆厅']
SIDES=['欧雅轩西餐厅','馨香饺子园','清真餐厅','团圆厅 · 2021']
MENUS=[
    ['小份菜','小份菜','大众菜','大众菜','面点','主食','家常菜','汤粥','盖饭','面食'],
    ['砂锅米线','风味小炒','小份菜','馄饨','面条','米饭','水饺','拌面','汤粥','小炒'],
    ['蘸水菜','盖饭','麻辣烫','风味小炒','主食','拌饭','拉面','小份菜','蒸菜','汤粥'],
    ['早午餐','自选热菜','面点','主食','时蔬','风味小炒','粗粮','凉菜','甜品','汤粥']]
H=RISE-.212
WEST=-17.61
EAST=6.62
HALL=14.72
REAR=48.92
# Each staircase is a pair of sloping supports with a shared intermediate landing.
STAIRS=[('south',-15.073,4.266,3.71,6.17),('west',1.433,63.172,4.,7.048)]

class DiningHall(Model):
    def __init__(self):
        super().__init__('food','学子餐厅',[(str(i+1)+'F',i*RISE) for i in range(4)],2.015,2.431)
        register_lift(self,'south','学子餐厅 · 南侧客梯',SOUTH,LANDING)
        self.belts=[]

    def write(self,stream):
        result=super().write(stream)
        result.update(titles=TITLES,escalators=self.belts)
        return result

def footprint(i):
    return unary_union([rect(-6.15,0,6.15,2.09),rect(WEST,1.94,11.785,12.114),
        rect(WEST,12.11,9.71,HALL),rect(WEST,HALL,EAST,REAR),
        rect(-12.18 if i==2 else -3.7,REAR,EAST,57.86),rect(-3.7,57.86,EAST,72.327),
        rect(5.99,67.174,20.426,78.796)])

def plate(i):
    p=footprint(i)
    if i in (1,2):p=p.difference(rect(-EDGE,START,EDGE,END))
    if i:
        for name,x,d,w,length in STAIRS:p=p.difference(rect(x-w/2,d,x+w/2,d+length))
    return p

def shell(m):
    i=m.level
    base=footprint(i)
    m.slab(plate(i),0,'d8d3c9',FLOOR)
    ceiling=base
    if i<2:ceiling=ceiling.difference(rect(-EDGE,START,EDGE,END))
    if i<3:
        for _,x,d,w,l in STAIRS:ceiling=ceiling.difference(rect(x-w/2,d,x+w/2,d+l))
    m.slab(ceiling,H+.17,'f3efe5',CEIL,False)
    ring=list(base.exterior.coords)
    for a,b in zip(ring,ring[1:]):
        if a[1]==b[1]==0 and not i:m.rim(0,0,12.3,H)
        else:m.wall(a,b,RISE,'e4e0d7',width=.161)
    if i:daylight(m,(0,.158),12.,5,.122,3.46,pi,False)
    else:
        for s in [-1.,1.]:daylight(m,(s*3.71,.136),4.91,2,.28,3.168,pi,False)
    daylight(m,(WEST+.145,31.846),33.29,10,.525,2.918,pi/2,False)
    daylight(m,(11.613,7.01),9.84,4,.488,2.94,-pi/2,False)
    daylight(m,(1.465,72.164),8.42,3,.154,3.308,0,False)
    daylight(m,(13.26,78.655),13.945,5,.211,3.292,0,False)
    for which,x,d,w,l in STAIRS:
        if i<3:stairs(m,which+'.'+str(i),x,d,RISE,w,l,glass=True)
        else:stair_cap(m,x,d,H,w,l,glass=True)
        # Glass railing along the rear edge and both open well sides.
        for s in (-1,1):rail(m,(x+s*w/2,d),(x+s*w/2,d+l),0,glass=True)
        rail(m,(x-w/2,d+l),(x+w/2,d+l),0,glass=True)
        m.sign(x-w*.319,d-.084,2.771,('海景步梯' if which=='west' else '南侧步梯')+'   '+str(i+1)+'F',2.155,.414,TEAL)
    lift_bank(m,m.lifts[0])
    escalators(m)
    m.zone('foyer.'+str(i),'东厅' if i==3 else '扶梯中庭',-5.98,0,5.98,HALL,'lobby')
    m.zone('bank.'+str(i),'客梯厅',-17.41,1.982,-8.62,4.196,'hall')
    for x in [-6.51,6.02]:
        for d in [3.152,6.926,11.777]:panel(m,x,d,H,1.184)
    for x in [-3.213,0,3.213]:
        panel(m,x,1.493,H,1.09,.268,pi/2)
        panel(m,x,13.16,H,1.09,.268,pi/2)
    if i>=2:lights(m,-4.8,3,4.8,11,H,3.1,1.63)
    panel(m,-11.244,3.138,H,1.65,.28,pi/2)

def shopfront(m,key,title,x,d,lo,hi,angle):
    # Pocket glass doors let the player look through the shopfront from the hall.
    with m.frame(x,d,0,angle):
        w=1.766
        m.door(key,0,0,title,w,2.283,style='glass')
        for s,limit in ((-1,lo),(1,hi)):
            width=limit-w*.5
            center=s*(w*.5+width/2)
            m.b(center,0,1.222,width,.071,2.45,'8ca1a1',GLASS,hit=True)
            for j in range(3):m.b(s*(w*.5+j*width/2),0,1.228,.061,.084,2.46,INK,ALU)
            for z in (.073,1.089,2.371):m.b(center,0,z,width,.083,.071,INK,ALU)
        m.b((hi-lo)/2,0,3.171,hi+lo,.143,1.485,'c6a47a',WOOD)

def pantry(m):
    # Fruit bins and a red refrigerator facing the aisle.
    shopfront(m,'fruit','学子水果超市',-8.52,10.989,3.572,3.684,pi/2)
    m.wall((WEST,7.417),(-8.52,7.417),H,openings=[(2.54,4.1,H)])
    m.wall((WEST,10.556),(-12.78,10.556),H)
    m.wall((-12.78,7.417),(-12.78,10.556),H)
    m.wall((WEST,HALL),(-8.52,HALL),H)
    m.zone('fruit.store','水果超市',-17.468,10.651,-8.614,14.57)
    for j in range(2):
        x=-10.559-j*3.218
        m.b(x,13.2,.393,2.469,.832,.781,WALNUT,WOOD,hit=True)
        m.instance('dining.fruit',lambda v:produce(v,False),x,13.2)
    for j in range(3):
        with m.frame(-16.962,11.29+j*1.065,0,pi/2):
            m.b(0,0,1.04,1.024,.678,2.08,WINE,ALU,hit=True)
            m.b(0,-.343,.934,.938,.043,1.726,'cedbdb',LINEN)
            for k in range(4):
                m.b(0,-.44,.271+k*.387,.91,.176,.035,SILVER,ALU)
                for t in range(7):
                    m.cyl((t-3)*.122,-.427,.415+k*.387,.047,.248,[RUST,BLUE,TEAL,BRASS][(k+j)%4],DIFFUSE,6)
            m.sign(0,-.354,1.965,'冷藏饮品',.931,.188,RUST,size=.106)
            m.b(0,-.539,.966,.962,.018,1.715,'a6c4c3',GLASS)
    m.target('fruit.counter',-10.56,12.67,1.011,'meal','果蔬台',data={'menu':'时令水果'})
    m.sign(-11.42,14.578,2.661,'新鲜水果    /    称重区',2.91,.488,GREEN)
    lights(m,-16.7,10.72,-8.6,14.6,H,2.72,1.641)
    m.shot('market',(-9.137,11.177,1.594),(-14.659,12.653,1.371),68)
    shopfront(m,'bread','学子面包房',6.934,4.082,2.029,2.05,-pi/2)
    m.zone('bread.store','学子面包房',7.01,2.,11.68,6.06)
    m.wall((6.934,6.111),(11.72,6.111),H)
    with m.frame(10.503,4.13,0,-pi/2):
        m.b(0,0,.362,2.737,1.12,.748,'af7549',WOOD,hit=True)
        m.instance('dining.bread',lambda v:produce(v,True),0,0)
        m.b(0,-.512,1.121,2.708,.038,.767,ICE,GLASS)
        for s in [-1,1]:m.b(s*1.339,-.51,1.126,.053,.042,.749,STEEL,ALU)
        m.b(0,-.247,1.548,2.737,.631,.073,WALNUT,WOOD)
        m.b(0,-.461,1.501,2.598,.071,.029,'ffdea1',LAMP)
        m.sign(0,-.279,2.609,'现烤面包    蛋挞',2.678,.481,'8a5632')
        m.target('bread.counter',0,-.587,1.101,'meal','烘焙柜',data={'menu':'面包和蛋挞'})
    pendant(m,8.489,4.116,2.556,H)
    m.shot('bread',(6.968,4.12,1.595),(10.533,4.06,1.409),64)

def annex(m):
    i=m.level
    name='wing.'+str(i)
    if i==0:pantry(m)
    else:
        m.wall((WEST,10.68),(-8.52,10.68),H)
        m.wall((-8.52,10.68),(-8.52,HALL),H)
        m.wall((WEST,HALL),(-8.52,HALL),H,openings=[(4.97,2.294,H)])
        for x in (-15.7,-10.227):
            place(m,x,12.679,BAMBOO)
            pendant(m,x,12.679,2.18,H)
        m.wall((6.934,1.96),(6.934,6.111),H)
        m.wall((6.934,6.111),(11.72,6.111),H)
    shopfront(m,'side'+str(i),SIDES[i],6.934,9.074,2.981,2.963,-pi/2)
    m.wall((6.934,12.055),(11.774,12.055),H)
    m.zone(name,SIDES[i],7.01,6.14,11.7,11.993)
    if i<3:
        counter(m,'special.'+str(i),10.527,8.985,['叉烧饭','手工水饺','清真盖饭'][i],1,tone=[RUST,GOLD,GREEN][i])
        for d in (7.264,10.956):
            place(m,8.223,d,[BAMBOO,JADE,GREEN][i])
            pendant(m,8.223,d,2.327,H)
        m.shot(['western','jiaozi','halal'][i],(7.157,9.059,1.634),(10.64,9.261,1.664),69)
    else:
        m.cyl(9.79,9.13,.732,1.173,.118,'984138',TEXTILE,32,True)
        m.cyl(9.79,9.13,.357,.37,.708,WALNUT,WOOD)
        m.block(9.79,9.13,.481,2.319,2.319,.978)
        for j in range(8):
            a=tau*j/8
            x,d=rot((0,-1.443),9.79,9.13,a)
            seat(m,x,d,a,CLAY)
            set_seat(m,x,d,a,.63)
            x,d=rot((0,.516),9.79,9.13,a)
            dish(m,x,d,.79,['d49e49','52854e','a94623'][j%3],'ecd9ab')
        pendant(m,9.79,9.13,2.353,H)
        m.sign(9.016,11.94,2.152,'团圆饭   ·   2021',3.586,.692,WINE,size=.303)
        m.shot('reunion',(6.87,7.618,1.646),(9.412,9.855,1.332),70)
    if i==3:
        for x in [-2.461,2.461]:
            for d in [5.238,8.411]:
                place(m,x,d,CLAY)
                pendant(m,x,d,2.281,H)
        for x in [-4.421,4.421]:
            for k in range(14):m.b(x,5.2+k*.241,1.42,.081,.096,2.84,WALNUT,WOOD,hit=True)
        m.shot('eastHall',(.0,1.491,1.659),(.0,8.5,1.438),69)

def hall(m):
    i=m.level
    m.zone('hall.'+str(i),TITLES[i],-17.41,HALL,2.261,REAR,'lobby')
    m.zone('queue.'+str(i),'取餐窗口',2.317,17.219,6.472,48.46,'hall')
    # Keep a clear aisle from the atrium through to the return and stair hall.
    m.sign(.0,14.53,3.038,str(i+1)+' F     /     '+TITLES[i],4.632,.546,'815a36',size=.246)
    for x in [-1.984,1.984]:m.pipe((x,14.537,3.288),(x,14.537,H),.017,INK,ALU)
    for j in range(10):
        key=('' if not i else f'f{i+1}.')+'window.'+str(j+1)
        counter(m,key,5.495,18.151+3.17*j,MENUS[i][j],j+1,tone=[GOLD,RUST,GREEN,WINE][i])
    returns(m,'return2' if not i else f'f{i+1}.return',5.695,15.341,-pi/2)
    m.sign(3.962,14.531,2.973,'供餐窗口   →',2.576,.415,TEAL,size=.196)
    m.sign(-5.754,14.569,2.957,'南侧客梯   →',2.586,.414,NAVY,pi,.19)
    m.label(-5.754,14.523,2.957,'←   南侧客梯',.19,WHITE)
    # Stone posts, ceiling beams, recessed lamps and pools under wicker pendants.
    for j in range(6):
        d=15.021+6.569*j
        m.b(-5.485,d,H-.141,24.19,.372,.288,'eee9db',WALL)
        for x in [-11.914,-4.759,2.426]:
            m.b(x,d,H/2,.524,.519,H,'d2c6b2',STONE,hit=True)
            m.b(x,d,.125,.568,.56,.246,'8b6d57',STONE)
            m.b(x,d,H-.312,.615,.618,.222,IVORY,WALL)
            if x>0:
                m.sign(x,d-.326,1.837,'取餐区',.589,.311,TEAL,size=.115)
        if j<5:
            for x in [-8.97,-1.515]:
                divider(m,x,d)
            for k in range(4):
                x=-14.646+5.541*k
                pendant(m,x,d+3.273,2.637,H)
            for x in [-12.73,-5.852,3.793]:
                for dt in [1.708,4.938]:panel(m,x,d+dt,H,.945,.183)
    for x in [-11.914,-4.759,2.426]:
        m.b(x,31.62,H-.106,.236,34.421,.209,IVORY,WALL)
    # Pairs of tables leave a transverse walk at every structural bay.
    for j in range(10):
        d=16.795+3.2845*j
        for col,x in enumerate([-15.939,-13.79,-10.366,-8.228,-6.107,-3.175,-1.048,1.089]):
            if not i and col==0 and j in (1,2,3):
                booth(m,x,d)
                continue
            if i==3 and col>=6:continue
            tone=(BAMBOO if col<5 else JADE) if not i else [JADE,'c17c49',JADE,CLAY][i]
            place(m,x,d,tone)
    # A quiet terracotta wayfinding stripe between the counters and tables.
    for j in range(18):
        m.b(3.508+(.192 if j%2 else -.192),17.129+1.769*j,.004,.583,.583,.007,'b88f78',STONE)
    if i==3:
        for j in range(4):
            counter(m,'buffet.'+str(j),.298,19.633+j*7.168,['自选主食','家常热菜','现拌凉菜','汤品'][j],j+1,tone=WINE)
        m.shot('buffet',(-1.686,15.629,1.579),(.118,20.485,1.213),65)
    if i==0:
        m.shot('seats',(-4.437,16.052,1.618),(-2.436,28.946,1.442),66)
        m.shot('gable',(-12.667,23.414,1.584),(-16.513,22.386,1.319),72)
        m.shot('counter',(3.248,16.258,1.606),(5.22,19.179,1.572),68)
        m.shot('queue',(3.449,16.068,1.684),(4.893,25.817,1.497),62)
    m.shot('dining'+str(i+1),(1.72,16.174,1.554),(-5.96,28.94,1.386),66)

def rear(m):
    i=m.level
    m.zone('lounge.'+str(i),'西侧休息区',-3.544,49.,6.416,57.78,'hall')
    for x in [-2.251,5.102]:
        for d in [51.523,54.751]:place(m,x,d,CLAY if i==3 else BAMBOO)
        divider(m,x,56.776)
    if i==2:
        m.zone('weigh','自选称重',-12.03,49.06,-3.847,57.694)
        counter(m,'weigh',-7.961,56.615,'自选称重',1,angle=0,tone=GREEN)
        for x in [-10.615,-5.293]:
            m.b(x,53.259,.439,1.126,3.467,.885,PALE,WOOD,hit=True)
            for j in [-1,1]:m.instance('dining.serving',pans,x,53.259+j*.733,.914,pi/2)
        m.shot('weigh',(-7.6,49.443,1.624),(-8.16,53.646,1.23))
        lights(m,-12.,49,-4,57.8,H)
    for x in [-2.21,4.98]:
        bench(m,x,60.963,2.768)
        m.sign(x,61.18,2.388,'海景步梯',2.948,.459,NAVY)
    for d in [52.,57.8,62.,66.5,70.83]:
        panel(m,-2.766,d,H);panel(m,5.342,d,H)
    for j in range(4):
        place(m,8.853+3.25*j,74.1,BAMBOO)
        pendant(m,8.853+3.25*j,74.1,2.325,H)
    m.zone('window.'+str(i),'临窗休息区',6.831,67.445,20.13,78.606,'hall')
    daylight(m,(20.247,72.948),10.294,3,.473,2.856,-pi/2,False)
    returns(m,'rear.'+str(i),5.703,50.006,-pi/2)
    if i==3:m.shot('window',(7.477,70.573,1.584),(14.856,75.136,1.329))

def canteen():
    m=DiningHall()
    for i,(_,z) in enumerate(m.floors):
        m.level=i
        with m.frame(y=z):
            shell(m)
            with m.group('canteen.'+str(i)):
                annex(m)
                hall(m)
                rear(m)
            m.shot('lobby'+str(i+1),(.0,1.047,1.669),(.0,9.521,2.135),71)
            m.shot('landing'+str(i+1),(-10.68,2.114,1.542),(-10.68,4.03,1.659),74)
            if i in (1,2):
                m.shot('bridge'+str(i+1),(-6.154,10.747,1.681),(1.768,4.437,-.285),69)
    with m.group('fx.tray'):
        dinner(m)
    m.shot('entrance',(.043,.916,1.634),(0,12.625,2.436),62)
    return m
