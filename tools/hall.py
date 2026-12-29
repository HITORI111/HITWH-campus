"""H main hall, axial outlook. Geometry matches the measured rhythms of
814528380 at 00:16 / 00:21, 39456868193 at 00:02 / 00:19, and winter 05.
The portal, stepped mass and side courts share the local H survey origin.
"""
from math import sin,cos,pi,tau,hypot,sqrt,atan2
from random import Random
from buildkit import box,beam,frame,solid,tri,quad,triangle,cyl,sign,node,ground
import songhai as sh

CREAM='edecdf'
WHITE='f7f5ed'
IVORY='e4e3da'
TRIM='bdbfb9'
BAND='8c9490'
REVEAL='a2a6a0'
BRONZE='8e856f'
FRAME='526164'
SLATE='354446'
STONE='c1bbb0'
GILT='ab843b'
SOCKET='dcdcd5'
GLASS=['163c38','21484c','325b53','3c655c','195056','477266','274342','345953','284641']
def window(pt,u,w,y,h,shade,depth=.365,frame_outer=.124,arched=False):
    # Glazing set behind the frontmost pilasters. Faces share UVs only
    # within each opening. The side cheeks are real 3D faces.
    lo,hi=u-w*.5,u+w*.5
    low,high=y-h*.5,y+h*.5
    def face(l,r,a,b,z,c,k=0):
        quad(pt(l,a,z),pt(r,a,z),pt(r,b,z),pt(l,b,z),c,k)
    outer=depth+frame_outer
    face(lo-.087,hi+.087,low-.11,high+.101,depth-.03,SLATE)
    a,b,c,d=pt(lo,low,depth),pt(hi,low,depth),pt(hi,high,depth),pt(lo,high,depth)
    triangle(a,b,c,shade,21,(0,0),(1,0),(1,1))
    triangle(a,c,d,shade,21,(0,0),(1,1),(0,1))
    for x in (lo-.031,hi+.031):
        quad(pt(x,low,depth),pt(x,high,depth),pt(x,high,outer),pt(x,low,outer),REVEAL,17)
        face(x-.035,x+.035,low-.104,high+.107,outer,CREAM)
    for v in (low,high):
        off=.132 if v==low else .0
        quad(pt(lo-.084,v,depth),pt(hi+.084,v,depth),pt(hi+.084,v,outer+off),pt(lo-.084,v,outer+off),TRIM)
        face(lo-.124,hi+.124,v-.067,v+.016,outer+off,WHITE)
    face(lo,hi,y+.212*h-.033,y+.212*h+.037,depth+.031,FRAME)
    for j in range(1,3 if w>2.5 else 2):
        v=lo+j*w/(3 if w>2.5 else 2)
        face(v-.03,v+.03,low,high,depth+.037,BRONZE)
    if arched:fan(pt,u,high-.071,w*.5,.54*w,depth,shade)

def fan(pt,x,y,r,rise,q,shade):
    def point(a,k=0.,d=0.):return pt(x+(r+k)*cos(a),y+(rise+k)*sin(a),q+d)
    t=pt(x,y,q)
    # Each arch has a shadow reveal, a cast archivolt and a keystone.
    for j in range(18):
        a,b=j*pi/18.,(j+1)*pi/18.
        tri(t,point(a),point(b),shade,19)
        quad(point(a),point(b),point(b,.073,.187),point(a,.073,.187),'a7a7a4')
        quad(point(a,.073,.187),point(b,.073,.187),point(b,.256,.197),point(a,.256,.197),WHITE,17)
        if j in (4,9,14):beam(pt(x,y,q+.031),point(a,0.,.033),.032,FRAME,5)

