"""Dormitory kit, in metres. Room labels are game identifiers.
Photo features are separated from hypothetical bay assignments.
"""
from .fixtures import *
from . import belongings as props, six_beds, stack

H=3.207
TURQ='508691'
SLATE='4b677c'
CUPBOARD='4368a0'
PORCELAIN='f3f2eb'
SEA='547b8e'
BIRCH='d1ab7f'

def arch(m,x,d,width,h=2.812,low=.748,heat=True):
    with m.frame(x,d):
        r=width/2
        spring=h-r
        m.b(0,0,(low+spring)/2,width,.049,spring-low,'d6e1e7',PANE)
        for i in range(18):
            a,b=pi*i/18,pi*(i+1)/18
            def v(t,r,k):return (r*cos(t),k,spring+r*sin(t))
            m.tri((0,0,spring),v(a,r,.0),v(b,r,.0),'d8e7eb',PANE)
            m.quad(v(a,r+.107,-.071),v(b,r+.107,-.071),v(b,r-.035,-.071),v(a,r-.035,-.071),'e3e7e3',ALU)
            m.quad(v(a,r-.035,-.071),v(b,r-.035,-.071),v(b,r-.035,.04),v(a,r-.035,.04),STEEL,ALU)
        for u in [-r,0,r]:
            m.b(u,-.064,(low+spring)*.5,.087,.084,spring-low,IVORY,ALU)
        for y in [low,(spring-low)*.432+low,spring]:m.b(0,-.066,y,width+.123,.084,.078,IVORY,ALU)
        m.b(0,-.101,low-.057,width+.264,.32,.097,TRIM,STONE)
        if heat:radiator(m,0,-.142,width*.85)

def radiator(m,x,d,width=1.046):
    m.b(x,d,.327,width,.174,.563,'cbcfc8',ALU)
    for i in range(14):
        m.b(x+(i-6.5)*width/14,d-.101,.322,width*.041,.123,.54,'edece2',ALU)
    m.block(x,d,.325,width,.424,.648)

def bunk(m,style,sgn):
    # Inward along the bed, with the ladder on the aisle side.
    modern=style==14
    steel='e7ebee' if modern else 'b8bdb7'
    front='769ab7' if modern else '456595' if style==12 else '7492a2'
    for t in [-1,1]:
        for u in [-1,1]:
            m.b(t*.447,u*.989,.948,.054,.054,1.893,steel,ALU)
            m.b(t*.447,u*.989,.032,.064,.064,.065,GREY,ALU)
        m.b(.0,t*.983,1.766,.927,.066,.097,steel,ALU)
        m.pipe((-.439,t*.984,2.184),(.439,t*.984,2.184),.025,steel,ALU)
        for x in [-.434,0.,.434]:m.b(x,t*.984,1.974,.029,.029,.424,steel,ALU)
    m.b(0,0,1.792,.949,2.009,.131,steel,ALU)
    props.quilt(m,0,0,1.858,(style+sgn)%6)
    x=-sgn*.444
    m.pipe((x,-.916,2.186),(x,.357,2.186),.026,steel,ALU)
    for v in (-.916,-.588,-.261,.065,.357):m.b(x,v,1.974,.036,.036,.424,steel,ALU)
    for v in [.484,.903]:
        m.pipe((-sgn*.704,v,.014),(x,v,1.845),.027,steel,ALU)
        m.pipe((x,v,1.841),(x,v,2.184),.026,steel,ALU)
    for i in range(6):
        m.b(-sgn*(.685-i*.041),.693,.18+i*.28,.089,.424,.032,'b0b7b3',ALU)
    m.b(0,.626,.877,.818,.614,1.707,'abad9f',ALU)
    m.b(-sgn*.414,.626,.887,.039,.586,1.589,front,LINEN)
    m.b(-sgn*.438,.802,.916,.043,.03,.19,SILVER,ALU)
    m.b(0,-.356,.769,.862,1.274,.071,BIRCH,WOOD)
    m.b(0,-.351,.646,.802,1.261,.161,front,LINEN)
    for t in [-1,0,1]:
        m.b(-sgn*.401,-.349+t*.417,.657,.033,.147,.031,SILVER,ALU)
    m.b(sgn*.298,-.318,1.211,.233,1.254,.037,BIRCH,WOOD)
    m.b(sgn*.374,-.319,1.179,.059,1.253,.863,IVORY,LINEN)
    with m.frame(sgn*.268,-.322,0,-sgn*pi/2):
        props.books(m,-.497,0,1.23,11 if sgn==1 else 9,style+sgn,True)
        props.books(m,.164,0,1.23,6,style,True)
    for v in (-.93,.257):m.b(sgn*.267,v,1.443,.211,.035,.481,BIRCH,WOOD)
    m.b(sgn*.298,-.328,1.674,.233,1.254,.034,BIRCH,WOOD)
    m.b(-sgn*.251,-.327,.421,.343,.367,.069,'b2b4a8',LINEN)
    for i in [-1,1]:
        m.b(-sgn*.251,-.327+i*.145,.218,.268,.031,.434,STEEL,ALU)
    if modern:m.b(-sgn*.496,.617,1.392,.018,.293,.147,WHITE)

