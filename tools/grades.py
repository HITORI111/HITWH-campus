"""Reconstruct a shared road profile inside the existing OSM widths.

A height sample includes trees/roofs in the source DSM. Smooth along roads
first. Blend at junctions before extending to the verge so a cross-street
cannot build a ridge across the middle of another road.
"""
import numpy as np
from scipy.ndimage import gaussian_filter, gaussian_filter1d, map_coordinates
from scipy.spatial import cKDTree
from geo import roads, LineString

PROFILES=(110496025,110496027,116521891,142940648,657768291,657768307,
          657768308,657768328,1262432757,1262432759)

def soften(h, x, z):
    paths=[]
    # The northern perimeter was split into two ways at an arbitrary
    # point on the incline. Treat it as one continuous elevation profile.
    north=LineString(list(roads[1262432759].coords)+list(roads[1262432757].coords)[1:])
    for i in PROFILES:
        if i==1262432757:continue
        line=north if i==1262432759 else roads[i]
        L=line.length
        arc=np.linspace(0,L,int(L/.65)+1)
        points=np.array([line.interpolate(d).coords[0] for d in arc])
        px,pz=points.T
        sample=map_coordinates(h,[pz+1100,px+800],order=1,mode='nearest')
        smooth=gaussian_filter1d(sample,13.4,mode='nearest')
        # Equalise crests and hollows on the steeper hillside roads.
        heavy=gaussian_filter1d(sample,26.2,mode='nearest')
        alpha=np.clip((abs(np.gradient(smooth,arc))-.07)*11.,0,1)
        alpha=gaussian_filter1d(alpha,14.)
        y=smooth*(1-alpha)+heavy*alpha
        # A grade limiter propagates only uphill towards the ends of a cut.
        for _ in range(2):
            for a in (y,y[::-1]):
                for j in range(1,len(a)):
                    a[j]=min(a[j-1]+.084,max(a[j],a[j-1]-.084))
            y=gaussian_filter1d(y,5,mode='nearest')
        paths.append((i,points,y))
    samples=np.vstack([p for i,p,y in paths])
    # The short link between 希望路 and the upper service drive has a rise
    # over its whole length. Reconcile both ends with the connected roads
    # before smoothing so the final six metres do not take all the climb.
    by_id={i:(p,y) for i,p,y in paths}
    p,y=by_id[657768307]
    ends=[]
    for position,other in [(p[0],657768291),(p[-1],657768308)]:
        q,zroad=by_id[other]
        ends.append(zroad[np.argmin(np.linalg.norm(q-position,axis=1))])
    y[:]=np.linspace(*ends,len(y))
    yy=np.concatenate([y for i,p,y in paths])
    nearby=cKDTree(samples)
    total=np.zeros_like(h)
    weight=np.zeros_like(h)
    fade=np.zeros_like(h)
    for i,p,y in paths:
        # A shared height at intersections. Soft normalisation keeps the long
        # streets unchanged away from crossings.
        d,j=nearby.query(p,k=44)
        ww=np.exp(-d**2*.025)
        y=(yy[j]*ww).sum(-1)/ww.sum(-1)
        y=gaussian_filter1d(y,6)
        x0,z0=np.floor(p.min(0)-18).astype(int)
        x1,z1=np.ceil(p.max(0)+19).astype(int)
        sl=np.s_[z0+1100:z1+1100,x0+800:x1+800]
        zz,xx=np.mgrid[z0:z1,x0:x1]
        d,j=cKDTree(p).query(np.stack((xx,zz),axis=-1),distance_upper_bound=17.)
        r=5.8 if i==110496025 else 4.7
        active=d<16.
        d=d[active]
        k=j[active]
        # Project onto the tangent between adjacent centre samples.
        ab=p[np.minimum(k+1,len(p)-1)]-p[np.maximum(k-1,0)]
        unit=ab/np.maximum(np.linalg.norm(ab,axis=1,keepdims=True),.01)
        along=((np.column_stack((xx[active],zz[active]))-p[k])*unit).sum(-1)
        target=y[k]+np.gradient(y)[k]*np.clip(along,-.37,.37)/.65
        target-=.012*np.minimum(d,r) # light crown, about 5 cm over a lane
        f=np.clip((d-r)/(15.-r),0.,1.)
        f=1.-f*f*(3.-2.*f)
        w0=f/(1.+.037*d*d)
        total[sl][active]+=w0*target
        weight[sl][active]+=w0
        fade[sl][active]=np.maximum(fade[sl][active],f)
    # Retain the canteen alignment, warehouse threshold, grade of No. 6
    # underpass, No. 7 entrances and the built surfaces of the upper court.
    # The west sidewalk descends independently of 学子路. Feather *all*
    # boundaries, including where the side lane curves behind the dorm.
    keep=np.clip((33.-abs(z+162))/11.,0.,1.)*np.clip((12.-abs(x+336))/6.,0.,1.)
    fade*=1.-keep*keep*(3.-2.*keep)
    import dormsites as dorm
    v=(z-dorm.CZ)*dorm.C-(x-dorm.CX)*dorm.S
    u=(x-dorm.CX)*dorm.C+(z-dorm.CZ)*dorm.S
    cut=np.clip((71.-abs(u))/8,0,1)*np.clip((13.-abs(v-5.))/6,0,1)
    yard=np.clip((29.-abs(u))/8,0,1)*np.clip((17.-abs(v-23.))/6,0,1)
    fade*=1.-np.maximum(cut,yard)
    unified=total/np.maximum(1.e-7,weight)
    # Smooth bends and opposing approach gradients before applying the
    # preserved thresholds. Divide by the support so open ground cannot
    # introduce a fictitious zero-height band along the edge.
    mask=(weight>0).astype('f4')
    blurred=gaussian_filter(unified,2.35)/np.maximum(1.e-6,gaussian_filter(mask,2.35))
    h+=fade*(.77*blurred+.23*unified-h)
