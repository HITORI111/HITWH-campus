"""望海园. Paths in local map metres; see docs/seagarden.md for evidence.

The white, wind-carved figure and the garden's metal string sculpture are
different objects on different plateaus. Keep the sculptures and the planted
areas separately adjustable; there is no dependence on the video files at run time.
"""
from math import cos, pi, sin, tau
from random import Random

import numpy as np
from scipy.interpolate import PchipInterpolator
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union
from shapely.prepared import prep

from buildkit import beam, box, cyl, ground, node, quad, solid, tri
from geo import pts, roads


GODDESS=(-36.,-425.)
STRINGS=(-25.,-365.)
ANGLE=-.174
E,N=cos(ANGLE),sin(ANGLE)
BRICK,PAVER=12,11
PEARL="e9edf1"
IRON="30383a"


def grid(u,v):
    """Two straight axes through the red square, from OSM 657768314/315."""
    return STRINGS[0]+E*u-N*v, STRINGS[1]+N*u+E*v


def _smooth(obj,start):
    """Area-weighted surface normals. Call separately on each continuous sweep."""
    verts=obj["verts"]
    sums={}
    pos=np.asarray(verts[start:])[:,:3].reshape(-1,3,3)
    area_vectors=np.cross(pos[:,2]-pos[:,0],pos[:,1]-pos[:,0])
    for i,vec in enumerate(area_vectors):
        j=start+i*3
        for p in verts[j:j+3]:
            k=p[:3]
            sums[k]=sums.get(k,0)+vec
    for k,v in sums.items():
        sums[k]=tuple(v/max(np.linalg.norm(v),1e-15))
    for i in range(start,len(verts)):
        p=verts[i]
        verts[i]=(*p[:3],*sums[p[:3]],*p[6:])


def _loft(obj,profile,faces,steps,fn,color):
    """Loft a closed profile of sections with shape-preserving interpolation."""
    first=len(obj["verts"])
    p=PchipInterpolator([s[0] for s in profile],profile)
    rings=p(np.linspace(profile[0][0],profile[-1][0],steps))
    for j,row in enumerate(rings):
        now=[fn(row,tau*i/faces) for i in range(faces)]
        if j:
            for i in range(faces):
                quad(last[i-1],now[i-1],now[i],last[i],color)
        else:
            for i in range(1,faces-1):
                tri(now[0],now[i],now[i+1],color)
        last=now
    for i in range(1,faces-1):
        tri(last[0],last[i+1],last[i],color)
    _smooth(obj,first)


