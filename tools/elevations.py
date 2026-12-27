"""Additional exterior families outside the v0.5 study area.
Every piece is keyed to a host footprint. Unlabelled buildings stay anonymous.
The 2026 satellite samples corroborate roof colours, not heights or entrances.
"""
import math
from math import atan2,cos,sin,pi,tau,hypot
import numpy as np
from shapely.geometry import Polygon,Point,LineString
from shapely.geometry.polygon import orient
from shapely.affinity import rotate
import buildkit as bk
from buildkit import B,box,solid,node,sign,tri,quad,triangle,cyl,beam,ground
from geo import names,roads,pts
from facades import RED_HIPS,Wall
from frontage5 import Skin,PANE,PLASTER
from residential import SEVEN,EIGHT,NINE,TEN,ELEVEN,LINKED
import entries

D1,D2,D5,D6=155225091,174336463,155225090,174336462
A,BH,C,E,F=174337032,174337191,252143266,252143256,252143267
EAT=174335476
INNOVATION=1226893268
TH=17344858
RESEARCH=174335474
ENGINE=1226934977
LAB=1226934976
EASTSHOP=252143242
MATERIALS=287830610
TINY=1226934978
POLICE=1262432756
SHOPS={LAB,ENGINE,F,EASTSHOP,423328890,423329816,423328153}
ROOFCOLOR={LAB:'908e87',F:'aaa196',ENGINE:'44aaba',EASTSHOP:'348cbd',423328890:'6f899a'}
BEDS={D1,D2,D5,D6}
HILL={i for i in RED_HIPS if i>288000000}
SOUTH={287735368,287735510,287735746,287735763,287735976,287735363,287735569,287735597}
# Alternate massing is optically inferred and can be replaced independently.
# There is no numbered lecture-hall facade on the 100-metre-long tank hall.
HEIGHT={
 D1:(5,16.05),D2:(5,16.28),287830633:(2,7.65),
 LAB:(1,8.82),ENGINE:(1,7.39),EASTSHOP:(1,7.13),F:(1,7.03),
 423328890:(1,5.17),423329816:(1,4.01),423328153:(1,4.26),
 287735950:(3,12.133),287735548:(3,12.339),287735661:(3,11.97),
 423328452:(4,14.75),EAT:(2,9.56),RESEARCH:(7,29.25),C:(5,18.9),E:(4,15.65),
 174336464:(4,13.89),MATERIALS:(3,12.69),TINY:(1,3.97),
 287735628:(4,14.282),INNOVATION:(8,29.884),
 **{i:(6,18.489)for i in SOUTH}}
TAN='e6dcc5'
WHITE='f5f3eb'
WARM='ebe8db'
LINTEL='bcb7a9'
STONE='a19f97'
BROWN='927462'
GRAY='727e85'
RAIL='758988'
PAINT='d7dad4'
SHADE='687378'
SLATE='475d69'
TILE='b97053'
DARK='2f4248'
IRON='5d6c72'
BRASS='a78950'
MASON='917f6e'

def active(i):
    return (i in HEIGHT or i in BEDS or i in HILL or i in {A,BH,TH,POLICE} or
            (i in B and not names[i] and i not in (174334433,))) and i!=INNOVATION

def category(i):
    if i==D5:return '5 · bay counts and top/ground arches from 2025 approved elevation'
    if i in BEDS:return 'dormitory · OSM and repair plan, inferred reveals'
    if i in HILL:return 'hill · red hip and three floors from aerials 15, 16, 21'
    if i in SOUTH:return 'southern residences · aerial 02 and admissions film 00:08'
    if i in SHOPS:return 'workshop · aerial 03; roof hue from phase-aligned September and November RGB'
    if i==RESEARCH:return 'institute · aerials 02/03, volume and portico inferred'
    if i==TH:return 'Tanhai · opening rhythm from aerial 33'
    if i==EAT:return 'canteen · footprint and steps from 2025 dormitory master plan; unseen elevations approximate'
    if i in (A,BH,C,E):return 'academic · aerials 03/09 and frame 002'
    if i==MATERIALS:return 'laboratory · campus master plan and aerial 02, estimated height'
    return 'unidentified · footprint retained, visual family inferred'

