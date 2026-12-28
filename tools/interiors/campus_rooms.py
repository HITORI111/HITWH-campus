"""Portable indoor layouts. Shared construction details with individual floor
programmes. Rooms beyond those identified by number are playable estimates."""
from .fixtures import *
from . import teaching,dorm,visits
from .dining_transit import register_lift,lift_bank

# name, storeys, teaching wing, exhibit palette, entrance datum
ACADEMIC={
    'a':('安学楼 · A 楼',4,'材料工程','365d65',0),
    'b':('博学楼 · B 楼',4,'语言文学','794d3c',0),
    'c':('崇学楼 · C 楼',4,'海洋生态','236670',0),
    'd':('D 楼 · 旧课堂场景',4,'制图与校园旧影','845e3c',0),
    'e':('怡学楼 · E 楼',4,'海洋科学','436b84',0),
    'f':('范学楼 · F 楼',2,'实验中心','325747',0),
    'tanxue':('探学楼 · 材料学科',5,'材料展廊','385569',0),
    'h':('主楼 · H 楼',6,'创新实践','774240',1),
    'yan':('研学楼 · 科研展厅',5,'科研展厅','386565',0),
    't':('探海楼 · T 楼',4,'海洋展厅','31597d',0),
    'n':('宁学楼 · N 楼',5,'东厅','295c72',1)}
APARTMENTS={
    1:('怡海楼 · 一公寓',4),2:('二公寓',5),3:('山海楼 · 三公寓',6),
    4:('思海楼 · 四公寓',6),5:('舞海楼 · 五公寓',6),7:('齐海楼 · 七公寓',6),
    8:('八公寓',6),9:('聚海楼 · 九公寓',6),10:('拾海楼 · 十公寓',6),11:('曦海楼 · 十一公寓',6)}
PREFIX={'tanxue':'TX','yan':'Y'}
LIFT_X,LIFT_D=8.415,8.218
STAIR_X,STAIR_D=-8.2,6.955
STEP_W,STEP_L=4.026,6.96

def wide_lobby(m,i,entry,name,theme,tint):
    h=4.13
    if i==entry:m.rim(0,0,23.2,h)
    else:m.wall((-11.6,0),(11.6,0),h)
    for side in [-1,1]:
        daylight(m,(side*6.373,.128),9.77,3,.651,2.913,pi,False)
        m.wall((side*11.6,0),(side*11.6,15.06),h)
        daylight(m,(side*11.462,7.736),13.118,4,.756,2.9,-side*pi/2,False)
    for k in [-1,1]:
        m.b(k*4.768,11.774,h/2,.625,.612,h,'c2bcaf',STONE,hit=True)
        m.b(k*4.768,11.774,.234,.687,.652,.473,'827b70',STONE)
        m.sign(k*4.768,11.388,2.386,m.floors[i][0],.806,.592,tint,size=.268)
        bench(m,k*5.537,4.035,2.014,-k*pi/2,'ba875c')
        pot(m,k*5.552,2.131,.94)
    m.b(0,14.845,3.757,22.962,.724,.715,'d8d7ce')
    m.sign(0,14.418,3.326,theme+'    /    '+m.floors[i][0],4.024,.619,tint,size=.24)
    m.zone('lobby.'+str(i),theme,-11.6,0,11.6,15.,'lobby')
    # Floor slabs stop at the outside faces of the stairwell.
    m.floor(-11.6,0,11.6,STAIR_D)
    m.floor(-11.6,STAIR_D,STAIR_X-STEP_W/2,STAIR_D+STEP_L)
    m.floor(STAIR_X+STEP_W/2,STAIR_D,11.6,STAIR_D+STEP_L)
    m.floor(-11.6,STAIR_D+STEP_L,11.6,15.)
    m.ceiling(-11.6,0,11.6,STAIR_D,h)
    m.ceiling(-11.6,STAIR_D,STAIR_X-STEP_W/2,15,h)
    m.ceiling(STAIR_X+STEP_W/2,STAIR_D,11.6,15,h)
    m.ceiling(STAIR_X-STEP_W/2,STAIR_D+STEP_L,STAIR_X+STEP_W/2,15,h)
    if i+1<len(m.floors):
        rise=m.floors[i+1][1]-m.floors[i][1]
        stairs(m,'flight.'+str(i),STAIR_X,STAIR_D,rise,STEP_W,STEP_L,glass=True)
    else:
        stair_cap(m,STAIR_X,STAIR_D,h,STEP_W,STEP_L,glass=True)
    for s in (-1,1):
        u=STAIR_X+s*STEP_W/2
        rail(m,(u,STAIR_D),(u,STAIR_D+STEP_L),0.,glass=True)
    rail(m,(STAIR_X-STEP_W/2,STAIR_D+STEP_L),(STAIR_X+STEP_W/2,STAIR_D+STEP_L),0,glass=True)
    if m.lifts and i in m.lifts[0]['levels']:lift_bank(m,m.lifts[0])
    else:
        # Cases for the department's teaching displays.
        for j in range(3):
            with m.frame(8.735,7.542+2.341*j,0,-pi/2):
                m.b(0,0,.472,2.084,.995,.945,'855e3e',WOOD,hit=True)
                m.b(0,0,1.347,2.09,.989,.843,ICE,GLASS)
                m.b(0,0,1.797,2.127,1.004,.091,STEEL,ALU)
                for k in (-1,0,1):
                    m.cyl(k*.526,0,1.183,.211,.378,[tint,BRASS,'598b87'][k+1],ALU,8,r2=.121+.046*j)
                m.sign(0,-.54,.661,theme,1.773,.348,tint,size=.151)
    lights(m,-5.721,0,5.721,14.,h,3.47)
    lights(m,-10.152,1.52,-6.117,6.7,h)
    lights(m,6.221,1.52,10.516,6.7,h)
    m.shot('hall'+str(i+1),(0,1.14,1.54),(.0,12.22,1.63),63)

