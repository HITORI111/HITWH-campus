"""Semicircular raised bed on the library axis, based on frames 02:31 and 02:42.
No legible text is invented on the stone."""
from buildkit import *
from random import Random
from shapely.geometry import box as rect

def boulder(site,x,z):
    """Closed irregular shoulder and weathered crest. Pixel evidence
    establishes the silhouette class only, not the back or inscription."""
    from scipy.interpolate import PchipInterpolator,CubicSpline
    rings=27
    sides=104
    course=np.asarray([[.27,.93,0.,-.04],[.69,1.06,.0,0.],[1.31,1.,.123,.078],
         [1.83,.891,.109,.123],[2.126,.783,.21,.287],[2.389,.617,.432,.219],
         [2.525,.338,.77,.196],[2.568,.167,.822,.151]])
    t=np.linspace(0.,7.,rings)
    h,r,skew,shift=PchipInterpolator(np.arange(len(course)),course)(t).T[:,:,None]
    theta=np.arange(sides)[None,:]*2.*pi/sides
    rand=Random(459)
    radial=1.
    for freq,amp in [(2,.034),(3,.051),(6,.03),(9,.025),(16,.011),(27,.007)]:
        radial+=amp*np.sin(theta*freq+rand.uniform(0,6.28)+h*rand.uniform(-1.68,1.67))
    c,s=np.cos(theta),np.sin(theta)
    X=1.224*np.sign(c)*np.abs(c)**.73*r*radial+shift
    Z=2.815*np.sign(s)*np.abs(s)**.714*r*radial+skew
    Y=h+.167*s*(h/2.6)+.039*np.sin(4.*theta+2.7*h)+.023*np.sin(8.*theta+5.7*h)
    center=np.array(site.q(x,z,.0))
    v=np.stack([X,Y,Z],axis=2).reshape(-1,3)
    n=len(v)
    v=np.vstack([v,v[:sides].mean(0),v[-sides:].mean(0)])+center
    faces=[]
    for j in range(rings-1):
        for k in range(sides):
            a=j*sides+k;b=j*sides+(k+1)%sides
            faces.extend([(a,a+sides,b),(b,a+sides,b+sides)])
    for i in range(sides):
        j=(i+1)%sides
        faces.extend([(n,i,j),(n+1,n-sides+j,n-sides+i)])
    f=np.asarray(faces,dtype=int)
    a,b,c=np.moveaxis(v[f],1,0)
    normals=np.cross(b-a,c-a)
    assert (normals*(a-center)).sum()>0
    sums=np.zeros_like(v)
    for col in f.T:np.add.at(sums,col,normals)
    def unit(v):return v/np.maximum(1.e-9,np.linalg.norm(v,axis=-1,keepdims=True))
    norm=unit(unit(sums)[f]*.77+unit(normals)[:,None,:]*.23)
    color=np.broadcast_to((*rgb('777873'),35./255.,0.,0.),(*f.shape,6))
    cloud=np.concatenate([v[f],norm,color],axis=2)[:,::-1,:].reshape(-1,12)
    start=len(site.rec['verts'])
    site.rec['verts'].extend(map(tuple,cloud))
    site.rec['rock_geometry']=[start,len(cloud)]
    site.rec['source']='358853967 / 151 and 162 s, shape inferred'