def shape(label,levels,H,base,colour,roof,facade):
    if label not in HEIGHT and not active(label):return levels,H,base,colour,roof,facade
    levels,H=HEIGHT.get(label,(levels,H))
    if label in SHOPS:
        base='817e76';colour='c0c2bf';roof=ROOFCOLOR.get(label,'848981')
    elif label in HILL:colour='ebe5d6';base='aa8975'
    elif label in SOUTH:colour='dfded8';base='9c9385'
    elif label==D5:colour='eee9db';base='a59c8f'
    elif label in (287735950,287735548):roof='a16855'
    elif label==INNOVATION:colour='efeee8';base='7e8588'
    return levels,H,base,colour,roof,6

def opening(w,u,y,width,h,face,depth,idx,layer=16,div=2,return_colour='b0b3ad'):
    # Reveal planes recede behind the actual wall. The clear opening receives
    # its own 0..1 UVs without stretching reflections across adjacent rooms.
    q=face-depth
    w.recess(u,y,width,h,q,face,return_colour)
    w.panel(u,y,width,h,'263238',q)
    seed=abs(sin(2.753*u+y*3.464+idx*1.19))
    colour=bytes((23+int(seed*41),47+int(25*abs(sin(u+idx))),56+int(36*seed))).hex()
    w.pane(u,y,width-.114,h-.115,q+.024,colour,layer)
    a,b=u-width*.5,u+width*.5
    lo,hi=y-h*.5,y+h*.5
    for j in range(1,div):
        c=a+width*(j/div)
        w.face(c,y,.071,h,'607174',q+.079)
        w.face(c-.018,y,.015,h,'b7bdb6',q+.084)
        for sign0 in (-1,1):
            v=c+sign0*.034
            quad(w.pt(v,lo,q+.015),w.pt(v,hi,q+.015),w.pt(v,hi,q+.079),w.pt(v,lo,q+.079),SHADE)
    w.face(u,y+.21*h,width,.069,'7c827e',q+.089)
    w.face(u,y+.21*h-.03,width,.021,SLATE,q+.094)
    p=w.pt
    for side in (-1,1):
        u0=u+side*.5*width
        w.face(u0,y,.048,h+.093,'d6d6c9',face+.006)
    quad(p(a-.082,lo-.021,face+.104),p(b+.082,lo-.021,face+.104),
         p(b+.082,lo+.016,q),p(a-.082,lo+.016,q),WHITE)
    w.face(u,lo-.061,width+.164,.085,'d4d1c4',face+.108)
    w.face(u,lo-.128,width+.149,.042,'807e78',face+.031)
    w.face(u,hi+.041,width+.092,.081,'dfdfd6',face+.011)

def arch_light(w,u,y,width,rise,q,tone,fan=False):
    a=width*.5
    def pos(j,expand,d):
        phi=pi*j/16.
        return w.pt(u+(a+expand)*cos(phi),y+(rise+expand)*sin(phi),d)
    for j in range(16):
        tri(w.pt(u,y-.02,q-.173),pos(j,0,q-.173),pos(j+1,0,q-.173),tone,19)
        quad(pos(j,0,q-.173),pos(j+1,0,q-.173),pos(j+1,.016,q),pos(j,.016,q),LINTEL,17)
        quad(pos(j,.012,q+.012),pos(j,.144,q+.025),pos(j+1,.144,q+.025),pos(j+1,.012,q+.012),WHITE,17)
        if fan and j in (4,8,12):beam(w.pt(u,y,q-.092),pos(j,0,q-.08),.021,RAIL,4)