def _goddess():
    """Wind-swept figure in the round. Snow 52 controls the leading profile."""
    obj=node("goddess","望海女神",*GODDESS,"landmark")
    # In the working section +u points screen right from the west approach.
    # The sculpture turns slightly as it rises. Preserve the split crest and
    # tapered neck of the abstract original. Face and robe details are interpreted.
    def P(u,h,v):
        return .13*u-.99151*v,h,.99151*u+.13*v
    def edge(a,b):
        return [(-a+.061,-b),(a-.061,-b),(a,-b+.061),(a,b-.061),
                (a-.061,b),(-a+.061,b),(-a,b-.061),(-a,-b+.061)]
    # The island, recessed plinth, honed cap and bevels are individual courses.
    cyl(0,.074,0,2.15,.29,"bbbab4",60)
    cyl(0,.189,0,2.04,.085,"718644",60)
    courses=[(.16,1.,.86,"333c45"),(.295,1.,.86,"555c62"),
             (.343,.944,.804,"7f8585"),(.387,.914,.774,"323940"),
             (.413,.944,.804,"6b7070"),(.83,.944,.804,"535e68"),
             (.858,.92,.78,"80878a"),(.888,.969,.829,"4a535f"),
             (.972,.969,.829,"666d72"),(1.012,.925,.785,"a0a7ac")]
    for j,(h,rx,rz,col) in enumerate(courses):
        section=[P(x,h,z) for x,z in edge(rx,rz)]
        if j:
            for i in range(8):
                quad(last[i-1],section[i-1],section[i],last[i],col)
        last=section
    for i in range(8):
        tri(P(0,1.012,0),last[i],last[i-1],"90989e")
    solid(0,.55,0,2.01,1.28,1.7,1.44)
    solid(0,3.34,0,1.06,4.8,1.19)
    solid(0,.108,0,3.13,.264,3.13)
    # y, centre u, depth offset, half-width, half-depth, fold rotation
    shape=[
        (0., .075, .012,.246,.33,-.22),
        (.35,.068, .023,.316,.365,-.32),
        (.91,.016, .057,.349,.41,-.38),
        (1.32,-.09,.057,.388,.428,-.50),
        (1.57,-.099,.04,.394,.441,-.48),
        (1.91,-.091,.011,.4,.452,-.29),
        (2.10,-.11,-.04,.441,.456,-.10),
        (2.50,-.088,-.07,.454,.430,.18),
        (2.85,-.065,-.056,.403,.355,.38),
        (3.18,-.041,.012,.26,.282,.51),
        (3.37,-.045,.076,.242,.297,.52),
        (3.55,-.06,.082,.272,.331,.39),
        (3.81,-.05,.061,.391,.398,.04),
        (3.98,-.027,.031,.427,.406,-.27),
        (4.13,.028,-.015,.341,.352,-.43),
        (4.29,.06,-.033,.311,.239,-.47),
        (4.43,.04,-.01,.19,.175,-.26),
        (4.52,.015,.02,.142,.151,-.21),
        (4.63,-.01,.025,.134,.148,.022),
        (4.74,-.06,.049,.192,.222,.14),
        (4.97,-.073,.047,.252,.248,.29),
        (5.09,-.025,.017,.243,.223,.46),
        (5.22,.059,-.07,.193,.161,.54),
        (5.34,.197,-.118,.109,.087,.65),
        (5.435,.286,-.128,.009,.009,.7)]
    def skin(row,t):
        y,u,v,w,d,a=row
        # Fluting dissolves at the waist. A broad diagonal facet folds over
        # the upper section like the windward shoulder visible in aerial 19.
        f=min(1.,max(0.,(3.38-y)*1.35))
        h=max(0.,1-abs(y-4.055)/.54)
        ripple=.075*f*sin(t*8+y*1.34)+.018*sin(t*3+y*2)
        radius=1+ripple-.076*h*abs(sin(t*2-.45))
        x=w*radius*cos(t)
        z=d*radius*sin(t)
        return P(u+x*cos(a)-z*sin(a),1.008+y+.072*h*cos(t),v+z*cos(a)+x*sin(a))
    _loft(obj,shape,36,91,skin,PEARL)
    # Aerial 19 shows the curved wave relief gathered on the reverse.
    def curl(row,t):
        y,u,v,w,d=row
        return P(u+w*cos(t),1.003+y,v+d*sin(t))
    # The forehead and cheeks turn toward the sea. Low-relief planes, never a portrait.
    _loft(obj,[(4.616,-.094,.15,.042,.052),(4.683,-.097,.19,.128,.128),
               (4.78,-.104,.207,.18,.142),(4.89,-.107,.215,.201,.147),
               (5.057,-.089,.184,.187,.149),(5.18,-.073,.116,.126,.102),
               (5.21,-.055,.10,.006,.007)],26,28,curl,"f0eff0")
    _loft(obj,[(4.773,-.137,.324,.021,.024),(4.809,-.14,.36,.034,.052),
               (4.929,-.122,.342,.023,.025),(4.981,-.107,.324,.016,.02)],
          12,12,curl,"edeff1")
    for side in [-1,1]:
        for k in range(4):
            a=k*.029
            _loft(obj,[(4.36+a,-.04+side*.156,-.094-a,.016,.021),
                       (4.64,.016+side*.143,.03-a*2,.041,.048),
                       (4.9,-.082+side*(.212-a*.2),.165-2*a,.048,.067),
                       (5.1,-.038+side*(.172-a*.46),.265-a*2,.068,.072),
                       (5.227,-.017+side*.10,.126-a,.106,.09),
                       (5.34,.17+side*.045,-.066-a,.091,.067),
                       (5.47-.44*a,.324,-.164-a,.006,.007)],10,26,curl,"dce3e8")
    # Draped sleeves meet at the breast; the hems descend in windblown folds.
    for side in [-1,1]:
        _loft(obj,[(3.23,.084*side,.155,.044,.071),
                   (3.36,.239*side,.23,.107,.092),
                   (3.56,(.36*side)-.034,.175,.123,.142),
                   (4.013,(.364*side)-.03,.039,.144,.197),
                   (4.24,.337*side,.008,.148,.172),
                   (4.36,.27*side,.015,.073,.096),
                   (4.392,.205*side,.006,.036,.047)],20,36,curl,"e8edef")
        _loft(obj,[(3.32,.21*side,.17,.028,.04),
                   (3.444,.337*side,.265,.097,.111),
                   (3.619,.223*side,.36,.113,.076),
                   (3.749,.108*side,.45,.071,.067),
                   (3.847,.053*side,.478,.061,.073),
                   (4.06,.012*side,.426,.012,.01)],16,23,curl,"eff1ef")
    for j in range(-2,3):
        _loft(obj,[(.072,.09*j,.164,.036,.032),(.76,.112*j,.31+.048*cos(j),.094,.089),
                   (1.6,-.085+.116*j,.413-.057*abs(j),.081,.107),
                   (2.18,-.088+.14*j,.36-.042*abs(j),.106,.091),
                   (2.61,-.032+.127*j,.317-.048*abs(j),.103,.087),
                   (3.16,.064*j,.267-.032*abs(j),.059,.076),
                   (3.4,.026*j,.2,.029,.046)],12,28,curl,"e9edef")
    for k in range(5):
        a=pi*(k+1)/6
        h=(.87,1.24,1.63,1.12,.78)[k]
        u,v=.51*cos(a),-.41*sin(a)
        _loft(obj,[(0,u*.5,v*.52,.15,.175),(.22*h,u,v,.191,.245),
                   (.61*h,u*1.04-.05,v*1.22,.178,.20),(.86*h,u-.074,v*1.18,.109,.129),
                   (h,u+.012,v*.83,.012,.012)],14,15,curl,"e3e9ee")
    # Swept ridge pinching in near the waist, turning along the trailing edge.
    _loft(obj,[(.06,.15,-.185,.09,.112),(.54,.345,-.262,.195,.19),
               (1.12,.34,-.189,.18,.263),(1.54,.217,-.204,.134,.242),
               (1.96,.115,-.265,.167,.23),(2.34,-.01,-.316,.217,.189),
               (2.84,-.25,-.294,.10,.14),(3.14,-.20,-.094,.037,.04)],
          20,38,curl,"e6ebef")
    return obj


