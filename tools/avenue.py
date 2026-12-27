"""Three-dimensional, branch-driven street trees. No photographs in the canopy.
The twig mask, leaf venation and bark shading are generated from metric geometry.
"""
from math import sin,cos,pi,tau,hypot,sqrt
import random,zlib,struct
import numpy as np
from geo import ROOT

def atlas(folder):
    # Four different sprays. Red = local lightness, green = blade angle /
    # species response, blue = normal tilt and zero for wood, alpha = coverage.
    size=512
    out=np.zeros((2*size,2*size,4),'u1')
    rng=random.Random(617)
    for k in range(4):
        grid=np.zeros((size,size,4),np.float32)
        def line(a,b,r0,r1):
            x,y=a
            dx,dy=b[0]-x,b[1]-y
            sy=slice(max(0,int(min(y,b[1])-r0-2)),int(max(y,b[1])+r0+3))
            sx=slice(max(0,int(min(x,b[0])-r0-2)),int(max(x,b[0])+r0+3))
            yy,xx=np.ogrid[sy,sx]
            t=np.clip(((xx-x)*dx+(yy-y)*dy)/(dx*dx+dy*dy+.0001),0,1)
            dist=np.hypot(xx-x-t*dx,yy-y-t*dy)
            fg=dist<r0*(1.-t)+r1*t
            grid[sy,sx][fg]=[.58,.5,0.,1.]
        leaves=[]
        def leaf(x,y,a):
            l=rng.uniform(40,75)
            w=l*rng.uniform(.23,.47)
            tx=x+.17*l*cos(a)
            ty=y+.17*l*sin(a)
            line((x,y),(tx,ty),1.3,.71)
            leaves.append((tx,ty,l,w,a))
        def shoot(x,y,a,length,n):
            old=x,y
            for j in range(n):
                ang=a+rng.uniform(-.23,.23)
                x+=cos(ang)*length/n
                y+=sin(ang)*length/n
                line(old,(x,y),2.91-2*j/n,2.91-2*(j+1)/n)
                old=x,y
                if j>0:
                    for s in (-1,1):
                        leaf(x,y,a+s*rng.uniform(.52,1.58))
            leaf(x,y,a)
        shoot(252,498,-1.57+rng.uniform(-.17,.17),388,8)
        for side in (-1,1):
            for j in range(3):
                angle=-1.57+side*(1.18-.26*j+rng.uniform(-.12,.12))
                origin=(250,433-j*91+rng.uniform(-13,13))
                # Short connecting node between central rib and laterals.
                line((248-4*j,origin[1]+26),origin,2.45,2.)
                shoot(*origin,angle,rng.uniform(127,163),4)
        rng.shuffle(leaves)
        for x,y,L,W,theta in leaves:
            r=int(L+W*.23)+2
            sy=slice(max(0,int(y)-r),min(size,int(y)+r+1))
            sx=slice(max(0,int(x)-r),min(size,int(x)+r+1))
            yy,xx=np.ogrid[sy,sx]
            u=((xx-x)*cos(theta)+(yy-y)*sin(theta))/L
            v=(-(xx-x)*sin(theta)+(yy-y)*cos(theta))/W
            v+=.13*np.sin(u*3.)*rng.uniform(-1.,1.)
            a=np.abs(v)
            # Toothed, lobed broadleaf, highlighted central rib and lateral veins.
            margin=np.sin(np.clip(u,0,1)**.73*pi)**.79
            margin*=.83+.17*np.cos(5*pi*u+.72)+.038*np.sin(u*111.+v)
            inside=(a<margin)&(u>0)&(u<1)
            shade=rng.uniform(.27,.86)+.105*u+.13*v
            shade+=.13*(a<.022)+.041*(np.abs((u-.29*a+.016)% .151-.016)<.009)
            shade-=.056*np.cos(39*u-11*a)
            b=grid[sy,sx]
            b[:,:,0][inside]=shade[inside]
            b[:,:,1][inside]=rng.uniform(.11,.95)
            b[:,:,2][inside]=(.53+.36*v)[inside]
            b[:,:,3][inside]=1
        grid[:5]=0;grid[-5:]=0;grid[:,:5]=0;grid[:,-5:]=0
        # Extend the colours through transparent texels to prevent dark halos.
        from scipy.ndimage import distance_transform_edt
        ids=distance_transform_edt(grid[:,:,3]<.5,return_distances=False,return_indices=True)
        grid[:,:,:3]=grid[ids[0],ids[1],:3]
        r,c=divmod(k,2)
        out[r*size:(r+1)*size,c*size:(c+1)*size]=np.rint(np.clip(grid,0,1)*255)
    (folder/'spray.bin').write_bytes(zlib.compress(out.tobytes(),6))
    print('Leaf cover',np.mean(out[:,:,3])/255.)

def unit(q):return q/max(.00001,sqrt(q@q))
def member(p,n,c,uv):
    return (*p,*n,*c,1.,*uv)
