"""Shared details at human scale. All desks and bedding are invented."""
from math import sin, cos, pi
from .model import ALU, WOOD, LINEN, STONE, TEXTILE, LAMP, DARK, IVORY, STEEL, TRIM, WHITE, NAVY, WINE, TEAL

INKS = ('3f6374','c07557','e4c686','687a5e','dacbb2','405679','904849','a5bbc0')
CLOTH = ('749da7','a7b9cb','b09278','779184','687d9c','d6b18c')
def books(m,x,d,h,n,seed=0,detail=False):
    for i in range(n):
        w=.044
        height=.217+.041*cos((i+seed)*2.67)
        z=d+.01*sin(i*3+seed)
        u=x+i*w
        m.b(u,z,h+height/2,w-.002,.157,height,INKS[(i*3+seed)%len(INKS)],LINEN)
        if detail:
            for offset in (.034,height-.026):
                m.b(u,z-.08,h+offset,.038,.004,.009,'f4ecd8',LINEN)
            m.b(u,z-.081,h+.064,.027,.005,.036,'e8e0cc',LINEN)

def plant(m,x,d,h,scale=1.,seed=0):
    with m.frame(x,d,h):
        r=.113*scale
        m.cyl(0,0,.081*scale,r*.79,.162*scale,'c07351' if seed%2 else 'e2c795',STONE,9,r2=r)
        m.cyl(0,0,.152*scale,r*1.09,.038*scale,'d29a72' if seed%2 else 'f2dfba',STONE,9)
        m.cyl(0,0,.173*scale,r*.92,.008,'594f3f',LINEN,9)
        for i in range(11):
            a=i*2.4+seed
            t=(.21+.09*cos(i*1.7))*scale
            r=(.11+.065*sin(i*2.1))*scale
            def point(u,v,e):
                return (u*r*cos(a)-v*scale*sin(a),u*r*sin(a)+v*scale*cos(a),.17*scale+e*t)
            root=point(.05,0,0);tip=point(1.26,0,.63+.27*cos(i))
            ridge=point(.53,0,.83)
            shade=('4d804e','729548','3c754f','618e5c')[i%4]
            for side in (-1,1):
                wing=point(.54,.042*side,.54)
                m.tri(root,wing,ridge,shade,LINEN)
                m.tri(wing,tip,ridge,shade,LINEN)

def tumbler(m,x,d,h,tone='daab55'):
    m.cyl(x,d,h+.112,.041,.224,tone,LINEN,10)
    m.cyl(x,d,h+.221,.042,.028,'435761',ALU,10)
    m.cyl(x,d,h+.243,.041,.021,IVORY,ALU,10)

def laptop(m,x,d,h,detail=True):
    with m.frame(x,d,h):
        m.b(0,0,.009,.351,.254,.018,'879195',ALU)
        m.b(0,.023,.021,.324,.149,.007,'263442',LINEN)
        m.b(0,-.082,.021,.111,.053,.004,'acb2ae',ALU)
        if detail:
            for j in range(5):
                m.b(0,-.042+j*.029,.025,.324,.002,.002,'71787c',ALU)
        # Open screen tipped away from the user with a simple seaside wallpaper.
        def face(x0,x1,y0,y1,gap,tone,kind=LINEN):
            def p(a,b):return (a,.106+.195*b-gap,.016+b)
            m.quad(p(x0,y0),p(x1,y0),p(x1,y1),p(x0,y1),tone,kind)
        face(-.174,.174,0,.22,0,DARK)
        face(-.163,.163,.025,.208,.004,'498199',LAMP)
        face(-.163,.163,.025,.098,.006,'28506b',LAMP)
        for i in range(5):
            u=-.163+.0652*i
            m.tri((u,.115,.105),(u+.0652,.115,.105),(u+.021,.112,.129+.024*cos(i)),'354d61',LINEN)
        if detail:
            for i in range(3):face(.053+i*.008,.087-i*.008,.066+i*.009,.068+i*.009,.011,'9dbdc5',LINEN)
            for i in range(12):
                def sun(j):return (.069+.018*cos(pi*j/6),.12,.17+.018*sin(pi*j/6))
                m.tri((.069,.12,.17),sun(i),sun(i+1),'fdd79a',LAMP)

def notes(m,x,d,h,a=0.):
    with m.frame(x,d,h,a):
        m.b(0,0,.01,.338,.232,.02,'506b78',LINEN)
        for sign in (-1,1):
            m.b(.083*sign,0,.023,.16,.224,.013,'fbf6e8',LINEN)
            for j in range(7):
                m.b(.083*sign,.08-.021*j,.031,.089 if j==6 else .12,.002,.002,'88847d',LINEN)
        m.b(.106,-.064,.037,.009,.14,.01,'2b4e60',ALU,-.21)

def curtain(m,x,d,h,width,height,tone,folds=10):
    for i in range(folds):
        def pt(j,y):
            return (x+width*((j/folds)-.5)*(1. if y>0 else .88), d+.029*(-1)**j, h+height*y)
        m.quad(pt(i,0),pt(i+1,0),pt(i+1,1),pt(i,1),tone,TEXTILE)
        m.quad(pt(i,.049),pt(i+1,.049),pt(i+1,.065),pt(i,.065),'b4bec2',LINEN)

