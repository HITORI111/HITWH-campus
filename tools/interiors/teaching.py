"""M / G / N. Names use the Weihai exam roll and university photos.
Only the floor, known classroom features and stair ends are constrained.
Classroom placement within each floor and west/east order remain inferred.
"""
from .fixtures import *

M_ROOMS=((102,104,105,106,108),(201,204,203,205,207),
         (301,304,303,305,307),(401,404,403,405,407))
def blackboard(m,w,H,style,tag):
    # Front faces negative depth. A split sliding blackboard leaves
    # visible slate around the offset screen in the M104/M204 photographs.
    red=style=='auditorium'
    h=2.33 if red else 2.011
    if red:
        # The oak lining returns around the pair of front doors. The
        # previous continuous sheet was visible even with both leaves open.
        axis=w*.389
        cut=.839
        m.b(0,.008,2.31,2*(axis-cut),.174,4.593,'ae7049',WOOD)
        for side in [-1,1]:
            left=axis+cut;right=w*.5-.091
            m.b(side*(left+right)*.5,.008,2.31,right-left,.174,4.593,'ae7049',WOOD)
            m.b(side*axis,.008,3.517,cut*2,.174,2.173,'ae7049',WOOD)
            m.sign(side*axis,-.128,2.65,'安 全 出 口',1.22,.269,'24624f',size=.136)
        sw=min(w*.611,10.8)
        for s in (-1,1):
            for j in range(12):
                m.b(s*(sw*.5+.33+.108*j),-.155,2.514,.124,.18+(j%2)*.089,4.82,'743348' if j%2 else '532034',TEXTILE)
        m.b(0,-.226,2.45,sw+.25,.211,3.678,'282e38',ALU)
        m.b(0,-.343,2.45,sw,.045,3.43,'ebf1fd',DIFFUSE)
        for j in range(4):m.b(0,-.383,.91+.093*j,sw,.035,.087,['98293a','b83a3e','d3675c','efd3bc'][j],DIFFUSE)
        m.label(0,-.409,2.666,'学 术 交 流 会',.493,'96373e')
        m.label(0,-.412,2.031,tag,.253,'94403c')
    else:
        sw=min(8.34,w*.594)
        m.b(0,-.055,1.982,sw+.188,.166,2.32,'8a8a7d',ALU)
        for j in range(4):
            for r in range(2):
                m.b(sw*(j-1.5)*.25,-.171-r*.022,1.405+1.152*r,sw*.25-.044,.078,1.108,'194337' if j%2 else '224a3c',BLACK)
        m.b(0,-.228,.81,sw+.218,.196,.068,'b7b8b2',ALU)
        m.b(sw*.233,-.312,2.028,sw*.504,.078,2.158,'e3e1d7',DIFFUSE)
        m.b(sw*.232,-.311,3.195,sw*.544,.162,.146,INK,ALU)
        m.b(sw*.232,-.334,.931,sw*.509,.108,.06,GREY,ALU)
        # A quiet, fictional presentation slide, no copied slide artwork.
        m.b(sw*.233,-.359,2.735,sw*.444,.02,.047,TEAL)
        m.label(sw*.233,-.381,2.351,tag+'   /   课程放映',.188,'28556a')
        m.label(sw*.233,-.38,1.845,'哈尔滨工业大学（威海）',.124,'45697c')
        m.label(-sw*.235,-.245,2.481,'f ( x )    =    sin ( x )',.208,'d0d1bc')
        for j in range(18):
            m.pipe((-sw*.412+j*.154,-.252,1.621+.223*sin(j*.33)),(-sw*.412+(j+1)*.154,-.252,1.621+.223*sin((j+1)*.33)),.008,'ddd8b2',DIFFUSE,5)
    m.b(0,-.744,H-.252,sw+.146,.277,.38,'e0ded6')
    for k in [-1,1]:
        m.b(k*sw*.241,-.805,H-.463,sw*.407,.138,.056,LIT,LAMP)
        m.b(k*(w*.5-1.185),-.219,3.124,.444,.376,.569,'343639',LINEN)
    m.b(0,-5.135,H-.31,.073,.072,.603,SILVER,ALU)
    m.b(0,-5.135,H-.652,.421,.43,.193,WHITE,ALU)
    m.cyl(0,-5.134,H-.728,.078,.089,'85c4cf',PANE,9)
    if not red:
        clock=-min(sw*.667,w*.5-2.079)
        m.b(clock,-.134,3.054,1.05,.17,.421,DARK)
        m.label(clock,-.232,3.054,'08 : 00',.193,'ea6447')