def street(i,w,j,o):
    L=w.length
    # The shared first-floor passage of six extends through the complete
    # footprint. All mid and upper layers stop on that threshold.
    levels=o['levels']
    q=.462
    if i==D6:q=.578
    if i==TH:q=.731
    if i==RESEARCH:q=.526
    if i==1226893268:q=.38
    h=o['cap_y']
    tint=WHITE if i==RESEARCH else 'ece5d2' if i in BEDS else WARM
    if i in HILL:tint='eee6d7'
    if i in SOUTH:tint='e1ded3'
    if i in (POLICE,TINY):tint='d5d6ca'
    if i==MATERIALS:tint='dbd9cd'
    if i==287735950:tint='ececec'
    side=(i in HILL|SOUTH and L<15.5) or (i in BEDS and L<22.9)
    if i==D5:side=j in (1,4,6)
    structural= i in (BH,A,C,E,RESEARCH)
    pitch=3.27 if i in BEDS else 3.551 if structural else 3.76
    if i==RESEARCH:pitch=3.337
    if i==EAT:pitch=3.83
    n=max(1,round(L/pitch))
    if i==D5:n={0:16,1:4,2:12,3:6,4:4,5:10,6:4}[j]
    if i==D1 and L>30:n=14
    if i==TH:n=12 if j in (0,3) else max(3,round(L/4.17))
    flagged=next(((frac*L,width)for edge,frac,kind,width,col in entries.SPECS.get(i,[])if edge==j),None)
    if i in DOORS and DOORS[i][0]==j:
        flagged=(L*DOORS[i][1],DOORS[i][2]+.351)
    if i==D6:
        p0,p1=w.pt(0.,0.,0.),w.pt(L,0.,0.)
        if j==10:
            from dormsites import CX,CZ
            axis=np.array([w.dx,w.dz])
            main=np.array([CX-o['pos'][0],CZ-o['pos'][2]])
            flagged=(np.dot(main-np.array([p0[0],p0[2]]),axis),9.261)
        if j==8:flagged=(L*.5,9.261)
    rail=i in HILL|SOUTH and not side and L>12.3
    # Short walls of three-storey houses have narrow return lights and
    # no full-height glass shaft. The window count is an estimate there.
    if side and i!=D5:
        n=1 if L<12.34 else 2 if L<18.7 else 3
    bottom=ground(o['pos'][0]+w.x+w.dx*L*.5,o['pos'][2]+w.z+w.dz*L*.5)-o['pos'][1]
    rise=(h-(o['base_y'] if i==D6 else 0.))/(5 if i==D6 else levels)
    step=L/n
    trim=WHITE if i not in SOUTH else PAINT
    for row in range(levels):
        low=(o['base_y']+rise*(row-1) if i==D6 and row else 0. if i==D6 else row*rise)
        hi=(o['base_y'] if i==D6 and not row else low+rise)
        if row==0:low=min(-.88,bottom-1.41)
        level=hi-max(1.49,rise*.467)
        if not row:level=max(1.746,hi*.517) if i!=D6 else 2.003
        if i==D5:level=(row+.482)*rise
        height=(hi-max(low,0))*(.596 if not structural else .629)
        if side:height=min(height,2.016)
        if i==D5:height=1.706 if row in (0,5) else 1.778
        if i in (TINY,POLICE):height=1.67
        if i==EAT:height=2.696
        if i==D6 and not row:height=1.901
        if i==TH and j==3 and row==3:
            # Preserve the continuous slit of the main side.
            continue
        if i==TH and row==0:continue
        for k in range(n):
            a=k*step;b=a+step;u=(a+b)*.5
            exposed=L>=6.0 and height>1.21
            arch=i==D5 and row in (0,levels-1) and (j!=3 or row>0)
            ww=step*(.714 if i==EAT else .563 if structural else .627 if i in SOUTH else .559)
            if i==D5:ww=min(step*.668,1.948 if row else 2.52)
            elif side:ww=min(1.527,step*.49)
            if rail and j%2==0 and k%4==1:ww=min(2.892,step*.783)
            if flagged and (row==0 or (row==1 and i not in (D5,D6))) and abs(u-flagged[0])<flagged[1]*.5+step*.392:
                # The established entrance and sign remain visible through
                # a real cut in the secondary frontage.
                cut=4.97 if i==D6 else 5.039
                if hi>cut+.01:w.panel(u,(hi+cut)*.5,step+.008,hi-cut,tint,q,17)
                continue
            if not exposed:
                w.panel(u,(hi+low)/2,step,hi-low,tint,q,17);continue
            if i==D6 and j==10 and not row and k in (n-1,0):continue
            y0=level-height*.5
            y1=level+height*.5
            if arch:y0-=.214;y1-=.314
            band=STONE if row==0 and i not in HILL else tint
            w.panel(u,(low+y0)*.5,step+.006,y0-low,band,q,17)
            gap=(step-ww)*.5
            window_top=y1+(.655 if arch else 0.)
            w.panel(u,(window_top+hi)*.5,step+.006,hi-window_top,tint,q,17)
            for sign0 in (-1.,1.):
                w.panel(u+sign0*(ww+gap)*.5,(window_top+y0)*.5,gap+.006,window_top-y0,tint,q,17)
            if arch:
                w.panel(u,window_top-.322,ww+.004,.671,tint,q-.204,17)
                arch_light(w,u,y1-.013,ww,.676,q,'243741',True)
            depth=.143 if not structural else .18
            opening(w,u,(y1+y0)*.5,ww,y1-y0,q,depth,j+row*19+k,
                    19 if arch else 21 if i==RESEARCH else 16,3 if ww>1.916 else 2)
            if rail and row and k%4==1:
                # Short Juliet ledge, wall sockets and a projecting sill.
                w.slab(u,y0-.18,ww+.345,.16,.705,'cdcac0',q+.197,12)
                for r in range(8):
                    t=u+(r/7.-.5)*(ww+.163)
                    w.face(t,y0+.249,.041,.917,RAIL,q+.527)
                w.slab(u,y0+.734,ww+.306,.077,.106,IRON,q+.482)
            # Wall-mounted AC cases are common on the unrenovated long
            # dorm wings. Leave five's renewed photograph clear of them.
            if i in (D1,D2,D6) and L>22 and row>0 and (k+row*2+j)%4==0:
                u0=a+.491
                w.slab(u0,level-.613,.744,.576,.461,'ced0c9',q+.172,17)
                for l in range(5):w.face(u0,level-.792+l*.081,.625,.026,GRAY,q+.418)
                for s in (-1,1):w.slab(u0+s*.242,level-.961,.087,.122,.486,IRON,q+.213)
        if row and i in SOUTH|BEDS:
            w.slab(L*.5,hi-.088,L+.12,.093,.242,WHITE,q-.069,17)
    # Corners, stone bed band and gutter returns wrap around the wall.
    for x in (.105,L-.105):
        w.slab(x,h*.488,.229,h*1.052,.268,trim,q-.111,17)
    if structural or i in (D1,D2,D6):
        every=3 if not structural else 2
        for k in range(every,n,every):
            at=k*step
            foot=5.208 if flagged and abs(at-flagged[0])<flagged[1]*.6 else .134
            w.slab(at,(h+foot)*.5,.343,h-foot,.288,trim,q+.07,17)
            w.slab(at,h-.184,.469,.293,.466,trim,q+.094)
    if L>11.6:
        for side0 in (.74,L-.74):
            x,y,z0=w.pt(side0,.0,.0)
            foot=ground(o['pos'][0]+x,o['pos'][2]+z0)-o['pos'][1]
            beam(w.pt(side0,foot+.31,q+.069),w.pt(side0,h-.391,q+.069),.058,GRAY,6)
            for j0 in range(max(1,levels-1)):
                w.slab(side0,foot+.756+2.768*j0,.197,.059,.167,LINTEL,q+.079)
    stripe= 'b96b50' if i==287735950 else trim
    w.slab(L*.5,h-.194,L+.165,.357,.689,stripe,q-.132,17)
    w.slab(L*.5,h-.511,L+.138,.103,.547,SHADE,q-.175,17)
    if i==D5:
        if j in (1,4):
            for side0 in (-1,1):
                beam(w.pt(L*.5,h+2.49,.384),w.pt(L*.5+side0*L*.483,h+.665,.384),.124,WHITE,6)
            tri(w.pt(.24,h+.509,.36),w.pt(L-.24,h+.509,.36),w.pt(L*.5,h+2.426,.36),TAN,17)
            w.slab(L*.5,h+.59,L+.117,.26,.573,WHITE,.166)
        w.slab(L*.5,rise+.27,L+.17,.344,.934,WHITE,.418)
        w.slab(L*.5,h-rise+.269,L+.17,.125,.464,WHITE,.419)
        count=max(1,round(L/.62))
        for k in range(count):w.slab((k+.5)*L/count,h+.17,.327,.29,.615,WHITE,.398)
    return n

