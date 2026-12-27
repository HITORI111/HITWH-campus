"""HITWH landmarks. Dimensions are visual estimates in metres, re-anchored
to site coordinates. References are numbered as in references/hitwh-aerial.
"""
from buildkit import box, beam, solid, cyl, quad, tri, node, sign
from math import pi, sin, cos, atan2, hypot, sqrt
import songhai as sh

IVORY = 'ebe8db'
WHITE = 'f8f6eb'
WARM = 'dec298'
HAZE = 'c6c9c3'
SLATE = '555f69'
RIM = '89939c'
INK = '344552'
GOLD = 'a0814e'
GLASS = ('354d5b', '386079', '33576b', '426472', '325d62', '51857d')
BAY = (1, 4, 5, 2, 1, 3, 0, 2, 3, 4, 0, 1, 1)


def _pillar(x, z, foot, height, r, paint=IVORY, sides=10):
    cyl(x, foot + height*.5, z, r, height, paint, sides, r*.86)
    for y, h, k, col in [(.04,.08,1.38,HAZE),(.1,.045,1.19,WHITE),
                         (.91,.033,1,HAZE), (.96,.08,1.24,WHITE)]:
        cyl(x, foot+height*y, z, r*k, h*height, col, sides)


def _order(x,z,base,top,r,paint=WARM):
    """Fluted shaft, mouldings and two layers of leaf relief. Frames 033 and 210."""
    a=base+r*.84
    b=top-r*2.2
    # Profile rings at the torus, neck, bell, and abacus.
    rings=[(base,1.33),(base+.18*r,1.33),(base+.26*r,1.18),
           (base+.38*r,1.19),(base+.48*r,1.26),(base+.64*r,1.11),
           (a,1.03),(b,.92),(b+.1*r,1.04),(b+.22*r,1.04),
           (b+.32*r,.91),(top-.74*r,1.16),(top-.38*r,1.36),(top-.27*r,1.37)]
    def p(t,y,rad):
        return x+r*rad*sin(t),y,z+r*rad*cos(t)
    for h,((y0,r0),(y1,r1)) in enumerate(zip(rings,rings[1:])):
        if h==6: continue
        for i in range(16):
            t=i*pi/8
            u=t+pi/8
            quad(p(t,y0,r0),p(u,y0,r0),p(u,y1,r1),p(t,y1,r1),paint if h not in (1,8) else 'bca785')
    for i in range(18):
        t=i*pi/9
        u=t+pi/9
        v=(t+u)/2
        for angle,ra,end,rb in [(t,1,v,.92),(v,.92,u,1)]:
            quad(p(angle,a,ra),p(end,a,rb),p(end,b,rb*.916),p(angle,b,ra*.916),paint)
    for tier in range(2):
        for j in range(10):
            t=(j+tier*.5)*pi/5
            h=b+(.28+tier*.64)*r
            k=.92+.13*tier
            bottom=p(t,h,k)
            middle=p(t,h+.69*r,k+.28)
            upper=p(t,h+1.02*r,k+.48)
            for side in (-1,1):
                outer=p(t+side*.26,h+.64*r,k+.21)
                tri(bottom,outer,middle,paint) if side>0 else tri(bottom,middle,outer,paint)
                tri(middle,outer,upper,paint) if side>0 else tri(middle,upper,outer,paint)
    box(x,top-.14*r,z,2.92*r,.3*r,2.92*r,paint)


def _balusters(x,z,y,width,n):
    for dy,h,w in [(0,.22,.44),(.91,.12,.27),(1.03,.14,.39)]:
        box(x,y+dy,z,width+.13,h,w,IVORY)
    for j in range(n):
        xx=x+width*((j+.5)/n-.5)
        cyl(xx,y+.32,z,.119,.48,WHITE,6,.061)
        cyl(xx,y+.69,z,.061,.32,WHITE,6,.106)


def _gable(x, y, z, width, rise):
    """Shallow Greek pediment facing the main approach."""
    a=(x-width/2,y,z)
    b=(x+width/2,y,z)
    c=(x,y+rise,z)
    tri(a,b,c,HAZE)
    tri((x-width*.4,y+.16,z+.03),(x+width*.4,y+.16,z+.03),(x,y+rise*.87,z+.03),IVORY)
    for edge in (a,b):
        beam(edge,c,.19,WHITE)
    box(x,y-.15,z-.28,width+.35,.4,.85,WHITE)
    box(x,y-.45,z-.32,width,.18,.72,HAZE)