def lecture(m,tag,w,L,H,style='lecture',window_side=0,offset=0.,single=False):
    """Local +depth faces the front, both wall openings lead to the gallery."""
    red=style=='auditorium';flat=style=='flat'
    doors_at=[-w*.389,w*.389] if not single else [-w*.389]
    half=w*.5;turn=pi
    m.zone(tag,tag+(' 报告厅' if red else ' 教室'),-half,0,half,L)
    with m.group('class.'+tag):
        m.wall((-half,0),(half,0),H)
        for s in (-1,1):
            m.wall((half*s,0),(half*s,L),H,width=.138)
            if s==window_side:
                daylight(m,(s*(half-.098),L*.452),L*.776,max(3,round(L/3.23)),1.093 if flat else 1.34,min(2.251,H-1.79),-s*pi/2,True)
            elif red:
                for j in range(8):
                    d=L*(j+.5)/8
                    m.b(s*(half-.104),d,H*.516,.131,L/8-.071,H-.681,'b77d4e',WOOD)
                    m.b(s*(half-.179),d,H-.813,.067,L/8-.101,.079,BRASS,ALU)
            elif not window_side:
                for j in range(3):
                    m.b(s*(half-.102),L*(j+1)*.24,2.,.107,1.71,1.8,'d8ded8',LINEN)
            else:
                for j in range(3):
                    m.b(s*(half-.139),L*(j+.83)/3.294,H-.77,.213,1.84,.491,'f1efe7',ALU)
                    m.b(s*(half-.257),L*(j+.83)/3.294,H-.837,.022,1.619,.135,'8f9188',ALU)
        m.wall((-half,L),(half,L),H,'d8cfc2' if red else IVORY,[(u+half,1.46,2.341)for u in doors_at])
        for j,u in enumerate(doors_at):
            m.door(tag+'.'+str(j+1),u,L,tag,1.46,2.34,turn,'blue' if flat else 'oak')
        m.floor(-half,0,half,L,tone='9b9287' if red else 'adaea6',k=STONE)
        m.ceiling(-half,0,half,L,H)
        lights(m,-half+.23,0,half-.23,L-.84,H,3.83,1.43)
        # Dropped beams, linear grilles and pendant stems distinguish
        # the stepped classrooms from the report hall's broad soffits.
        for j in range(1,round(L/3.92)+1):
            y=L*j/(round(L/3.92)+1)
            deep=.293 if red else .232 if flat else .318
            m.b(0,y,H-.5*deep,w-.192,.364,deep,'e3e2d9',WALL)
            for sign in [-1,1]:
                m.b(sign*w*.263,y-.265,H-.056,1.207,.163,.088,'b7bab6',ALU)
                for t in range(3):
                    m.b(sign*w*.263,y-.265+.039*(t-1),H-.101,1.119,.019,.019,STEEL,ALU)
        if tag in ('M104','M204'):
            # Grey louvre units at the front. The two rooms have different fittings.
            for s in (-1,1):
                with m.frame(s*(half-.284),L-2.338,0,-s*pi/2):
                    m.b(0,0,1.148,.767,.372,2.29,'dfdfd8',ALU,hit=True)
                    for j in range(15):m.b(0,-.198,.177+j*.066,.631,.056,.035,GREY,ALU)
                    m.b(0,-.196,1.879,.639,.038,.44,'6c7874',ALU)
                    for j in range(6):m.b(0,-.219,1.687+j*.076,.638,.013,.018,SILVER,ALU)
            if tag=='M104':
                m.b(5.244,L-.129,2.137,1.506,.079,.992,'91483d',ALU)
                m.b(5.244,L-.177,2.137,1.358,.024,.787,'af6456')
                m.label(5.244,L-.214,2.161,'明 学',.212,IVORY)
            else:
                for s in [-1.,1.]:
                    m.sign(s*w*.389,L-.214,2.654,'安 全 出 口',1.26,.243,'266848',size=.132)
        with m.frame(0,L-.142):
            blackboard(m,w,H,style,tag)
        # Low teaching dais with inset below the screen and a front step.
        span=min(w*.623,10.1)
        m.b(0,L-1.304,.092,span,2.266,.184,'b08a60' if red else 'a09c94',WOOD if red else STONE)
        m.b(0,L-2.471,.041,span+.196,.21,.082,'797468',STONE)
        m.pad(0,L-1.237,.181,span,2.134)
        m.pad(0,L-2.438,.09,span+.17,.271,-.0)
        podium=span*.395 if red else -min(2.519,span*.23)
        color='70382e' if red else GREY if flat else 'b48348'
        m.b(podium,L-1.714,.678,1.273,.616,1.016,color,WOOD,hit=True)
        m.b(podium,L-1.73,1.204,1.413,.762,.073,TRIM if flat else WALNUT,WOOD)
        m.b(podium,L-2.03,.241,1.341,.06,.09,INK,ALU)
        m.pipe((podium-.331,L-1.81,1.23),(podium-.31,L-1.646,1.526),.015,INK,ALU)
        m.b(podium+.188,L-1.788,1.295,.528,.315,.112,INK,ALU)
        if red:
            m.b(-span*.387,L-1.712,.554,1.481,.669,.842,TILE,ALU,hit=True)
            display(m,-span*.387,L-1.66,.983)
        sw=min(w*.611,10.8) if red else min(8.34,w*.594)
        m.target(tag+'.screen',podium,L-2.133,1.37,'lecture',tag+' 讲台',reach=3.1,
            data=dict(screen=m.pos(0 if red else sw*.233,L-.616,2.45 if red else 2.06),
                      width=sw if red else sw*.505,height=3.46 if red else 2.16,projection=True))
        rows=max(5,min(13,int((L-4.25)/(.98 if red else 1.079))))
        spacing=min(1.221,(L-4.97)/rows)
        step=.0 if flat else min(.138,1.313/rows)
        front=L-3.636
        left=-half+1.439;right=half-1.439
        gap=1.55 if red else 1.425
        shift=offset*(right-left)
        segments=[(left,shift-gap*.5),(shift+gap*.5,right)]
        if w>24.:
            lo,hi=segments.pop(0)
            mid=(lo+hi)/2;segments[0:0]=[(lo,mid-.628),(mid+.628,hi)]
        nseats=0
        for j in range(rows):
            v=front-(j+.5)*spacing;y=(j+.5)*step
            if step:
                m.b(0,v,y*.5-.014,w-.215,spacing+.001,y+.028,'737675' if not red else '855d54',STONE if not red else TEXTILE)
                m.b(shift,v+.5*spacing-.037,y+.005,gap,.054,.008,'756a59',ALU)
            for index,(u0,u1) in enumerate(segments):
                width=u1-u0
                if width<1.:continue
                count=max(2,round(width/(.708 if red else .755)))
                nseats+=count
                with m.frame(0,v,y):
                    m.block((u0+u1)/2,-.026,.464,width-.05,.78,.928)
                    for c in range(count):
                        x=u0+width*(c+.5)/count
                        # N335 also uses the pale plywood family. Other rooms
                        # without that reference retain the blue moulded shell.
                        tone=('823044' if (j+index)%3 else '70283f') if red else (
                            '3e76ae' if flat and tag!='N335' else 'bb965d' if tag=='M104' else 'cca975')
                        seat(m,x,-.181,0,tone,1 if red else 0,False)
                        m.seating[m.level].append([*m.pos(x,-.181),-m.T[3],-.092])
                    if not red:
                        ndesk=max(1,round(count/3.))
                        for k in range(ndesk):
                            x=u0+width*(k+.5)/ndesk
                            wd=width/ndesk-.02
                            tc='d5d9d6' if flat or tag=='M104' else 'dec89f'
                            m.instance('classdesk%.3f'%wd+tc,lambda r:table(r,wd,.364,tc,'45494b',.754),x,.284)
                            if (j+k+index)%9==2:
                                m.b(x+.25,.305,.777,.191,.259,.028,'456678',LINEN,.05)
        if step:
            rear=front-spacing*rows
            m.pad(0,(front+rear)*.5,step*rows*.5,w-.14,front-rear+.008,-step/spacing)
            m.b(0,rear*.5,step*rows*.5-.014,w-.214,rear,step*rows+.028,'777b77',STONE)
            m.pad(0,rear*.5,step*rows,w-.148,rear+.011)
        m.sections[-1].update(seats=nseats,aisle=shift,tiered=bool(step))
        m.shot(tag+'.rear',(shift*.427,.952,1.63+rows*step),(0,L-1.6,1.47),54 if flat else 49 if red else 53)
        m.shot(tag+'.podium',(podium+.88,L-2.88,1.79),(0,1.85,1.5+rows*step),70)
        if tag in ('G202','M104','M204','N335','G101','G203'):
            m.shot(tag+'.front',(-half+1.08,front-.291,1.69),(0,L-1,1.81),71)

