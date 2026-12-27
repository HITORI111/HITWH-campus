"""Sculpted face profiles, eyelids, brow arcs, mouth and ears."""
from students.common import *
from scipy.interpolate import PchipInterpolator
# Height, half-width at cheek and distance of front/back surfaces from Z=0.
# Surface deformation is continuous across the bridge, alae, eye sockets
# and lips. There is no facial texture painted over a mannequin.
KEYS=np.asarray([
    [1.502,.012,-.069,-.047],
    [1.508,.029,-.085,-.023],
    [1.519,.048,-.095,.012],
    [1.539,.064,-.099,.051],
    [1.559,.0735,-.101,.077],
    [1.582,.078,-.102,.087],
    [1.603,.0835,-.1025,.093],
    [1.626,.083,-.102,.0965],
    [1.648,.082,-.103,.098],
    [1.676,.083,-.098,.098],
    [1.703,.079,-.083,.088],
    [1.725,.062,-.060,.071],
    [1.742,.033,-.028,.039],
    [1.747,.005,-.001,.011]],float)
def keys(form,look):
    k=KEYS.copy()
    if form==0:
        k[:,1]*=np.array([1.16,1.219,1.179,1.125,1.061,1.051,1.01,1.016,1.03,1.042,1.045,1.04,1.,1.])
        k[:5,2]-=[.0015,.002,.0016,.0008,.0005]
    if look==1:k[2:7,1]*=.946
    if look==2:k[3:9,1]*=1.069
    return k

def contours(x,y,form,variant):
    def brush(dx,dy,w,d):return np.exp(-((x-dx)/w)**2-((y-dy)/d)**2)
    softened=.82 if form else 1.
    face=-(.0087+.002*(variant==1))*softened*brush(0,1.606,.0097,.036)
    face-=.0147*softened*brush(0,1.586,.0129,.0124)
    face-=.00362*brush(0,1.552,.027,.012)
    face-=.00214*brush(0,1.522,.023,.018)
    face+=.0023*brush(.0,1.567,.004,.009)
    for s in (-1.,1.):
        face+=.0059*brush(.0314*s,1.626,.019,.013)
        face-=.0048*brush(.036*s,1.647,.021,.0092)
        face-=.0045*brush(.041*s,1.599,.025,.019)
        face-=.0084*softened*brush(.011*s,1.581,.0053,.0052)
        face-=.0027*brush(.019*s,1.575,.004,.009)
    return face