def _row(x, z, length, angle, y, levels, pitch=3.7, spacing=3.1, glass=GLASS,
         width=.54, glazed=False, arch=False, lighttrim=True):
    """Wall-local U/Y, facing the outward normal (-sin,cos)."""
    ca,sa=cos(angle),sin(angle)
    num=max(1,round(length/spacing))
    sep=length/num
    hw=sep*width*.5
    wh=pitch*(.79 if glazed else .58)
    def pt(u,v,bias):
        return x+ca*u-sa*bias,v,z+sa*u+ca*bias
    def rect(u0,u1,y0,y1,depth,color,kind=0):
        quad(pt(u0,y0,depth),pt(u1,y0,depth),pt(u1,y1,depth),pt(u0,y1,depth),color,kind)
    for i in range(num):
        u=(i+.5-num/2)*sep
        for j in range(levels):
            v=y+pitch*(j+.52)
            y0,y1=v-wh*.5,v+wh*.5
            tint=glass[BAY[(i*5+3*j+int(x+z))%len(BAY)]%len(glass)]
            rect(u-hw-.1,u+hw+.1,y0-.1,y1+.12,.046,INK)
            rect(u-hw,u+hw,y0,y1,.083,tint,1)
            if not glazed and lighttrim:
                # Close-up snow-mov/05: bronze cross-bars, a taller lower
                # pane, and partly drawn green shades behind the glazing.
                transom=y0+wh*.66
                if not arch and (3*i+j+round(z))%7 in (0,3,5):
                    shade=transom if (i+j)%2 else y0+.14
                    rect(u-hw+.08,u+hw-.08,shade,y1-.056,.099,'638f7a')
                rect(u-hw,u+hw,transom-.035,transom+.035,.125,'756f64')
                rect(u-.035,u+.035,y0,transom if i%3==0 else y1,.123,'726a5c')
                rect(u-hw-.17,u+hw+.17,y0-.17,y0-.04,.108,WHITE)
            if arch:
                for k in range(9):
                    t0,t1=pi*k/9,pi*(k+1)/9
                    def point(t,offs):
                        return pt(u+(hw+offs)*cos(t),y1+(hw*.54+offs)*sin(t),.08)
                    tri(pt(u,y1,.08),point(t0,0),point(t1,0),tint,1)
                    quad(point(t0,0),point(t0,.16),point(t1,.16),point(t1,0),WHITE)


def _body(x,z,width,depth,foot,h,levels,spacing=3.4,front=True):
    from hall import row
    box(x,foot+h/2,z,width,h,depth,IVORY,17)
    box(x,foot+h-.14,z,width+.88,.42,depth+.88,WHITE)
    box(x,foot+h-.52,z,width+.45,.26,depth+.45,RIM)
    box(x,foot+h+.04,z,width-.66,.3,depth-.66,'a4a39b')
    pitch=(h-.92)/levels
    for d in range(0 if front else 1,4):
        row(x-sin(d*pi/2)*width*.5,z+cos(d*pi/2)*depth*.5,
             (depth if d%2 else width)-.5, d*pi/2,foot+.25,levels,pitch,spacing)
    if foot==0:
        # #13 and 814528380 @ 00:21 show a shallow coping, inset deck
        # and projecting rectangular piers on both end wings.
        for end in (-1,1):
            edge_z=z+end*(depth*.5-.051)
            edge_x=x+end*(width*.5-.051)
            box(x,h+.46,edge_z,width+.12,.84,.381,IVORY)
            box(edge_x,h+.46,z,.381,.84,depth+.16,IVORY)
            box(x,h+.91,edge_z,width+.39,.138,.489,WHITE)
            box(edge_x,h+.91,z,.489,.138,depth+.42,WHITE)
            for j in range(round(width/8.6)+1):
                u=x+width*(j/round(width/8.6)-.5)
                box(u,h+.61,edge_z,.66,1.17,.71,WHITE)
            for j in range(1,round(depth/8.6)):
                v=z+depth*(j/round(depth/8.6)-.5)
                box(edge_x,h+.61,v,.71,1.17,.66,WHITE)
        for j in range(1,round(width/5.6)):
            box(x+width*(j/round(width/5.6)-.5),h+.214,z,.06,.059,depth-.98,RIM)
        box(x,-.62,z,width+.24,2.04,depth+.24,SLATE)
        solid(x,h*.5-1,z,width,h+2,depth)