def row(x,z,length,angle,base,levels,pitch,spacing=3.4,glass=None,width=.584,glazed=False,arch=False,lighttrim=True):
    ca,sa=cos(angle),sin(angle)
    def point(u,y,q):return x+ca*u-sa*q,y,z+sa*u+ca*q
    n=max(1,round(length/spacing))
    step=length/n
    colours=glass or GLASS
    for k in range(n):
        u=(k+.5)*step-length/2
        for level in range(levels):
            w=step*width
            h=(.611 if not glazed else .79)*pitch
            shade=colours[(k*31+level*7+int(x+z))%len(colours)]
            window(point,u,w,base+pitch*(level+.526),h,shade,.087,.134,arch)

def range_front(side):
    def pt(u,y,z):return (side*u,y,20.+z)
    def slab(u,y,z,w,h,d,col,kind=17):
        box(side*u,y,20+z,w,h,d,col,kind)
    back=14.75;outer=49.12
    width=outer-back
    pitch=width/12.
    mid=(outer+back)*.5
    # A continuous strip of twelve openings under each group of four fans.
    for k in range(12):
        u=back+pitch*(k+.5)
        for level in range(5):
            y=6.393+(level+.509)*4.063
            window(pt,u,pitch*.648,y,2.321,GLASS[(7*k+level*3+side)%9],.095,.146)
            slab(u,y-1.376,.153,pitch-.55,.173,.32,'d4d4ce')
            slab(u,y+1.304,.111,pitch-.5,.071,.247,'c6cbc4')
    for k in range(13):
        u=back+k*pitch
        slab(u,16.55,.259,.634,20.68,.806,WHITE)
        for y in (6.728,26.369):
            slab(u,y,.388,.779,.317,.921,IVORY)
        if k%3==0:
            slab(u,29.63,.388,.661,6.282,.931,WHITE)
            slab(u,32.86,.37,.922,.586,1.208,WHITE)
    for k in range(4):
        x=back+pitch*(k*3+1.5)
        fan(pt,x,26.953,pitch*1.29,2.314,.113,'1c4d48')
        slab(x,28.609,.255,.958,3.625,.569,CREAM)
        for s in (-1,1):
            slab(x+s*1.636,27.743,.206,.073,1.49,.128,BRONZE)
        slab(x,26.862,.328,pitch*2.96,.295,.838,WHITE)
    for y,h,d,c in [(6.431,.54,1.48,WHITE),(5.926,.197,1.15,BAND),(26.632,.313,.896,TRIM),
                    (31.195,.291,1.313,IVORY),(31.487,.207,1.356,WHITE)]:
        slab(mid,y,.227,width+.154,h,d,c)
    # Glazed arches on the lower storey.
    for k in range(8):
        u=back+width*(k+.5)/8.
        window(pt,u,width*.083,1.93,2.738,GLASS[(k+side)%9],.129,.307,True)
        if k:slab(u-width/16,2.991,.286,.776,5.822,.678,IVORY)
    # A pair of end bays sits between the last fan and each wing.
    slab(53.638,16.395,.01,8.613,32.712,.293,CREAM)
    for j in (-1,1):
        for k in range(6):
            window(pt,53.14+j*1.766,1.994,8.53+k*4.033,2.325,GLASS[(k*2+side+j)%9],.185,.113)
    # Recessed, sheltered corner openings as seen in the drone approach.
    # There is no evidence for the passage continuing through the rear wall.
    x=55.214
    fan(pt,x,2.785,2.112,2.071,.185,'182129')
    quad(pt(x-2.117,0,.191),pt(x+2.117,0,.191),pt(x+2.117,2.812,.191),pt(x-2.117,2.812,.191),'1c2629')
    for u in [52.713,57.735]:slab(u,1.501,.38,.644,3.182,.719,IVORY)
    for k in range(6):
        slab(51.27,.492+.795*k,.183,1.894,.767,.238,CREAM if k%2 else IVORY)
    slab(x,5.739,.331,5.709,.144,.826,WHITE)
    # Thin warm architectural lighting in the same bays as the winter dusk shot.
    for k in range(13):
        slab(back+pitch*k,6.662,.849,.399,.146,.134,'f0c67d',22)

