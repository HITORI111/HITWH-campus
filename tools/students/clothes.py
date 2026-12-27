"""Construction patterns for interchangeable tops, legs and shoes.
Each outfit can be worn on either adult body, independent of activity."""
from students.common import *
from scipy.interpolate import PchipInterpolator
TOPS=['tee','hoodie','track','varsity','shirt','knit','utility','stage','denim']
BOTTOMS=['straight','jogger','cargo','wide','pleats','skort','shorts']
SHOES=['runners','canvas','hikers','loafers']
def shirt_folds(key,strength=1.):
    def fold(points,stations,theta):
        n=points.copy()
        p=stations[:,None];a=theta[None,:]
        f=(.577*np.sin(11*a+.711*p+key)+.264*np.sin(a*17.-.477*p+key*.71)
           +.289*np.sin(p*3.31+1.26*np.cos(a*4.67+key)))*strength
        n[...,0]+=.0041*f*np.cos(a)
        n[...,2]-=.0041*f*np.sin(a)
        n[...,1]+=.0027*f*np.sin(p*.895)
        return n
    return fold
def textile(v,station,theta):
    a=theta[None,:]
    p=station[:,None]
    shade=.954+.031*np.sin(a*7.+p*.59)+.023*np.cos(a*11.-p*.24)
    return shade[...,None]
