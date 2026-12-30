"""Reusable room components. Coordinates are (x, depth, height)."""
from .model import *
from . import seating

def rail(m,p,q,h0,h1=None,tint=STEEL,glass=False,block=True):
    h1=h0 if h1 is None else h1
    x,d=p;dx,dz=q[0]-x,q[1]-d;length=hypot(dx,dz)
    if length<.01:return
    with m.frame(x,d,0,atan2(dz,dx)):
        n=max(1,ceil(length/1.21))
        for i in range(n+1):
            h=h0+(h1-h0)*i/n
            m.b(i*length/n,0,h+.534,.048,.055,1.068,tint,ALU)
            if not glass and i<n:
                for j in range(1,6):
                    f=(i+j/6)/n
                    m.b(length*f,0,h0+f*(h1-h0)+.513,.021,.032,.89,tint,ALU)
        for y,r in [(1.075,.043),(.106,.028)]:
            m.pipe((0,0,h0+y),(length,0,h1+y),r,tint,ALU)
        if glass:m.quad((0,0,h0+.121),(length,0,h1+.121),(length,0,h1+.988),(0,0,h0+.988),'8dced5',GLASS)
        if block:
            n=1 if abs(h1-h0)<.01 else max(2,ceil(length/.63))
            for i in range(n):
                f=(i+.5)/n
                m.block(length*f,0,h0+(h1-h0)*f+.55,length/n+.026,.087,1.28,shade=False)

def stairs(m,key,x,d,rise,w=4.95,length=10.,a=0,glass=False,colour='c8c6bc'):
    """Two parallel runs sharing a landing. The corridor is at local depth 0."""
    with m.frame(x,d,0,a):
        mid=rise/2
        n=max(10,round(mid/.166));wid=w/2-.138
        u=wid*.5+.076
        run=length-2.
        m.zone(key,'楼梯',-w/2,0,w/2,length,'stair')
        for side in (-1.,1.):
            y=mid*.5 if side<0 else mid*1.5
            m.pad(side*u,run*.5,y,wid+.15,run+.01,-side*mid/run)
            for i in range(n):
                v=(i+.5)*run/n
                top=y-side*(v/run-.5)*mid
                m.b(side*u,v,top-.147,wid,run/n+.002,.294,colour,STONE)
                m.b(side*u,v+side*(run/n*.5-.044),top+.005,wid-.068,.045,.009,'707878',ALU)
                if i in (0,n-1):m.b(side*u,v,top+.009,wid*.87,.111,.012,'d29f4a',STONE)
            low,high=(0.,mid) if side<0 else (rise,mid)
            # Continuous side stringers and rail. No hanging gap at landings.
            for s in (-1.,1.):
                r=side*u+s*wid*.5
                m.quad((r,0,low-.26),(r,run,high-.26),(r,run,high-.042),(r,0,low-.042),'a9a597',STONE)
            rail(m,(side*.079,.03),(side*.079,run),low,high,STEEL,glass)
            rail(m,(side*(w/2-.04),0.),(side*(w/2-.04),run),low,high,STEEL,glass)
        m.floor(-w/2,run,w/2,length,mid,colour,STONE,.23)
        rail(m,(-w/2,length-.038),(w/2,length-.038),mid,glass=glass)
        m.sign(0,length-.19,mid+1.59,str(m.floors[m.level+1][0])+'   ↑',1.44,.65,TEAL,size=.305)
        # Side wall on both edges, no collision boxes spanning the flights.
        if not glass:
            for side in (-1,1):
                m.wall((side*w/2,0),(side*w/2,length),rise,width=.11)
            m.wall((-w/2,length),(w/2,length),rise,width=.15)
            m.b(0,length-.144,mid+2.104,2.43,.093,.224,SILVER,ALU)
            m.b(0,length-.21,mid+2.09,2.28,.068,.159,LIT,LAMP)
            for side in (-1,1):
                m.b(side*1.635,length-.107,mid+1.1,.67,.046,1.79,'adc8d4',PANE)
        if m.level==0:
            # No access under the descending run at this floor.
            m.b(u,0,(rise-.19)*.5,wid,.15,rise-.19,PLASTER,WALL,hit=True)

def stair_cap(m,x,d,H,w,length,a=0,glass=False):
    # Face the opening above the climbing run and return the handrail.
    with m.frame(x,d,0,a):
        if not glass:
            for s in (-1.,1.):m.wall((s*w/2,0),(s*w/2,length),H,width=.11)
            m.wall((-w/2,length),(w/2,length),H)
            m.ceiling(-w/2,0,w/2,length,H)
        rail(m,(-w/2,0),(0.,0),.0,glass=glass)

