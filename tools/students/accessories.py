"""Independent wearables. All expressions and graphics are original."""
from students.common import *
GLASSES=['none','round','square','shade']
GEAR=['none','phones','studs','clips']
BAGS=['none','ruck','sling','guitar','satchel']
BADGES=['none','union','club','library']

def glasses(m,style):
    shade=style=='shade'
    wire='242b35' if style!='round' else '9d7852'
    for s,label in SIDE:
        center=vec(s*.035,1.625,-.119)
        width=.028 if not shade else .033
        height=.0223 if style=='round' else .0191
        q=np.linspace(0,tau,26)
        exponent=1. if style=='round' else .538
        x=width*np.sign(np.cos(q))*abs(np.cos(q))**exponent
        y=height*np.sign(np.sin(q))*abs(np.sin(q))**exponent
        pos=np.column_stack([x,y,.31*s*x])
        rim=pos+center
        m.tube([(*p,.00196 if not shade else .0031)for p in rim],wire,'head',METAL,7,1,Z,ends=False)
        if shade:
            for i in range(len(q)-1):m.plane([center,rim[i],rim[i+1]],'30404d','head',TINT)
        stem_curve(m,[(s*.062,1.633,-.109),(s*.084,1.634,-.086),(s*.088,1.635,-.029),
                     (s*.09,1.626,-.007),(s*.091,1.609,.003)],.00227,wire,'head',METAL)
    stem_curve(m,[(-.009,1.632,-.123),(.0,1.636,-.126),(.009,1.632,-.123)],.00183,wire,'head',METAL,6,2,Y)

def headset(m,kind):
    if kind=='phones':
        for j in range(2):
            path=[]
            for a in np.linspace(.0,pi,21):
                path.append((.114*cos(a),1.616+.172*sin(a),-.0+.012*j))
            stem_curve(m,path,.00934,INK if not j else WHITE,'head',BASE if not j else POP,8,1,Z)
    for s,k in SIDE:
        if kind=='phones':
            m.ellipsoid((s*.104,1.614,-.004),(.024,.05,.045),INK,'head',BASE,14,10,flat=.866)
            m.ellipsoid((s*.121,1.614,-.003),(.017,.048,.043),WHITE,'head',POP,14,9,flat=.824)
            m.oval((s*.139,1.614,-.003),(.023,.029),.0029,GLINT,'head',METAL,(0.,1.57,.0),17)
            m.stem((s*.139,1.604,-.004),(s*.139,1.624,-.004),.0032,GLINT,'head',METAL,6)
        if kind=='studs':
            m.oval((s*.089,1.572,-.011),(.012,.014),.00189,'c3a574','head',METAL,(.0,s*.51,.0),17)
            stud(m,(s*.089,1.562,-.013),.004,.0035,WHITE,'head',POP)
        if kind=='clips':
            # Four-point enamel pins near the temple.
            a=vec(s*.072,1.686,-.096)
            for i in range(8):
                def tip(j):
                    r=.00671 if j%2 else .0156
                    return a+vec(cos(j*pi/4),sin(j*pi/4),.31*cos(j*pi/4)*s)*r
                m.plane([a-vec(0,0,.004),tip(i),tip(i+1)],WHITE,'head',POP if i%3 else BRIGHT)