def _entrance(x,z,base,width):
    """Two glazed leaves with metal push bars, a transom and deep reveals."""
    box(x,base+1.65,z+.035,width+.24,3.32,.25,'344751')
    for side in [-1,1]:
        u=x+side*width*.25
        box(u,base+1.37,z+.175,width/2-.07,2.68,.12,'426172',1)
        for col in [-1,1]:
            box(u+col*(width*.25-.038),base+1.37,z+.241,.07,2.71,.075,'b3b8b2')
        box(u,base+.16,z+.256,width/2,.26,.075,'838d91')
        box(u,base+1.03,z+.255,width/2,.145,.071,'ae8c56')
        p=x+side*.17
        for y in [.87,1.69]:
            box(p,base+y,z+.317,.069,.068,.17,GOLD)
        box(p,base+1.28,z+.396,.079,.88,.08,'d9ae67')
    box(x,base+2.74,z+.225,width+.19,.119,.176,HAZE)
    box(x,base+3.01,z+.197,width,.43,.12,'416474',1)
    box(x,base+3.32,z+.174,width+.42,.155,.38,'a6a5a1')


def _main():
    import hall
    hall.main()


def _ring(x,z,r1,r2,y,height,c0,c1,start=-pi,end=pi,n=64,ratio=1):
    def p(a,r,v):
        return x+sin(a)*r,v,z+cos(a)*r*ratio
    for i in range(n):
        a,b=start+(end-start)*i/n,start+(end-start)*(i+1)/n
        v=y+height
        quad(p(a,r1,v),p(a,r2,v),p(b,r2,v),p(b,r1,v),c1)
        if height:
            quad(p(a,r2,y),p(b,r2,y),p(b,r2,v),p(a,r2,v),c0)
            quad(p(b,r1,y),p(a,r1,y),p(a,r1,v),p(b,r1,v),c0)
            quad(p(a,r1,y),p(b,r1,y),p(b,r2,y),p(a,r2,y),c0)
    if height and end-start<2*pi-.01:
        for a in [start,end]:
            quad(p(a,r1,y),p(a,r2,y),p(a,r2,y+height),p(a,r1,y+height),c0)