def workshop(i,w,j,o):
    L=w.length;H=w.h
    q=.441;span=max(1,round(L/5.231))
    step=L/span
    pad=H*.399
    top=H*.836
    lower='9fa29c' if i in (LAB,EASTSHOP)else 'aaaba1'
    for k in range(span):
        u=(k+.5)*step
        loading=j==0 and k==span//2 and i in (LAB,F,EASTSHOP)
        w.slab(u,H*.45,step+.018,H*1.112,.284,'c0c4bc',.089,17)
        if not loading:
            if step>3.28:
                opening(w,u,(pad+top)/2,step*.717,top-pad,q,.134,j+k,19,3)
                w.panel(u,top+.233,step-.56,.277,'dfded7',q+.006)
                w.panel(u,pad*.443,step*.786,pad*.73,lower,q-.082,17)
                for h in np.arange(.46,pad-.28,.399):
                    w.face(u,h,step*.776,.027,'878e90',q-.066,12)
        else:
            w.slab(u,2.249,4.307,5.094,.442,'4e5a62',q-.139,17)
            for h in np.arange(.16,4.62,.238):
                w.panel(u,h,4.161,.206,'919e9e',q+.141,17)
            w.slab(u,4.911,4.83,.189,1.441,'738487',q+.536)
        for v in (-step*.489,step*.489):
            w.slab(u+v,H*.44,.265,H*1.139,.457,'e3e1da',q-.084,17)
    w.slab(L/2,H-.226,L+.372,.489,.897,ROOFCOLOR.get(i,GRAY),.289)
    return span

