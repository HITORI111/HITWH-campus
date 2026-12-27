"""Two level changes between the student centre and the sports hall.

Photo 27 and the 232.4 s flight show a planted lower retaining ledge
and a high court. These elevations and returns are model estimates.
Protect the original diagonal street, including its road shoulders.
"""
import numpy as np
WEST_LEVEL=22.5
WEST_DROP=.968
EAST_LEVEL=27.839
STEP=.894
LOW_FACE=-211.
UPPER_FACE=-208.

def blend(t):
    t=np.clip(t,0.,1.)
    return t*t*(3.-2.*t)

def edges(z):
    # The wall flares towards the narrow end of the diagonal street.
    # Preserve a service path along the west face of the gym.
    t=blend((z+578.)/21.)
    return LOW_FACE+2.918*t,UPPER_FACE+6.472*t

def road_z(x):
    # The public road continues on its original OSM alignment.
    from geo import roads
    pts=np.asarray(roads[110496027].coords)
    order=pts[:,0].argsort()
    return np.interp(x,pts[order,0],pts[order,1])

def grade(h,x,z):
    sl=np.s_[1100-640:1101-540,800-294:801-103]
    X=x[:,sl[1]]
    Z=z[sl[0],:]
    old=h[sl]
    # Preserve the west flights and the base under the circular coffee
    # shop. Ease only the northern return and the east access lane.
    west=WEST_LEVEL+1.765*blend((-606.3-Z)/20.82)
    west=west-.654*blend((-X-264.)/16.)*blend((-Z-604.)/12.)
    east=EAST_LEVEL+.376*blend((X+154.)/35.)
    # The two one-cell drops are faced continuously with stone in
    # squares.py. The planted bench between them is not a vehicle ramp.
    a,b=edges(Z)
    low=blend(X-a)
    high=blend(X-b)
    step=west+STEP*low
    desired=step+(east-step)*high
    # Reach grade before the sidewalk. At the gym entrance allocate a
    # longer approach to accommodate the change in height from the road.
    shoulder=road_z(X)-6.64
    plateau=np.interp(X,[-213.,-207.,-189.,-165.,-155.,-143.,-118.],
                       [-553.,-557.,-558.77,-564.67,-573.49,-573.49,-570.301])
    access=blend((shoulder-Z)/np.maximum(6.,shoulder-plateau))
    rear=blend((Z+638.)/15.13)
    sides=blend((X+293.)/10.95)*blend((-X-104.)/14.09)
    normal=old+access*(desired-old)
    # Ease the longitudinal slope at the red forecourt, keeping the door
    # on a flat landing while following the real diagonal curb below.
    t=np.clip((shoulder-Z)/np.maximum(6.,shoulder-plateau),0.,1.)
    eps=.138
    s=np.where(t<eps,.5*t*t/eps,np.where(t>1.-eps,(1.-eps)-.5*(1.-t)**2/eps,t-.5*eps))
    t=s/(1.-eps)
    idx=shoulder+1100-sl[0].start
    j=np.clip(np.floor(idx).astype(int),0,old.shape[0]-2)
    anchor=np.take_along_axis(old,j,axis=0)*(j+1.-idx)+np.take_along_axis(old,j+1,axis=0)*(idx-j)
    ramp=anchor+(east-anchor)*t
    approach=blend((X+173.7)/13.8)*blend((shoulder-Z)/2.1)
    normal+=approach*(ramp-normal)
    h[sl]+=rear*sides*(normal-old)
    # The foot of the two broad west flights is below the ring of the
    # building. Continue this pad around the end walls, blend to the
    # original level at the central street and stop under the landing.
    sl=np.s_[1100-643:1101-539,800-309:801-245]
    X=x[:,sl[1]]
    Z=z[sl[0],:]
    w=blend((X+308.)/14.)*blend((-X-248.)/30.)
    w=w*blend((Z+642.)/28.)*blend((-Z-540.)/15.)
    w=w*(1.-blend((X+281.5)/5.2)*blend((Z+611.)/6.)*blend((-Z-566.)/6.))
    h[sl]+=w*(WEST_LEVEL-WEST_DROP-h[sl])
    return h