SAND='bfaa81'
def bedroom(m,key,w,l,style=6):
    if style==6:
        x0,d0=six_beds.furnish(m,key,w)
        m.instance('six.patina.'+str(round(w,3)),lambda b:six_beds.old_room(b,w,l,sum(key.encode())),0,0)
    else:
        x0,d0=-(w*.5-.638),1.297
        n=2 if l>5.06 else 1
        for side in (-1,1):
            for j in range(n):
                x=side*(w*.5-.638)
                d=1.297+2.14*j
                m.instance('bed.%d.%d'%(style,side),lambda b:bunk(b,style,side),x,d)
                theme=(j*2+(side>0)+sum(key.encode()))%4
                m.instance('desktop.'+str(theme),lambda b:props.desk_things(b,theme),x,d-.331,.805,-side*pi/2)
                m.block(x-side*.112,d,.982,1.225,2.052,2.069)
                m.block(x-side*.667,d+.665,.847,.197,.531,1.734)
        m.sections[-1].update(occupants=2*n,upper=2*n,lower=0,stools=2*n)
    m.b(0,l*.5,H-.34,.395,.395,.053,'f0ebdc',LAMP)
    panel(m,0,1.729,H,1.231)
    if l>4.2:panel(m,0,4.229,H,1.231)
    with m.frame(x0,d0):
        m.b(.189,-.076,1.62,.132,.659,.056,'c3c8c9',ALU)
        with m.group('fx.'+key+'.light'):
            m.b(.189,-.076,1.572,.137,.584,.041,LIT,LAMP)
            m.b(-.394,.647,1.289,.068,.049,.064,'f9db94',LAMP)
        m.target(key+'.light',.697,0,1.391,'lamp','床下阅读灯',data={'on':'床下阅读灯已开启','off':'床下阅读灯已关闭','bulb':m.pos(.113,-.056,1.473)})
    if key in ('A0.0','La1','L2','R1'):
        m.shot('desk.'+key,(.027,1.635,1.419),(x0,1.333,1.115),61.)
        m.shot('aisle.'+key,(-.085,.202,1.488),(-.047,l-.359,1.292),68.)
        if style==6:
            m.shot('stools',(.576,4.982,1.413),(x0,2.393,1.084),65.)
            m.shot('bunks',(-.459,.29,1.548),(1.11,2.695,1.198),71.)
    if style==12 and l>=6.22:
        cut=l-1.184
        m.wall((-w/2,cut),(w/2,cut),H,openings=[(w/2,1.05,2.25)],width=.103)
        m.door(key+'.balcony',0,cut,'',1.05,2.25,style='glass')
        for s in (-1.,1.):
            window(m,s*(w*.257+.237),cut-.098,w*.249,.784,1.476,heat=True)
        arch(m,0,l-.157,1.839,2.79,.347,False)
        m.instance('balcony.hangers',lambda b:props.drying_rail(b,0,0,0,2.42,2),0,l-.717,2.876)
        m.instance('sill.plant',lambda b:props.plant(b,0,0,0,.92),-.744,l-.342,.342)
        m.shot('arches.'+key,(0,l-3.571,1.492),(0,l,1.42),64)
    elif style==14:
        private(m,key,w,l)
    else:
        window(m,0,l-.147,min(w*.698,2.218),.961,1.628,0,True)
        m.b(0,l-.278,2.851,1.198,.223,.323,IVORY,ALU)
        m.b(0,l-.404,2.796,1.017,.029,.067,STEEL,ALU)
        if style==13:m.b(0,l-.452,2.831,.117,.014,.059,'7396ab',ALU)
        for sign in [-1,1]:
            m.instance('bed.curtain',lambda b:props.curtain(b,0,0,.0,.373,2.14,'758d9a'),sign*.979,l-.505,.612)
        m.instance('sill.plant',lambda b:props.plant(b,0,0,0,.92),.662,l-.341,.935)
        m.b(0,l-.447,2.713,2.599,.061,.055,STEEL,ALU)
    m.shot('beds.'+key,(.112,.419,1.51),(-.594,min(4.47,l),1.411),73)
    m.shot('back.'+key,(-.153,min(4.856,l-.644),1.582),(.29,.624,1.234),71)