def _strings():
    """Independent open metal work on the central four-sided planting bed."""
    obj=node("flowerbed","望海园 · 弦形雕塑",*STRINGS,"landmark")
    def P(u,y,v):return E*u-N*v,y,N*u+E*v
    for j in range(5):
        width=8.85-1.39*j
        y=j*.197
        box(0,y+.053,0,width,.21,width,"622136",rot=ANGLE)
        box(0,y+.158,0,width-.1,.086,width-.1,["b31c3b","cf892e","b51442","416e33","bd263b"][j],rot=ANGLE)
        for side in [-1,1]:
            for k in range(round(width/.26)-2):
                a=-width/2+.32+k*.26
                col=["c41e43","b21337","e14b57","a72839"][(k+j)%4] if not j%2 else ["c9a238","8e9d31","9bad33"][k%3]
                for u,v in [(a,side*(width/2-.33)),(side*(width/2-.33),a)]:
                    box(*P(u,y+.221,v),.25,.12+.06*cos(k*2),.29,col,rot=ANGLE+.18*sin(k))
    solid(0,.44,0,8.9,1,8.9,ANGLE)
    solid(0,2.95,0,2,4,2,ANGLE)
    for side in [-1,1]:
        for i in range(31):
            u=-4.65+i*.31
            for a,b in [(u,side*4.65),(side*4.65,u)]:
                box(*P(a,.225,b),.069,.51,.066,"e8eee9",rot=ANGLE)
        for y in (.13,.36):
            box(*P(0,y,side*4.65),9.38,.058,.045,"eef1e8",rot=ANGLE)
            box(*P(side*4.65,y,0),.045,.058,9.38,"eef1e8",rot=ANGLE)
    # Three polished ribs in two planes, with a fan of taut strings.
    def sweep(profile,width=.16):
        def section(row,t):
            y,u,v=row
            return P(u+width*cos(t),y,v+width*.59*sin(t))
        _loft(obj,profile,12,28,section,"dde4e8")
    sweep([(1.,-.99,.26),(2.61,-1.02,.16),(3.23,-.82,.14),
           (3.48,-.24,.09),(3.54,.49,.08),(3.59,.74,.08)])
    sweep([(1.,.04,-.12),(2.73,.03,-.12),(3.64,-.03,-.16),
           (4.33,.15,-.16),(4.77,.54,-.18),(4.85,.84,-.18)])
    sweep([(1.,1.04,.51),(2.31,.766,.40),(3.33,.24,.15),(3.69,-.13,-.13)])
    for i in range(1,8):
        beam(P(.07,3.46,.10),P(.08+.092*i,4.55+.033*i,-.14),.013,"a4a8af",5)
    return obj


