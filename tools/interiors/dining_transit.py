"""The Xuezi entrance atrium. Moving parts are ordinary native model groups."""
from .fixtures import *

RISE=4.09
START=2.792
END=11.185
WIDTH=1.285
LANE=4.479
EDGE=5.384
SOUTH=-10.697
LANDING=4.27

def escalators(m):
    level=m.level
    if level<2:
        for x in [-LANE,LANE]:
            key='belt.'+str(level)+('.left' if x<0 else '.right')
            run=END-START
            pitch=run/23
            m.belts.append(dict(id=key,x=x,start=START,end=END,level=level,step=pitch,rise=RISE))
            m.zone(key,'扶梯',x-WIDTH/2,START,x+WIDTH/2,END,'stair')
            m.pad(x,(START+END)/2,RISE/2,WIDTH,run+.01,RISE/run)
            with m.group(key):
                for i in range(23):
                    d=START+(i+.5)*pitch
                    y=(i+.5)*RISE/23
                    m.b(x,d,y-.104,WIDTH,pitch+.001,.205,'39464a',ALU)
                    m.b(x,d-pitch*.43,y+.002,WIDTH-.045,.031,.01,'efba4d',ALU)
                    for j in range(-7,8):m.b(x+.076*j,d,y,.014,pitch-.082,.009,'637071',ALU)
            for side in [-1,1]:
                u=x+side*(WIDTH/2+.028)
                rail(m,(u,START),(u,END),0,RISE,'939fa1',True)
                m.quad((u,START,-.375),(u,END,RISE-.375),(u,END,RISE+.176),(u,START,.176),'a2abab',ALU)
                m.pipe((u,START,1.085),(u,END,RISE+1.085),.055,'282932',LINEN,10)
                for d,h,t in [(START,0,-1),(END,RISE,1)]:
                    m.pipe((u,d,h+1.085),(u,d+t*.236,h+.979),.055,INK,LINEN)
                    m.pipe((u,d+t*.236,h+.979),(u,d+t*.236,h+.284),.051,INK,LINEN)
            a,b=x-WIDTH*.5,x+WIDTH*.5
            m.quad((a,START,-.358),(b,START,-.358),(b,END,RISE-.358),(a,END,RISE-.358),SILVER,ALU)
            for d,y in [(START-.193,.018),(END+.193,RISE+.018)]:
                m.b(x,d,y,WIDTH,.38,.026,STEEL,ALU)
            if level==0:
                # No headroom under the first part of either incline.
                m.block(x,6.08,.308,WIDTH+.15,2.70,.626)
    if level in (1,2):
        for side in [-1,1]:
            rail(m,(side*EDGE,START),(side*EDGE,END),0,glass=True)
            if level==2:
                rail(m,(side*(LANE-WIDTH*.5),START),(side*(LANE-WIDTH*.5),END),0,glass=True)
        inner=LANE-WIDTH*.5
        rail(m,(-inner,END),(inner,END),0,glass=True)
        limit=inner if level==1 else EDGE
        rail(m,(-limit,START),(limit,START),0,glass=True)
        m.b(0,END,-.166,2*EDGE,.192,.222,NAVY,ALU)
        for side in [-1,1]:m.b(side*EDGE,6.994,-.166,.158,8.42,.232,NAVY,ALU)
        m.sign(0,END,1.369,('2F    馨香饺子园' if level==1 else '3F    清真餐厅'),3.173,.493,'8b5831',size=.221)
    if level==0:
        # A central menu board, clear above the walking route.
        for j,t in enumerate(['一楼   热菜','二楼   风味','三楼   小吃']):
            with m.frame((j-1)*1.868,END-.372,2.829):
                m.b(0,0,0,1.88,.114,1.119,INK,ALU)
                m.b(0,-.066,0,1.816,.027,1.052,'eef1e2',DIFFUSE)
                m.b(0,-.091,.346,1.814,.033,.316,[NAVY,'984631',GREEN][j],DIFFUSE)
                m.label(0,-.116,.356,t,.178)
                for k,s in enumerate([['大众菜　小份菜','米饭　　面食'],['砂锅　　米线','饺子　　汤面'],['蘸水菜　盖饭','自选　　称重']][j]):
                    m.label(0,-.104,-.038-.274*k,s,.152,INK)
                m.b(0,0,.784,.028,.033,.55,INK,ALU)
        for side in [-1,1]:
            for j in range(4):
                with m.frame(side*3.373,4.917+j*.994,0,side*-pi/2):
                    m.b(0,0,.997,.93,.075,1.78,SILVER,ALU,hit=True)
                    m.b(0,-.049,1.012,.861,.033,1.632,IVORY)
                    m.sign(0,-.084,1.685,['食堂公示','文明就餐','今日菜品','热菜精选'][j],.857,.266,TEAL if j<2 else RUST,size=.125)
                    for k in range(3):
                        m.b(0,-.081,1.363-k*.444,.777,.023,.228,BLUE if j<2 else '9a9e63',DIFFUSE)
                        if j<2:
                            m.label(0,-.102,1.363-k*.444,['开放时间','按需取餐','归还餐盘'][k] if j==0 else ['节约粮食','有序排队','保持整洁'][k],.089,IVORY,dist=6)
                        else:
                            for col in range(4):
                                m.b((col-1.5)*.186,-.102,1.361-k*.444,.147,.022,.149,['c29453','915033','69904c','c57638'][(k+col+j)%4],LINEN)
                        for t in range(3):m.b(-.061,-.084,1.189-k*.444-.044*t,.642,.021,.014,STEEL,LINEN)