def roof(o,i,p,x,z,H):
    # Low ridges and a standing seam rather than a stack of lecture floors.
    # Workshop colours are corroborated by the two RGB scenes at each centre.
    if i not in SHOPS:return
    color=ROOFCOLOR.get(i,'9b9a91')
    o['roof_type']='folded sheet, aerial 03'
    o['roof_colour']=color
    if i==LAB:
        # L-shaped water hall. The elongated test-basin roof runs along X.
        spans=[((212.6,248.48),133.14,23.79,.0),((171.14,221.64),49.16,29.48,.0)]
    else:
        r=orient(p.minimum_rotated_rectangle,1)
        coords=np.asarray(r.exterior.coords)
        delta=np.diff(coords,axis=0)
        length=np.linalg.norm(delta,axis=1)
        v=delta[length.argmax()]
        spans=[(p.centroid.coords[0],length.max(),length.min(),atan2(v[1],v[0]))]
    for (a,b),w,d,ang in spans:
        count=2 if d>=29 else 1
        for k in range(count):
            v=(d/count)*(k+.5)-d/2
            half=d/(2*count)+.146
            L=w+.347;rise=min(1.612,d/count*.064)
            def q(u,t,h):return a-x+cos(ang)*u-sin(ang)*(v+t),H+.698+h,b-z+sin(ang)*u+cos(ang)*(v+t)
            for e in (-1,1):
                quad(q(-L*.5,e*half,0.),q(L*.5,e*half,.0),q(L*.5,.0,rise),q(-L*.5,0.,rise),color,28)
                for side in (-1,1):
                    t=L*.5*side
                    tri(q(t,e*half,0.),q(t,0.,0.),q(t,.0,rise),'bec3bb',17)
                beam(q(-L*.5,e*half,.0),q(L*.5,e*half,.0),.113,'758286',6)
                for pos in np.linspace(-L*.5,L*.5,max(4,round(L/1.844))):
                    beam(q(pos,.0,rise+.012),q(pos,e*half,.012),.036,'a4b4b2' if i not in (ENGINE,EASTSHOP) else '779eac',4)
            beam(q(-L*.5,.0,rise),q(L*.5,.0,rise),.105,'ced0c9',7)
            # The structural roof below remains sealed. This solid follows
            # the prism over both halves of the sloping external sheet.
            solid(*q(0,0,.148),L,.631,half*2,ang)