def shower(m,x,d):
    with m.frame(x,d):
        m.pipe((0,0,.127),(0,0,2.129),.024,SILVER,ALU)
        m.pipe((.0,0,2.129),(0,-.204,2.14),.029,SILVER,ALU)
        m.cyl(0,-.226,2.086,.122,.079,STEEL,ALU,12,r2=.066)
        m.b(0,-.029,1.111,.262,.117,.112,SILVER,ALU)
        m.b(.26,-.363,.012,.182,.177,.029,STEEL,ALU)
        for j in range(4):m.b(.201+.042*j,-.363,.031,.023,.144,.008,INK)
def wc(m,x,d):
    with m.frame(x,d):
        m.b(0,0,.031,.455,.762,.069,PORCELAIN,BATH)
        m.b(0,.018,.071,.269,.526,.009,'637981',ALU)
        for s in [-1,1]:
            for i in range(8):m.b(.174*s,(i-3.5)*.061,.074,.057,.031,.018,'c8cbc9',ALU)
            m.b(s*.147,.286,.085,.153,.087,.07,PORCELAIN,BATH)
        m.cyl(0,.17,.078,.084,.016,'445b65',ALU,14)
        m.b(.0,.641,.891,.398,.216,.316,IVORY,BATH)
        m.b(.0,.683,.384,.091,.096,.771,GREY,ALU)
def private(m,key,w,l):
    cut=l-1.976
    assert w>4 and cut>4.75
    m.wall((-w/2,cut),(w/2,cut),H,openings=[(w/2,1.171,2.169)],width=.116)
    m.door(key+'.bath',0,cut,'卫浴',1.171,2.169,style='blue')
    m.b(0,l-.111,1.46,w-.173,.129,2.912,'d3ddd9',BATH)
    m.b(0,l-1.023,.011,w-.131,1.81,.021,'adb7b5',BATH)
    shower(m,w*.291,l-.274)
    wc(m,-w*.311,l-.984)
    m.b(.737,l-.662,1.166,.067,1.111,2.311,'8aa5ad',GLASS,hit=True)
    m.b(0,l-.417,.833,.897,.511,.168,WHITE,BATH,hit=True)
    m.b(0,l-.413,.921,.651,.308,.018,'91a2a6',ALU)
    m.b(0,l-.228,1.155,.056,.061,.39,SILVER,ALU)
    m.b(0,l-.286,1.324,.054,.211,.056,SILVER,ALU)
    m.b(0,l-.208,1.891,.913,.041,.899,'87a0a7',ALU)
    outlet(m,key+'.tap',0,l-.48,1.282,.911)
    panel(m,.0,l-.984,H,.794)
    m.shot('private.'+key,(0,cut+.242,1.551),(1.226,l,.996),72)
def outlet(m,key,x,d,y,base):
    with m.group('fx.'+key):
        m.cyl(x,d,(y+base)*.5,.013,y-base,'99d2e5',DIFFUSE,6)
        m.cyl(x,d,base+.009,.063,.016,'add8e6',DIFFUSE,9)
    m.target(key,x,d-.394,1.173,'tap','水龙头',reach=1.836,data={'on':'水龙头已打开','off':'水龙头已关好'})