def window(m,c,d,w,low=1.,ht=2.1,a=0,blind=False,bars=3,heat=True):
    """Recessed reveal, differentiated sashes, daylight and window sill."""
    with m.frame(c,d,low,a):
        m.b(0,0,ht*.5,w+.19,.195,ht+.21,'abb6b8',ALU)
        m.b(0,-.110,ht*.5,w,.037,ht,ICE,PANE)
        if not m.prototype:
            m.glazing.append((m.level,*m.pos(0,-.110),w,ht,m.T[3]))
        m.b(0,-.078,-.074,w+.357,.453,.093,'e4e2d9',STONE)
        for i in range(bars+1):
            m.b((i/bars-.5)*w,-.158,ht*.5,.055,.096,ht+.082,'677681',ALU)
        for y in (0.,ht*.696,ht):m.b(0,-.158,y,w+.064,.091,.065,'647381',ALU)
        if blind:
            for sign0 in (-1,1):
                for i in range(7):
                    m.b(sign0*(w*.5-i*.038),-.238-.046*(i%2),ht*.5-.18,.065,.08,ht+.67,'657587' if i%2 else '78899a',TEXTILE)
        if heat and low>=.79:
            m.b(0,-.135,-low+.395,w*.67,.19,.564,'d2d2cc',ALU)
            for i in range(13):m.b((i-6)*w*.048,-.227,-low+.394,w*.039,.112,.543,'e7e6df',ALU)
            m.block(0,-.145,-low+.34,w*.69,.331,.681)

def daylight(m,w,d,n,y=1.05,ht=2.25,a=0,blind=True):
    with m.frame(w[0],w[1],0.,a):
        for i in range(n):
            window(m,((i+.5)/n-.5)*d,0,d/n*.754,y,ht,blind=blind)

def panel(m,x,d,h,l=1.88,w=.28,a=0):
    m.b(x,d,h-.076,w+.087,l+.087,.091,'9da7aa',ALU,a)
    m.b(x,d,h-.132,w,l,.038,'fff9e9',LAMP,a)

def lights(m,x1,d1,x2,d2,h,pitch=3.86,wide=1.55):
    n=max(1,round((x2-x1)/pitch));k=max(1,round((d2-d1)/pitch))
    for i in range(n):
        for j in range(k):
            panel(m,x1+(i+.5)*(x2-x1)/n,d1+(j+.5)*(d2-d1)/k,h,wide)
def bench(m,x,d,l=2.08,a=0,col=OAK):
    key=f'bench:{l:.4f}:'+col
    m.instance(key,lambda v:seating.bench(v,l,col),x,d,a=a)
    m.block(x,d,.465,l,.497,.93,a)
def fronds(m,x,d,h,size,turn,count=12):
    """A low rosette of folded leaves. Size is the approximate crown radius."""
    colours=('47694b','55824c','759744','39705a','91a956')
    for i in range(count):
        a=turn+2.4*i
        spread=.52+.47*(i%5)/4
        rise=1.13-.64*spread+.13*cos(i*1.733+turn)
        width=.118+.055*sin(i*2.17)**2
        def point(t,side=0.):
            reach=t*spread
            lateral=width*side
            y=rise*t+(.39-.13*spread)*sin(pi*t)-.066*abs(side)
            return (x+size*(reach*cos(a)-lateral*sin(a)),
                    d+size*(reach*sin(a)+lateral*cos(a)),h+y*size)
        root=point(0.)
        tip=point(1.)
        mid,crest=point(.33),point(.71)
        for side in (-1,1):
            left,right=point(.33,side),point(.71,.73*side)
            colour=colours[(i+int(side>0))%len(colours)]
            m.tri(root,mid,left,colour,DIFFUSE)
            m.quad(mid,crest,right,left,colour,DIFFUSE)
            m.tri(crest,tip,right,colour,DIFFUSE)


def pot(m,x,d,s=.75):
    m.cyl(x,d,s*.244,.192*s,.485*s,'dbd3bd',STONE,n=12,r2=.303*s,hit=True)
    m.cyl(x,d,.479*s,.275*s,.031*s,'5a4635',WALL,12)
    m.cyl(x,d,.456*s,.303*s,.043*s,'ebe1ca',STONE,16,r2=.31*s)
    for i in range(5):
        a=i*2.4
        r=.159*s
        height=(.82+.18*cos(a))*s
        u=x+r*cos(a);v=d+r*sin(a)
        m.pipe((x,d,.48*s),(u,v,height),.009*s,'58794b',DIFFUSE,5)
        fronds(m,u,v,height-.013*s,.303*s,a,6)
    fronds(m,x,d,.487*s,.344*s,.7,10)


def display(m,x,d,y,w=.525,c='395b72',a=0):
    with m.frame(x,d,y,a):
        m.b(0,0,.016,w*.43,.186,.028,INK,ALU)
        m.b(0,0,.165,.066,.068,.317,GREY,ALU)
        m.b(0,0,.328,w,.046,w*.596,INK,ALU)
        m.b(0,-.027,.332,w-.028,.016,w*.54,c,DIFFUSE)
        m.b(0,-.181,.016,w*.84,.132,.032,DARK,ALU)
        m.b(w*.556,-.175,.024,.062,.086,.044,INK,ALU)
def chair(m,tone,style=0):
    seating.chair(m,tone,style)
def seat(m,x,d,angle=0,tone='3f6285',style=0,collide=True):
    m.instance('seat-'+str(style)+tone,lambda v:chair(v,tone,style),x,d,a=angle)
    if collide:m.block(x,d,.45,.494,.476,.9,angle)
def table(m,w,l,col,metal=INK,h=.765):
    seating.table(m,w,l,col,metal,h)
def desk(m,x,d,w=1.8,l=.742,col=PALE,a=0,metal=INK):
    k=f'table:{w:.3f}-{l:.3f}'+col+metal
    m.instance(k,lambda v:table(v,w,l,col,metal),x,d,a=a)
    m.block(x,d,.38,w,l,.765,a)