def innovation(o,p,x,z,H):
    # Two eight-storey wings are visible in photo 31, above a lower shared
    # volume inside the one mapped outline. The courtyard depth is inferred.
    from residential import envelope
    pts0=np.asarray(p.exterior.coords)
    def along(a,b,v):return tuple((1-v)*a+v*b)
    def strip(a,b):return orient(Polygon([along(pts0[0],pts0[3],a),along(pts0[1],pts0[2],a),
                               along(pts0[1],pts0[2],b),along(pts0[0],pts0[3],b)]),1)
    base=6.514
    lowest=min(ground(*q)-o['pos'][1]for q in pts0)-4.13
    rec=envelope(o,p,x,z,lowest,base,layer=-1)
    o.update(roof_triangles=rec['roof_triangles'],shell_count=rec['count'],base_y=lowest,cap_y=base,roofline=H,
             fidelity='two upper wings on one OSM outline',evidence='aerial 31 and 24; depth and heights inferred')
    for j,(a,b)in enumerate(zip(pts0,pts0[1:])):
        w=Wall(a,b,x,z)
        L=w.length
        low=min(-1.722,ground(*a)-o['pos'][1]-.317,ground(*b)-o['pos'][1]-.317)
        w.slab(L*.5,(base+low)*.5,L+.047,base-low,.518,'808b9a',.061,17)
        n=7 if j in (0,2) else round(L/8.51)
        for k in range(n):
            u=L*(k+.5)/n
            front=j==0 and k==3
            width=5.126 if front else 4.23
            w.slab(u,1.84,width,3.95,.383,'284355',.308,19)
            arch_light(w,u,3.708,width,1.983,.701,'253f56',True)
            for bar in (-1,0,1):w.face(u+bar*width*.25,1.921,.077,3.75,'6e8186',.547)
            if front:
                w.slab(u,3.517,7.313,.143,3.191,'335769',1.671,19)
                w.slab(u,3.633,7.429,.132,3.266,'a29f93',1.682)
                for m in (-1,1):
                    w.slab(u+m*3.78,3.211,1.29,7.31,1.482,'ac9f90',.649)
                    beam(w.pt(u+m*2.83,5.47,.521),w.pt(u+m*2.83,3.736,3.196),.047,RAIL,6)
                for a0 in range(5):w.slab(u,.352-a0*.114,7.095+a0*.273,.217,1.233+a0*.36,'b7ac9a',.834+a0*.183)
                sign('创新创业园',*w.pt(u,5.963,1.465),.608,BRASS,w.angle+pi)
                o['entrances']=[dict(pos=list((np.asarray(a)+np.asarray(b))*.5),normal=[w.dz,-w.dx],confirmed=False,family='arched')]
        w.slab(L*.5,6.443,L+.775,.48,1.016,TRIM6,.31,17)
    for side,(lo,hi) in enumerate([(0.,.336),(.666,1.)]):
        wing=strip(lo,hi)
        envelope(o,wing,x,z,base-.063,H,layer=1,levels=6)
        import enterprise
        enterprise.upper(o,wing,side)
        if side==1:
            g=wing.centroid
            for s in (-1.,1.):
                box(g.x-x+8.34*s,H+.976,g.y-z,9.46,1.953,6.224,'ebeae4',17)
                box(g.x-x+8.34*s,H+1.97,g.y-z,9.655,.161,6.413,'acafa9',12)
                solid(g.x-x+8.34*s,H+1.01,g.y-z,9.6,1.992,6.301)
    enterprise.doorway(o)
    o['decor_end']=len(o['verts'])
    return o
TRIM6='dddcd4'

def linked(o,i):
    # Additional deep, outward-facing masonry around the inner courts. The
    # v0.5 measured balcony windows on the opposite facade remain unchanged.
    if i==SEVEN:
        raw=orient(B[i].simplify(.35),1).interiors[0]
        edges={1,5,7,11}
    else:
        raw=orient(B[i].simplify(.35),1).exterior
        edges={0,10} if i in (TEN,ELEVEN) else set()
        if i==TEN:edges.add(8)
        if i==ELEVEN:edges.add(2)
    if not edges:return
    corners=list(raw.coords)
    rec=node('inside6-'+str(i),o['name']+' · 内侧窗台',*o['pos'][::2],'detail')
    rec.update(pos=list(o['pos']),parent_id=str(i),walls=[],family='courtyard',fits={})
    for j in sorted(edges):
        w=Skin(o,j,corners)
        L=w.length
        if L<6.25:continue
        n=max(2,round(L/3.371))
        for k in range(6):
            low=k*w.pitch if k else -.139
            high=(k+1)*w.pitch
            w.bands(0,L,low,high,.653,w.pitch*.614,n,.408,'e8e7dd',k,bars=2)
        rec['walls'].append(j)
    assert rec['walls']