def school(key):
    name,n,theme,tint,entry=ACADEMIC[key]
    h=4.55
    floors=[('B1' if key=='h' and i==0 else str(i+1-int(key=='h'))+'F',(i-entry)*h) for i in range(n)]
    if key=='n':floors[0]=('1F',-4.21)
    m=Model(key,name,floors,2.346 if key in ['n','h'] else 2.155,2.514)
    m.entry_level=entry
    m.titles=[theme+' · '+level[0] for level in floors]
    if key in ('h','yan','n'):
        register_lift(m,'front',name.split(' · ')[0]+' · 客梯',LIFT_X,LIFT_D,levels=list(range(int(key=='h'),n)))
    if key=='n':m.titles=['南厅与教室','东厅、双庭与 N229','智慧教室','合班教室','候课区与教室']
    for i,(_,z) in enumerate(floors):
        m.level=i
        with m.frame(y=z),m.group('academic.'+str(i)):
            wide_lobby(m,i,entry,name,theme,tint)
            if key=='n':
                courts(m,i)
                continue
            # Main gallery followed by the front doors of both classrooms.
            m.floor(-15.5,15.,15.5,20.62)
            m.ceiling(-15.5,15.,15.5,20.62,4.19)
            lights(m,-15.31,15.,15.31,20.57,4.19)
            for side in [-1,1]:
                m.wall((11.6*side,15.),(15.5*side,15.),4.55)
                m.wall((15.5*side,15.),(15.5*side,20.62),4.55)
                window(m,15.371*side,17.8,3.84,.623,2.74,-side*pi/2,heat=False)
                code=PREFIX.get(key,key.upper())+str(i+1)+('01' if side<0 else '02')
                use='lecture' if key in ('b','t','h') and side>0 else 'flat'
                with m.frame(side*7.75,34.162,0,pi):
                    teaching.lecture(m,code,15.5,13.542,4.091,style=use,window_side=-side)
    return m