def sinks(m,key,w,l,style=6,washer=False):
    m.b(0,l/2,.009,w-.203,l-.174,.016,'bbbdb6',BATH)
    m.b(0,l-.112,1.37,w-.219,.099,2.748,'e9e6df',BATH)
    if style==12:arch(m,0,l-.228,min(1.846,w*.48))
    else:window(m,0,l-.291,w*.635,.951,1.619,heat=not washer)
    dist=l-1.96 if washer else l-1.315
    n=max(3,int(dist/.869))
    for s in (-1,1):
        with m.frame(s*(w/2-.179),dist/2+.673,0,-s*pi/2):
            m.b(0,0,1.163,l-.276,.179,2.326,'e6e4da',BATH)
            m.b(0,-.414,.632,dist,.712,.112,'e8e3de',STONE,hit=True)
            m.b(0,-.764,.751,dist,.096,.249,PORCELAIN,STONE)
            m.b(0,-.146,.746,dist,.111,.241,PORCELAIN,STONE)
            m.b(0,-.417,.686,dist-.076,.466,.014,'c4c5bc',STONE)
            for j in range(3):
                m.b(dist*(j-1)*.488,-.474,.338,.094,.557,.679,TILE,BATH)
            if s>0:
                m.b(0,-.111,1.777,dist+.094,.066,.794,'d4d2c6',ALU)
                for j in range(n):
                    m.b(dist*((j+.5)/n-.5),-.154,1.778,dist/n-.012,.041,.743,'92a7b2',ALU)
                    m.b(dist*((j+.5)/n-.5),-.172,1.744,dist/n-.032,.027,.059,'c5d4d7',DIFFUSE)
            for j in range(n):
                u=dist*((j+.5)/n-.5)
                m.b(u,-.251,1.062,.061,.349,.054,SILVER,ALU)
                m.b(u,-.401,1.012,.079,.08,.108,STEEL,ALU)
                m.b(u,-.228,1.127,.129,.056,.041,SILVER,ALU)
                m.cyl(u,-.401,.692,.052,.012,'485256',ALU,10)
                if j==n//2 or j==0 or j==n-1:outlet(m,key+'.tap.'+('r' if s>0 else 'l')+str(j),u,-.401,.978,.711)
        if washer:
            x=s*.611
            m.b(x,l-.789,.588,.81,.833,1.123,'ebece3',ALU,hit=True)
            m.b(x,l-.789,.173,.838,.856,.209,'798083',ALU)
            m.b(x,l-.789,1.167,.849,.847,.111,'6b777a',ALU)
            m.b(x,l-.728,1.228,.763,.611,.051,'57717f',ALU)
            m.b(x,l-1.134,1.246,.673,.134,.033,'354347',ALU)
            for k in range(5):m.b(x+.089*k-.171,l-1.152,1.271,.054,.054,.014,IVORY,ALU)
            name=key+'.washer.'+('r' if s>0 else 'l')
            with m.group('fx.'+name):
                m.b(x,l-1.222,1.146,.373,.038,.069,'52ffa7',LAMP)
            m.target(name,x,l-1.319,1.166,'washer','洗衣机',data={'on':'洗衣机已启动','off':'洗衣机已停止'})
    panel(m,0,l*.561,H,1.276)
    m.shot('sinks.'+key,(.0,.47,1.492),(.0,l-.654,1.296),67)
def sanitary(m,key,w,l,bath=False):
    m.b(0,l*.5,.007,w-.244,l-.182,.015,'b8c3bf',BATH)
    m.b(0,l-.156,1.396,w-.173,.217,2.819,'d3d9d7',BATH)
    n=max(2,int((w-.234)/1.168))
    W=(w-.212)/n
    cut=l-1.749
    m.wall((-w/2+.106,cut),(w/2-.106,cut),2.184,'bfc6c0',
            [((i+.5)*W,.971,2.046)for i in range(n)],.098,trim=False)
    for j in range(n):
        x=(j+.5)*W-w/2+.106
        m.door(key+'.stall.'+str(j),x,cut,'',.971,2.046,style='silver')
        m.doors[-1]['title']='淋浴间' if bath else '隔间'
        if j+1<n:m.b(x+W/2,l-.921,1.166,.063,1.61,2.029,'b8c1bd',LINEN,hit=True)
        if bath:shower(m,x,l-.295)
        else:wc(m,x,l-1.041)
    if not bath:
        for i in range(3):
            with m.frame(-w/2+.144,.776+i*.925,0,pi/2):
                m.b(0,-.042,.842,.387,.173,.938,WHITE,BATH)
                m.b(0,-.221,.481,.469,.401,.326,IVORY,BATH,hit=True)
                m.b(0,-.295,.642,.333,.187,.016,'a2b0b1',ALU)
                m.b(0,-.154,1.072,.172,.073,.129,GREY,ALU)
                m.b(.394,-.29,.871,.033,.631,1.041,'a1b0b3',LINEN)
                m.block(.39,-.29,.952,.054,.643,1.167)
    else:
        for j in range(3):
            bench(m,-w/2+.573,.81+j*1.033,.944,pi/2)
    panel(m,0,1.791,H,1.216)
    panel(m,0,l-.97,H,w*.744,.258,pi/2)
    m.shot('stalls.'+key,(w*.161,.42,1.586),(-.49,l,1.122),68)

def study(m,key,w,l):
    daylight(m,(0,l-.148),w-.458,4,.86,1.784,0,False)
    for j in [-1,0,1]:
        m.b(w*j*.301,l*.5,H-.116,.302,l,.228,'e5e5df')
    for i in [-1,1]:
        for j in [-1,1]:
            x=j*w*.224;z=l*.5+1.217*i
            desk(m,x,z,w*.292,.899,'dbba88',metal='4b5b60')
            m.b(x,z,1.023,w*.287,.052,.512,'b0bfc6',LINEN)
            for s in [-1,1]:
                for k in ([-1,0,1] if w>8. else [0]):seat(m,x+.884*k,z+.631*s,pi if s>0 else .0,'54727b')
            m.b(x-.543,z+.239,.787,.234,.276,.035,'527f92',LINEN,.14)
            panel(m,x,z,H-.103,.319,2.)
            m.b(x,z,1.323,w*.283,.064,.056,STEEL,ALU)
    m.b(0,l-.23,2.616,.391,.082,.213,INK)
    m.label(0,l-.292,2.619,'08:00',.121,'ffaf81',dist=12.)
    m.target(key+'.study',-w*.062,l/2-1.212,1.024,'study','自习座位',data={'line':'自习室    ·    请保持安静'})
    m.shot('study.'+key,(.0,.586,1.623),(-1.97,4.751,1.165),69)