def bag(m,style):
    if style in ['ruck','satchel']:
        soft=style=='ruck'
        d=.193 if soft else .182
        z=.202 if soft else .181
        tag=PACK
        x0=.0;y0=1.183;w=.314;h=.438
        boxlet(m,x0,y0,z,w,h,d,WHITE,'chest',tag)
        boxlet(m,x0,y0,z+.02,w-.017,h-.024,d-.015,'d1d5d1','chest',tag)
        boxlet(m,.0,1.126,z+d*.52,.282,.223,.061,'e4e8e9','chest',tag)
        if soft:
            for s in (-1,1):
                boxlet(m,.155*s,1.073,z,.058,.181,.136,'212e3b','chest',PANEL)
        # Zip curves and webbing pull loops.
        for i in range(2):
            path=[(-.143,1.182,z+.071*i),(-.136,1.364,z+.066*i),(-.077,1.398,z+.059*i),
                  (.077,1.398,z+.059*i),(.136,1.364,z+.066*i),(.143,1.182,z+.071*i)]
            stem_curve(m,path,.00578,INK,'chest',BASE,7,3,Z)
            boxlet(m,.146,1.182,z+.049*i,.015,.057,.012,'ceccbb','chest',METAL)
        stem_curve(m,[(-.04,1.388,z),(-.036,1.421,z),(.036,1.421,z),(.04,1.388,z)],
                   .00986,'c4c2c2','chest',tag)
        if not soft:
            boxlet(m,0,1.28,z+d*.741,.294,.179,.023,'383533','chest',PANEL)
            for s in (-1,1):
                boxlet(m,.087*s,1.183,z+d*.748,.031,.197,.019,'98754f','chest',BASE)
                boxlet(m,.087*s,1.151,z+d*.824,.04,.047,.013,'b29c72','chest',METAL)
        else:
            boxlet(m,.0,1.099,z+d*.691,.083,.041,.006,WHITE,'chest',POP)
            boxlet(m,.0,1.23,z+d*.738,.233,.009,.015,'ede7da','chest',THREAD)
    if style=='sling':
        boxlet(m,.159,.962,.142,.216,.239,.131,WHITE,'hips',PACK)
        boxlet(m,.172,1.01,.199,.211,.11,.056,'d8d8d8','hips',PACK)
        boxlet(m,.172,.999,.227,.027,.084,.016,WHITE,'hips',POP)
        rows=[(.196,1.01,.14,.017),(.026,1.299,.147,.015),(-.128,1.429,.067,.017),
              (-.121,1.456,.0,.017),(-.123,1.421,-.082,.018),(-.047,1.312,-.151,.018),
              (.056,1.187,-.137,.018),(.154,1.046,-.078,.018),(.19,1.014,.039,.017),(.194,.979,.117,.018)]
        m.tube(rows,'313a46',['hips','chest','chest','chest','chest','chest','spine','hips','hips','hips'],BASE,9,3)
        boxlet(m,.066,1.169,-.148,.039,.063,.025,'a9aaa8','spine',METAL)
        return
    if style=='guitar':
        # Padded instrument case follows an offset diagonal. It is not
        # glued to the profile of any particular student.
        controls=[(-.157,.803,.219,.065,.061),(-.149,.836,.219,.133,.076),
                   (-.116,.971,.211,.164,.092),(-.071,1.099,.201,.108,.076),
                   (-.041,1.187,.195,.123,.093),(-.012,1.286,.188,.103,.077),
                   (.041,1.394,.184,.058,.059),(.222,1.795,.182,.052,.048),
                   (.246,1.912,.174,.061,.051),(.271,1.971,.172,.032,.039)]
        m.tube(controls,'d8d9d7','chest',PACK,17,3,shape=.809)
        for side in [-1.,1.]:
            pts=[(x+r*side*.991,y,z+.021)for x,y,z,r,h in controls]
            stem_curve(m,pts,.0069,'beafa4','chest',THREAD,6,3)
        boxlet(m,-.102,1.02,.296,.14,.202,.041,'333943','chest',BASE)
        for j in range(3):boxlet(m,-.113+.031*j,.968,.319,.014,.044+.019*j,.008,WHITE,'chest',POP)
        m.oval((.047,1.38,.253),(.037,.05),.0043,WHITE,'chest',POP,(.02,.0,-.39))
    # Two weight-bearing straps running over the shoulders.
    for s in (-1.,1.):
        points=[(.144*s,1.041,.096),(.167*s,1.155,-.035),(.142*s,1.267,-.094),
                (.131*s,1.356,-.104),(.118*s,1.421,-.073),(.102*s,1.458,.0),
                (.106*s,1.428,.089),(.097*s,1.358,.156),(.092*s,1.31,.206)]
        joints=['spine','spine','chest','chest','chest','chest','chest','chest','chest']
        m.tube([(*p,.024,.011)for p in points],'dad9d7',joints,PACK,8,3,X)
        boxlet(m,s*.153,1.236,-.091,.048,.033,.028,'252d32','chest',PANEL)

def badge(m,kind):
    ink={'union':'315d8b','club':'b65744','library':'267868'}[kind]
    for s in (-1.,1.):
        m.tube([(s*.072,1.469,-.036,.0078,.004),(s*.071,1.407,-.111,.0071,.004),
               (s*.042,1.30,-.159,.0071,.004),(s*.005,1.209,-.147,.0068,.004)],ink,'chest',BASE,6,3)
    stud(m,(.0,1.209,-.149),.009,.004,'b7b3ad','chest')
    boxlet(m,0.,1.152,-.144,.069,.098,.011,'eceae1','chest',BRIGHT)
    boxlet(m,0.,1.185,-.152,.063,.019,.008,ink,'chest',BASE)
    boxlet(m,-.015,1.15,-.152,.018,.023,.006,'788a98','chest',BASE)
    for i in range(3):
        boxlet(m,.012,1.159-.008*i,-.152,.024-.002*i,.0036,.006,LINE,'chest',BASE)
    boxlet(m,.0,1.119,-.152,.039,.004,.006,ink,'chest',BASE)
def build(book,r):
    for slot,parts,function in [('frames',GLASSES,glasses),('extra',GEAR,headset),
                                ('bag',BAGS,bag),('badge',BADGES,badge)]:
        for name in parts[1:]:
            m=Mesh(r);function(m,name)
            book.add(slot+'_'+name,m,group=slot)