def drying_rail(m,x,d,h,w,seed=0):
    """Tension rod, hanger hooks, a short-sleeved shirt and folded towels."""
    with m.frame(x,d,h):
        m.b(0,0,0,w,.04,.039,'c6cecb',ALU)
        for s in (-1.,1.):m.b(w*.449*s,0,.127,.031,.036,.253,STEEL,ALU)
        for j in range(3):
            u=(j-1)*min(.53,w*.286)
            with m.frame(u,.011*(-1)**j,0,-.16 if j==1 else .131):
                m.b(0,0,-.058,.018,.02,.14,IVORY,ALU)
                for s in (-1,1):
                    m.pipe((0,0,-.103),(.218*s,0,-.203),.009,IVORY,ALU,4)
                m.b(0,0,-.205,.439,.019,.016,IVORY,ALU)
                if j==1:
                    col=CLOTH[seed%len(CLOTH)]
                    m.quad((-.193,-.018,-.217),(-.154,-.033,-.913),(.172,-.01,-.901),(.186,-.018,-.217),col,TEXTILE)
                    for y in (-.841,-.81):m.b(.005,-.034,y,.324,.01,.012,'e9dede',LINEN)
                elif j==seed%2*2:
                    tone=('f2ede0','53798b','b57868','566d83')[seed%4]
                    for s in (-1,1):
                        m.quad((0,-.021,-.158),(.18*s,-.03,-.183),(.197*s,-.058,-.741),(0,-.038,-.752),tone,TEXTILE)
                        m.quad((.18*s,-.03,-.183),(.31*s,-.01,-.296),(.235*s,-.012,-.408),(.17*s,-.046,-.361),tone,TEXTILE)
                    m.b(0,-.031,-.171,.123,.012,.026,'acc1c9',LINEN)

def desk_fan(m,x,d,h,tone='dde0d7',radius=.143):
    """Small oscillator with blade guard, rear motor and weighted base."""
    with m.frame(x,d,h):
        r=radius
        m.b(0,.027,.014,r*1.46,r*.96,.028,tone,LINEN)
        m.b(0,.05,r*.75,.041,.041,r*1.38,tone,ALU)
        with m.frame(0,0,r*1.65):
            m.pipe((0,.0,0),(0,.101,0),r*.344,STEEL,ALU,10)
            for j in range(16):
                a=j*pi/8;b=(j+1)*pi/8
                def p(t,w,v):return r*w*cos(t),v,r*w*sin(t)
                m.pipe(p(a,1.,0),p(b,1.,0),.005,tone,ALU,4)
                m.pipe((0,-.061,0),p(a,1.,0),.0028,tone,ALU,3)
                if j%4==0:m.quad((0,-.02,0),p(a,.67,-.011),p(b,.86,-.009),p(b+.39,.72,-.009),'6796aa',LINEN)
            m.pipe((0,-.059,0),(0,-.069,0),r*.195,tone,LINEN,9)

def stool(m):
    m.b(0,0,.429,.341,.345,.057,'ae7447',WOOD)
    for s in (-1,1):
        for t in (-1,1):
            m.b(.131*s,.131*t,.212,.033,.033,.414,'7a6551',WOOD)
            m.b(.131*s,.131*t,.026,.038,.038,.049,DARK,ALU)
        m.b(0,.13*s,.142,.274,.027,.035,'925531',WOOD)
        m.b(.13*s,0,.296,.029,.277,.037,'925531',WOOD)

def quilt(m,x,d,h,seed=0):
    """Raised pillow, folded quilt with rounded drop and sewn stripe."""
    with m.frame(x,d,h):
        m.b(0,0,.049,.866,1.92,.098,'dce4df',TEXTILE)
        m.b(0,-.68,.153,.626,.401,.111,'ede8d8',TEXTILE,.026)
        col=CLOTH[seed%6]
        for i in range(9):
            left=-.424+.094*i;right=left+.094
            def p(x,v,t=0):return (x,v,.217-.207*x*x+.012*sin(x*14.+v*5.+seed)+t)
            m.quad(p(left,.053),p(left,.92),p(right,.92),p(right,.053),col,TEXTILE)
            m.quad((left,.053,.097),(right,.053,.097),p(right,.053),p(left,.053),col,TEXTILE)
            m.quad(p(left,.162,.008),p(left,.211,.008),p(right,.211,.008),p(right,.162,.008),'d1dad0',TEXTILE)
        m.b(0,.484,.112,.848,.862,.039,col,TEXTILE)
        for side in (-1.,1.):
            x=.423*side
            m.quad((x,.053,.098),(x,.921,.098),(x,.921,.18),(x,.053,.18),col,TEXTILE)
        m.b(.0,.914,.138,.842,.012,.079,col,TEXTILE)

def desk_things(m,theme):
    """Origin on a worktop, +d faces the wall."""
    if theme==0:
        laptop(m,-.052,-.014,0)
        tumbler(m,.213,.079,0)
    elif theme==1:
        notes(m,.02,-.091,0,-.076)
        m.cyl(-.181,.074,.059,.047,.118,'39556b',LINEN,9)
        for i in range(5):
            m.pipe((-.182,.073,.079),(-.185+.026*(i-2),.072+.022*sin(i),.211-.009*i),.005,INKS[i],LINEN,5)
    elif theme==2:
        desk_fan(m,.129,.018,0)
        m.b(-.125,-.05,.022,.195,.258,.043,NAVY,LINEN,.13)
    else:
        for k in range(3):
            m.b(-.043,.053,.021+.042*k,.222,.264,.041,INKS[k+theme],LINEN,.07*k)
            m.b(-.043,.053,.023+.042*k,.221,.265,.026,'edead5',LINEN,.07*k)
        tumbler(m,.206,-.036,0,'648675')