def _muhly(far=False):
    """One fountain of panicles, scattered in batches. Kind 8 controls bloom."""
    node("muhly_far" if far else "muhly","粉黛乱子草",0,0,"prototype")
    rng=Random(1022)
    palette=["c47790","cd88a0","ad657d","d791a6","e6a6b4","aa697e","c87c91"]
    # The splayed blades meet below ground level, so individual clumps can
    # follow the grade without a floating skirt at the edge of the terrace.
    for i in range(7 if far else 31):
        a=i*2.399
        ca,sa=cos(a),sin(a)
        r=.715*rng.uniform(.25,1.02)
        h=rng.uniform(.73,1.04)-.22*r
        w=rng.uniform(.029,.086) if not far else .213
        def p(length,y,width):
            return ca*length-sa*width,y,sa*length+ca*width
        c=palette[i%len(palette)]
        if far:
            tri(p(.05,-.2,-w),p(.05,-.2,w),p(r,h,.03),c,8)
            tri(p(r*.42,h*.33,-w),p(r,h,.03),p(r*.6,h*.44,w),c,8)
        else:
            left=p(.84*r,h*.72,-w)
            right=p(.84*r,h*.72,w)
            tri(p(.58*r,-.18,-.025),left,right,"947550",8)
            tri(left,p(r,h,.012),right,c,8)
            tri(p(.64*r,.08,.012),p(.85*r,.69*h,.038),p(r*1.02,h+.073,-.023),
                "d78fa7" if i%2 else "d899ac",8)
            if i%3==0:
                tri(p(.12*r,-.09,-.03),p(.72*r,.24,.05),p(.93*r,.54,.02),"829044",8)


def _garden_lamp():
    """Three small old-style lanterns on curved arms in the aerial garden views."""
    node('gardenlamp','望海园 · 庭灯',0,0,'prototype')
    cyl(0,.24,0,.115,.79,IRON,7,.081)
    cyl(0,1.95,0,.057,2.65,IRON,7,.04)
    cyl(0,3.26,0,.106,.14,IRON,7,.062)
    for i in (-1,0,1):
        x=i*.32
        y=3.42-.255*abs(i)
        if i:
            beam((0,2.97,0),(x,2.87,0),.026,IRON,5)
            beam((x,2.87,0),(x,3.01,0),.026,IRON,5)
        cyl(x,y-.136,0,.082,.065,IRON,5,.095)
        cyl(x,y+.025,0,.081,.28,"f9e8b4",5,.127,2)
        cyl(x,y+.226,0,.17,.161,IRON,5,.022)
        cyl(x,y+.318,0,.024,.072,IRON,5)
        for j in range(5):
            a=j*tau/5
            beam((x+.081*cos(a),y-.115,-.081*sin(a)),
                 (x+.127*cos(a),y+.165,-.127*sin(a)),.011,IRON,3)


def _boxwood():
    node("goldleaf","金叶绿篱",0,0,"prototype")
    rng=Random(156)
    for i in range(6):
        a=i*2.39
        x,z=(.28*cos(a),.28*sin(a)) if i else (0,0)
        h=.56+rng.random()*.16
        pts0=[(x+.28*cos(t+a),h,z+.28*sin(t+a)) for t in (0,pi/2,pi,pi*1.5)]
        pts1=[(u,-.17,v) for u,_,v in pts0]
        for j in range(4):
            quad(pts0[j-1],pts0[j],pts1[j],pts1[j-1],"7e9c36",4)
            tri((x,h+.078,z),pts0[j],pts0[j-1],["b5bd48","a3b538","9db334"][i%3],4)