def paint_face(m,form,variant):
    k=keys(form,variant)
    profile=PchipInterpolator(k[:,0],k[:,1:],axis=0)
    def depth(x,y):
        w,a,b=profile(y)
        r=min(.999,max(-.999,x/w))
        return .5*(a+b)-.5*(b-a)*sqrt(1.-r*r)+contours(x,y,form,variant)
    def point(p,y,advance=.0):
        return np.array([p,y,depth(p,y)-advance])
    def shade(p,u,a):
        x,y,z=p.transpose(2,0,1)
        def hot(x0,y0,dx,dy):return np.exp(-((abs(x)-x0)/dx)**2-((y-y0)/dy)**2)
        color=np.ones_like(p)
        color*=1.-.086*hot(.033,1.635,.021,.012)[...,None]
        color-=np.array([.007,.081,.056])*hot(.048,1.596,.025,.023)[...,None]
        color-=np.array([.0,.067,.046])*hot(.0,1.584,.014,.014)[...,None]
        color-=np.array([.11,.126,.12])*hot(.0,1.572,.012,.005)[...,None]
        color*=1.-.15*hot(.007,1.501,.088,.014)[...,None]
        return color
    # Fixed horizontal profiles are essential. A tube perpendicular to
    # the centroid path would fold at the chin and detach the mouth.
    from figurekit import surface_normals
    ys=np.unique(np.r_[np.linspace(1.502,1.542,10,endpoint=False),
                       np.linspace(1.542,1.653,46,endpoint=False),
                       np.linspace(1.653,1.747,18)])
    keyangles=np.linspace(-pi,pi,91)
    angles=keyangles-.534*np.sin(keyangles)
    phi=angles[None,:]
    w,a,b=profile(ys).T[:,:,None]
    x=w*np.sin(phi)
    y=ys[:,None]+0.*x
    z=(b+a)*.5-(b-a)*.5*np.cos(phi)
    z+=contours(x,y,form,variant)*np.maximum(.0,np.cos(phi))**1.382
    pts=np.stack([x,y,z],axis=2)
    aim=unit(np.stack([x,(y-1.621)*.46,z-(b+a)*.5],axis=2))
    normals=surface_normals(pts,aim)
    uv=np.stack(np.meshgrid(np.linspace(0,1,len(angles)),np.linspace(0,1,len(ys))),axis=2)
    m.grid(pts,normals,uv,shade(pts,None,None),SKIN,'head')
    for i in [0,-1]:
        from_top=1. if i<0 else -1.
        ring=pts[i,:-1]
        count=len(ring)
        m.emit(np.vstack([ring.mean(axis=0),ring]),np.tile([0.,from_top,0.],(count+1,1)),
               np.zeros((count+1,2)),WHITE,SKIN,'head',[(0,j+1,(j+1)%count+1) for j in range(count)])
    # A warm lower lip and a darker upper bow. Leave the corners soft.
    us=np.linspace(-1.,1.,18)
    L=.023 if variant!=1 else .021
    mouth=[]
    for t in us:
        u=t*L
        high=1.5547+.0032*t*t-.000728*cos(t*pi*1.68)
        d=.00336*max(.0,1.-t*t)**.69
        mid=point(u,high,.00181)
        mouth.append(mid)
    for sign0 in (-1.,1.):
        v=[]
        for t,mid in zip(us,mouth):
            h=mid[1]+sign0*(.0043 if sign0<0 else .00351)*(1.-t*t)**.68
            v.append((mid,point(t*L,h,.0003)))
        patch(m,v,[0,.16,-1.],'c38477' if sign0<0 else '9f5a52',LIP,'head')
    stem_curve(m,mouth,.000673,'6e413f','head',BASE,5,1,Y)
    for s,tag in SIDE:
        # Curved sockets, iris and pupil are separate meshes on an eyelid
        # bone. Blink scales about the iris centre, not the skull origin.
        bone='eye_'+tag
        middle=s*(.033 if variant==2 else .0318)
        radius=[.0168,.0161,.0175][variant]+(.00116 if form else 0.)
        y=1.6259
        crease=[];rim=[];low=[]
        strip=[]
        for t in np.linspace(-1.,1.,19):
            u=middle+s*t*radius
            sweep=(1.-t*t)**.676
            y0=y+(.0014 if variant!=1 else .0032)*t
            y1=y0+(.00671+.00148*form)*sweep
            y2=y0-(.00477+.0011*form)*sweep
            p1=point(u,y1,.00212)
            p2=point(u,y2,.00212)
            strip.append((p1,p2))
            crease.append(point(u,y1+.00372,.0012))
            rim.append(point(u,y1,.0031))
            low.append(point(u,y2,.00273))
        patch(m,strip,(s*.244,.057,-1.),'f1eddf',EYEWHITE,bone)
        stem_curve(m,crease,.000536,'af7c6e','head',LIP,5,1,Y)
        stem_curve(m,rim,[.0005+.0008*(1.-(t*.804-.146)**2)+.00036*form for t in np.linspace(-1.,1.,19)],
                   '291f20',bone,BASE,6,1,Y)
        stem_curve(m,low,.000544,'704e40',bone,BASE,5,1,Y)
        cornea=point(middle,y+.00082,.00488)
        m.ellipsoid(cornea,(.00689+.0007*form,.0063+.00063*form,.00214),'504136',bone,IRIS,18,10,(0,-s*.428,.01))
        m.ellipsoid(cornea+vec(.0,.00026,-.0022),(.00402,.00436,.00129),'17151c',bone,PUPIL,12,6)
        m.ellipsoid(cornea+vec(-.0014,.00265,-.00327),(.00144,.00129,.00077),'fffbf8',bone,LIGHT,9,5)
        # Tapered expressive brows. Offset toward the temples, clear of hair.
        brow=[]
        for k in range(10):
            t=k/9
            u=s*(.0135+t*.0433)
            h=1.6439+.00612*sin(pi*t*.914)+.00151*form+.00274*(t-.5)*(1 if variant==1 else -.26)
            brow.append(point(u,h,.00226))
        stem_curve(m,brow,[.00169,.00204,.00251,.0026,.00251,.00237,.00223,.00196,.00137,.00029] if form else
                   [.0017,.00283,.0031,.0031,.0031,.0032,.00259,.00213,.00163,.00037],
                   'ece0d4','head',BROW,7,2,Y)
        nostril=point(s*.0084,1.5786,.00024)
        m.ellipsoid(nostril,(.0027,.00119,.00111),'87534a','head',LIP,11,5,(-.224,-s*.18,.23*s))
        # Softly attached ear helix and concha.
        w=.081 if form else .083
        m.ellipsoid((s*w,1.606,-.006),(.017,.034,.019),'efd9cb','head',SKIN,14,10,(-.128,.0,-s*.091))
        m.ellipsoid((s*(w+.0132),1.611,-.009),(.0039,.018,.0112),'cc8774','head',LIP,12,7)
        stem_curve(m,[(s*(w+.015),1.593,-.01),(s*(w+.017),1.622,-.014),(s*(w+.013),1.633,-.004),
                      (s*(w+.016),1.623,.003),(s*(w+.018),1.612,.004)],.002782,'ebd1c5','head',SKIN,6,2)
    m.tube([(0,1.378,.005,.076,.055),(0,1.436,.003,.058,.054),
            (0,1.494,-.002,.0488 if form else .0527,.049),(0,1.544,-.009,.058,.061),
            (0,1.573,-.003,.055,.059)],'f0ddcf',['chest','neck','neck','head','head'],SKIN,18,3)

