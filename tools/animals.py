"""Original skinned wildlife in the campus coordinate frame.
Black swan references: 25 in the aerial set, 43 and 48 in the snow set.
All joints and polygons are constructed here; plumage uses layered vanes.
"""
from figurekit import Collection,Mesh,Rig,X,Y,Z,miter,rot,unit,vec,rgb
from math import pi,tau,cos,sin
from random import Random
import numpy as np

def swan(book):
    r=Rig('cygnus')
    r.joint('keel',None,(0,.098,.0))
    spine=[(0,.097,-.228,.123,.134),(0,.188,-.323,.087,.088),
           (0,.297,-.363,.065,.067),(0,.405,-.349,.052,.053),
           (0,.502,-.316,.045,.045),(0,.596,-.303,.041,.042),
           (0,.681,-.323,.041,.042),(0,.748,-.361,.041,.04),
           (0,.788,-.418,.046,.043),(0,.787,-.463,.052,.057),
           (0,.774,-.492,.047,.043)]
    neck=['keel']
    for j,i in enumerate((1,3,5,7,8)):
        neck.append(r.joint('neck'+str(j),neck[-1],spine[i][:3]))
    head=r.joint('head',neck[-1],(0,.78,-.46))
    for sign,tag in [(-1,'l'),(1,'r')]:
        r.joint('wing_'+tag,'keel',(sign*.109,.159,-.139))
        r.joint('hip_'+tag,'keel',(sign*.069,.042,.035))
        r.joint('paddle_'+tag,'hip_'+tag,(sign*.09,-.115,.109))
    r.joint('train','keel',(0,.14,.343))
    rng=Random(9243)
    m=Mesh(r)
    black='1d1f24'
    def scale(p,s,a):
        lit=(.836+.15*np.sin(p[:,:,1]*5.3))*(1.+.124*np.cos(p[:,:,0]*33+p[:,:,2]*26))
        return lit[...,None]
    m.tube([(0,.016,.529,.013,.014),(0,.069,.421,.102,.075),(0,.087,.302,.171,.125),
            (0,.109,.125,.212,.163),(0,.107,-.083,.196,.176),(0,.125,-.255,.159,.152),
            (0,.132,-.349,.109,.094),(0,.126,-.398,.028,.032),(0,.126,-.406,.008,.009)],
            '27282e',['train','train',miter('train','keel',.87)]+['keel']*6,1,24,3,shade=scale)
    flow=['keel',neck[1],miter(neck[1],neck[2],.28),neck[2],miter(neck[2],neck[3],.441),
          neck[3],miter(neck[3],neck[4],.42),neck[4],neck[5],head,head]
    m.tube(spine,black,flow,1,18,4,shade=scale)
    m.ellipsoid((0,.782,-.492),(.058,.063,.091),'242527',head,1,20,14,(.133,0,0))
    # Tapered coral bill with the distinct pale subterminal bar.
    bill=[(0,.761,-.545,.046,.031),(0,.752,-.572,.041,.029),(0,.727,-.613,.032,.022),
          (0,.715,-.651,.034,.018),(0,.713,-.663,.032,.017),(0,.71,-.681,.024,.012),(0,.709,-.689,.009,.006)]
    m.tube(bill[:4],'cb332d',head,3,16,3)
    m.tube(bill[3:5],'f4e7d5',head,3,16,1)
    m.tube(bill[4:],'db4735',head,3,16,3)
    m.tube([(0,.73,-.552,.032,.012),(0,.711,-.612,.03,.006),(0,.705,-.673,.024,.005)],
           '962925',head,3,10,2)
    for sign,tag in [(-1.,'l'),(1.,'r')]:
        m.ellipsoid((sign*.023,.760,-.592),(.005,.0032,.012),'5c2422',head,0,9,5,(-.44,.05*sign,.0))
        m.ellipsoid((sign*.050,.798,-.523),(.006,.0088,.011),'683327',head,2,13,8)
        m.ellipsoid((sign*.053,.798,-.524),(.006,.007,.008),'0d111a',head,2,12,6)
        m.ellipsoid((sign*.059,.802,-.527),(.0019,.0017,.0021),'f9e3ca',head,5,7,4)
        wing='wing_'+tag
        m.tube([(sign*.091,.164,-.262,.014,.011),(sign*.135,.188,-.178,.07,.056),
                (sign*.139,.205,-.058,.091,.089),(sign*.145,.218,.106,.092,.11),
                (sign*.114,.223,.269,.088,.119),(sign*.078,.246,.394,.064,.086),
                (sign*.052,.269,.477,.012,.016)],'2d2e33',wing,1,16,3)
        # Curled tertials, ragged tips and overlapping scapular feathers.
        for row in range(5):
            for j in range(13):
                a=j/12.
                y0=.108+row*.033+rng.uniform(-.008,.009)+.016*sin(a*3.34)
                z0=-.226+a*.475+row*.017+rng.uniform(-.017,.023)
                x0=sign*(.157+.055*sin(pi*a)-.009*row-.048*a+.013*sin(j*1.39))
                yy=.028+.012*row+.042*a
                raised=(a**1.45)*max(0.,(row-1.75)/2.5)
                end=vec(x0*(.732+.083*a),y0+yy+rng.uniform(.0,.042)*raised,
                        z0+.195+rng.uniform(.012,.046))
                start=vec(x0,y0,z0)
                middle=(start+end)*.5+vec(.036*sign,-.002-.018*a,.013)
                tip=end+vec(-.036*sign,.004+raised*rng.uniform(.023,.085),.026+raised*.031)
                tone=rng.choice(['2e3037','383741','313137','242732','2a2d35'])
                m.tube([(*start,.016,.026),(*middle,.027,.032),(*end,.012,.019),(*tip,.002,.004)],
                       tone,wing,1,6,2)
        for j in range(6):
            # A restrained flash of pale secondary feathers beneath the wing.
            a=j/6.
            m.ellipsoid((sign*(.131+.056*a),.16,.287-.039*a),(.023,.008,.073),
                        'c5c6c0' if j in (0,1) else '383c41',wing,1,8,5,(.068,-.31*sign,.061))
        hip='hip_'+tag;paw='paddle_'+tag
        m.tube([(sign*.076,.047,.043,.029),(sign*.097,-.066,.12,.019),
                (sign*.094,-.116,.108,.014),(sign*.087,-.181,.056,.014)],'363539',[hip,hip,paw,paw],0,8,2)
        for j in range(3):
            a=vec(sign*.089,-.181,.056)
            b=vec(sign*.09+(j-1)*.054,-.191,-.067+.034*abs(j-1))
            m.stem(a,b,(.012,.007),'393536',paw,6)
            if j>0:m.plane([a,b,prev],'443d3d',paw,0)
            prev=b
    for j in range(-5,6):
        m.ellipsoid((j*.021,.113-.0014*j*j,.428-.0023*j*j),(.023,.023,.159),
                    '242529','train',1,7,5,(-.152,.033*j,0.))
    book.add('black_swan',m,label='黑天鹅',group='animal',waterline=.012)