def dispenser(m,key,x,d,a=0):
    with m.frame(x,d,0,a):
        m.b(0,0,1.014,.761,.721,2.019,'27323a',ALU,hit=True)
        m.b(0,-.342,1.267,.673,.067,.838,'586368',ALU)
        m.b(0,-.564,.903,.727,.417,.051,'912d32',ALU)
        m.b(0,-.526,1.693,.736,.431,.432,'354451',ALU)
        m.b(0,-.747,1.746,.286,.041,.113,'628feb',LAMP)
        for u in [-.161,.161]:
            m.cyl(u,-.631,1.446,.034,.141,SILVER,ALU)
            m.b(u,-.74,1.594,.091,.043,.056,WINE if u>0 else BLUE,ALU)
        m.target(key,.0,-.841,1.354,'water','直饮水机',data={'line':'已接一杯水'})
        m.block(0,-.549,1.408,.696,.415,1.079)
def room(m,key,title,width,depth,kind,style=6):
    h=H
    w=width
    l=depth
    if kind=='limit':title='楼梯间'
    label=title if kind!='bed' else '寝 室'
    m.zone(key,title,-w/2,0,w/2,l,{'wash':'wash','study':'study','limit':'stair'}.get(kind,'room'))
    door=1.17 if kind=='bed' else 1.543
    m.wall((-w/2,0),(w/2,0),h,'eaeae2',[(w*.5,door,2.203)],width=.151)
    m.door(key,0.,0.,label,door,2.203,style='glass' if kind=='study' else 'blue' if style in (12,13,14) else 'oak')
    for side in [-1,1]:
        m.b(side*(w+door)*.25,-.101,.611,(w-door)*.5-.16,.067,1.081,'89a6b5' if style==6 else 'a8b7b9',LINEN)
        m.b(side*(w+door)*.25,-.149,1.171,(w-door)*.5-.13,.051,.051,SLATE,ALU)
        m.wall((side*(w*.5-.039),0),(side*(w*.5-.039),l),h,width=.085)
    m.wall((-w/2,l),(w/2,l),h)
    if kind=='limit':
        stack.stairwell(m,key,w,l)
        return
    with m.group('class.'+key):
        if kind=='bed':bedroom(m,key,w,l,style)
        elif kind=='study':study(m,key,w,l)
        elif kind in ['wash','laundry']:sinks(m,key,w,l,style,kind=='laundry')
        elif kind in ['wc','showers']:sanitary(m,key,w,l,kind=='showers')
        elif kind=='gym':gym(m,key,w,l)
        elif kind=='foyer':
            for j in range(3):arch(m,(j-1)*w/3.,l-.196,1.974)
            for x in [-w*.229,0,w*.229]:m.b(x,.5*l,H-.152,.279,l,.311,IVORY)
            for d in [l*.262,l*.723]:
                m.b(0,d,H-.119,w,.34,.247,IVORY)
                for s in [-1.,1.]:panel(m,s*w*.157,d,H-.234,1.332)
            m.shot('arches.'+key,(-.317,.735,1.532),(1.193,l,1.233),73)

def row(m,side,k,d1,d2,depth,style=6,kind='bed',title='',hall=1.469):
    labels={'bed':'寝室','wash':'洗漱间','wc':'卫生间','study':'自习室','showers':'淋浴间',
        'gym':'健身区','laundry':'洗衣房','foyer':'活动室','limit':'上层暂未开放'}
    with m.frame(side*hall,(d1+d2)/2,0,-side*pi/2):
        room(m,k,title or labels[kind],d2-d1,depth,kind,style)

def corridor(m,length,style,prefix=''):
    m.zone(prefix+'walk','走廊',-1.469,0,1.469,length,'hall')
    for i in [-1,1]:
        m.b(i*1.19,length*.5,.007,.099,length,.013,'6f7676',STONE)
        m.b(i*1.326,length*.5,H-.121,.259,length,.241,'e2e3de')
    count=max(2,round(length/4.184))
    for j in range(count):
        z=(j+.5)*length/count
        panel(m,0,z,H,.927,.286,pi/2)
        if j%3==1:
            m.b(.0,z+1.971,H-.164,2.944,.217,.327,'ecebe6')
    m.shot('corridor.'+prefix,(.09,.884,1.589),(.21,length*.681,1.493),55)

