"""Library east road, lower perimeter walk and Tanhai parking apron.

Rear height is estimated from both obliques 27 and 30. The west entrance,
stone bed, datum at the building centre and front steps remain unchanged.
"""
import numpy as np

CX,CZ=-229.,-714.
LEVEL=26.5
REAR_RISE=4.18
REAR_HALF=20.93
RETURN=65.9
# Independent local dimensions of rear cheek and hanging apron.
APRON_IN=24.95
APRON_OUT=45.08
APRON_ANGLE=.0
WALK_RADIUS=37.03
WALK_ANGLE=.0
WALK_SEMI=59.438
WALK_WIDTH=4.176
# A narrow grass and low curb between the outside walk and the road.
STEM=39.45
START_X=40.
TOP_X=41.
BANK_END=47.4

def smooth(v):
    v=np.clip(v,0.,1.)
    return v*v*(3.-2.*v)

def approach(offset):
    return REAR_RISE*(1.-smooth((abs(offset)-REAR_HALF)/(RETURN-REAR_HALF)))

def grade(h,x,z):
    # The row across from the Tanhai entrance in 33 spans a break in
    # the coarse height grid. Keep the crossfall across the lane, but
    # carry the local shoulder level beneath both axles. Blend back to
    # the original terrain before reaching the open area to the south.
    strip=np.s_[1100-770:1101-750,800-393:801-326]
    u=x[:,strip[1]]
    v=z[strip[0],:]
    face=h[strip]
    weight=smooth((u+392.)/10.)*smooth((-u-326.)/9.)
    run=np.clip((v+762.)/12.,0.,1.)
    # One metre of tangent at the parking lip, then a continuous ramp.
    # Blending a constant height into a falling bank would double the
    # grade roughly half way down the return.
    k=1./12.
    t=np.where(run<k,.5*run*run/k,run-.5*k)/(1.-.5*k)
    target=face[0:1]+t*(face[-1:]-face[0:1])
    face+=weight*(target-face)
    sl=np.s_[1100-783:1100-644,800-220:800-145]
    u=np.abs(z[sl[0],:]-CZ)
    d=x[:,sl[1]]-CX
    def fade(a,b,v):return 1.-smooth((v-a)/(b-a))
    # Level road crossfall and a nearly vertical retained edge adjacent to
    # the existing low circular walk. The embankment flares near the turns,
    # just beyond the two tapered ends of the retaining wall.
    flare=smooth((u-BANK_END)/12.13)
    low=START_X-24.561*flare
    high=TOP_X-6.56*flare
    weight=smooth((d-low)/(high-low))
    gain=approach(u)*weight
    # At the orchard side the terrain is already higher than the service
    # court. Let the underlying slope take over, without cutting a trench.
    base=h[sl]
    delta=np.maximum(0.,LEVEL+gain-base)
    join=fade(71.82,82.32,d)*fade(RETURN,RETURN+1.,u)*weight
    h[sl]+=delta*join
    return h