up=np.array((0.,1.,0.))
def tree(seed):
    rng=random.Random(seed)
    R=rng.uniform
    trunk=[];green=[]
    def emit(dst,p,q,r,s):
        dst.extend([p,q,r,p,r,s])
    def limb(points,rads,sides,path=0):
        guide=np.array((1.,0.,.0)) if abs(unit(points[-1]-points[0])[0])<.8 else np.array((.0,0.,1.))
        phase=R(0,tau)
        for j,(a,r) in enumerate(zip(points,rads)):
            tangent=unit(points[min(j+1,len(points)-1)]-points[max(j-1,0)])
            guide=unit(guide-tangent*(tangent@guide))
            normal=np.cross(tangent,guide)
            loop=[]
            if j:path+=np.linalg.norm(points[j]-points[j-1])
            for k in range(sides+1):
                angle=tau*k/sides+phase
                ray=guide*cos(angle)+normal*sin(angle)
                scale=1.+.033*sin(angle*3+path*1.37)+.027*cos(angle*5-path*.61)
                if a[1]<.66:scale+=.15*cos(angle*7+path)
                p=a+ray*r*scale
                loop.append(member(p,unit(ray+tangent*.043),(.64,.75,.44),(k/sides,path)))
            if j:
                for k in range(sides):emit(trunk,last[k],loop[k],loop[k+1],last[k+1])
            last=loop
    def spray(p,direction,length):
        # A twig supports three sprays on different axes, with a bent midrib.
        width=length*R(.73,1.08)
        a=R(0,tau)
        axis=unit(direction)
        side=unit(np.cross(axis,[sin(a),cos(a),R(-.8,.8)]))
        facing=unit(np.cross(side,axis))
        row,col=divmod(rng.randrange(4),2)
        main=unit(p-[0,6.45,0]+direction*.55)
        shade=R(.72,1.04)*min(1.,.52+.13*hypot(p[0],p[2])+.044*(p[1]-4.))
        phase=R(0,1)
        for j,t in enumerate((0.,.56,1.)):
            root=p+axis*length*t+facing*length*.168*sin(t*pi)
            for k,sign in enumerate((-1,1)):
                loc=root+side*(width*sign*.5)
                n=unit(main*.66+up*.49+facing*.29+side*.238*sign+axis*.15*t)
                v=member(loc,n,(shade*(.83+.17*t),phase,t),((col+k)*.5,(row+1-t)*.5))
                if not k:left=v
                else:right=v
            if j:emit(green,l,r,right,left)
            l,r=left,right
    jitter=lambda a:np.array([R(-a,a),R(-a,a),R(-a,a)])
    # The first fork is clear of pedestrians. Irregular trunk sweep and flared roots.
    yaw=R(0,tau)
    height=R(.94,1.07)
    spine=[np.array([.012*y+.11*sin(y*.74+yaw)-.11*sin(yaw),y*height,-.018*y+.016*y*sin(y+.31)]) for y in (-.29,.08,.31,.86,1.4,2.05,2.63,3.04,3.61,4.43,5.36,6.46,7.53,8.63)]
    limb(spine,[.332,.272,.214,.187,.176,.167,.156,.148,.131,.99e-1,.078,.059,.036,.014],13)
    for k in range(6):
        axis=np.array([cos(k+seed),0,sin(k+seed)])
        limb([spine[2]+axis*.116,axis*.284+up*.071,axis*.45-up*.035],[.077,.062,.019],5)
    for i in range(14):
        ang=yaw+i*2.39996+R(-.19,.19)
        h=5+int(i*.546)
        start=spine[h]
        radial=np.array([cos(ang),0,sin(ang)])
        tangent=np.cross(up,radial)
        reach=R(2.03,2.83)*(.73 if i<3 or i>11 else 1.)
        gain=R(1.39,2.49)
        end=start+radial*reach+gain*up
        elbow=start+radial*(.31*reach)+up*gain*.51+jitter(.145)
        mid=start+radial*(.71*reach)+up*gain*.66+jitter(.21)
        rad=R(.065,.098)*(1.-i*.034)
        limb([start,elbow,mid,end],[rad,rad*.79,rad*.55,.018],7)
        for j,origin in enumerate([elbow,(mid+elbow)*.5,mid,(mid+end)*.5,end]):
            lateral=(1 if j%2 else -1)*R(.39,.93)
            direction=radial*R(.1,.47)+tangent*lateral+up*R(.44,1.23)
            b=origin+direction*.55+jitter(.158)
            c=origin+direction
            limb([origin,b,c],[.033,.023,.008],5)
            for k,base in enumerate((b,c)):
                f=unit(direction*.48+jitter(.79)+up*.16)
                if i<2 and f[1]<-.28:f[1]=.07
                tip=base+f*R(.29,.58)
                limb([base,tip],[.015,.006],4)
                for t in range(3):
                    spray(tip-.07*f,unit(f*.74+jitter(.91)+up*.09),R(1.05,1.62))
    return trunk,green

def write(folder):
    atlas(folder)
    with (folder/'trees.bin').open('wb') as f:
        for k in range(3):
            for a in tree(104+k*233):
                v=np.asarray(a,'<f4')
                assert np.isfinite(v).all()
                f.write(struct.pack('<I',len(v)))
                for i,j in [(0,3),(3,6),(6,10),(10,12)]:f.write(v[:,i:j].tobytes())
if __name__=='__main__':write(ROOT/'game/data')