def six(west=False):
    m=Model('d6w' if west else 'd6e','六公寓 · '+('西区' if west else '东区'),[('1F',0.)],1.916,2.418)
    l=55.423 if west else 60.216
    a,b=(26.44,32.69) if west else (30.241,34.791)
    stack.plates(m,7.133,l,a+.114,b-.114,-1,H,'b9b7ac')
    with m.group('upper.rim'):m.b(0,0,H/2,m.entry[0]+.02,.152,H,PLASTER)
    m.rim(.0,.0,14.263,H)
    corridor(m,l,6,'main')
    deep=5.663
    row(m,1,'study',0,11.465,deep,kind='study',title='西自习室' if west else '东自习室')
    row(m,-1,'bath1',0,5.842,deep,kind='wash')
    row(m,-1,'wc1',5.842,11.465,deep,kind='wc')
    # One wash block per section, split by the through lobby and west hall.
    sections=[(11.465,26.44,4),(32.69,l,6)] if west else [(11.465,30.241,5),(34.791,l,7)]
    for j,(a,b,n) in enumerate(sections):
        for side in (-1,1):
            if j==1 and side==-1 and west:
                row(m,-1,'bath2',a,a+5.002,deep,kind='wash')
                row(m,-1,'wc2',a+5.002,a+10.118,deep,kind='wc')
                left,count=a+10.118,3
            else:left,count=a,n
            for i in range(count):
                code=('A' if side<0 else 'B')+str(j)+'.'+str(i)
                row(m,side,code,left+(b-left)*i/count,left+(b-left)*(i+1)/count,deep)
    a,b=sections[0][1],sections[1][0]
    with m.frame(0,a):
        wide=b-a
        m.zone('cross','西厅' if west else '层厅',-7.02,0,7.02,wide,'lobby')
        with m.frame(-1.469,wide/2,0,pi/2):
            room(m,'stairs','上层暂未开放',wide,deep,'limit')
        m.wall((7.13,0),(7.13,wide),H)
        window(m,6.998,wide*.5,wide*.71,.717,1.947,-pi/2,heat=False)
        m.sign(1.675,.212,2.263,'西   厅' if west else '东   厅',1.446,.48,NAVY,pi)
        bench(m,6.446,wide*.493,wide*.517,-pi/2)
        dispenser(m,'water',2.736,wide-.535)
        panel(m,4.116,wide*.559,H,1.498)
        m.shot('cross',(-.271,.669,1.552),(5.718,wide*.473,1.214),70)
    m.wall((-1.469,l),(1.469,l),H)
    window(m,0,l-.144,1.79,.873,1.776)
    return m

def twelve():
    # Frontages are set from projected corners of the two unequal wings.
    m=Model('d12','十二公寓',[('1F',.0)],1.966,2.316)
    front=9.887
    m.floor(-29.846,0,30.889,front,tone='aaa79f',k=STONE)
    m.ceiling(-29.846,0,30.889,front,H)
    m.rim(.0,.0,14.072,H)
    with m.group('upper.rim'):m.b(0,0,H/2,m.entry[0]+.02,.152,H,PLASTER)
    m.wall((-4.48,front),(-19.822,front),H)
    m.wall((4.48,front),(20.876,front),H)
    m.wall((-29.846,0),(-29.846,front),H)
    m.wall((30.889,0),(30.889,front),H)
    m.zone('hall','拱窗前厅',-29.76,0,30.77,front,'lobby')
    with m.frame(0,front):
        room(m,'reading','拱窗厅',8.96,6.594,'foyer',12)
        m.floor(-4.48,0,4.48,6.594,tone='928f86',k=STONE)
        m.ceiling(-4.48,0,4.48,6.594,H)
    lights(m,-29.322,0,30.273,front,H,4.28,1.352)
    for s in [-1.,1.]:
        x=-21.29 if s<0 else 22.344
        end=61.995 if s<0 else 55.321
        n=12 if s<0 else 11
        outer=-29.846 if s<0 else 30.889
        m.wall((s*7.036,0),(outer,0),H)
        m.wall((x+1.468*s,front),(outer,front),H)
        for j in range(6):
            with m.frame(s*(8.913+j*3.646),.149,0,pi):
                arch(m,0,0,1.746)
        for j in range(4):
            u=s*(4.771+j*6.71)
            m.b(u,3.152,1.599,.356,.377,H,'ebe9e6',WALL,hit=True)
            m.b(u,front*.5,H-.122,.386,front,.246,'dbdbd2')
        for d in [3.115,7.18]:
            m.b(x*.667,d,H-.156,29.75,.406,.313,IVORY)
        for j in range(2):bench(m,s*(10.826+j*4.352),front-.764,3.135)
        m.sign(x,front-.883,2.579,'左 侧 走 廊' if s<0 else '右 侧 走 廊',2.164,.455,NAVY)
        m.sign(s*3.494,front-.246,1.681,'←  洗漱间' if s<0 else '洗衣房  →',1.751,.524,SLATE)
        with m.frame(x,front):
            length=end-front;label='L' if s<0 else 'R'
            bay=n//2
            stack.plates(m,8.544,length,bay*length/n+.114,(bay+1)*length/n-.114,1,H,'beb9b0')
            m.wall((-1.469,length),(1.469,length),H)
            arch(m,0,length-.18,1.875)
            corridor(m,length,12,label)
            for side in (-1,1):
                for i in range(n):
                    start=i*length/n;finish=(i+1)*length/n
                    use='bed'
                    if i==0:use=('wash' if s<0 else 'laundry') if side<0 else 'wc'
                    if i==n//2 and side==1:use='limit'
                    if side<0 and i==n-2:use='laundry' if s<0 else 'wash'
                    row(m,side,label+('a' if side<0 else 'b')+str(i),start,finish,7.075,12,use)
        m.shot('lobby.'+label,(s*.966,3.71,1.562),(x,4.97,1.459),62)
    m.shot('twelve',(-19.443,7.159,1.51),(-20.883,25.883,1.343),66)
    return m