def main_portico():
    from landmarks import _order,_gable,_entrance,_balusters
    # Deep central pier with three recessed door groups.
    box(0,17.99,20.139,29.5,36.24,2.648,CREAM,17)
    def pt(u,y,q):return (u,y,21.464+q)
    for k,u in enumerate((-12.824,-8.214,-3.455,0.,3.455,8.214,12.824)):
        for level in range(6):
            y=10.733+level*4.514
            window(pt,u,2.224,y,2.573,GLASS[(k*5+level*7)%9],.106,.228)
    box(0,20.29,22.816,21.21,.966,3.671,IVORY,17)
    box(0,20.795,22.894,21.44,.162,3.891,WHITE,17)
    _balusters(0,24.636,20.84,19.54,45)
    for u in (-9.754,-5.044,-3.564,3.564,5.044,9.754):
        _order(u,23.96,20.7,34.02,.509,'d9caaa')
        box(u,21.416,24.,1.096,1.28,1.16,TRIM)
        box(u,21.996,24.,1.264,.133,1.388,IVORY)
        box(u,21.031,24.67,.428,.087,.203,'f9d58e',22)
    _gable(0,34.496,24.88,22.045,2.446)
    box(0,33.751,22.874,21.8,.684,3.628,IVORY)
    box(0,36.183,20.359,29.93,.397,3.021,WHITE)
    for j in range(-18,19):box(j*.57,33.181,24.736,.302,.354,.34,WHITE)
    box(0,4.13,21.698,26.,7.799,.541,'263744')
    for k in range(18):
        x=(k-8.5)*1.422
        box(x,4.534,22.074,1.373,6.559,.146,GLASS[k%9],19)
        for y in (3.89,4.652,6.991):
            box(x,y,22.172,1.425,.082,.133,'818c87')
        box(x-.687,4.539,22.154,.068,6.664,.165,'867f74')
    solid(0,4.152,21.,26.45,8.317,2.481)
    for cx in (-7.822,0,7.822):
        _entrance(cx,22.116,sh.DOOR_RISE,4.22)
        for s in (-1,1):
            box(cx+2.216*s,5.84,22.281,.124,4.19,.273,TRIM)
        for z in (24.62,27.85,30.34):
            cyl(cx,8.128,z,.187,.094,'fff5e4',12,kind=2)
    for x in (-13.28,-11.67,-4.71,-3.09,3.09,4.71,11.67,13.28):
        _order(x,29.371,sh.DOOR_RISE,8.237,.441,'e1d7bf')
        solid(x,4.318,29.371,.938,8.166,.938)
        box(x,1.531,29.371,1.061,1.089,1.217,'c9c5b9')
        box(x,2.096,29.371,1.118,.179,1.26,'e6e1cf')
    # The plaque sits proud of the canopy. Photo 019 shows separated gold letters.
    box(0,8.43,25.454,29.676,.613,10.99,TRIM)
    box(0,8.894,25.397,29.968,.399,11.394,WHITE)
    box(0,8.808,31.21,12.22,2.352,.539,TRIM)
    box(0,8.854,31.532,12.056,2.129,.21,'eee8d9',17)
    import lettering
    lettering.build(0,8.829,31.643,9.31,1.246,.103,'d5aa52','82572a')
    for k in [-1,1]:
        box(0,8.845+k*1.136,31.618,12.352,.133,.298,WHITE)
        box(0,8.846+k*.989,31.641,12.167,.056,.11,BRONZE)
    # Soffit joints, railing line and lamp housings.
    for k in range(14):
        box((k-6.5)*2.102,8.093,26.294,.053,.041,8.899,'a8a99d')
    for k in range(13):
        x=(k-6)*2.281
        box(x,9.204,30.646,.315,.261,.245,'4e5452')
        box(x,9.286,30.789,.208,.148,.059,'ffd490',22)