def cat(book):
    r=Rig('cat')
    r.joint('body',None,(0,.215,.119))
    r.joint('thorax','body',(0,.217,-.071))
    r.joint('neck','thorax',(0,.239,-.161))
    r.joint('face','neck',(0,.279,-.225))
    for s,label in [(-1.,'l'),(1.,'r')]:
        r.joint('ear_'+label,'face',(s*.049,.358,-.235))
        r.joint('eye_'+label,'face',(s*.031,.320,-.324))
        for prefix,z in [('f',-.149),('b',.147)]:
            front=prefix=='f'
            femur=r.joint(prefix+label,'thorax' if front else 'body',
                          (s*.053,.218 if front else .226,z))
            mid=r.joint(prefix+label+'_k',femur,(s*.057,.122 if front else .142,-.116 if front else .082))
            paw=r.joint(prefix+label+'_p',mid,(s*.059,.047,-.171 if front else .141))
    m=Mesh(r)
    shell='ffffff'
    belly='dfdfdf'
    def shape(pt,u,a):
        return (.772+.173*np.sin(a)[None,:]+.039*np.sin(pt[:,:,2]*26.))[...,None]
    m.tube([(0,.237,.235,.011,.029),(0,.217,.216,.063,.063),
            (0,.211,.162,.093,.091),(0,.208,.096,.096,.092),
            (0,.212,.027,.088,.088),(0,.208,-.046,.089,.096),
            (0,.211,-.117,.082,.093),(0,.214,-.172,.069,.077),
            (0,.224,-.203,.046,.055),(0,.232,-.216,.018,.039)],shell,
           ['body','body','body','body',miter('body','thorax',.384),miter('body','thorax',.766),
            'thorax','thorax',miter('thorax','neck',.51),'neck'],6,22,3,shade=shape)
    m.tube([(0,.178,-.161,.063,.061),(0,.219,-.175,.078,.077),
            (0,.256,-.193,.075,.062),(0,.278,-.217,.066,.063),
            (0,.296,-.251,.051,.036)],shell,['thorax','thorax','neck',miter('neck','face',.67),'face'],6,18,3)
    # Tapered cheekbones, round skull and shorter muzzle.
    def cheeks(q,s):
        q[:,:,0]*=1.+.112*np.exp(-((s[:,:,1]+.334)/.37)**2)
        return q
    m.ellipsoid((0,.312,-.252),(.081,.074,.077),shell,'face',7,32,21,deform=cheeks)
    m.ellipsoid((0,.268,-.29),(.029,.019,.039),'dfd7c8','face',10,14,9)
    m.tube([(0,.318,-.299,.012,.014),(0,.305,-.318,.016,.019),(0,.292,-.341,.016,.009)],
           'eadcd2','face',10,12,3)
    for s,suf in [(-1.,'l'),(1.,'r')]:
        ear='ear_'+suf
        m.tube([(s*.046,.343,-.24,.034,.04),(s*.051,.367,-.24,.033,.026),
                (s*.057,.397,-.236,.021,.014),(s*.064,.423,-.228,.009,.004),
                (s*.065,.429,-.227,.002,.001)],shell,[miter('face',ear,.25),ear,ear,ear,ear],7,12,3)
        m.tube([(s*.048,.363,-.268,.018,.005),(s*.051,.377,-.262,.0198,.004),
                (s*.057,.398,-.252,.012,.004),(s*.063,.42,-.234,.003,.002)],'bc7e72',ear,10,10,2)
        for k in range(6):
            x=s*(.041+.006*k)
            m.stem((x,.371,-.267),(x*.98,.378+.011*sin(k),-.259),(.0012,.00023),'f0d4bb',ear,4,10)
        # Eyelid, olive iris, vertical pupil and a small catchlight.
        eye='eye_'+suf
        for x,y,z,sx,sy,sz,col,kind in [
                (.031,.321,-.323,.0186,.0147,.0084,'272422',0),
                (.0307,.32,-.3252,.0158,.0127,.0086,'9aaf74',12),
                (.029,.32,-.329,.0085,.0117,.0059,'0f1514',2),
                (.032,.3253,-.3346,.00266,.00257,.0019,'fffdf8',5),
                (.025,.316,-.334,.00136,.0013,.0012,'bcdacb',5)]:
            m.ellipsoid((s*x,y,z),(sx,sy,sz),col,eye,kind,16,9,(0,-s*.311,s*.118))
        m.tube([(s*.009,.325,-.325,.00188),(s*.019,.334,-.321,.0021),
                (s*.034,.337,-.314,.0027),(s*.049,.334,-.309,.00255)],
               '4c382b','face',0,5,3,Z)
        m.ellipsoid((s*.018,.284,-.319),(.022,.017,.021),'faf1df','face',10,16,8,(0,-s*.16,-s*.17))
        m.ellipsoid((s*.056,.292,-.284),(.026,.023,.017),shell,'face',7,12,8,(0,-s*.35,.0))
        m.tube([(0,.278,-.339,.0016),(s*.012,.273,-.337,.0014),(s*.024,.276,-.332,.00071)],
               '4b3933','face',0,5,3)
        for j in range(5):
            a=(s*.025,.286-.003*j,-.337+.003*j)
            b=(s*.076,.301-.009*j,-.353+.004*j)
            c=(s*(.126-.004*j),.304-.013*j,-.348+.006*j)
            m.tube([(*a,.00071),(*b,.00048),(*c,.000083)],'eadfc7','face',10,4,3,Y)
            m.ellipsoid(a,(.00156,.00147,.0015),'604b40','face',0,5,3)
        for k in range(2):
            m.stem((s*.045,.344,-.302),(s*(.081+.01*k),.371+.011*k,-.332),
                    (.00064,.00014),'f6e9cd','face',4,10)
    m.tube([(0,.297,-.342,.0113,.0068),(0,.292,-.344,.0101,.0051),
            (0,.287,-.345,.0036,.004)],'ac695f','face',3,12,3)
    m.stem((0,.289,-.346),(0,.274,-.341),.0012,'63423e','face',5)
    for x in (-.006,.006):m.ellipsoid((x,.294,-.347),(.0023,.00132,.0016),'64302f','face',0,8,4)
    for s,suf in [(-1.,'l'),(1.,'r')]:
        for prefix in ('f','b'):
            a=prefix+suf;k=a+'_k';paw=a+'_p';front=prefix=='f'
            base=r.rest[paw]
            if front:
                rows=[(s*.045,.238,-.147,.039,.049),(s*.057,.193,-.139,.037,.044),
                      (s*.057,.142,-.117,.026,.027),(s*.058,.121,-.116,.023,.024),
                      (s*.059,.088,-.143,.018,.019),(*base,.018,.017),(base[0],.038,base[2]-.012,.0196,.021)]
            else:
                rows=[(s*.039,.232,.156,.047,.059),(s*.057,.194,.133,.047,.054),
                      (s*.055,.158,.093,.037,.047),(s*.057,.142,.082,.033,.034),
                      (s*.059,.074,.158,.018,.021),(*base,.016,.018),(base[0],.038,base[2]-.012,.0195,.021)]
            m.tube(rows,'eeeced',[a,a,miter(a,k,.19),miter(a,k,.578),k,miter(k,paw,.76),paw],8,12,4)
            m.ellipsoid((base[0],.031,base[2]-.013),(.026,.027,.039),'f8f2e5',paw,10,14,8)
            for j in (-1,0,1):
                m.ellipsoid((base[0]+j*.014,.017,base[2]-.042+abs(j)*.004),(.012,.014,.018),
                            'f4eee4',paw,10,9,5)
    # Independent articulated tail, slightly curled at the end.
    curve=[(0,.234,.191,.024),(.013,.244,.239,.022),
           (.031,.266,.296,.021),(.053,.301,.344,.019),
           (.064,.352,.382,.0195),(.062,.412,.398,.019),
           (.04,.459,.391,.018),(.006,.488,.374,.016),
           (-.019,.485,.358,.012),(-.029,.477,.355,.004)]
    bones=['body']
    for q in curve[1:-1]:bones.append(r.joint('tail'+str(len(bones)-1),bones[-1],q[:3]))
    m.tube(curve,shell,bones+[bones[-1]],9,12,3)
    book.add('cat',m,label='校园猫',group='animal')

def build():
    book=Collection('wildlife')
    swan(book)
    cat(book)
    book.save()
if __name__=='__main__':build()