def courts(m,i):
    clear=4.17
    for a,b in [(15.,20.42),(55.13,61.27),(84.736,91.25)]:
        m.floor(-15.1,a,15.1,b)
        m.ceiling(-15.1,a,15.1,b,clear)
        lights(m,-15.,a,15.,b,clear)
        for side in [-1,1]:
            if a==55.13 and i==1 and side>0:continue
            m.wall((side*15.1,a),(side*15.1,b),4.55 if i else 4.12)
            window(m,side*14.977,(a+b)*.5,4.27,.643,2.799,-side*pi/2,heat=False)
    m.wall((-15.1,91.25),(15.1,91.25),4.55)
    daylight(m,(0,91.049),28.2,7,.735,2.98,blind=False)
    for s in (-1,1):
        m.wall((s*11.6,15),(s*15.1,15),4.55)
    for j,(a,b) in enumerate([(20.42,55.13),(61.27,84.736)]):
        for s in [-1,1]:
            u=12.755*s
            m.floor(u-2.345,a,u+2.345,b)
            m.ceiling(u-2.345,a,u+2.345,b,clear)
            lights(m,u-2.34,a,u+2.34,b,clear)
            m.zone(f'gallery.{i}.{j}.{s}','北廊' if s>0 else '南廊',u-2.345,a,u+2.345,b,'hall')
            for k in range(2):
                base=21 if j else 14
                if i==2 and s>0 and not j:base=35
                code='N'+str(i+1)+str(base+2*k+int(s<0))
                with m.frame(30.634*s,a+(k+.5)*(b-a)*.5,0,s*pi/2):
                    teaching.lecture(m,code,(b-a)*.5,15.534,clear,style='flat',window_side=1 if k else -1)
        # The two courtyards are continuous through the upper storeys. Avoid
        # a painted backdrop: the opposite gallery is visible through glazing.
        for x,y,span,angle in [(0,a,20.82,0),(0,b,20.82,pi),(-10.41,(a+b)/2,b-a,pi/2),(10.41,(a+b)/2,b-a,-pi/2)]:
            with m.frame(x,y,0,angle):
                m.b(0,0,2.227,span,.029,4.46,ICE,GLASS,hit=True)
                n=round(span/2.07)
                for k in range(n+1):m.b((k/n-.5)*span,0,2.23,.077,.139,4.52,INK,ALU)
                for z in [.116,1.114,3.554,4.29]:m.b(0,0,z,span,.147,.073,STEEL,ALU)
                m.b(0,0,4.37,span,.208,.333,IVORY,WALL)
        if not i:
            m.floor(-10.41,a,10.41,b,tone='91a674',k=LINEN,walk=False)
            for u in (-6.8,6.8):
                for v in (a+4.7,b-4.7):
                    m.cyl(u,v,.273,1.932,.564,'ae8f72',STONE,18)
                    m.cyl(u,v,3.79,.214,7.2,'74513a',WOOD)
                    for k in range(9):
                        ang=k*2.4
                        dx,dz=1.9*cos(ang),1.9*sin(ang)
                        m.pipe((u,v,3.831),(u+dx,v+dz,6.521+k*.516),.091,WALNUT,WOOD,6)
                        m.cyl(u+dx,v+dz,7.881+k*.516,2.014,3.334,['578052','466f4c','70975c'][k%3],LINEN,9,r2=.63)
            m.b(0,(a+b)/2,.018,3.65,b-a,.034,'d8c7ae',STONE)
    if i==1:
        for side in (-1,1):
            for k,title in enumerate(['工大记忆','学术沙龙','科创展廊']):
                x=side*(4.76+2.01*k)
                with m.frame(x,19.636):
                    m.b(0,0,1.408,1.727,.107,2.16,STEEL,ALU)
                    m.b(0,-.063,1.408,1.65,.021,2.083,IVORY,LINEN)
                    m.sign(0,-.104,2.225,title,1.592,.368,NAVY,size=.193)
                    m.b(0,-.083,1.586,1.31,.024,.681,'718da3',DIFFUSE)
                    for j in range(7):
                        m.b(-.05,-.086,1.078-.089*j,1.196-.281*(j%3==2),.023,.026,'607b86',LINEN)
                    for u in (-.684,.684):
                        m.b(u,0,.188,.036,.047,.376,STEEL,ALU)
                        m.b(u,0,.056,.084,.683,.068,INK,ALU)
                    m.block(0,0,1.174,1.727,.22,2.35)
            pot(m,side*2.888,19.691,1.146)
        m.floor(15.1,55.13,38.,61.27)
        m.ceiling(15.1,55.13,38.,61.27,clear)
        lights(m,15.1,55.13,38.,61.27,clear)
        for d in [55.13,61.27]:
            m.wall((15.1,d),(38.,d),4.55)
            daylight(m,(26.55,d+(.113 if d<58 else -.113)),21.,6,.74,2.837,pi if d<58 else 0,False)
        m.floor(38.,46.2,42.1,70.2)
        m.ceiling(38.,46.2,42.1,70.2,clear)
        lights(m,38.,46.2,42.1,70.2,clear)
        m.wall((38.,46.2),(38.,70.2),4.55,openings=[(12.,6.14,4.55)])
        for d in [46.2,70.2]:m.wall((38.,d),(42.1,d),4.55)
        with m.frame(64.112,58.2,0,pi/2):
            teaching.lecture(m,'N229',24.,22.012,7.49,'auditorium')
        m.sign(12.791,54.85,3.152,'N229 报告厅   →',3.63,.538,NAVY,size=.244)
        m.shot('foyer',(1.06,3.558,1.642),(-1.275,21.852,2.426),69)
        m.shot('courts',(12.727,21.837,1.651),(-2.526,42.582,3.133),64)