def forecourt():
    # From the same profile as the walk surface. All coordinates local to H.
    for j in range(7):
        z=sh.LIP+j*(sh.NOSE-sh.LIP)/7
        h=sh.DOOR_RISE*(7-j)/7
        end=sh.LIP+(j+1)*(sh.NOSE-sh.LIP)/7
        w=25.18+j*.353
        for k in range(15):
            x=w*((k+.5)/15-.5)
            shade=['c2b6a7','c9bcac','bfb4a5'][(j+k)%3]
            box(x,h-.109,(z+end)*.5,w/15-.009,.267,end-z+.021,shade,12)
        box(0,h+.017,end-.04,w+.016,.04,.085,'ded6c5',12)
    box(0,sh.DOOR_RISE-.128,26.93,27.56,.287,9.87,'beb8ac',12)
    for v in (23.126,26.56,31.426):box(0,sh.DOOR_RISE+.017,v,26.84,.011,.05,'655f54',12)
    for k in range(-5,6):
        box(k*2.27,sh.DOOR_RISE+.017,26.921,.039,.011,9.22,'857f78',12)
    for side in (-1,1):
        box(14.076*side,sh.DOOR_RISE-.086,27.314,2.233,.199,1.864,'b6b1ac',12)
        run=sh.ramp(side)
        for j,((x,z,h),(u,v,y))in enumerate(zip(run,run[1:])):
            x-=sh.HX;u-=sh.HX
            dx,dz=u-x,v-z
            yaw=atan2(dz,dx)
            length=hypot(dx,dz)
            def tangent(index):
                a0,b0,_=run[max(index-1,0)]
                a1,b1,_=run[min(index+1,len(run)-1)]
                return atan2(b1-b0,a1-a0)
            def edge(t,hh):
                a,b=tangent(j),tangent(j+1)
                return (x+t*sin(a),h+hh,z-t*cos(a)),(u+t*sin(b),y+hh,v-t*cos(b))
            def face(t0,h0,t1,h1,col):
                a,b=edge(t0,h0);c,d=edge(t1,h1)
                quad(a,b,d,c,col,12)
            face(-1.865,.039,1.865,.039,'beb7a8')
            for direction in (-1.,1.):
                inner=direction*1.642;outer=direction*1.957
                face(inner,.653,outer,.653,'ddd6c7')
                face(inner,.012,inner,.653,'adab9d')
                face(outer,.653,outer,-1.3,'a5a095')
                a,b=edge(1.802*direction,.281)
                # Only the parapet obstructs walking on a ramp.
                solid((a[0]+b[0])*.5,(a[1]+b[1])*.5-.48,(a[2]+b[2])*.5,length+.051,1.78,.34,yaw)
                if j%10==3:
                    lx,ly,lz=edge(1.637*direction,.351)[0]
                    box(lx,ly,lz,.231,.114,.062,'f9e5b3',2,yaw)
                if j in (0,len(run)-2):
                    a,b=edge(inner,.648);c,d=edge(outer,.648)
                    s,t=edge(inner,-.734);o,r=edge(outer,-.734)
                    quad(a,c,o,s,'d3cec3',12) if not j else quad(b,d,r,t,'d3cec3',12)


