"""Shared garden datums. Local metres, X eastward in the scene, Z south.
Plate 26 places the blue roof on the dormitory side of the west garden.
Only 657768292 supplies the axis. The individual flights are illustrative.
"""
from math import atan2,pi
import numpy as np
from geo import roads
PAVILION=(-484.90,-344.28)
WIDTH=7.35
SPINE=roads[657768292]
START=np.array(SPINE.coords[0])
FINISH=np.array(SPINE.coords[-1])
L=float(np.linalg.norm(FINISH-START))
AXIS=(FINISH-START)/L
SIDE=np.array([AXIS[1],-AXIS[0]])
YAW=atan2(AXIS[1],AXIS[0])-pi*.5
# Leave a level crossing around the branch at chainage 31.92.
FLIGHTS=((8.,5),(23.9,6),(40.5,6),(57.5,7),(74.4,8))
CUTS=(0.,16.,31.92,49.,65.,L)
def sections(sample):
    levels=[sample(*(START+AXIS*s))for s in CUTS]
    a=0.
    for j,(middle,n) in enumerate(FLIGHTS):
        run=.54*n
        lo=middle-run*.5
        yield a,lo,levels[j],levels[j],0
        for k in range(n):
            a,b=lo+.54*k,lo+.54*(k+1)
            z=levels[j];dh=(levels[j+1]-z)/n
            yield a,b,z+k*dh,z+(k+1)*dh,j+1
        a=b
    yield a,L,levels[-1],levels[-1],0

def grade(h):
    def sample(x,z):
        i,j=x+800,z+1100
        a,b=int(i),int(j); u,v=i-a,j-b
        return (1-v)*((1-u)*h[b,a]+u*h[b,a+1])+v*((1-u)*h[b+1,a]+u*h[b+1,a+1])
    def fade(x):
        u=np.clip(x,0.,1.)
        return u*u*(3.-2.*u)
    # A recess under the tread mesh keeps the metre grid below each riser.
    # Preserve the original heights at both connections to the paths.
    sl=np.s_[664:686,650:760]
    z,x=np.mgrid[-436:-414,-150:-40]
    dx,dz=x-START[0],z-START[1]
    u=AXIS[0]*dx+AXIS[1]*dz
    v=SIDE[0]*dx+SIDE[1]*dz
    cells=list(sections(sample))
    profile=np.interp(u,[c[0] for c in cells]+[L],[c[2]for c in cells]+[cells[-1][3]])
    end=np.minimum(u,L-u)
    # Store the endpoint datums within narrow pads so rebuilding the geometry
    # from the modified terrain gives the very same six landing heights.
    depth=np.zeros_like(u)
    for middle,n in FLIGHTS:
        depth=np.maximum(depth,.19*(1.-fade((abs(u-middle)-n*.27-.88)/1.65)))
    w=(1.-fade((abs(v)-4.5)/3.05))*fade((end+1.45)/1.25)
    h[sl]+=w*(profile-depth-h[sl])
    cx,cz=PAVILION
    y=sample(cx,cz)
    sl=np.s_[745:767,304:326]
    z,x=np.mgrid[-355:-333,-496:-474]
    dist=np.maximum(abs(x-cx)-3.94,abs(z-cz)-3.57)
    h[sl]+=(y-h[sl])*(1.-fade(dist/3.34))