def lobby(m,w,d,H,level,key,rooms,entry=True):
    if level==0 and entry:m.rim(0,0,w,H)
    else:
        m.wall((-w*.5,0),(w*.5,0),H)
        daylight(m,(0,.174),w*.895,3,.67,2.79,pi,False)
    for s in (-1.,1.):
        if level==0:m.b(s*(w*.5-.54),1.4,H*.5,.522,.522,H,'d6d2c4',STONE,hit=True)
        x=s*(w*.5-.256)
        m.sign(x,d*.42,1.82,'  ·  '.join(rooms),min(d*.53,5.361),.689,TEAL,a=-s*pi/2,size=.227)
        pot(m,s*(w/2-.764),d*.732,.946)
        bench(m,s*(w/2-.578),d*.604,2.248,a=-s*pi/2)
    m.sign(0,d-.218,H-.724,key+'   /   '+str(level+1)+' F',min(w*.682,3.564),.58,NAVY,size=.283)
    lights(m,-w*.49,.08,w*.49,d,H,4.21)
    m.zone(key+str(level+1)+'.hall','门厅' if level==0 else '层厅',-w/2,0,w/2,d,'lobby')
    m.shot('hall'+str(level+1),(0,.865,1.65),(.2,d+2.,1.55),62)

def ming():
    # The two facade notches are open to the sky. Corridors bend into
    # the wider rear wings before reaching the end staircases.
    H=4.864;L=16.98;D=23.84;clear=4.102
    m=Model('m','明学楼 · M 楼',[(f'{k+1}F',k*H)for k in range(4)],2.953,2.849)
    for level,nums in enumerate(M_ROOMS):
        rooms=['M'+str(n) for n in nums];m.level=level
        with m.frame(y=level*H):
            pair=rooms[:2][::-1] if level==1 else rooms[:2]
            for j,s in enumerate((-1.,1.)):
                tag=pair[j]
                with m.frame(s*11.735,4.83):
                    lecture(m,tag,14.57,L-4.83,clear,window_side=int(s),offset=.193 if tag=='M104' else 0.,single=tag=='M104')
            for j in range(3):
                width=(13.521,15.47,14.59)[j]
                x=(-21.796,-2.487,17.323)[j]
                depth=(11.19,15.76,11.53)[j]
                with m.frame(x,D+depth,0.,pi):
                    lecture(m,rooms[2+j],width,depth,clear,window_side=1 if j==0 else -1 if j==2 else 0)
            m.floor(-19.01,L,19.01,D)
            m.ceiling(-19.01,L,19.01,D,clear)
            m.floor(-4.46,0,4.46,L)
            m.ceiling(-4.46,0,4.46,L,clear)
            lobby(m,8.91,L,clear,level,'M',rooms)
            lights(m,-19.4,L,19.4,D,clear,3.5)
            for s in (-1.,1.):
                m.wall((s*4.45,0),(s*4.45,4.83),clear)
                window(m,s*4.327,2.712,3.492,.634,2.649,-s*pi/2,heat=False)
                m.wall((s*19.01,L),(s*19.01,D),clear,openings=[(4.978,3.65,clear)])
                window(m,s*18.887,18.512,2.373,.77,2.62,-s*pi/2,heat=False)
                # Landing corridors continue just behind the notches.
                x0,x1=(-34.31,-19.01) if s<0 else (19.01,34.31)
                end=(-28.5565 if s<0 else 24.618)
                ix,ex=((-15.0355,-10.222) if s<0 else (5.248,10.028))
                m.wall((ix,D),(ex,D),clear)
                window(m,(ix+ex)/2,D-.178,ex-ix-.43,.679,2.598,heat=False)
                m.floor(x0,20.113,x1,D)
                m.ceiling(x0,20.113,x1,D,clear)
                m.wall((x0,20.113),(x1,20.113),clear)
                daylight(m,((x0+x1)/2,20.25),x1-x0,5,.74,2.57,pi,False)
                m.wall((s*34.31,20.113),(s*34.31,D),clear)
                edge=28.88*s
                m.wall((end,D),(edge,D),clear)
                m.wall((s*34.035,D),(s*34.31,D),clear)
                m.sign(s*31.46,D-.325,3.181,str(level+1)+' F   楼梯',2.669,.577,NAVY,size=.24)
                for k in [-1.,1.]:m.b(s*31.46+k*1.068,D-.325,3.777,.027,.027,.641,STEEL,ALU)
                lights(m,x0,20.16,x1,D,clear,3.71)
                if level<3:stairs(m,'stairs'+str(level)+str(int(s)),s*31.46,D,H,5.15,10.54)
                else:stair_cap(m,s*31.46,D,clear,5.15,10.54)
            m.shot('gallery'+str(level),(-27.,22.109,1.61),(5.,21.861,1.66),58)
            m.shot('stair'+str(level),(-32.715,20.782,1.635),(-32.676,29.1,2.239),66)
            m.check('both_ends',[(-31.46,22.158),(31.46,22.158)])
    return m