def stonework():
    """Non-structural mouldings on the existing stone and bronze frames.

    The paired shafts leave the original entrance clear. Placement follows
    the four arched bays on each side of the portico in the 16 s view.
    """
    for s in (-1,1):
        step=(49.12-14.75)/4.
        for k in range(4):
            u=s*(14.75+step*(k+.5))
            # Projecting keystone and a narrow shadow at the spring line.
            box(u,29.32,20.529,.783,.572,.362,WHITE,17)
            box(u,29.64,20.517,1.014,.133,.476,IVORY,17)
            box(u,26.549,20.693,step-.647,.089,.142,BAND,12)
            for d in (-1,1):
                x=u+d*step*.318
                box(x,28.577,20.31,.132,2.697,.159,'cacbc5',12)
            for j in range(4):
                x=u+step*((j+.5)*.25-.5)
                box(x,30.814,20.514,.43,.266,.485,WHITE,17)
        for j in range(8):
            x=s*(14.75+34.37*(j+.5)/8.)
            box(x,4.904,20.373,.382,.516,.388,WHITE,17)
        # Recessed panels and horizontal joints at the outer end bays.
        for x in (s*49.729,s*57.4):
            box(x,16.36,20.328,.547,31.91,.391,IVORY,17)
            for y in (6.171,26.56,31.67):
                box(x,y,20.44,.858,.28,.549,WHITE,17)
        for y in (6.002,6.34,30.87):
            box(53.64*s,y,20.328,8.73,.189,.587,WHITE,17)
        # Return the end pediments around both corners of the projecting
        # pavilions. A lower band connects the four piers below each gable.
        end=37. if s<0 else 40.
        for z in (-1.,1.):
            x=69*s+10.42*z
            box(x,11.21,end+.11,.89,22.12,.405,WHITE,17)
            for y in (4.77,7.41,21.97):
                box(x,y,end+.268,1.19,.299,.558,TRIM,12)
        for k in range(18):
            box(69*s+(k-8.5)*.94,22.116,end+1.053,.449,.267,.389,WHITE,17)
        # Carry the tier at the first setback around the upper portico.
        for u in (10.998,14.432):
            box(s*u,21.26,21.542,.476,27.81,.352,WHITE,17)
        for y in (9.68,20.442,33.799):
            box(s*12.714,y,21.676,4.09,.216,.537,IVORY,17)
        for u in (11.67,13.28,3.09,4.71):
            for h,w in ((2.21,1.21),(7.83,1.36)):
                box(s*u,h,29.371,w,.108,w,'d7cebb',12)

    # A fine metal reveal at the head of the glazed vestibule. Each
    # mullion stops at the entrance transoms and cannot cover a door.
    for x in (-11.82,-5.41,-2.419,2.419,5.41,11.82):
        box(x,4.571,22.24,.119,6.861,.245,'a49576',12)
    for y in (4.491,6.728,7.707):
        box(0,y,22.247,25.86,.092,.173,BRONZE,12)
    for x in (-7.822,0.,7.822):
        box(x,4.58,22.41,4.86,.189,.62,'c5b9a0',12)
        for j in range(5):
            box(x+(j-2)*.887,5.64,22.288,.058,1.98,.127,FRAME,12)
    # The upper parapet has a small, darker coping in the top-down view.
    for w,d,top in ((24.886,17.804,39.72),(19.068,15.863,51.47),(10.012,9.866,64.18)):
        for s in (-1,1):
            box(0,top+.934,11.477+s*(d*.5+.733),w+1.8,.087,.381,'957e66',12)
            box(s*(w*.5+.733),top+.934,11.477,.381,.087,d+1.45,'957e66',12)
    for k in range(6):
        y=73.16+2.339*k
        cyl(0,y,11.477,.38-.032*k,.128,WHITE,12,kind=12)