def hands(m):
    for s,suf in SIDE:
        hand='hand_'+suf
        grip='grip_'+suf
        # The hand is oriented palm-in in the silhouette's neutral stance.
        x=s*.245
        m.tube([(s*.237,.927,-.016,.032,.033),(s*.242,.872,-.027,.0241,.0294),
                (x,.836,-.034,.0218,.0378),(x,.795,-.037,.018,.035),
                (x,.772,-.041,.01,.025)],WHITE,[miter('elbow_'+suf,hand,.57),hand,hand,hand,grip],SKIN,12,3)
        for j in range(4):
            a=-.065+.01791*j
            L=[.059,.068,.061,.046][j]
            base=.796-(.0026 if j in (0,3) else 0)
            knuckle=vec(x,base,a)
            bend=vec(x-s*.005,base-.44*L,a-.004)
            end=vec(x-s*.015,base-.921*L,a-.0091)
            tip=vec(x-s*.019,base-L,a-.0093)
            m.tube([(*knuckle,.00963),(*bend,.00834),(*end,.00728),(*tip,.00325)],'f7f2ed',[hand,grip,grip,grip],SKIN,8,2)
            m.ellipsoid(end+vec(s*.00534,.005,-.001),(.0021,.00572,.00438),'edc8ba',grip,LIP,8,4)
        m.tube([(x,.832,-.054,.0157),(x-.009*s,.814,-.075,.0131),
                (x-.022*s,.791,-.089,.0096),(x-.028*s,.78,-.091,.004)],
               'faf3ea',[hand]*3+[grip],SKIN,10,3)

def build(book,r):
    for form in range(2):
        for variant in range(3):
            part=Mesh(r)
            paint_face(part,form,variant)
            book.add('face_%d_%d'%(form,variant),part,group='face',form=form)
    part=Mesh(r);hands(part)
    book.add('hands',part,group='hands')