def gym(m,key,w,l):
    daylight(m,(0,l-.151),w-.33,5,.337,2.516,0,False)
    m.b(0,l*.51,.017,w-.261,l-.217,.027,'bcbfc1',LINEN)
    lights(m,-w*.5,.16,w*.5,l-.133,H,3.27,1.542)
    for s in [-1.,1.]:
        m.b(w*.317*s,l*.639,1.575,.575,.577,H,IVORY,WALL,hit=True)
        m.b(w*.317*s,l*.639,.091,.63,.617,.181,'888c8c',STONE)
        m.b(w*.317*s,l*.639,H-.247,.738,.739,.503,IVORY)
        m.b(w*.317*s,l*.26,H-.132,.553,l*.56,.265,TRIM)
        m.b(w*.4*s,l*.72,H-.127,1.25,.79,.249,'d1d8d6',ALU)
        for k in range(8):
            m.b(w*.4*s,l*.72+.083*(k-3.5),H-.259,1.052,.031,.041,'71878d',ALU)
        with m.frame(s*2.007,2.77,0,pi if s<0 else 0):
            m.block(0,0,.58,1.674,2.458,1.181)
            for edge in [-1,1]:
                m.b(0,.789*edge,.087,1.177,.099,.096,INK,ALU)
                m.b(edge*.553,.743,.946,.095,.099,1.81,INK,ALU)
                m.b(edge*.558,.693,1.301,.133,.223,.111,BRASS,ALU)
                m.pipe((edge*.617,.601,1.369),(edge*.811,.601,1.369),.214,DARK,LINEN,16)
                m.pipe((edge*.63,.601,1.369),(edge*.819,.601,1.369),.091,STEEL,ALU,16)
            m.pipe((-.984,.601,1.369),(.984,.601,1.369),.029,SILVER,ALU)
            m.b(0,0,.265,.113,1.741,.223,DARK,ALU)
            m.b(0,-.166,.478,.473,1.517,.137,'252d34',LINEN)
            m.b(0,-.845,.456,.506,.444,.091,'303c45',LINEN)
            m.cyl(0,-.588,.379,.14,.179,STEEL,ALU,10)
    m.target(key+'.bench',.86,2.518,1.167,'gym','训练凳',data={'line':'健身区    ·    训练凳与器械架'})
    m.shot('gym',(-.222,.603,1.554),(1.006,l-.389,1.817),73)
def lifts(m,x,d,a):
    with m.frame(x,d,0,a):
        for u in [-1.262,1.262]:
            m.b(u,0,1.278,1.931,.193,2.543,'646f75',ALU,hit=True)
            for side in [-1,1]:
                m.b(u+.416*side,-.116,1.202,.817,.087,2.362,'b7bfc1',ALU)
                m.b(u+.894*side,-.161,1.261,.084,.148,2.489,SILVER,ALU)
            m.b(u,-.148,2.654,.589,.067,.19,INK)
            m.label(u,-.193,2.666,'1  F',.099,'e6b985')
        m.b(0,-.177,1.119,.224,.131,.449,GREY,ALU)
        m.label(0,-.262,1.146,'–',.128,'ffae7e')
        m.target('lifts',0,-.309,1.187,'notice','电梯',data={'line':'当前仅开放首层，电梯暂不运行。'})
