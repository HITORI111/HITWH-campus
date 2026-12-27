"""Two unbranded silhouettes for parked cars, local +X is forward.

Smooth section curves, independent window belts and real wheel openings.
The low-distance model keeps the proportions and all four wheel centres;
there is no logo, licence number, hidden cabin or active traffic.
"""
from math import sin,cos,sqrt,tau,pi
import numpy as np
from scipy.interpolate import PchipInterpolator
import buildkit as b
from buildkit import box,beam,tri,quad,frame,cyl
PAINT,GLAZE,TRIM,TAIL=30,31,32,33
BLACK='1b232a'
RUBBER='202327'
SILVER='b1bec4'
GLASS='172a38'
HEAD='e5eff1'
RED='bf1b20'
AXLES=[-1.382,1.364]

def grid(points,col,kind,hint,shade=None):
    q=np.array(points,float)
    ideal=np.broadcast_to(np.asarray(hint,float),q.shape)
    norm=np.cross(np.gradient(q,axis=0),np.gradient(q,axis=1))
    norm=np.where((norm*ideal).sum(-1,keepdims=True)<0,-norm,norm)
    length=np.linalg.norm(norm,axis=-1,keepdims=True)
    norm=np.where(length>1e-8,norm/np.maximum(1.e-9,length),ideal)
    norm/=np.maximum(np.linalg.norm(norm,axis=-1,keepdims=True),1e-8)
    m,n=q.shape[:2]
    uv=np.stack(np.meshgrid(np.linspace(0,1,n),np.linspace(0,1,m)),axis=2)
    k=np.full((*q.shape[:2],1),kind/255.)
    rgb=np.broadcast_to(np.array(b.rgb(col)),q.shape)
    if shade is not None:rgb=rgb*np.array(shade)[...,None]
    z=np.concatenate((q,norm,rgb,k,uv),axis=2).reshape(-1,12)
    a=np.arange(m*n).reshape(m,n)[:-1,:-1].reshape(-1)
    ids=np.stack((a,a+n,a+n+1,a,a+n+1,a+1),1).reshape(-1,3)
    v=z[ids]
    cross=np.cross(v[:,1,:3]-v[:,0,:3],v[:,2,:3]-v[:,0,:3])
    flip=(cross*v[:,:,3:6].sum(1)).sum(-1)>0
    ids[flip]=ids[flip][:,[0,2,1]]
    ids=ids[np.sum(cross*cross,axis=1)>1e-15]
    b.current['verts'].extend(map(tuple,z[ids.ravel()]))

def wheel(x,s,detail):
    n=24 if detail else 10
    def point(r,z,t):return x+cos(t)*r,.337+sin(t)*r,z*s
    def shell(radius,z,r2,z2,tone,kind=0):
        for j in range(n):
            p=tau*j/n
            q=tau*(j+1)/n
            quad(point(radius,z,p),point(radius,z,q),point(r2,z2,q),point(r2,z2,p),tone,kind)
    shell(.333,.73,.334,.923,'171b1d')
    shell(.334,.923,.301,.958,RUBBER)
    shell(.301,.958,.226,.968,'171b20')
    shell(.22,.968,.172,.968,SILVER,TRIM)
    if detail:
        shell(.297,.957,.291,.966,'393c3b')
        shell(.291,.966,.281,.962,'1d1f25')
        shell(.23,.964,.213,.976,'697079',TRIM)
        shell(.213,.976,.19,.969,'c6cac8',TRIM)
        shell(.19,.97,.182,.922,'74787b')
        shell(.192,.933,.06,.933,'373a3b')
        shell(.075,.981,.065,.992,'bcc2c4',TRIM)
        for a in range(5):
            t=tau*a/5
            for ds in [-1,1]:
                q=t+.172*ds
                quad(point(.05,.985,t+.08*ds),point(.068,.985,t+.361*ds),
                     point(.209,.971,q+.091*ds),point(.183,.971,q-.056*ds),SILVER,TRIM)
            p=point(.046,.987,t)
            beam(p,(p[0],p[1],p[2]+.013*s),.011,'445057',6)
    else:
        shell(.172,.967,.012,.968,'50555b')
        for j in range(3):
            t=j*pi/3
            quad(point(.175,.974,t-.14),point(.175,.974,t+.14),
                 point(.175,.974,t+pi-.14),point(.175,.974,t+pi+.14),SILVER,TRIM)
    frame((x,.337,.923*s),(x,.337,.991*s),.070,.058,'79848d',10,TRIM)
    beam((x,.337,.994*s),(x,.337,.999*s),.031,'364048',10)