def _walks(paint,path):
    """Return all walking clearances, including existing OSM paths."""
    paths=[]
    for i,p in roads.items():
        if p.distance(Point(*STRINGS))<160:
            radius=5.26 if i in (657768291,116521891,142940660) else 1.76
            paths.append(p.buffer(radius))
    def walk(s,e,width,mat):
        seg=LineString([grid(*s),grid(*e)])
        path(list(seg.coords),width,mat)
        paths.append(seg.buffer(width/2))
    def circle(place,r,mat):
        area=Point(*place).buffer(r)
        paint(area,mat)
        paths.append(area)
    # The seaward approach opens into a Y towards the dormitories.
    path([(-55,-425),GODDESS],6.15,PAVER)
    paths.append(LineString([(-55,-425),GODDESS]).buffer(3.08))
    branch=[GODDESS,(-31,-440),(-12,-445),(13,-448),(29,-461)]
    path(branch,3.85,BRICK)
    paths.append(LineString(branch).buffer(1.93))
    walk((0,-60.95),(52,-60.95),3.05,PAVER)
    walk((0,-60.95),(46,-35),3.48,BRICK)
    walk((0,-60.95),(0,117),3.55,PAVER)
    walk((-26.4,0),(37,0),5.02,BRICK)
    for v,left,right in [(-30,-21,42),(27,-19,28),(68,-15,16)]:
        walk((left,v),(right,v),2.12,PAVER)
        circle(grid(0,v),2.92,PAVER)
        circle(grid(0,v),1.1,0)
    circle(GODDESS,6.77,PAVER)
    circle(GODDESS,6.43,BRICK)
    circle(GODDESS,2.63,0)
    square=Polygon([grid(u,v) for u,v in [(-9,-9),(9,-9),(9,9),(-9,9)]])
    paint(square,BRICK)
    paths.append(square)
    garden=node("seagarden","望海园 · 台阶与坡道",*STRINGS,"landmark")
    # The two red landings are separate walkable planes. The stair treads
    # remain tied to their modeled risers, while the landings receive an
    # explicit controller support so the player does not dip into the DEM at
    # the break between flights.
    garden['walk_surfaces']=[]
    def step(u,v):
        x,z=grid(u,v)
        return x-STRINGS[0],ground(x,z)-ground(*STRINGS),z-STRINGS[1]
    # Three flights separated by a red landing, as in the 2021 flight.
    from relief import HILL_RUNS,hillside
    for start,end,count in HILL_RUNS:
        corners=[hillside(d,t) for d,t in [(start,-1.8),(end,-1.8),(end,1.8),(start,1.8)]]
        boundary=Polygon(corners)
        paint(boundary,15)
        paths.append(boundary)
        ref=ground(*STRINGS)
        cuts=np.linspace(start,end,count+1)
        for j,(d,t) in enumerate(zip(cuts,cuts[1:])):
            left,right=hillside(t,-1.77),hillside(t,1.77)
            h=max(ground(*a) for a in [left,right,hillside(t)])-ref+.036
            def p(s,u,height):
                x,z=hillside(s,u)
                return (x-STRINGS[0],height,z-STRINGS[1])
            for k in range(3):
                u=k*1.18-1.77
                v=u+1.18
                quad(p(d,u,h),p(d,v,h),p(t,v,h),p(t,u,h),('c3bfb2','d0c9bc','bebcb4')[(k+j)%3],12)
                quad(p(d,u,h),p(d,u,h-.39),p(d,v,h-.39),p(d,v,h),'a19d91',12)
                quad(p(d,u,h+.004),p(d,v,h+.004),p(d+.051,v,h+.004),p(d+.051,u,h+.004),'e4dfd2',12)
            for side in (-1,1):
                u=side*1.775
                v=side*1.892
                quad(p(d,u,h+.031),p(d,v,h+.031),p(t,v,h+.031),p(t,u,h+.031),'b5aca2',12)
                quad(p(d,v,h+.031),p(t,v,h+.031),p(t,v,h-.471),p(d,v,h-.471),'9c998e',12)
    for i in [657768316,657768317]:
        curve=roads[i].offset_curve(2.02)
        for m in np.arange(2.,curve.length-2,8.12):
            p=curve.interpolate(m)
            if p.distance(roads[657768320])<3.1:continue
            x,y,z=p.x-STRINGS[0],ground(p.x,p.y)-ground(*STRINGS),p.y-STRINGS[1]
            cyl(x,y+.134,z,.095,.48,IRON,7)
            cyl(x,y+.37,z,.112,.14,"ffcf77",7,kind=2)
            cyl(x,y+.461,z,.131,.051,IRON,7,.058)
    # The paired blue / yellow units in the 2021 aerial at the red landing.
    for u,v in [(-36,3.25),(-8.75,4.62),(8.75,-4.62)]:
        x,y,z=step(u,v)
        for side,col in [(-1,"2073a0"),(1,"d7a432")]:
            box(x+side*.211*E,y+.47,z+side*.211*N,.39,1.01,.43,col,rot=ANGLE)
            box(x+side*.211*E,y+.843,z+side*.211*N,.34,.157,.446,"1c3433",rot=ANGLE)
        box(x,y+.999,z,.937,.112,.502,"2b4143",rot=ANGLE)
        solid(x,y+.44,z,.937,1.078,.503,ANGLE)
    # The red landings meet the stair flights face to face.  The first short
    # landing closes the one-metre break between flights one and two that is
    # visible in the stepped aerials; the longer upper landing is retained
    # before the final flight.
    for lo,hi in [(9.,10.),(16.,22.)]:
        landing=Polygon([hillside(d,t) for d,t in [(lo,-2.87),(hi,-2.87),(hi,2.87),(lo,2.87)]])
        paint(landing,BRICK)
        paths.append(landing)
        a=hillside(lo,0.)
        b=hillside(hi,0.)
        length=LineString([a,b]).length
        theta=np.arctan2(b[1]-a[1],b[0]-a[0])
        ga,gb=ground(*a),ground(*b)
        garden['walk_surfaces'].append(dict(
            center=[(a[0]+b[0])*.5,(a[1]+b[1])*.5],
            span=[5.74,length],y=(ga+gb)*.5+.03,
            yaw=float(theta-np.pi*.5),slope=float((gb-ga)/length)))

    # One local frame, including the direction of rise, for both the
    # visible stone and its continuous physical walking surface.
    import garden_grade as gg
    mx,mz=(gg.START+gg.FINISH)*.5
    long=node("seagarden-long-stair","望海园 · 长阶",mx,mz,"landmark")
    long.update(source="OSM 657768292 / view 21, inferred flights and width",
                walk_surfaces=[],riser_counts=[q[1]for q in gg.FLIGHTS])
    y0=long['pos'][1]
    for j,(a,b,h0,h1,flight) in enumerate(gg.sections(ground)):
        x0,z0=gg.START+gg.AXIS*((a+b)*.5)
        h=(h0+h1)*.5
        color=('cdc6b7','c9c3b4','c4bfb2')[j%3] if flight else 'bdaf97'
        box(x0-mx,h+.015-y0-.263,z0-mz,gg.WIDTH,.526,b-a,color,12,gg.YAW)
        long['walk_surfaces'].append(dict(center=[x0,z0],span=[gg.WIDTH,b-a],y=h+.015,
            yaw=gg.YAW,slope=(h1-h0)/(b-a),flight=flight))
    ribbon=gg.SPINE.buffer(gg.WIDTH*.5+.12,cap_style=2)
    paint(ribbon,11)
    paths.append(ribbon)
    # Fit the edge stonework to the landings, leaving the side junction open.
    node("long-stair-trim","望海园 · 踏步前缘与收边",mx,mz,"landmark")
    for j,(a,b,h0,h1,flight) in enumerate(gg.sections(ground)):
        def p(u,v,y):
            x,z=gg.START+gg.AXIS*v+gg.SIDE*u
            return (x-mx,y-y0,z-mz)
        top=.5*(h0+h1)+.015
        if flight:
            box(*p(0.,a+.034,top+.004),gg.WIDTH,.021,.068,'eee6d6',12,gg.YAW)
            for u in (-1.844,0.,1.844):
                box(*p(u,(a+b)/2,top+.004),.018,.012,b-a-.012,'887f74',12,gg.YAW)
        else:
            n=max(1,round((b-a)/1.035))
            for k in range(n):
                box(*p(0,a+k*(b-a)/n,top+.004),gg.WIDTH,.011,.016,'918c81',12,gg.YAW)
        if not flight and a<32<b:continue
        for side in (-1.,1.):
            u=side*(gg.WIDTH*.5-.077)
            box(*p(u,(a+b)/2,top-.058),.176,.236,b-a+.007,'b3afa3',12,gg.YAW)
    return unary_union(paths)


