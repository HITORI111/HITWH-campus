"""Reusable sculpted hair caps with swept locks and secondary joints."""
from students.common import *

STYLES=['crop','waves','bob','pony','long','double','undercut','bun']
def hairstyle(m,style):
    rng=Random(502+STYLES.index(style))
    short=style in ('crop','waves','undercut')
    crown=style in ('pony','bun','double')
    flow=style in ('bob','long')
    under=style=='undercut'
    long=style=='long'
    waves=style=='waves'
    wide=.1034 if short else .1013
    radius=.1172 if short else .119
    height=.154+(0.003 if flow else .0)
    def level(a):
        a=(a+pi)%tau-pi
        aa=abs(a)
        if aa<.838:return 1.666+.009*cos(a*3.64)
        if aa<1.26:return 1.656-(aa-.838)*.119
        if aa<1.91:return 1.636-.019*sin((aa-1.26)*pi/.65)
        return 1.613-.076*min(1.,(aa-1.91)/.519)
    def head(angle,alpha,extra=.0):
        c=cos(alpha)
        return vec((wide+extra)*c*sin(angle),1.621+(height+extra)*sin(alpha),
                   .002-(radius+extra)*c*cos(angle))
    n=50
    points=[];norms=[];uv=[]
    for k in range(14):
        line=[];nn=[];tex=[]
        for j in range(n+1):
            a=-pi+tau*j/n
            f=k/13
            beta=np.arcsin((level(a)-1.621)/height)
            p=head(a,beta+f*(pi*.4999-beta),.002*cos(a*7.)*sin(f*pi))
            line.append(p);nn.append(unit(p-[0.,1.627,.0]));tex.append([j/n,f])
        points.append(line);norms.append(nn);uv.append(tex)
    m.grid(np.array(points),np.array(norms),np.array(uv),'c4bfb5' if under else 'e4e2df',HAIR,'head')
    def lock(pts,width=.011,thick=.009,color='ffffff',joints='head',facing=X,n=6,steps=2):
        data=[]
        for j,p in enumerate(pts):
            progress=j/(len(pts)-1)
            y=(.39+.746*sin(min(1.,progress+.153)*pi))*(1.-max(0.,progress-.77)*3.89)
            if j==len(pts)-1:y=.083
            data.append((*p,width*y,thick*y))
        m.tube(data,color,joints,HAIR,n,steps,facing)
    # Follow the natural part over the cranium. Each lock ends at a
    # slightly different angle and length to avoid a plastic fringe.
    for j in range(34):
        a=-pi+tau*j/34.
        beta=np.arcsin((level(a)-1.621)/height)
        if under and abs(a)>1.06:continue
        phase=rng.uniform(-.106,.077)
        end=beta-rng.uniform(.104,.27) if abs(a)>.91 else beta-.018
        if under:end+=.119
        f1=.143 if style=='crop' else .087 if under else .041
        pts=[]
        for t in np.linspace(0.,1.,6):
            direction=a+phase*t+f1*sin(t*pi)*(1. if not waves else 1.25*sin(a*6.))+.138*(1-t)
            alpha=1.44*(1.-t)+end*t
            off=.001+rng.uniform(.002,.005)+.013*sin(pi*t)*(1.21 if waves else .71)
            p=head(direction,alpha,off)
            if abs(a)>2.36:p[2]+=.014*t
            pts.append(p)
        lock(pts,rng.uniform(.013,.022),rng.uniform(.007,.014),
             rng.choice(['e0ddda','f0ece6','f7f7f5','fffefd']),facing=vec(cos(a),0,sin(a)),n=7)
    # Wisps on the forehead. Every frontal point is in front of the skin.
    if short:
        for j in range(15):
            t=j/14.
            shift=rng.uniform(-.09,.09)
            lateral=(t-.5)*2.08
            base=.326+.17*abs(t-.54)+.074*sin(2.636*j)
            if waves:base-=.099
            if under:base+=.184
            phase=.29*(t-.5) if waves else -.592
            pts=[]
            for u,offset in zip((0.,.24,.54,.77,.926,1.),(-.003,.003,.0087,.006,.003,-.002)):
                theta=phase*(1.-u)+lateral*u+sin(u*pi)*(.277+.17*sin(t*1.543+shift))
                phi=1.44*(1.-u)+base*u
                p=head(theta,phi,offset+.0098*sin(pi*u)**2*(1.24 if under else .65))
                if u>=.91:p[1]-=.006
                pts.append(p)
            lock(pts,.0184,.0091 if not waves else .012,rng.choice(['e7e3df','ffffff','f3ece3']),
                 facing=vec(cos(lateral),0,sin(lateral)),n=8,steps=3)
        for s,k in SIDE:
            for j in range(4):
                z=-.063+j*.017
                lock([(s*.061,1.716,z+.011),(s*.091,1.676,z),(s*.094,1.636,z-.008),
                      (s*.087,1.604+j*.007,z+.007)],.014,.008,'dedbd8',facing=Z)
    else:
        # Side falls and parted bangs. Their tips bend with the head
        # rather than cutting straight through the ear while looking down.
        for s,key in SIDE:
            for j in range(8):
                t=j/7.
                h=1.578+.084*t if not flow else 1.491+.161*t
                z=-.071-.022*t
                pts=[(s*.004,1.755,-.032),(s*(.029+.013*t),1.741,-.085),
                     (s*(.069-.024*t),1.69,-.095-.013*t),
                     (s*(.081-.013*t),1.65,z-.018),(s*(.087-.013*t),.5*(1.65+h),z),
                     (s*(.089-.016*t),h,z+.026*s)]
                lock(pts,.0142-.005*t,.0093,'f4f1ed',n=7)
        if style in ('double','bob','long'):
            for j in range(10):
                t=j/9.;u=.13*(t-.5)
                end=1.652+.014*abs(t-.52)+.006*sin(2.*j)
                lock([(u*.42,1.755,-.041),(u*.84,1.723,-.09),(u,1.689,-.108+.018*abs(u/.065)),
                      (u+.006,end+.016,-.115+.016*abs(u/.065)),
                      (u+.009,end,-.106+.016*abs(u/.065))],.012,.009,'f4ece9')
    if flow:
        for j in range(28):
            a=1.153+(tau-2.306)*j/27.
            outer=np.sign(sin(a)) or 1.
            p=head(a,.49,.009)
            tip=1.485+rng.uniform(-.023,.017) if not long else 1.251+rng.uniform(-.052,.055)
            depth=.042-.073*cos(a)
            xx=.103*sin(a)
            ends=xx*.845+.011*sin(j*1.94)
            pts=[p,head(a,.095,.013),head(a,-.193,.017),
                 vec(xx+.012*outer,1.545,depth+.012*cos(j))]
            if long:
                pts+=[vec(xx*1.191,1.452,.084-.039*cos(a)),
                      vec(xx*.974,1.332,.146+.018*sin(j)),
                      vec(ends,tip,.15+.029*cos(j))]
            else:
                pts+=[vec(xx*1.08,tip+.013,depth+.008),vec(ends,tip,depth)]
            lock(pts,.0231,.0192,rng.choice(['efece8','e1dbdf','f9f2e9']),facing=vec(cos(a),0,sin(a)),n=7,steps=3)
    if crown:
        if style=='pony':
            m.ellipsoid((0,1.704,.106),(.046,.042,.035),'eeeae2','head',HAIR,15,9)
            for j in range(14):
                a=tau*j/14.
                dx=cos(a)
                pts=[(.026*dx,1.702,.103),(.04*dx,1.679,.166),(.038*dx,1.579,.192),
                     (.033*dx,1.486,.159),(.021*dx,1.389,.211),(.02*dx,1.355+rng.uniform(-.04,.04),.243)]
                lock(pts,.021,.0195,'e8e6e3',['head','pony','pony','tuft','tuft','tuft'],n=7)
            m.oval((0,1.699,.123),(.046,.038),.008,WHITE,'head',POP)
        else:
            for s in ([1]if style=='bun'else [-1,1]):
                u=.081*s if style=='double' else 0
                pos=vec(u,1.738,.069 if u==0 else .019)
                m.ellipsoid(pos,(.056,.053,.057),'e5dcd5','head',HAIR,18,10)
                for j in range(6):
                    m.oval(pos+vec(0,(j-2.5)*.013,.0),(.054-.00176*(j-2.5)**2,.054),
                           .00618,'efebe3','head',HAIR,(pi/2+j*.052,.0,.346*s),18)
                m.oval(pos+vec(0,-.032,0),(.049,.041),.0059,WHITE,'head',POP,(pi/2,0,.17*s))
                if style=='double':
                    for j in range(4):
                        a=.011*j
                        lock([(s*.085,1.731,.018),(s*.143,1.673,.042+a),(s*.126,1.584,.019+a),
                              (s*.145,1.525,.045+a),(s*.131,1.48+a,.066+a)],
                             .02,.014,'fbf1e9',['head','head','lock_'+('l' if s<0 else 'r'),
                                               'lock_'+('l' if s<0 else 'r'),'lock_'+('l' if s<0 else 'r')])
    if style in ('double','undercut'):
        for j in range(2):
            a=1.677+j*.014
            m.stem((.052,a,-.102),(.086,a+.012,-.078),.00348,'ffffff','head',POP,8)

def build(book,r):
    for name in STYLES:
        m=Mesh(r)
        hairstyle(m,name)
        book.add('hair_'+name,m,group='hair')