def enhance(o,i):
    import quarters_detail,terraces
    if terraces.main_id(i):return terraces.clad(o,True)
    if i in quarters_detail.TYPES:return quarters_detail.detail(o)
    if i==INNOVATION:
        import enterprise
        return enterprise.skin(o)
    if i in (TINY,6302554):
        import quarter_links
        return quarter_links.cover_detail(o) if i==TINY else quarter_links.extra(o)
    if i==TH:
        import ocean_hall
        return ocean_hall.detail(o)
    if i in LINKED:return linked(o,i)
    if not active(i) or i not in B:return None
    corners=list(orient(B[i].simplify(.35),1).exterior.coords)
    rec=node('front6-'+str(i),o['name']+' · 窗扇及外墙细部',*o['pos'][::2],'detail')
    rec.update(pos=list(o['pos']),parent_id=str(i),family=category(i),walls=[],bays=[],fits={})
    for j,(a,b)in enumerate(zip(corners,corners[1:])):
        w=Skin(o,j,corners)
        if w.length<4.22:continue
        if i==D6 and j in (0,1,3,4,5,6,7,9):continue
        if i in SHOPS:n=workshop(i,w,j,o)
        else:n=street(i,w,j,o)
        rec['walls'].append(j)
        rec['bays'].append(n)
    assert rec['walls'] and rec['verts'],i
    return rec

# Thresholds on traceable stepped or recessed walls only. The same tuple
# drives the doors, paving and guide. Do not infer a public entrance for
# every windowed end of an unlabelled workshop.
DOORS={
    EAT:(7,.5,8.702,'学苑餐厅','2025 campus plan, broad steps at the south-west return'),
    A:(6,.506,4.29,'A','OSM recessed bay, aperture face estimated'),
    BH:(4,.49,5.88,'B','OSM angled bay, aperture face estimated'),
    MATERIALS:(2,.496,6.644,'特种陶瓷实验室','2025 campus plan, south apron'),
}
def threshold(i):
    return entries.frame_at(i,*DOORS[i][:2])

def portal(o,i):
    if i not in DOORS:return
    x,y,z=o['pos'];a,b,r=threshold(i)
    f=entries.Local(a,b,r,x,y,z)
    edge,along,W,label,source=DOORS[i]
    cap=4.719 if i==EAT else 3.968
    top=.314
    podium='b6b2a7' if i!=EAT else 'b2a78f'
    tone='665546' if i==EAT else '506271'
    # A recessed north-south turn on A, a projected porch at B and a wider
    # roof over the canteen's split glazing all use the observed wall width.
    depth={A:1.491,BH:1.673,EAT:2.817,MATERIALS:1.88}[i]
    f.slab(0,2.07,.367,W+.636,4.813,.86,podium,17,True)
    for s in (-1.,1.):
        f.slab(s*(W*.5+.118),1.979,.733,.499,4.487,1.434,WARM,17,True)
        f.slab(s*(W*.5+.118),.322,.809,.638,.788,1.472,'92958e',12)
        if i==EAT:
            for y0 in np.arange(.81,cap-.1,.358):
                f.slab(s*(W*.5+.118),y0,1.453,.512,.031,.024,'816851',12)
            f.slab(s*W*.399,1.968,depth+.075,.388,4.043,.418,'9f9d94',17,True)
            f.slab(s*W*.399,.322,depth+.075,.555,1.025,.576,'84877f',12)
    entries._doors(f,W-.31,tone,top,8 if i==EAT else 4)
    f.slab(0,cap-.311,depth/2+.626,W+.986,.247,depth+1.124,tone,17,True)
    f.slab(0,cap-.149,depth/2+.626,W+1.184,.123,depth+1.266,WHITE,12)
    for k in range(-3,4):
        f.slab(W*.148*k,cap-.418,depth*.53+.794,.161,.056,.198,'fcebd4',2)
    if i in (EAT,MATERIALS):
        from architecture import stair
        x1,z1=f.plan(0,3.781)
        start=ground(x1,z1)-y
        end=top+f.y
        stair(o,x1,z1,W+1.241,2.252,end-start,4,r-pi,'bfb4a4',1.516,start)
        o['entry_rise']=end-start
    else:
        for step in range(4):
            v=1.78+step*.397
            width=W+.398+step*.317
            f.slab(0,top-.474-step*.092,v,width,.988,1.18,'b4ad9e',12)
            f.slab(0,top+.012-step*.092,v+.522,width+.073,.045,.165,'e3dfd8',12)
    if i in (EAT,MATERIALS):
        ink='fff5df' if i==EAT else '5c6060'
        plate='733b33' if i==EAT else 'e8e6de'
        f.slab(0,cap-.309,depth+1.308,W*.84,.938,.161,plate,17)
        f.label(' '.join(label) if i==EAT else label,0,cap-.288,depth+1.409,.63 if i==EAT else .376,ink)
    else:
        # A letter plate at the portal; the building name itself is mapped.
        f.slab(W*.378,3.107,1.506,.884,.878,.112,'3c5559')
        f.label(label,W*.378,3.105,1.58,.648,WHITE)
    if i==EAT:
        for k in range(12):
            u=(k-5.5)*.81
            f.slab(u,6.658,.642,.766,3.14,.24,'274256',19)
            f.slab(u-.381,6.685,.797,.052,3.24,.107,'8a9185')
        f.slab(0,8.421,.482,10.493,.31,1.147,WHITE,17)
    o['entrances']=[dict(pos=[a,b],normal=[-f.s,f.c],wall=edge,family='step bay',confirmed=False,source=source)]