def _seating(place):
    """Pairs of individual slatted seats, beside the main axes rather than in them."""
    # The benches in photo 19 are on the broad walk leading downhill from the statue.
    for x,side in [(-47.7,-1),(-51.1,-1),(-53.7,1)]:
        place('bench',x,-425+side*2.62,1,pi if side>0 else 0)
    for i in (-1,1):
        for j in (-1,1):
            place('bench',*grid(i*7.52,j*8.48),1,ANGLE+(pi if j>0 else 0))
            place('gardenlamp',*grid(i*9.26,j*8.97),1,ANGLE)
        for u in (-17,17,25):
            place('bench',*grid(u,i*2.09),1,ANGLE+(pi if i>0 else 0))
        for v in (-48,-37,-16,15,19.2,37.8,42,58.2):
            place('bench',*grid(i*1.28,v),.92,ANGLE+i*pi/2)
        for v in (-51,-26,-12,13,30,45,63):
            place('gardenlamp',*grid(i*2.01,v),1,ANGLE)
        for u in (-22,-12,12,29):
            place('gardenlamp',*grid(u,i*2.95),1,ANGLE)
    for v in [-30,27,68]:
        place('bush',*grid(0,v),1.03,v)


def _plant(place,walks):
    beds=Polygon(pts(657768322)).buffer(0)
    # The masks conform to the mapped park edge and stop before the roadway.
    in_park=prep(beds.buffer(-.65))
    put=prep(beds.buffer(-1.3).difference(walks.buffer(.83)))
    occupied=prep(walks.buffer(.23))
    # Yellow spiral tracery weaving through the pink field, repeated on the four beds.
    stems=[]
    for j,(u,v,orient) in enumerate(((-11,-14,1),(13,-15,-1),(-11,15,-1),(12,15,1),
                                     (-10,46,1),(10,46,-1),(-11,-42,-1),(14,-44,1))):
        phase=j*1.31
        stems.append(LineString([grid(u+orient*(.86+(6.8+cos(j))*t)*cos(2.83*pi*t+phase),
                                       v+(1.24+(9.35+sin(j))*t)*sin(2.83*pi*t+phase))
                                 for t in np.linspace(0,1,62)]))
    # Side borders are deliberately discontinuous at paths and plazas.
    for side in (-1,1):
        stems.append(LineString([grid(side*2.48,v) for v in (-57,89)]))
        stems.append(LineString([grid(u,side*3.22) for u in (-23,31)]))
    for j,line in enumerate(stems):
        for s in np.arange(0,line.length,.67):
            p=line.interpolate(s)
            if in_park.contains(p) and not occupied.contains(p):
                place("goldleaf",p.x,p.y,.75+.12*sin(s*.88+j)+.08*cos(s*2.8),s)
    # In the overview the lawn edge above the clock has a continuous dark hedge.
    hedge=Random(340)
    for v in np.arange(-52,96,.93):
        p=Point(*grid(-23.82+.98*sin(v*.08)+hedge.uniform(-.49,.49),v))
        if in_park.contains(p) and not occupied.contains(p):
            common=.75+.21*sin(v*.29)+.12*cos(v*.09)
            size=common * min(1.,(101-v)*.075,(v+55)*.14)
            place('bush',p.x,p.y,size*hedge.uniform(1.13,1.75),v)
            if hedge.random()<.43:
                place('pine',p.x,p.y,size*hedge.uniform(.127,.261),v)
            # Shallow clusters grow into the slope on the downslope side.
            for i in range(hedge.randrange(4)):
                a,b=grid(-24.22-hedge.random()*2.26,v+hedge.uniform(-1.,1.))
                if not occupied.contains(Point(a,b)):place('bush',a,b,size*hedge.uniform(.38,.89),i+v)
    # Trimmed forms along the three raised beds between the stone and 希望路.
    # Place these on both sides of the Y without closing the footway.
    for points in [[(-53,-428.61),(-41.7,-428.61)],
                   [(-53,-421.42),(-41.7,-421.42)],
                   [(-37.73,-431.5),(-32.77,-442.28),(-12,-447.29),(13,-450.33)],
                   [(-29.36,-429.13),(-12,-432.3),(12,-436.51)],
                   [(-30.21,-421.26),(-10,-413.4),(11,-405.52)]]:
        ln=LineString(points)
        for s in np.arange(.12,ln.length,.76):
            p=ln.interpolate(s)
            if not occupied.contains(p):
                place('bush',p.x,p.y,.66,s)
    for x,z in [(-26,-434),(-19,-435),(-14,-437),(-7,-438),(-5,-428),
                (4,-430),(14,-431)]:
        if not occupied.contains(Point(x,z)):
            place('bush',x,z,1.07,z)
    not_planted=prep(unary_union(stems).buffer(.64))
    rng=Random(1007)
    # Feather the outer band against the slope. The path inside each bed has
    # a deliberate clipped edge, but plants thin gradually against the lawn.
    def fade(x):
        t=max(0.,min(1.,x))
        return t*t*(3.-2.*t)
    for v in np.arange(-58,111,.84):
        for u in np.arange(-26.,42,.84):
            x,z=grid(u+rng.uniform(-.35,.35),v+rng.uniform(-.35,.35))
            p=Point(x,z)
            if not put.contains(p) or not_planted.contains(p):continue
            # Stagger the ends and avoid a single edge running across every bed.
            depth=min(beds.exterior.distance(p),26.5+u,
                      87-v+10*sin(u*.23)+7*sin(u*.37),59+v)
            roll=.53*sin(x*.28+z*.15)+.34*cos(z*.37-.2*x)+.13*sin(u*.82+v*.56)
            edge=fade((depth+3.8*roll+.4)/10.5)
            swell=.53+.29*sin(u*.37+v*.067)+.18*cos(v*.21-u*.16)
            density=edge*(.66+.34*swell)
            if rng.random()<density:
                size=(.48+.56*edge)*(.85+.31*swell+.12*roll+rng.uniform(-.124,.112))
                place('muhly',x,z,size,rng.uniform(0,tau))
            elif edge<.78 and rng.random()<.042:
                place('bush',x,z,rng.uniform(.23,.63),rng.uniform(0,tau))
    # The eastern background has an avenue of pale trunks in aerial 18.
    # Preserve the sightlines on paths and the turn into the training area.
    from geo import B
    clear_buildings=prep(unary_union([q.buffer(3.6) for q in B.values()]))
    lane=roads[657768291]
    for dist in np.arange(84.,275.,6.84):
        p=lane.interpolate(dist)
        q=lane.interpolate(dist+1)
        x,z=p.x-(q.y-p.y)*6.8,p.y+(q.x-p.x)*6.8
        if not clear_buildings.contains(Point(x,z)) and Point(x,z).distance(walks)>1.1:
            place('tree',x,z,rng.uniform(.83,1.16),rng.random()*tau)
    # Low transitional scrub on the grassy strip above the clock arc. Keep
    # the hill open, as shown in aerial 16 and in the 2021 video at 04:59.
    for _ in range(310):
        u,v=rng.uniform(-36.5,-23.8),rng.uniform(-52,79)
        x,z=grid(u,v)
        p=Point(x,z)
        if p.distance(walks)<1.1 or abs(v)<7:continue
        if p.distance(roads[657768317])<2.92:continue
        if x < roads[657768317].interpolate(roads[657768317].project(p)).x:continue
        density=fade((u+37)/14)*(.57+.29*sin(v*.28)+.14*sin(v*.17+u*.69))
        if rng.random()<density:
            place("bush",x,z,.21+.39*density,rng.uniform(0,tau))
    # The statue has an independent, narrow grass border inside its stone ring.
    for i in range(16):
        t=i*tau/16
        place('muhly',GODDESS[0]+1.61*cos(t),GODDESS[1]+1.61*sin(t),.48,t)


def build(place,paint,path_between):
    _goddess()
    _strings()
    _muhly()
    _muhly(True)
    _garden_lamp()
    _boxwood()
    paths=_walks(paint,path_between)
    _seating(place)
    _plant(place,paths)