def register_lift(m,key,title,x,d,a=0.,levels=None):
    lift=dict(id=key,title=title,x=x,y=d,a=a,levels=list(range(len(m.floors))) if levels is None else levels,groups=[])
    m.lifts.append(lift)
    return lift

def lift_bank(m,lift):
    """Doors travel in the X direction. The cabin is authored at floor zero."""
    floor=m.level
    def tag(role,leaf=0):
        name=f'lift.{lift["id"]}.{role}.{floor}.{leaf}'
        lift['groups'].append([name,role,floor,leaf])
        return m.group(name)
    with m.frame(lift['x'],lift['y'],0,lift['a']):
        m.block(0,1.416,1.876,2.879,2.856,3.76)
        for s in [-1.,1.]:
            m.b(1.392*s,1.453,1.97,.118,2.891,3.955,'b6ad9e',STONE)
            m.b(1.107*s,.016,1.967,.659,.147,3.931,'bcb7ac',STONE)
            m.b(.831*s,-.074,1.187,.098,.146,2.387,SILVER,ALU)
            with tag('landing',s):
                m.b(.387*s,0,1.144,.766,.057,2.288,'929ea1',ALU)
                m.b(.373*s,-.036,.271,.69,.016,.074,STEEL,ALU)
        m.b(0,.03,3.103,1.558,.151,1.668,'b9b3a6',STONE)
        m.b(0,2.846,1.94,2.77,.13,3.88,STEEL,ALU)
        m.b(0,-.074,2.332,1.772,.133,.094,STEEL,ALU)
        m.b(0,-.088,2.569,.621,.079,.279,INK,ALU)
        m.label(0,-.142,2.571,m.floors[floor][0],.186,'ffcf70')
        m.sign(0,-.099,3.18,lift['title'],2.73,.482,NAVY,size=.181)
        m.b(1.183,-.119,1.209,.207,.058,.55,STEEL,ALU)
        for t in [1.10,1.298]:
            m.b(1.183,-.16,t,.085,.024,.085,LIT,LAMP,pi/4)
        if floor!=lift['levels'][0]:return
        with tag('cab'):
            m.b(0,1.31,-.048,2.466,2.639,.093,'b6aea6',STONE)
            m.b(0,1.31,2.457,2.476,2.62,.082,'bebdb6',ALU)
            m.b(0,1.39,2.39,1.795,1.824,.048,LIT,LAMP)
            m.b(0,2.618,1.202,2.466,.072,2.42,'b0b5af',ALU)
            for s in [-1,1]:
                m.b(1.22*s,1.31,1.21,.074,2.62,2.423,'b6b6b1',ALU)
                m.b(s*.999,.043,1.193,.462,.059,2.404,'979e99',ALU)
                m.pipe((1.103*s,.23,.929),(1.103*s,2.45,.929),.028,SILVER,ALU)
                m.b(1.148*s,.772,1.396,.024,.304,.69,'475257',ALU)
                for j in range(4):
                    m.b(1.122*s,.772,1.59-.129*j,.028,.105,.078,'dcc998',DIFFUSE)
            m.b(0,.05,2.35,1.559,.127,.145,INK,ALU)
            m.pipe((-1.123,2.503,.929),(1.123,2.503,.929),.029,STEEL,ALU)
        for s in [-1,1]:
            with tag('inner',s):
                m.b(.387*s,.078,1.144,.764,.044,2.29,'adb2ad',ALU)
