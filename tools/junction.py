"""The Xuezi/Yuanyao T junction, measured in a shared local frame.

Origin is the crossing of two recorded OSM centrelines. u positive to the
right, v along the drone view in the user's source 358853967, 04:15–20.
North in these functions is along Xuezi, not map north. See junction_audit.py.
"""
from math import pi,cos,sin,hypot,ceil
import numpy as np
from shapely.geometry import Polygon,LineString,Point,box as rectangle
from geo import roads
ORIGIN=roads[116521891].coords[0]
TURN=.01546
C,S=cos(TURN),sin(TURN)
BASE=14.891
A=.58
B=1.16
DOOR=1.91
WING=38.16
RECESS=6.60
OPEN=6.38
END=12.27
STAIRS=[(4.6,6.48,.0,A,4),(12.15,14.03,A,B,4),(25.62,28.063,B,DOOR,6)]

def xy(u,v):
    return ORIGIN[0]+u*C+v*S,ORIGIN[1]+u*S-v*C
def uv(x,z):
    return (x-ORIGIN[0])*C+(z-ORIGIN[1])*S,(x-ORIGIN[0])*S-(z-ORIGIN[1])*C
def area(u,v,r,s):
    return Polygon([xy(u,v),xy(r,v),xy(r,s),xy(u,s)])
def level(v):
    return BASE+.00082*v
def grades(h,x,z):
    """Flights have smooth supporting collision, identical ground on landings.
    Do not lift the roadway, or continue the terrace across Yuanyao."""
    mask=np.s_[672:755,470:548]
    u,v=uv(x[:,mask[1]],z[mask[0],:])
    ramp=lambda q:np.clip(q,0.,1.)
    def ease(q):
        a=ramp(q)
        return a*a*(3.-2.*a)
    def flight(k):
        first,last,a,b,n=STAIRS[k]
        return (b-a)*ramp((u-first)/(last-first))
    guard=ease((v-4.37)/1.75)*(1.-ease((v-40.)/5.65))
    deck=flight(0)*guard
    deck+=flight(1)*ease((v-6.8)/2.15)*(1.-ease((v-36.25)/4.82))
    deck+=flight(2)*ease((v-7.8)/5.2)*(1.-ease((v-26.)/7.3))
    edge=1.-ease((u-31.85)/14.2)
    cover=ease((u-3.67)/.89)*edge*ease((v-3.21)/1.)*(1.-ease((v-42.)/5.98))
    # The door of the canteen is above the topmost landing. Keep visual
    # thresholds and the physical support at exactly the same reference.
    target=level(v)+deck
    h[mask]+=cover*(target-h[mask])