def gong():
    # Fit both tilted wings and the offset rear bay in the projected G footprint.
    H=5.37;w=11.732;L=10.629;C=3.348;a=.448
    arm=4.976;hub_x=1.876;rear=19.373
    m=Model('g','功学楼 · G 楼',[('1F',0),('2F',H)],2.078,2.926)
    for level in range(2):
        m.level=level;labels=['G%d0%d'%(level+1,j)for j in [1,2,3]]
        with m.frame(y=level*H):
            # Two angled wings open onto a tapered, full-height junction.
            corners=[]
            for j,s in enumerate([-1.,1.]):
                with m.frame(s*13.495,2.329,0.,-s*a):
                    lecture(m,labels[j*2],w,L,H-.29,window_side=int(s),offset=.0)
                    mid=(w/2+arm*.5)*s
                    m.floor(-w/2-(arm if s<0 else 0),L,w/2+(arm if s>0 else 0),L+C)
                    m.ceiling(-w/2-(arm if s<0 else 0),L,w/2+(arm if s>0 else 0),L+C,H-.29)
                    edge=s*(w/2+arm)
                    m.wall((-s*w/2,L+C),(edge,L+C),H)
                    m.wall((edge,L),(edge,L+C),H)
                    for x in [-4,0,4]:
                        window(m,x,L+C-.128,2.72,1.063,2.535,0,heat=False)
                    m.sign(mid,L+C-.116,1.737,str(level+1)+' F   楼梯',2.526,.757,NAVY,size=.31)
                    if level==0:stairs(m,'end.'+str(j),mid,L,H,4.96,L,pi)
                    else:stair_cap(m,mid,L,H-.26,4.96,L,pi)
                    corners.append([(-s*w/2,t)for t in (0,L,L+C)])
            pts=[ [rot(p,s*13.495,2.329,-s*a)for p in seq]for s,seq in zip([-1,1],corners)]
            hub=Polygon([(-7.372,0),(7.372,0),*pts[1],(hub_x+10.2,rear),(hub_x-10.2,rear),*pts[0][::-1]])
            assert hub.is_valid
            m.slab(hub,0.)
            m.slab(hub,H-.12,PLASTER,CEIL,False)
            for s,p in zip((-1,1),pts):
                m.wall((7.372*s,0),p[0],H)
                m.wall(p[2],(hub_x+10.2*s,rear),H)
                m.b(s*6.36,9.2,H*.5,.588,.588,H,'e5d2b7',STONE,hit=True)
                m.b(s*6.36,9.2,.44,.679,.679,.89,'89786a',STONE)
                m.sign(s*6.355,8.844,2.35,'←  楼梯' if s<0 else '楼梯  →',1.242,.311,NAVY)
                bench(m,7.065*s,12.129,3.9,-s*1.19)
            lobby(m,14.74,7.63,H-.29,level,'G',labels)
            lights(m,-8,8,10.7,rear-.113,H-.29,4.164)
            with m.frame(hub_x,rear+17.25,0.,pi):
                lecture(m,labels[1],20.4,17.25,H-.29,style='auditorium' if level else 'lecture',window_side=0)
            m.shot('G-crossing'+str(level),(-3.,6.48,1.67),(6.,17.,1.289),62)
            m.check('hub',[(0,1.23),(0,16.63)])
    return m