def top(m,form,style):
    # Top length and shoulder width are independent choices.
    roomy=style in ('hoodie','tee','stage','utility')
    zippered=style in ('track','utility','hoodie','varsity','denim')
    collar=style in ('shirt','knit','denim')
    varsity=style=='varsity'
    sporty=style=='track'
    tee=style in ('tee','stage')
    slim=scale_width(form)
    accent=POP if not varsity else BRIGHT
    loose=.014 if roomy else .0018
    start=.846 if roomy else .892 if style in ('track','denim','varsity','shirt') else .879
    hip=.174+loose
    waist=(.151 if form==0 else .142)+loose
    rib=.169*slim+loose*.36
    radius=.122+loose
    # (y, z, half width, half depth): a sewn body with a rolled hem.
    profile=[(start,.008,hip-.003,radius-.002),(start+.049,.008,hip,radius),
            (start+.071,.009,hip+.0028,radius+.0006),(1.019,.005,hip-.002,radius),
            (1.094,.001,waist,.104+loose),(1.204,-.004,waist+.006,.108+loose),
            (1.293,-.01,rib,.119+loose*.62),(1.363,-.006,.19*slim+loose,.104+.65*loose),
            (1.395,.0,.193*slim+loose*.41,.093),(1.424,.0,.143*slim,.075),
            (1.463,-.004,.072,.063)]
    rows=[(0.,y,z,a,b)for y,z,a,b in profile]
    bindings=['hips']*3+[miter('hips','spine',.56),'spine',miter('spine','chest',.786)]+['chest']*5
    color_tag=DENIM if style=='denim' else TOP
    m.tube(rows,WHITE,bindings,color_tag,38,3,X,curve=shirt_folds(.25,.63 if collar else 1.),shade=textile,shape=.936,fixed=Y)
    # Rib knit hem follows the same rest axes, so it cannot stay behind
    # when the pelvis counter-rotates during a stride.
    m.tube([(0,start-.001,.008,hip+.003,radius+.004),(0,start+.006,.008,hip+.005,radius+.004),
            (0,start+.048,.008,hip+.006,radius+.006)],'d9d7d8','hips',color_tag,30,2,shape=.939)
    if varsity or sporty:
        for offset in [.012,.029]:
            m.tube([(0,start+offset,.008,hip+.0069,radius+.007),(0,start+offset+.0041,.008,hip+.0073,radius+.0076)],
                   WHITE,'hips',accent,28,1,shape=.938)
    for s,key in SIDE:
        arm='arm_'+key;fore='elbow_'+key;hand='hand_'+key
        upper=.061 if not roomy else .071
        lower=.048 if not roomy else .057
        # Loose shoulder cap, slightly gathered sleeves and fitted cuffs.
        lines=[(s*.135,1.426,.0,.019,.032),(s*.156,1.406,-.002,upper*.858,upper*1.18),
               (s*.173,1.375,-.004,upper*1.026,upper*1.2),(s*.191,1.32,.001,upper,upper*1.142),
               (s*.201,1.244,.01,upper*.937,upper*1.052)]
        bind=[miter('chest',arm,.389),miter('chest',arm,.667),arm,arm,arm]
        if tee:
            lines+=[(s*.207,1.213,.013,upper,upper*1.096),(s*.207,1.19,.015,upper*1.01,upper*1.051)]
            bind+=[arm,arm]
        else:
            lines+=[(s*.214,1.143,.022,lower*1.17,lower*1.15),(s*.215,1.118,.026,lower*1.178,lower*1.224),
                   (s*.218,1.082,.024,lower*1.112,lower*1.12),(s*.222,1.042,.011,lower,lower*1.064),
                   (s*.233,.976,-.006,lower*.995,lower*1.06),(s*.238,.941,-.012,lower*1.034,lower*1.031),
                   (s*.239,.913,-.018,lower*.87,lower*.92)]
            bind+=[miter(arm,fore,.283),miter(arm,fore,.566),fore,fore,fore,fore,fore]
        sleeve_tag=BRIGHT if varsity else color_tag
        m.tube(lines,WHITE,bind,sleeve_tag,20,3,X,curve=shirt_folds(1.82*s,.76 if not collar else .35),shade=textile,fixed=Y)
        if tee:
            m.tube([(s*.207,1.191,.015,upper*1.017,upper*1.077),(s*.206,1.208,.013,upper*1.019,upper*1.11)],
                   'd9d4d2',arm,color_tag if style=='tee' else accent,20,1)
            m.tube([(s*.206,1.238,.014,.044,.045),(s*.214,1.129,.022,.035,.037),
                    (s*.216,1.098,.023,.034,.036),(s*.223,1.049,.012,.035,.036),
                    (s*.239,.933,-.012,.026,.028),(s*.241,.889,-.02,.024,.027)],WHITE,
                   [arm,miter(arm,fore,.345),miter(arm,fore,.715),fore,fore,fore],SKIN,15,3)
        else:
            m.tube([(s*.238,.943,-.013,lower,lower*1.063),(s*.241,.891,-.023,.037,.04),
                    (s*.242,.875,-.025,.033,.037)],'e5e4e1',fore,color_tag,16,3)
        if sporty or style=='stage':
            # Two sewn stripes wrap naturally over the shoulder seam.
            for off in [-.014,.012]:
                pts=[(u+s*(rad+.0027),y,z+off)for u,y,z,rad,_ in lines[2:]]
                stem_curve(m,pts,.0056,WHITE,bind[2:],BRIGHT if sporty else POP,5,2,Z)
        if varsity:
            for h in (.894,.912):
                m.tube([(s*.24,h,-.019,.041,.044),(s*.24,h+.0057,-.019,.042,.044)],
                       WHITE,fore,BRIGHT,15,1)
    guide=PchipInterpolator([x[0]for x in profile],np.array(profile)[:,1:],axis=0)
    def front(x,y,d=.0):
        z,w,b=guide(y)
        depth=b*max(.0,1-abs(x/w)**2.17)**.461
        return (x,y,z-depth-d-.005)
    if zippered or style=='shirt':
        path=[front(0.,y,.006)for y,_,_,_ in profile]
        stem_curve(m,path,.0068,'cfcfc9' if style=='shirt' else '394244',bindings,THREAD,6,3)
        if style in ('shirt','varsity','denim'):
            for k,y in enumerate([.951,1.031,1.112,1.196,1.278,1.355,1.41]):
                stud(m,front(0.,y,.014),.0066,.004,GLINT,'hips' if k<2 else 'spine' if k<4 else 'chest')
        else:
            stem_curve(m,[front(.002,y,.013)for y in [1.258,1.338,1.42]],.0017,GLINT,'chest',METAL,5)
            boxlet(m,.0,1.314,front(0.,1.31,.016)[2],.017,.033,.009,GLINT,'chest',METAL)
    if style=='hoodie':
        # Hollow-looking hood, rolled neckline and two independently bound
        # draw cords. These avoid a seam through the hood's shoulder.
        m.ellipsoid((0,1.39,.103),(.164,.113,.069),'d9d8d4','chest',TOP,21,12,(-.22,.0,.0))
        for k in range(2):
            path=[]
            for t in np.linspace(-1.94,1.94,24):
                path.append((.153*sin(t),1.455+.034*cos(t)+k*.017,.092*cos(t)+.009))
            stem_curve(m,path,.024-k*.007,WHITE,'chest',TOP,8,2)
        for s in [-1,1]:
            u=.045*s
            h=1.429
            stud(m,front(u,h,.047),.009,.007,GLINT,'chest')
            thread=[front(u,h,.052),front(u*1.157,1.367,.021),
                    front(u*.827,1.288,.013),front(u*.89,1.249+.022*s,.011)]
            stem_curve(m,thread,.00358,EGGSHELL,'chest',THREAD,6,3)
            v=thread[-1]
            m.stem(v,(v[0],v[1]-.018,v[2]),.0038,INK,'chest',6,BASE)
            line=[front(s*u,y,.009)for u,y in [(.026,1.103),(.075,1.098),(.115,1.01),(.118,.938)]]
            stem_curve(m,line,.0044,'d7d4d1',['spine','spine','hips','hips'],TOP,6)
    elif collar:
        m.tube([(0,1.429,-.005,.083,.064),(0,1.463,-.002,.069,.066),(0,1.485,-.001,.062,.063)],WHITE,
               ['chest','neck','neck'],BRIGHT if style=='knit' else TOP,20,2,shape=.84)
        for side in [-1.,1.]:
            patch(m,[(.035*side,1.476,-.071),(.098*side,1.441,-.067),front(.048*side,1.373,.018),
                     front(.011*side,1.434,.018)],(.0,.31,-1),WHITE,BRIGHT if style=='knit' else TOP,'chest')
            if style=='denim' or style=='shirt':
                l=.052*side;h=.126*side
                patch(m,[front(l,1.329,.009),front(h,1.329,.009),front(h,1.243,.009),
                         front(l,1.243,.009)],(.0,.061,-1.),'d3d8d8',color_tag,'chest')
                stem_curve(m,[front(t*side,1.31,.015)for t in (.052,.088,.126)],.0026,GLINT,'chest',THREAD)
        if style=='knit':
            m.tube([(0,1.437,-.093,.017,.006),(0,1.403,-.113,.012,.006),(0,1.332,-.145,.023,.008),
                    (0,1.243,-.141,.026,.007),(0,1.202,-.135,.003,.002)],WHITE,'chest',POP,7,3)
            for s in [-1.,1.]:
                stem_curve(m,[front(.096*s,1.429,.015),front(.052*s,1.378,.023),
                              front(0.,1.311,.021)],.00929,'c9bfad','chest',TOP,7)
    else:
        m.tube([(0,1.418,-.002,.119,.079),(0,1.446,-.003,.096,.075),
                (0,1.462+(.033 if sporty else .006),-.003,.064,.064)],
               WHITE,'chest',accent if varsity or sporty else color_tag,26,3,fixed=Y)
    if style in ('utility','track'):
        for s in [-1.,1.]:
            path=[front(.143*s,1.139,.007),front(.119*s,1.101,.009),front(.078*s,1.029,.008)]
            stem_curve(m,path,.00612,LINE,['spine','spine',miter('spine','hips',.48)],PANEL,6,3)
            path=[front(.016*s,1.325,.009),front(.086*s,1.331,.014),front(.151*s,1.351,.013)]
            stem_curve(m,path,.00621,WHITE,'chest',BRIGHT if sporty else POP)
    if style in ('tee','stage','varsity','utility'):
        # Original abstract sail emblem, no licensed characters or logos.
        x=.081 if style!='stage' else 0.
        y=1.316
        size=.027 if style!='stage' else .069
        for offset in (0.,.73):
            coords=[(-.83+offset,-.684),(-.23+offset,.871),(.164+offset,.114),(-.357+offset,-.668)]
            patch(m,[front(x+size*u,y+size*v,.021)for u,v in coords],(0,.01,-1.),WHITE,
                  POP if not offset else BRIGHT,'chest')
        stem_curve(m,[front(x+size*u,y+size*v,.014) for u,v in [(-.923,-.939),(.0,-1.001),(.987,-.934)]],
                   size*.094,WHITE,'chest',BRIGHT,5,3,Y)