def tower(number,bank=None):
    # 13A/B: entry near the right end of the long block. 14A/B/C:
    # near the left. Do not centre the lobby on a repeating corridor.
    low=number==13
    key='d13' if low else 'd14'
    m=Model(key,'十三公寓' if low else '十四公寓',[('1F',0.)],1.61 if low else 1.76,2.32)
    direction=-1 if low else 1
    length=31.312 if low else 32.681
    across=10.722 if low else 11.582
    width=19.99 if low else 21.912
    gap=3.928
    xmin=-gap if low else -6.658
    xmax=8.062 if low else gap
    m.floor(xmin,0,xmax,width,tone='d8d5cb')
    m.ceiling(xmin,0,xmax,width,H)
    m.rim(0,0,7.856,H)
    beyond=xmax if low else xmin
    m.wall((beyond,0),(-direction*gap,0),H)
    if bank:
        # The shaft supplies the frame, moving panels, display and car.
        m.wall((beyond,0),(beyond,width),H,openings=[(r['y'],1.74,2.516)for r in bank])
        for r in bank:
            m.block(r['x'],r['y'],1.246,.076,1.776,2.492)
    else:m.wall((beyond,0),(beyond,width),H)
    m.wall((xmin,width),(xmax,width),H,openings=[(-xmin,1.618,2.191)])
    m.door('stairs',0,width,'楼梯封闭 · 请乘客梯' if bank else '上层暂未开放',1.618,2.191,style='silver',locked=True)
    if not bank:lifts(m,beyond+direction*.193,across+.461,-pi/2 if low else pi/2)
    m.zone('hall','首层门厅',xmin,0,xmax,width,'hall')
    for x in (direction*2.91,-direction*3.219):
        for d in [3.4,width-3.481]:
            m.b(x,d,1.604,.547,.551,H,'dedad0',STONE,hit=True)
            m.b(x,d,.182,.609,.609,.359,'797976',STONE)
    lights(m,xmin+.159,0,xmax-.159,width,H,3.074)
    with m.frame(beyond+direction*.197,4.36,0,-pi/2 if low else pi/2):
        window(m,0,0,4.573,.466,2.341,heat=False)
        bench(m,.0,-.731,3.926,0,'ad835f')
    with m.frame(beyond+direction*.207,width-3.564,0,-pi/2 if low else pi/2):
        dispenser(m,'water',-.776,-.472)
        m.sign(.841,-.166,1.672,'直 饮 水',1.283,.409,TEAL,size=.186)
    m.shot('tower',(.0,1.386,1.592),(beyond*.464,across,1.704),71)
    m.shot('lift',(-beyond*.157,across-1.09,1.552),(beyond,across+.186,1.582),66)
    m.sign(direction*1.841,across+1.884,2.501,'←   寝室    /    淋浴间' if low else '寝室    /    健身区   →',2.978,.462,NAVY,size=.188)
    for j in [-1,1]:m.b(direction*1.841+j*1.214,across+1.884,2.959,.031,.037,.501,STEEL,ALU)
    with m.frame(direction*gap,across,0,-direction*pi/2):
        a=across-1.532;b=width-across
        left,right=(a,b) if low else (b,a)
        m.floor(-left,.0,right,length,tone='c4c6bf')
        m.ceiling(-left,.0,right,length,H)
        m.wall((-1.469,length),(1.469,length),H)
        window(m,0,length-.181,1.868,.834,1.873)
        corridor(m,length,number,'res')
        for side in [-1,1]:
            depth=(left if side<0 else right)-1.469
            # First-floor utility rooms are wider than the sleeping bays.
            if low:
                uses=['showers','wash','bed','bed','bed','bed'] if side<0 else ['laundry','wc','bed','bed','bed','bed','bed']
            else:
                uses=['laundry','wash','bed','bed','bed','bed'] if side<0 else ['gym','bed','bed','bed','bed']
            sizes={'gym':10.073,'laundry':4.96,'wash':5.091,'showers':8.56,'wc':4.747}
            take=(length-sum(sizes.get(t,0.) for t in uses))/uses.count('bed')
            assert take>3.623,(number,take)
            start=0.
            for j,kind in enumerate(uses):
                end=start+sizes.get(kind,take)
                row(m,side,('L' if side<0 else 'R')+str(j),start,end,depth,number,kind)
                start=end
    m.wall((direction*gap,.0),(direction*gap,1.534),H)
    return m