def tower():
    from landmarks import _body
    # Setbacks and pinnacles. The height anchor is the top of the central mast.
    for j,(w,d,start,stop,count,spacing) in enumerate([
                 (24.886,17.804,31.78,39.72,2,3.55),
                 (19.068,15.863,39.72,51.47,3,3.77),
                 (10.012,9.866,51.47,sh.CROWN,3,3.281)]):
        _body(0,11.477,w,d,start,stop-start,count,spacing)
        box(0,stop-.912,11.477,w+.356,.178,d+.356,'b6b4a7')
        for s in (-1.,1.):
            for k in range(round(w)):
                box(w*((k+.5)/round(w)-.5),stop-.657,11.477+s*d*.5,.47,.305,.744,WHITE)
            for k in range(round(d)):
                box(s*w*.5,stop-.657,11.477+d*((k+.5)/round(d)-.5),.75,.305,.445,WHITE)
        for delta,exp,hue,size,material in [(-.305,1.082,TRIM,.274,0),(-.056,1.635,CREAM,.224,0),
                  (.236,1.485,WHITE,.462,0),(.54,1.652,'a89d87',.19,0),
                  (.654,1.7,'ffd573',.12,22),(.81,1.818,BAND,.162,0)]:
            box(0,stop+delta,11.477,w+exp,size,d+exp,hue,material)
        if not j:continue
        for dx in (-1.,1.):
            for dz in (-1.,1.):
                x,z=dx*(w*.5-.83),11.477+dz*(d*.5-.83)
                box(x,stop+1.174,z,1.402,.798,1.397,WHITE)
                for a,b,r,R,c in [(1.52,1.77,.837,.769,TRIM),(1.77,2.65,.71,.398,IVORY),
                       (2.65,2.832,.52,.429,WHITE),(2.832,4.549,.298,.017,IVORY)]:
                    cyl(x,stop+(a+b)*.5,z,r,b-a,c,12,R)
                cyl(x,stop+1.934,z,.791,.106,'edc57c',12,kind=22)
    # Gold-bronze crown and the slender white mast, not a stack of flat cubes.
    profile=[(64.18,2.723),(64.916,2.824),(65.376,2.437),(66.89,2.12),
             (68.437,1.97),(69.842,1.284),(71.225,.782),(71.349,.946),
             (71.634,1.512),(71.906,1.216),(72.38,.749),(72.68,.392),
             (76.21,.244),(76.325,.557),(76.774,.633),(77.196,.312),(77.393,.219),(88.631,.057)]
    for j,((y,r),(top,a))in enumerate(zip(profile,profile[1:])):
        shade='9ea3a5' if j<6 else GILT if j in (6,7,8,9,12,13,14) else '8c8981'
        cyl(0,(y+top)*.5,11.477,r,top-y,shade,24,a)
    for j in range(12):
        a=tau*j/12.
        for (ya,ra),(yb,rb)in zip(profile[:6],profile[1:7]):
            beam((ra*sin(a),ya,11.477+ra*cos(a)),(rb*sin(a),yb,11.477+rb*cos(a)),.116,WHITE,5)
    cyl(0,88.714,11.477,.152,.172,'fa8564',8,.061,2)

def main():
    from landmarks import _body,_balusters,_gable
    rec=node('main','主楼 · H 楼',sh.HX,0)
    rec.update(levels=7,central_levels=15,height_m=sh.TALL,body_span_m=160.,
               evidence='814528380 @ 16,21 / 39456868193 @ 02,19 / 2020 campus history; plan tied to OSM H')
    import hall_courts
    _body(0,11.,116.,18.,0.,31.78,7,front=False,rear=False)
    hall_courts.rear(rec)
    hall_courts.clerestory(rec)
    _body(.5,-22.5,23.,49.,0.,22.64,6,front=False,rear=False)
    for s in [-1,1]:
        width=22.
        x=69.*s
        start=-41. if s<0 else 3.
        end=37. if s<0 else 40.
        _body(x,(start+end)/2,width,end-start,0,22.59,5,front=False,rear=False,sides=False)
        hall_courts.wing_faces(rec,s,start,end)
        hall_courts.north_end(rec,x,start,22.59,s)
        row(x,end,width-.64,0,.27,5,4.318,3.619,width=.548)
        _gable(x,22.701,end+1.033,17.682,2.327)
        for a in (-7.72,-2.58,2.58,7.72):
            box(x+a,14.532,end+.435,1.014,15.46,1.026,WHITE,17)
            box(x+a,6.754,end+.633,2.241,.831,1.524,TRIM)
            box(x+a,7.342,end+.627,2.455,.439,1.531,WHITE)
            box(x+a,7.566,end+.933,.362,.122,.182,'ffce87',22)
        box(x,21.942,end+.541,17.812,.492,1.358,WHITE,17)
        box(x,7.948,end+.437,17.583,.414,.853,WHITE,17)
        _balusters(x,end+.817,8.01,15.749,33)
        range_front(s)
    main_portico()
    tower()
    # Collider triangles are used for the upper portico. The outdoor
    # steps have a continuous terrain surface and solid cheek walls.
    import rear_link
    rear_link.bridge(rec)
    rec['contact_end']=len(rec['verts'])
    forecourt()
    stonework()