def trousers(m,form,style):
    skirt=style in ('pleats','skort')
    short=style=='shorts'
    loose=style=='wide'
    cargo=style=='cargo'
    socks=style in ('jogger','skort')
    waist=.155 if form else .156
    m.tube([(0,1.027,.007,.151,.098),(0,.962,.013,waist,.106),
            (0,.895,.016,.162,.105),(0,.858,.013,.142,.097),
            (0,.838,.013,.102,.077)],'e8e8ea','hips',LOWER,28,3,shape=.944)
    if skirt:
        length=.603 if style=='pleats' else .627
        # Independent front and rear fans follow the leading thigh or hip,
        # never pulling the centre seam in opposite directions.
        n=96
        p=np.linspace(0,tau,n+1)
        rows=[];ns=[];bindings=[];uv=[]
        for j in range(11):
            a=j/10
            # Keep pleats inside the hem until the actual waist seam.
            # A constant early flare breaks through thin knitted tops.
            t=max(.0,min(1.,(a-.26)/.74))
            fall=t*t*(3.-2.*t)
            angular=24.*p+.117*np.sin(p*13.)
            notch=.739*np.sin(angular)+.318*np.sin(2.*angular)
            width=.142+.102*fall+.017*notch*fall
            depth=.097+.064*fall+.014*notch*fall
            y=.982+(.97*length-.982)*a+.0046*np.cos(6.*p)*a
            x=np.cos(p)*width;z=-np.sin(p)*depth+.01-.017*a
            rows.append(np.column_stack([x,y,z]))
            ns.append(np.column_stack([x/width,.151+0.*p,(z-.01)/depth]))
            uv.append(np.column_stack([p/tau,p*0.+a]))
            joint=[]
            for angle in p:
                v=.5+.5*np.tanh(3.941*sin(angle))
                blend=min(1.,max(.0,(a-.249)/.75))**.863
                joint.append(m.rig.influence({'hips':1.-blend,'hem_front':v*blend,'hem_back':(1.-v)*blend}))
            bindings.append(joint)
        from figurekit import surface_normals
        verts=np.asarray(rows)
        ideal=unit(np.asarray(ns))
        nrm=surface_normals(verts,ideal)
        ids,weights=(np.asarray([[b[k] for b in row]for row in bindings])for k in (0,1))
        shade=(.86+.108*np.cos(p*24))[None,:,None]*np.ones_like(verts)
        m.grid(verts,nrm,np.array(uv),shade,LOWER,(ids,weights))
        for i in (1,2):
            a=verts[-1]+vec(0,.014*i,0)
            b=a+vec(0,.005,0)
            edge=np.stack([a,b])*[1.011,1.,1.011]
            m.grid(edge,np.stack([ideal[-1],ideal[-1]]),np.asarray(uv[-2:]),WHITE,
                   BRIGHT if i==1 else POP,(np.stack([ids[-1],ids[-1]]),np.stack([weights[-1],weights[-1]])))
    for sign,key in SIDE:
        hip='thigh_'+key;knee='knee_'+key;foot='ankle_'+key
        def leg(rows,tag,bind,tint=WHITE,fold=.0,sections=18):
            m.tube([(sign*u,h,z,w,d)for u,h,z,w,d in rows],tint,bind,tag,sections,3,X,fixed=Y,
                   curve=shirt_folds(1.32*sign,fold)if fold else None,shade=textile if tag!=SKIN else None)
        seam=miter(hip,knee,.391)
        below=miter(hip,knee,.756)
        if short or skirt:
            # Legs below the hem, independently selectable tall socks.
            rows=[(.093,.734,.003,.056,.064),(.096,.638,-.008,.056,.06),
                  (.096,.559,-.011,.051,.05),(.097,.511,-.016,.047,.051),
                  (.098,.477,-.008,.043,.043),(.099,.398,.011,.049,.056),
                  (.099,.339,.018,.048,.051),(.099,.269,.021,.038,.04),
                  (.098,.142,.019,.029,.033),(.098,.082,.018,.029,.036)]
            leg(rows,SOCK if style=='pleats' else SKIN,[hip,hip,hip,seam,below,knee,knee,knee,knee,foot],
                '292937' if style=='pleats' else WHITE)
            if style!='pleats':
                high=.406 if socks else .207
                leg([(.099,high,.014,.052 if socks else .037,.058 if socks else .048),
                    (.099,high-.047,.016,.052 if socks else .037,.056 if socks else .048),
                    (.098,.129,.019,.03,.035),(.098,.076,.017,.029,.033)],BRIGHT,[knee,knee,knee,foot])
                if socks:
                    for offset in [.019,.031]:
                        leg([(.099,high-offset,.015,.053,.059),(.099,high-offset-.006,.015,.053,.059)],POP,knee)
            if short or skirt:
                h=.602 if short else .626
                leg([(.081,.936,.011,.073,.089),(.088,.845,.017,.084,.092),
                      (.094,.772,.006,.076,.078),(.096,h,.0,.066,.07)],LOWER,[miter('hips',hip,.427),hip,hip,hip],fold=.49)
        else:
            v=.022 if loose else .009 if cargo else .0
            calf=.045 if style=='jogger' else .068+v
            rows=[(.079,.962,.014,.077,.091),(.081,.893,.013,.078,.089),
                  (.088,.811,.011,.084+v*.44,.094),(.089,.738,.002,.076+v*.591,.087+v*.5),
                  (.094,.599,-.009,.067+v,.078+v),(.097,.529,-.015,.066+v,.076+v),
                  (.097,.488,-.01,.066+v,.068+v),(.098,.449,-.001,.061+v,.069+v),
                  (.099,.329,.015,.061+v,.071+v),(.099,.229,.021,.056+v,.065+v),
                  (.098,.172,.018,calf+.005,calf+.012),(.098,.135,.014,calf,calf+.009)]
            leg(rows,LOWER,[miter('hips',hip,.18),miter('hips',hip,.588),hip,hip,hip,seam,below,knee,knee,knee,knee,knee],
                fold=.72 if cargo else .878 if loose else .517,sections=22)
            leg([(.098,.172,.017,calf+.002,calf+.01),(.098,.136,.013,calf+.007,calf+.013),
                 (.098,.121,.011,calf+.006,calf+.009)],LOWER,knee,'d4d3d1',sections=15)
            if style=='jogger':
                for depth in (.0,.011):
                    pts=[(sign*(w+u+.002),h,z+depth)for u,h,z,w,d in rows[2:10]]
                    stem_curve(m,pts,.00351,WHITE,[hip,hip,hip,seam,below,knee,knee,knee],BRIGHT,5,1,Z)
            if cargo:
                boxlet(m,.166*sign,.681,.001,.037,.168,.128,'f3f2ec',hip,LOWER)
                boxlet(m,.184*sign,.743,.001,.014,.047,.134,'d8d8d3',hip,LOWER)
                for z in (-.04,.04):m.ellipsoid((.193*sign,.737,z),(.003,.005,.005),GLINT,hip,METAL,7,5)