def build(col,tall,detail=True):
    # x, width at shoulder, lower window height, glass canopy width, top.
    h=1.574 if tall else 1.443
    control=np.asarray([
      [-2.217,.692,.724,.658,.748],[-2.148,.835,.791,.791,.837],
      [-2.033,.892,.87,.817,.924],[-1.915,.899,.911,.798,.959 if tall else .935],
      [-1.794,.911,.937,.774,1.28 if tall else .951],
      [-1.607,.921,.936,.749,h-.108 if tall else .986],
      [-1.3,.908,.927,.711,h-.042 if tall else 1.196],
      [-1.034,.908,.919,.701,h-.018 if tall else h-.084],
      [-.738,.901,.913,.708,h-.01],[-.254,.9,.908,.717,h],
      [.223,.902,.901,.72,h-.017],[.474,.904,.907,.744,h-.065],
      [.738,.918,.913,.755,1.31 if tall else 1.252],
      [1.26,.93,.891,.819,.982],[1.427,.923,.875,.823,.918],[1.834,.896,.823,.817,.877],
      [2.036,.861,.77,.796,.823],[2.147,.802,.691,.768,.741],[2.202,.696,.627,.646,.668]])
    interp=PchipInterpolator(control[:,0],control[:,1:],axis=0)
    xa=-1.915 if tall else -1.607
    xb=1.26
    def width(x):return float(interp(x)[0])
    samples=list(control[:,0])
    if detail:samples+=list(np.linspace(-2.214,2.201,33))
    for axle in AXLES:
        samples.extend([axle+.381*cos(j*pi/(18 if detail else 6)) for j in range(19 if detail else 7)])
    samples=np.unique(np.round(samples,6))
    # Side panels are cut away above each tyre. Separate inset liner and lip.
    for s in [-1,1]:
        rows=[]
        shades=[]
        for x in samples:
            w,belt,cap,high=interp(x)
            arch=min(abs(x-c) for c in AXLES)
            wheel_edge=arch<=.38101
            rocker=.208+.092*max(.0,abs(x)-1.72)
            if wheel_edge:rocker=.344+sqrt(max(.0,.381**2-arch**2))
            profile=[(0,.862),(.24,.97),(.35,.996),(.695,.995),(.801,.983),(.857,1.008),(1.,.936)] if detail else [(0,.908),(.36,1.),(.78,.99),(1.,.936)]
            row=[(x,rocker+t*(belt-rocker),s*r*w) for t,r in profile]
            light=[.548,.832,.926,.975,.871,1.,.936] if detail else [.61,.876,.956,.95]
            rows.append(row);shades.append(light)
        grid(rows,col,PAINT,(0.,.1,s),shades)
        for x in AXLES:
            n=19 if detail else 8
            for j in range(n):
                def point(t,r,off):
                    a=pi*t/n
                    u=x+r*cos(a)
                    return (u,.338+r*sin(a),s*(width(u)+off))
                z=BLACK if tall else col
                quad(point(j,.367,-.188),point(j,.367,.014),point(j+1,.367,.014),point(j+1,.367,-.188),BLACK,0)
                quad(point(j,.366,.014),point(j,.404,.017),point(j+1,.404,.017),point(j+1,.366,.014),z,0 if tall else PAINT)
                if detail:quad(point(j,.404,.017),point(j,.42,-.01),point(j+1,.42,-.01),point(j+1,.404,.017),col,PAINT)
            wheel(x,s,detail)
        box(0.,.211,.809*s,2.006,.11,.114,BLACK)
        if detail:
            box(.0,.28,.894*s,1.96,.049,.049,SILVER if tall else col,TRIM)
            for x in (-1.151,.037):
                box(x,.789,s*.902,.213,.037,.047,col,PAINT)
                box(x,.781,s*.926,.164,.016,.006,SILVER,TRIM)
                box(x-.078,.781,s*.936,.012,.012,.008,'252c33')
            # Recessed door seams and exterior mirror arms.
            for x in (-.214,.963):
                last=None
                for y,w in [(.28,.851),(.4,.899),(.671,.895),(.806,.914),(.902,.849)]:
                    q=(x+(y-.41)*(.083 if x>0 else -.047),y,w*s)
                    if last:beam(last,q,.0068,'313b42',4)
                    last=q
        beam((.735,.927,.791*s),(.613,1.014,.986*s),.038,BLACK,6)
        grid([[(.62+dx,1.043+.091*cos(a),s*(.982+.156*sin(a))) for a in np.linspace(0,tau,13 if detail else 7)] for dx in [-.046,.037]],col,PAINT,(.35,.8,s))
        frame((.559,1.043,.984*s),(.613,1.043,.984*s),.087,.091,GLASS,10,GLAZE,.139)
        # Deep side glazing; a separate dark B pillar has a true silhouette.
        for left,right in [(xa,-.269),(-.203,xb)]:
            row=[]
            xs=np.unique(np.r_[left,samples[(samples>left)&(samples<right)],right])
            for x in xs:
                w,base,cap,top=interp(x)
                high=max(base+.027,top-.042)
                row.append([(x,base+.004,.936*w*s),(x,high,cap*s)])
            grid(row,'152739',GLAZE,(0,.16,s))
            for j in range(len(row)-1):
                for k in [0,1]:
                    p,q=row[j][k],row[j+1][k]
                    v=.013 if k==0 else .036
                    quad(p,q,(q[0],q[1]+v,q[2]+.003*s),(p[0],p[1]+v,p[2]+.003*s),SILVER if k==0 else col,TRIM if k==0 else PAINT)
        beam((-.237,.89,s*.842),(-.237,h-.015,.717*s),.061,BLACK,6)
        if detail:
            beam((-1.,.935,.844*s),(-.926,h-.07,.712*s),.028,BLACK,5)
            if tall:
                beam((-1.418,h-.002,.592*s),(.402,h+.021,.602*s),.03,SILVER,6)
                beam((-1.447,h-.037,.594*s),(-1.327,h+.016,.594*s),.058,BLACK,5)
            for dx in (-1,1):
                x=dx*.218
                beam((x-.4,h+.002,.585*s),(x,h+.002,.596*s),.006,'59616b',4)
        # Lower quarter panels outside the windows.
        for xs in [samples[samples<=xa],samples[samples>=xb]]:
            row=[]
            for x in xs:
                w,base,cap,top=interp(x)
                row.append([(x,base,.936*w*s),(x,top,cap*s)])
            grid(row,col,PAINT,(0.,.32,s))
    # Hood, rear and glass are different patches in a common silhouette.
    cuts=[-2.217,xa,-1.568 if tall else -.816,.325,1.26,2.202]
    for j,(l,r) in enumerate(zip(cuts,cuts[1:])):
        xs=np.unique(np.r_[l,samples[(samples>l)&(samples<r)],r])
        row=[]
        glass=j in [1,3]
        for x in xs:
            w,base,cap,top=interp(x)
            def vertex(t):
                z=cap*t
                rise=.037*(1.-t*t)
                if j==4:rise+=.017*np.exp(-((abs(t)-.784)/.119)**2)
                return x,top+rise,z
            row.append([vertex(t) for t in np.linspace(-1.,1.,11 if detail else 5)])
        grid(row,GLASS if glass else col,GLAZE if glass else PAINT,(0.,1.,0.))
        if glass:
            for edge in [0,-1]:
                for a,b1 in zip(row,row[1:]):
                    beam(a[edge],b1[edge],.034,col,5)
    for s in [-1,1]:
        # End caps, radiator slot, inset lights and fog lamps.
        x=2.199 if s>0 else -2.213
        _,base,cap,top=interp(x)
        q=np.linspace(-1.,1.,15 if detail else 7)
        rows=[]
        for t in q:
            off=.016-.028*t*t
            rows.append([(x+.0,.239, .624*t),(x+s*off,.369,.692*t),(x+s*off,.57,.702*t),(x,top+.037*(1.-t*t),cap*t)])
        grid(rows,col,PAINT,(s,.0,.0))
        if s>0:
            box(x+.013,.511,0,.066,.216,1.176,BLACK)
            box(x-.043,.275,.0,.109,.107,1.261,BLACK)
            for m in range(4):box(x+.049,.439+m*.048,0,.014,.009,1.087,'576268',TRIM)
            if detail:
                for m in [-1,1]:
                    beam((1.076,.993,.383*m),(1.239,.988,-.21*m),.009,RUBBER,5)
        else:
            box(x-.028,.506,.0,.037,.027,1.189,'88949c',TRIM)
            box(x+.016,.257,0,.109,.094,1.235,BLACK)
        box(x+.059*s,.46,0,.029,.159,.48,'c5cbd0',TRIM)
        box(x+.079*s,.46,0,.019,.132,.439,'365b80',0)
        for hand in [-1,1]:
            # A continuous lens ribbon hugs the front or rear corner. A
            # flat triangle fan cuts through the curved outer skin here.
            curve=([(2.233,.379,.606,.699),(2.244,.655,.607,.716),
                    (2.211,.763,.612,.73),(2.165,.843,.647,.763),
                    (2.114,.899,.684,.792),(2.045,.919,.72,.798),
                    (1.909,.93,.761,.809)] if s>0 else
                   [(-2.261,.375,.677,.805),(-2.255,.645,.66,.813),
                    (-2.237,.744,.657,.813),(-2.182,.861,.669,.828),
                    (-2.122,.922,.7,.842),(-2.006,.926,.743,.859),
                    (-1.846,.941,.786,.877)])
            def strip(q,t,push):
                x,z,l,h0=q
                return (x+s*push*.7,l+(h0-l)*t,(z+push*.7)*hand)
            for a,b1 in zip(curve,curve[1:]):
                for low,high,color,dist in [(0,.17,BLACK,0.),(.17,.72,'adb9c7' if s>0 else 'be1420',.002),
                                       (.72,.951,'f4f7ef' if s>0 else 'fa4744',.008),(.951,1.,BLACK,0.)]:
                    if not detail and low not in (0,.17):continue
                    if not detail and low==.17:high=1.
                    quad(strip(a,low,dist),strip(a,high,dist),strip(b1,high,dist),strip(b1,low,dist),color,TAIL)
                for h0 in (0.,1.):
                    quad(strip(a,h0,0),strip(a,h0,-.049),strip(b1,h0,-.049),strip(b1,h0,0),BLACK,0)
            if detail:
                for t in (0,1):
                    u=curve[-1]if t else curve[0]
                    quad(strip(u,0.,0.),strip(u,1.,0.),strip(u,1.,-.03),strip(u,0.,-.03),BLACK,0)
                if s<0:beam((-2.212,.234,.463*hand),(-2.086,.234,.463*hand),.053,'121b21',11)
    box(.0,.18,.0,3.892,.13,1.486,'1f2229')
    b.current.update(style='crossover' if tall else 'sedan',axles=AXLES,rolling_radius=.337)