def rooms_on_level(m,index,style,shared=False):
    # A pair of full rooms on either side of the passage. The first west bay
    # becomes a reading room on community floors. End stairs remain continuous.
    length=19.4
    depth=6.02
    width=depth+1.469
    m.floor(-width,0,width,length,tone='d0cbbd')
    m.ceiling(-width,0,width,length,dorm.H)
    dorm.corridor(m,length,style,str(index)+'.')
    for side in (-1,1):
        for j in range(4):
            key=f'f{index+1}.'+('w' if side<0 else 'e')+str(j)
            kind='study' if shared and side<0 and not j else 'bed'
            dorm.row(m,side,key,4.85*j,4.85*(j+1),depth,style,kind)
    m.sign(1.316,13.492,2.068,str(index+1)+' F',1.218,.504,TEAL,-pi/2,.26)
    for side in [-1,1]:m.wall((side*width,length),(side*2.034,length),dorm.H)
    if index<len(m.floors)-1:
        stairs(m,'stairs.'+str(index),0,length,3.39,4.068,6.58)
    else:stair_cap(m,0,length,dorm.H,4.068,6.58)
    if not index or (m.key in ['d13','d14'] and index==1):
        m.b(1.018,length+.136,1.456,1.966,.153,2.919,PLASTER,WALL)
    m.shot('floor'+str(index+1),(.05,1.12,1.63),(.0,18.36,1.467),65)

def residence(number):
    name,count=APARTMENTS[number]
    m=Model('apt'+str(number),name,[(str(i+1)+'F',3.39*i) for i in range(count)],1.923,2.436)
    m.titles=['书院门厅与自习室']+['寝室与走廊']*(count-1)
    for i in range(count):
        m.level=i
        with m.frame(y=i*3.39),m.group('residence.'+str(i)):
            m.floor(-7.489,0,7.489,6.471)
            m.ceiling(-7.489,0,7.489,6.471,dorm.H)
            if not i:m.rim(0,0,14.978,dorm.H)
            else:m.wall((-7.489,0),(7.489,0),dorm.H)
            lights(m,-7.412,.224,7.412,6.433,dorm.H)
            for side in [-1,1]:
                m.wall((side*7.489,0),(side*7.489,6.47),dorm.H)
                daylight(m,(4.511*side,.142),4.781,2,.928,1.932,pi,False)
                bench(m,side*5.181,4.214,2.821,0.,[PALE,OAK,WALNUT][number%3])
                pot(m,side*2.974,4.234,.789)
                m.wall((side*7.489,6.47),(side*1.469,6.47),dorm.H)
                m.sign(side*4.44,6.316,1.971,name.split(' · ')[0]+'   /   '+str(i+1)+'F',
                       3.126,.562,[NAVY,GREEN,WALNUT][number%3],size=.22)
            m.zone('lobby.'+str(i),'书院门厅',-7.485,0,7.485,6.47,'lobby')
            with m.frame(d=6.47):rooms_on_level(m,i,12 if number%2 else 13,not i)
            if not i:m.shot('lobby',(0,1.116,1.603),(2.54,9.75,1.411))
    return m

def highrise(number):
    low=number==13
    side=-1 if low else 1
    x,d=(8.062,10.722) if low else (-6.658,11.582)
    bank=[dict(id='hall'+str(j+1),title=str(j+1)+' 号客梯',x=x,y=d+offset,a=side*pi/2,
               levels=list(range(13)),groups=[]) for j,offset in enumerate((-1.42,1.42) if low else (-2.94,0,2.94))]
    m=dorm.tower(number,bank)
    m.lifts=bank
    m.floors=[(str(i+1)+'F',i*3.39) for i in range(13)]
    m.titles=['公寓门厅与生活区','自习区与寝室']+['寝室与走廊']*11
    for i in range(13):
        m.level=i
        with m.frame(y=i*3.39),m.group('residence.'+str(i)):
            for spec in bank:lift_bank(m,spec)
            if i:
                with m.frame(0,d,0,-side*pi/2):
                    length=abs(x)
                    m.floor(-7.489,-length,7.489,0)
                    m.ceiling(-7.489,-length,7.489,0,dorm.H)
                    m.wall((-7.489,-length),(7.489,-length),dorm.H,openings=[(7.489+q['y']-d if low else 7.489+d-q['y'],1.76,2.504) for q in bank])
                    lights(m,-7.33,-length,7.33,0,dorm.H)
                    for s in [-1,1]:
                        m.wall((s*7.489,-length),(s*7.489,0),dorm.H)
                        window(m,s*7.343,-length/2,3.538,.868,2.1,-s*pi/2,heat=False)
                        m.wall((s*7.489,0),(s*1.469,0),dorm.H)
                        m.sign(3.951*s,-.18,1.774,str(i+1)+' F    /    '+m.titles[i],3.258,.496,NAVY,size=.222)
                    m.zone(f'lobby.{i}','电梯厅',-7.489,-length,7.489,0,'hall')
                    rooms_on_level(m,i,13,i==1)
    return m