def ning():
    # A short right turn from the northern glass bay enters the wing.
    # All classroom floors are north of the open ground-level crossing.
    H=4.16
    m=Model('n','宁学楼 · N 楼',[('1F',0.),('2F',H),('3F',2*H)],1.89,2.619)
    for level in range(3):
        m.level=level
        with m.frame(y=H*level):
            m.floor(-2.28,0,5.081,4.845)
            m.ceiling(-2.28,0,5.081,4.845,H-.208)
            if level==0:m.rim(0,0,4.56,H)
            else:
                m.wall((-2.28,0),(2.28,0),H)
                daylight(m,(0,.117),4.43,2,.89,2.25,pi,False)
            m.wall((2.28,0),(5.081,0),H)
            m.wall((-2.28,0),(-2.28,4.85),H)
            m.wall((-2.28,4.845),(5.081,4.845),H)
            m.sign(.353,4.66,2.07,'教 室   /   楼 梯     →',3.18,.579,NAVY,size=.231)
            bench(m,.02,4.223,2.66)
            pot(m,-1.766,4.13)
            lights(m,-2.24,0,5.081,4.8,H-.208)
            with m.frame(5.081,38.9,0,-pi/2):
                m.floor(0,0,38.9,4.75)
                m.ceiling(0,0,38.9,4.75,H-.208)
                m.wall((0,0),(34.055,0),H)
                daylight(m,(16.73,.109),32.74,9,.856,2.436,pi,False)
                m.wall((0,0),(0,4.75),H)
                m.wall((38.9,0),(38.9,4.75),H)
                lights(m,0,0,38.9,4.75,H-.209)
                bench(m,19.414,.87,3.174,pi)
                pot(m,21.558,.827)
                m.sign(.153,2.44,1.78,'N  /  %d F'%(level+1),2.24,.681,TEAL,pi/2,.32)
                m.zone('hall'+str(level),'带窗走廊',0,0,38.9,4.75,'hall')
                if level<2:stairs(m,'stair.'+str(level),2.564,4.75,H,5.06,10.661)
                else:stair_cap(m,2.564,4.75,H-.211,5.06,10.661)
                if level==1:
                    m.wall((5.1,4.75),(38.9,4.75),H,openings=[(10.,1.6,2.24)])
                    m.door('limit',15.1,4.75,'其他区域未开放',1.60,locked=True)
                else:
                    m.wall((5.1,4.75),(8.3,4.75),H)
                    m.wall((35.3,4.75),(38.9,4.75),H)
                    for j in range(2):
                        base=8.3+j*13.5;tag=(('N114','N116')if not level else ('N335','N337'))[1-j]
                        with m.frame(base+6.75,18.872,0,pi):
                            lecture(m,tag,13.5,14.122,H-.211,style='flat',window_side=1 if j else -1)
                m.shot('N-hall'+str(level),(36.6,2.137,1.615),(2.,2.148,1.56),58)
    return m