def surroundings(place,paint,path):
    from north_sites import Site
    from shapely.geometry import box as rect
    from shapely.ops import unary_union
    from shapely.affinity import rotate
    protected=unary_union([v.buffer(.342)for v in B.values()])
    streets=unary_union([g.buffer(3.62) for i,g in roads.items()])
    for i in DOORS:
        x,z,r=threshold(i)
        f=entries.Local(x,z,r,x,0,z)
        w=DOORS[i][2]
        plaza=Polygon([f.plan(u,v)for u,v in [(-w-.59,-.01),(w+.59,-.01),(w+.15,8.12),(-w-.15,8.12)]])
        paint(plaza.difference(streets).difference(protected),15 if i in (EAT,MATERIALS) else 17)
        if i==EAT:
            # Extend visible step geometry to meet the irregular plaza mapped
            # between the student dining hall and the residential cross street.
            route=LineString([f.plan(0,7.3),f.plan(.0,17.7)])
            paint(route.buffer(2.38).difference(protected).difference(streets),17)
    i=INNOVATION
    x,z,r=entries.frame_at(i,0,.5)
    f=entries.Local(x,z,r,0.,0.,0.)
    site=Site('enterprise-court','创新创业园 · 前院停车区',x,z-12.,place,paint)
    def transform(points):return Polygon([f.plan(u,v)for u,v in points])
    shape=transform([(-34.68,.0),(34.68,.0),(34.68,24.35),(-34.68,24.35)])
    paint(shape.difference(streets),14)
    paint(transform([(-5.,.0),(5.,.0),(5.,14.18),(-5.,14.18)]),15)
    for side in (-1,1):
        zone=transform([(side*u,v)for u,v in [(7.64,17.97),(29.32,17.97),(29.32,21.97),(7.64,21.97)]])
        paint(zone.buffer(.264),9)
        paint(zone,0)
        for j in range(8):
            p=f.plan(side*(8.98+j*2.63),19.7)
            place('bush',*p,1.33,j)
        for j in range(9):
            u=side*(6.89+j*2.732)
            v=7.54
            px,pz=f.plan(u,v)
            heading=r+pi/2
            area=transform([(u+a,v+b)for a,b in [(-1.321,-2.54),(1.321,-2.54),(1.321,2.54),(-1.321,2.54)]])
            if streets.intersects(area) or protected.intersects(area):continue
            site.bays(px,pz,1,heading,{0} if j%4 else set(),2.656)
    site.report()