def shoes(m,style):
    boot=style in ('hikers','canvas')
    platform=style=='hikers'
    for sign,key in SIDE:
        x=sign*.098;foot='ankle_'+key
        top=.191 if boot else .129
        # Shoe silhouettes are traced from sole to heel cup and toe box.
        def base(shift,r,tag,tint=WHITE):
            data=[(x,.012+shift,-.04,.049,.119),(x,.018+shift,-.04,.052+r,.127),
                  (x,.038+shift,-.04,.054+r,.129),(x,.052+shift,-.04,.053+r,.126)]
            m.tube(data,tint,foot,tag,18,2,shape=.703,fixed=Y)
        base(-.011,.001,SOLE,'e5e3dc' if not platform else '53504d')
        if platform:base(.006,.001,SOLE,'666468')
        y=.041 if not platform else .057
        m.tube([(x,y,-.043,.054,.124),(x,y+.028,-.041,.054,.123),
                (x,y+.047,-.023,.049,.102),(x,y+.081,.013,.044,.069),
                (x,max(y+.087,top),.017,.038,.056)],WHITE,foot,SHOE,18,3,shape=.866,fixed=Y)
        if boot:
            m.tube([(x,top-.024,.017,.043,.057),(x,top+.001,.016,.044,.059)],'373937' if platform else 'd2d2d2',foot,SHOE,18,1)
        m.ellipsoid((x,y+.059,-.043),(.034,.031,.043),'f5f0e0',foot,SHOE,12,6,(.63,.0,.0))
        if style!='loafers':
            for j in range(5):
                z=-.102+j*.013
                yy=y+.049+.0092*j
                m.stem((x-.027,yy,z),(x+.027,yy+.004,z+.005),.00345,WHITE,foot,BRIGHT,6)
                for side in [-1,1]:
                    m.ellipsoid((x+.028*side,yy-.003,z),(.0041,.0039,.0042),GLINT,foot,METAL,7,4)
            for s in (-1.,1.):
                stem_curve(m,[(x+s*.051,y+.021,-.102),(x+s*.054,y+.042,-.067),(x+s*.05,y+.074,.057)],
                           .00577,WHITE,foot,POP,6,2,Y)
                m.stem((x+s*.054,y+.036,-.047),(x+s*.045,y+.075,-.007),.006,WHITE,foot,BRIGHT,5)
        else:
            boxlet(m,x,y+.07,-.081,.086,.014,.041,'684536',foot,SHOE)
            m.oval((x,y+.081,-.085),(.019,.008),.0023,'cbac69',foot,METAL,(1.38,0,0),13)
        boxlet(m,x,y+.039,.073,.042,.067,.017,'dcd7cb',foot,POP)

def build(book,r):
    for form in range(2):
        for label in TOPS:
            m=Mesh(r);top(m,form,label)
            book.add('shirt_%d_%s'%(form,label),m,group='shirt',form=form)
        for label in BOTTOMS:
            m=Mesh(r);trousers(m,form,label)
            book.add('lower_%d_%s'%(form,label),m,group='lower',form=form)
    for label in SHOES:
        m=Mesh(r);shoes(m,label)
        book.add('shoe_'+label,m,group='shoe')
