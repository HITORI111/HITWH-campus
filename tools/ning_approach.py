"""N 楼. The apron follows the mapped site when the building is moved.
The stair edges are visible in the 233.9 / 234.96 s flight. The physical
pitch, rise and continuation under the glass are estimates in map metres.
"""
import numpy as np
REFERENCE=True  # Five-storey B19 is also built from code on a clean checkout.
WEST,EAST=-336.,-332.
LEFT,RIGHT=-604.08,-573.96
BASE=22.50
RISE=1.136
COUNT=8

def grade(h,x,z):
    sl=np.s_[1100-616:1101-561,800-360:801-321]
    d=x[:,sl[1]]
    u=z[sl[0],:]
    def ramp(a,b,v):
        t=np.clip((v-a)/(b-a),0.,1.)
        return t*t*(3.-2.*t)
    # Land on the old level before the drive. Fade under the two wings
    # and at the back of the threshold. No new vertical discontinuity
    # across the existing central walking route.
    blend=ramp(LEFT-10.,LEFT+0.08,u)*ramp(RIGHT+11.,RIGHT-.08,u)
    blend=blend*ramp(-359.,-352.,d)*ramp(-323.,-330.,d)
    t=np.clip((EAST-d)/(EAST-WEST),0.,1.)
    target=BASE+RISE*t
    h[sl]+=blend*(target-h[sl])
    if not REFERENCE:return h
    # The 1F south entrance sits 4.21 m below the 2F east threshold.
    # Blend only along the exposed lower wings. Keep the east apron fixed.
    sl=np.s_[1100-682:1101-536,800-491:801-343]
    u=x[:,sl[1]];v=z[sl[0],:]
    side=ramp(-490.,-467.,u)*ramp(-346.,-376.,u)
    lower=ramp(-615.,-569.,v)*ramp(-537.,-554.,v)
    west=ramp(-431.,-459.,u)*ramp(-642.,-625.,v)*ramp(-537.,-554.,v)
    h[sl]+=side*np.maximum(lower,west)*(BASE+RISE-4.80-h[sl])
    return h

def steps(site):
    """Each of the eight stone noses has a separate vertical riser.
    The terrain, rather than a second box collider, supports the visitor.
    """
    from buildkit import box,quad
    x0,_,z0=site.rec['pos']
    y=BASE-site.y
    def pt(x,h,z):return x-x0,y+h,z-z0
    c=.5*(LEFT+RIGHT)
    span=RIGHT-LEFT
    run=(EAST-WEST)/COUNT
    for i in range(COUNT):
        x=EAST-run*i
        level=RISE*(i+1)/COUNT
        tone=('c8c6be','c1c0b8','c6c6bb','c9c8c0')[i%4]
        box(*pt(x-run*.5,level-.084,c),run+.001,.184,span,tone,12)
        box(*pt(x-.037,level-.012,c),.084,.059,span+.017,'aaa9a2',12)
        for j in range(-10,10):
            z=c+1.491*(j+.5*(i%2))
            box(*pt(x-run*.5,level+.009,z),run-.027,.005,.014,'878684',12)
    for sign,z in [(-1.,LEFT),(1.,RIGHT)]:
        # A thin raking stone cheek returns along each end.
        a,b=z,z+sign*.323
        p=(pt(EAST,.134,a),pt(WEST,RISE+.134,a),pt(WEST,RISE+.134,b),pt(EAST,.134,b))
        quad(*(p if sign>0 else p[::-1]),'d1ccc0',12)
        for edge,d in ((a,-sign),(b,sign)):
            v=(pt(EAST,.134,edge),pt(WEST,RISE+.134,edge),pt(WEST,RISE-.157,edge),pt(EAST,-.157,edge))
            quad(*(v if d>0 else v[::-1]),'a7a29b',12)
        box(*pt(WEST-.32,RISE+.044,z+sign*.158),.66,.179,.337,'c8c5bd',12)
    site.rec['entry_stairs']=dict(count=COUNT,toe=EAST,landing=WEST,rise=RISE,z=[LEFT,RIGHT])