def _arc():
    # #11 and the 2026 frontal frame show a segment, shorter than a semicircle.
    o=node('arc','日月湖长廊',sh.CX,sh.CZ)
    o['gallery_angle']=2*sh.HALF_ANGLE
    o['gallery_radius']=sh.RAD
    o['pairs']=10
    angle=sh.HALF_ANGLE
    delta=sh.SHIFT
    # The compass is inlaid in the actual paving shader. No overlapping disks.
    # Paired fluted shafts with alternating stone courses, as seen in
    # 814528380 @ 00:33. The axial gap remains clear.
    for i in range(10):
        a=(i/9-.5)*2*angle
        for r in (32.75-delta,36.25-delta):
            x,z=sin(a)*r,cos(a)*r
            _order(x,z,1.26,8.31,.485,'ddc6a1')
            box(x,.54,z,1.27,1.24,1.27,'988c7c',rot=-a)
            for level in range(5):
                for side in range(4):
                    t=a+side*pi*.5
                    # Offset every other row by half a brick.
                    cuts=[-.63,-.32,.32,.63] if level%2 else [-.63,0,.63]
                    for j,(lo,hi) in enumerate(zip(cuts,cuts[1:])):
                        def m(u,h):
                            return x+.644*sin(t)+u*cos(t),h,z+.644*cos(t)-u*sin(t)
                        y=.23*level
                        tone=['bcb1a0','ccc0ad','ded6ca','bdb4af'][(level*7+j+i+side)%4]
                        quad(m(lo+.011,y),m(hi-.011,y),m(hi-.011,y+.214),m(lo+.011,y+.214),tone)
            box(x,1.19,z,1.4,.15,1.4,HAZE,rot=-a)
            solid(x,4,z,1.30,9.3,1.30,-a)
    # Dark fascia plaques with four diamond motifs and recessed downlights
    # show up clearly in 358853967 @ 03:30.
    for i in range(9):
        a=((i+.5)/9-.5)*2*angle
        x,z=sin(a)*sh.RAD,cos(a)*sh.RAD
        cyl(x,8.266,z,.34,.058,'655e57',12)
        cyl(x,8.224,z,.28,.045,'ffdeb2',12,kind=2)
        for r,side in [(37.19-delta,1),(31.85-delta,-1)]:
            def f(u,v,depth):
                return ((r+depth*side)*sin(a)+u*cos(a),v,(r+depth*side)*cos(a)-u*sin(a))
            box(*f(0,9.47,0),3.79,.76,.19,'64686d',rot=-a)
            for k in [-1.41,-.47,.47,1.41]:
                edges=[(k-.23,9.47),(k,9.73),(k+.23,9.47),(k,9.21)]
                for j in range(4):
                    p0,p1=edges[j-1],edges[j]
                    tri(f(*p0,.113),f(*p1,.113),f(k,9.47,.19),
                        ('8c8c85','b0aca2','747471','838588')[j])
    for r1,r2,y,h,col in [(31.56,37.42,8.28,.22,HAZE),(31.64,37.36,8.5,.21,SLATE),
                           (31.91,37.17,8.71,1.52,IVORY),
                           (31.7,37.35,10.23,.18,'8a8e90'),
                           (31.52,37.48,10.41,.27,SLATE),
                           (31.34,37.59,10.68,.16,RIM),(31.8,37.2,10.84,.24,'c8ba9e')]:
        _ring(0,0,r1-delta,r2-delta,y,h,col,col,-angle,angle,64)
    # Exposed inner gutter and radial dividers in the overhead winter view.
    _ring(0,0,32.16-delta,36.83-delta,11.056,.068,'b7b1a3','aba9a3',-angle,angle,64)
    for r in (31.87-delta,37.04-delta):
        _ring(0,0,r-.183,r+.183,10.97,.58,HAZE,WHITE,-angle,angle,64)
    for i in range(10):
        t=(i/9-.5)*2*angle
        box(sh.RAD*sin(t),11.21,sh.RAD*cos(t),.176,.27,5.19,HAZE,rot=-t)
    # Central scroll crest, with a moulded ridge on either face.
    for depth,flip in [(37.17-delta,1),(31.78-delta,-1)]:
        for i in range(28):
            def q(j,up=0):
                t=pi*(j/28)
                return (3.01*cos(t),10.95+2.08*sin(t)+up,depth-.08*cos(t)**2)
            tri((0,10.96,depth),q(i),q(i+1),IVORY)
            quad(q(i),q(i+1),q(i+1,.19),q(i,.19),SLATE)
            beam(q(i,.28),q(i+1,.28),.097,HAZE,5)
        for s in [-1,1]:
            for n in range(2):
                x0=s*(2.52+1.25*n)
                for k in range(21):
                    def spiral(j):
                        t=j/21*pi*2.76
                        radius=.59-j*.024
                        return x0+s*radius*cos(t),11.34+radius*sin(t),depth+flip*.19
                    beam(spiral(k),spiral(k+1),.114,'888d8c',5)
            for k in range(3):
                for i in range(8):
                    def tail(j):
                        t=j/8
                        return s*(3.46+t*(3.41-.52*k)),10.94+(1.08-.23*k)*(1-t*t),depth+flip*.02
                    beam(tail(i),tail(i+1),.115,HAZE,5)
            tri((s*3.46,10.94,depth),(s*6.81,10.94,depth),(s*3.46,12,depth),IVORY)


def _gate():
    from south_portal import build as portal
    return portal(_order,_pillar)


def _motto():
    import inscribed
    inscribed.build()


def _library():
    import bookhall
    return bookhall.build()


def _cupola(x,z,base,r,roof):
    for i in range(9):
        a,b=i*pi/18,(i+1)*pi/18
        bottom=base+r*sin(a)
        h=r*(sin(b)-sin(a))
        cyl(x,bottom+h*.5,z,r*cos(a),h,roof,32,max(.05,r*cos(b)))
    cyl(x,base+r+.3,z,r*.067,.88,GOLD,10,.03)


def _museum():
    from history import build as history_build
    history_build()


def _study():
    node('dome','研学楼穹顶',156,348)
    cyl(0,35,0,16,3,IVORY,32)
    for i in range(2):
        cyl(0,38.5+4*i,0,13.88,4,GLASS[2],32,kind=1)
        cyl(0,40.51+4*i,0,15.04,.76,WHITE,32)
    for j in range(28):
        a=j*pi/14
        _pillar(sin(a)*14.29,cos(a)*14.29,36.45,8.2,.55)
    _cupola(0,0,44.81,13.81,IVORY)
    # Thin open lantern and central mast silhouette in 358853967 @ 03:30.
    cyl(0,58.72,0,1.39,.34,HAZE,16)
    for j in range(6):
        t=j*pi/3
        cyl(.89*sin(t),60.22,.89*cos(t),.094,2.79,SLATE,6)
    cyl(0,61.69,0,1.19,.38,SLATE,16,.77)
    cyl(0,63.34,0,.094,3.12,INK,8,.037)


def build():
    _main()
    _arc()
    _gate()
    import lakeside
    lakeside.build()
    _motto()
    _library()
    _museum()
    _study()