def add(site,paint):
    rng=Random(230224)
    cx,cz=-303.,-714.
    r=7.2
    bed=Point(cx,cz).buffer(r,quad_segs=14).intersection(rect(cx,cz-r-1,cx+r+1,cz+r+1))
    paint(bed,13)
    for i in range(3):
        paint(bed.buffer(1.4+i*.91).boundary.buffer(.122).intersection(rect(cx,cz-12,cx+12,cz+12)),3 if i!=1 else 9)
    # courses of rough grey stone, inset joints and a pale coping
    def wall(u,v):
        x,z=(u[0]+v[0])*.5,(u[1]+v[1])*.5
        a=atan2(v[1]-u[1],v[0]-u[0]);l=math.dist(u,v)
        if l<.015:return
        site.part(x,z,.104,l+.01,.412,.309,'6f7771',a)
        site.part(x,z,.265,l-.011,.245,.328,rng.choice(['9a9e94','8e9187','888d89']),a)
        site.part(x,z,.438,l-.008,.139,.39,'cbc6b9',a)
    ring=bed.exterior.segmentize(1.06)
    for u,v in zip(ring.coords,list(ring.coords)[1:]):wall(u,v)
    for a,b in zip(bed.exterior.coords,list(bed.exterior.coords)[1:]):
        tri(site.q(cx+1,cz,.369),site.q(*a,.369),site.q(*b,.369),'5a4e39')
    for i in range(9):
        dz=(i-4)*1.584
        span=sqrt(max(.05,r**2-dz*dz))
        solid(*site.q(cx+span*.5,cz+dz,.229),span,.57,1.6)
    # The stone is broad with an asymmetric crown. Its widest face is toward the road.
    boulder(site,cx+1.86,cz)
    solid(*site.q(cx+1.94,cz,1.1),2.53,2.37,5.8)
    site.rec['stone_bed']=[cx,cz,r]
    # The side and winter angles show a fine protective rail over the
    # curved coping. Leave the face towards Xuezi open to the stone.
    for j in range(22):
        def edge(k,h):
            t=(k/22.-.5)*pi
            return site.q(cx+(r-.132)*cos(t),cz+(r-.132)*sin(t),h)
        beam(edge(j,.504),edge(j,1.031),.021,'52665f',5)
        for h in (.564,.78,1.036):
            beam(edge(j,h),edge(j+1,h),.014 if h<.9 else .021,'52665f',4)
    beam(edge(22,.504),edge(22,1.031),.021,'52665f',5)
    # Seasonal mass planting, progressively higher towards the centre.
    for i in range(680):
        x,z=cx+.25+rng.random()*(r-.5),cz+rng.uniform(-r,r)
        rad=hypot(x-cx,z-cz)
        if rad>r-.235 or (x<cx+3.25 and abs(z-cz)<2.98):continue
        tone=rng.choice(['608833','829c46','5a7530','677f3e'])
        h=.51+.34*(1-rad/r)+rng.random()*.1
        cyl(*site.q(x,z,(h+.37)*.5),.219,h-.37,tone,7,.152,4)
        for k in range(5):
            cp,sp=cos(1.257*k+x),sin(1.257*k+x)
            a,b=x+.159*cp,z+.159*sp
            tip=site.q(x+.286*cp,z+.286*sp,h+rng.uniform(-.044,.05))
            quad(site.q(x,z,h-.084),site.q(a-.082*sp,b+.082*cp,h+.014),tip,
                 site.q(a+.072*sp,b-.072*cp,h-.061),tone,4)
        color=['f3b646','f2d367','ead39d'] if rad>5.9 else (['c45744','cf4c42','ae3838'] if rad>4.81 else ['e7af95','ea8a9e','e5a789'])
        for k in range(3):
            d=2*pi*k/3
            X=x+.117*cos(d);Z=z+.117*sin(d)
            top=h+.029+.039*rng.random()
            paint0=rng.choice(color)
            for b in range(6):
                q=d+b*pi/3
                a,e=cos(q),sin(q)
                mid=site.q(X,Z,top-.006)
                v=site.q(X+.082*a,Z+.082*e,top+.034)
                tri(mid,site.q(X+.053*a-.045*e,Z+.053*e+.045*a,top+.023),v,paint0,11)
                tri(mid,v,site.q(X+.053*a+.045*e,Z+.053*e-.045*a,top+.023),paint0,11)
            tri(site.q(X-.031,Z,top),site.q(X+.02,Z+.026,top),site.q(X+.02,Z-.026,top),'f4bd44',11)
