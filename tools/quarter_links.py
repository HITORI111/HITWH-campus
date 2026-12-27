"""Low shelter, service court and secondary roof returns in the housing plan."""
from architecture import *
from quarters_detail import register,pipe,skylight,archivolt
from shapely.affinity import rotate
import entries
TINY=1226934978
CENTRE=6302554

def cover():
    """B75. Provisional open frame on the base-map shelter extent.
    A name and an outline do not establish the present enclosure, function,
    or whether this structure is below grade. No invented door or sign.
    """
    p=orient(B[TINY].simplify(.35),1)
    x,z=p.centroid.coords[0]
    o=node(TINY,names[TINY],x,z)
    o.update(levels=1,fidelity='provisional shelter; sides, grade and extent unknown',
        evidence='OSM amenity=shelter layer=-1 / name on repair plan, no photograph',
        passage=list(p.exterior.coords)[:-1],roofline=3.908)
    shell(o,p,3.381,3.908,'847e70','a39f97',True)
    f=sides(o)[0];other=sides(o)[2]
    for v in (f,other):
        for j in range(9):
            x0=.788+(v.length-1.576)*j/8.
            u,_,w=v.pt(x0,0,-.826)
            lo=ground(x+u,z+w)-o['pos'][1]-.191
            col='777976' if j%4==0 else '858681'
            jamb(o,v,x0,(lo+3.423)*.5,.286,3.423-lo,.328,-.826,col)
            v.slab(x0,lo+.336,.501,.652,.52,'b2b0a5',-.826,12)
            v.slab(x0,3.211,.712,.433,.551,'767976',-.826,12)
            for d in (-1.,1.):
                beam(v.pt(x0,2.357,-.826),v.pt(x0+d*.9,3.38,-.826),.087,'69685f',5)
        v.slab(v.c,3.444,v.length+.045,.556,.328,'65584f',-.846,12)
        v.slab(v.c,3.81,v.length+.109,.28,.304,'837466',.045,12)
    for k in range(4):
        a=sides(o)[k]
        a.slab(a.c,3.925,a.length+.126,.11,.387,'9d9b90',.04,12)
    # The longitudinal centreline deliberately remains traversable.
    a=np.asarray(p.exterior.coords[:4])
    o['test_span']=[((a[0]+a[3])/2.).tolist(),((a[1]+a[2])/2.).tolist()]
    return o
def cover_detail(o):
    rec=layer(o,'三元亭 · 棚架暂拟，柱脚及穿行位置待现场确认')
    walls=sides(o)
    for v in (walls[0],walls[2]):
        for j in range(8):
            x0=.788+(v.length-1.576)*(j+.5)/8.
            v.slab(x0,3.309,2.486,.048,.32,'f3eacb',-1.248,12)
            v.slab(x0,3.339,.125,.16,4.216,'776462',-2.913,12)
        for y in (3.42,3.57,3.72):
            v.slab(v.c,y,v.length,.046,.044,'544638',.067,12)
        for k in range(39):
            v.slab(k*v.length/39,3.929,.057,.036,4.423,'837b72',-2.115,12)
        rec['walls'].append(v.j)
    return rec

def arcade(o):
    """B76. Light rim, stepped end friezes and a continuous open well.
    Retain the through street and omit unverified shop names.
    """
    c=sides(o)
    for f in c:
        f.slab(f.c,3.819,f.length+.032,.378,.687,'e5ded2',.345,17)
        f.slab(f.c,3.58,f.length+.103,.117,.64,'716358',.362,12)
        f.slab(f.c,7.294,f.length+.146,.081,.261,'dfd3b9',.36,12)
        parapet(f,7.63,TRIM,.064,.541)
        if f.j in (0,2):
            # Four large terminal lights in the east elevation in 09 / 13.
            for u in (.467,f.length-.467):
                f.slab(u,4.184,.794,8.012,.916,WHITE,.287,17)
            f.slab(f.c,7.62,11.923,.392,1.083,WHITE,.394,17)
            for side in (1,-1):
                u=f.c+side*5.841
                f.slab(u,5.686,.565,4.016,.754,'ece5d4',.495,17)
            f.slab(f.c,7.812,f.length+.139,.63,.724,TRIM,.244,17)
            for k in range(4):
                x=f.c+(k-1.5)*2.783
                f.slab(x,5.746,2.778,3.649,.15,'e2ddce',.502,17)
                f.pane(x,5.684,1.924,1.669,.624,GLASS[(k+2)%6],16)
                archivolt(f,x,6.453,.954,.467,.953,.674,1)
            for s in (-1.,1.):
                f.slab(f.c+s*4.698,1.844,.918,3.759,1.439,'988e7e',.614,12)
        else:
            for s in (.214,.751):
                u=f.length*s
                f.slab(u,5.897,5.117,4.288,.829,'dfd7c7',.42,17)
                panes(f,u-2.142,u+2.142,4.634,6.907,3,1,.946,16)
                f.slab(u,8.111,5.447,.175,1.106,TRIM,.446,17)
                f.slab(u,4.102,5.273,.389,1.523,TRIM,.619,17)
    # Two long inside faces, visible from the passage and from above.
    inner=list(orient(B[CENTRE],1).interiors[0].coords)
    for j in range(4):
        f=Skin(o,j,inner)
        if f.length<26.:
            f.slab(f.c,6.018,f.length+.25,4.113,.536,'dfddcd',.354,17)
            panes(f,.551,f.length-.555,4.561,6.984,8,1,.647,16)
            continue
        n=round(f.length/4.612)
        step=f.length/n
        for k in range(n):
            x=step*(k+.5)
            col=('764842','4c6159','505965','845f42')[(k//3+j)%4]
            f.slab(x,3.346,step-.046,.495,.194,col,.207,12)
            f.slab(x,3.697,step+.013,.168,1.127,'b7aea1',.467,12)
            f.slab(x,3.612,.851,.037,.221,'ffcda0',.457,2)
            f.slab(x-step*.5,1.798,.356,3.779,.629,STONE,.324,12)
            # Frosted lower panels, entrance leaves and separate transoms;
            # this is a shopfront family, not evidence for a particular shop.
            doors(f,x,-.047,step-.417,3.124,4,.235)
        for x in (1.76,f.length-1.76):
            f.slab(x,5.511,.376,4.376,.669,WHITE,.284,17)
    o.update(fidelity='2 floors and through street observed. Plan rim traced. Interior shopfronts indicative.',
             court_size=list(np.round([c[1].length,c[0].length],3)),
             light_well=list(np.round([max(LineString(seg).length for seg in zip(inner,inner[1:])),min(LineString(seg).length for seg in zip(inner,inner[1:]))],3)))
def extra(o):
    rec=layer(o,'大服 · 内廊、端墙及横向门厅')
    for f in sides(o):
        rec['walls'].append(f.j)
        if f.j in (0,2):
            for k in range(4):
                x=f.c+(k-1.5)*2.783
                f.window(x,5.672,1.943,1.673,.921,1,k,3,16,.269)
        else:
            for i in range(32):
                f.slab(f.length*(i+.5)/32,7.788,.086,.387,.468,'c5c0ae',.213,12)
        for x in (.93,f.length-.984):pipe(f,x,f.level,7.886,.488)
    return rec


def returns34(o,i):
    """Entrance wall at Three has one continuous band across the door.
    Four has a high projecting centre and an unusually shallow canopy.
    Do not extend the generic entrance cladding through these bands.
    """
    fs=sides(o)
    is3=i==174336460
    f=fs[1 if is3 else 3]
    h=o['cap_y']
    o.update(source='dorm-before / dorm-repair, central stair',reference_count=18 if is3 else 16)
    if is3:
        # A continuous railing about one bay behind the main coping and
        # the small centre pediment on the roof.
        for j in (1,3):
            g=fs[j]
            for x in (1.239,g.length-1.189):pipe(g,x,g.level,h,.79)
            for t in (.328,.689):
                g.slab(t*g.length,h+.102,.22,.211,12.378,'aca494',-6.482,12)
        g=fs[3]
        for a in np.linspace(1.746,g.length-1.705,9):
            g.slab(a,h+.317,.542,.681,.782,'bcb6ac',-1.89,12)
            g.slab(a,h+.681,.694,.067,.863,'8c8a86',-1.89,12)
    else:
        # Cornice steps around the central bay. Conceal the old
        # one-dimensional entry strip with the four openings on the riser.
        f.slab(f.c,10.811,f.length,15.034,.535,'e8d6b7',.601,17)
        for k in range(4):
            u=f.length*(k+.5)/4
            f.pane(u,5.118,1.328,1.683,.924,GLASS[(k+3)%6],16)
        for g in [fs[k]for k in (1,5,7)]:
            pipe(g,.711,g.level,h,.836)
            pipe(g,g.length-.683,g.level,h,.836)
            if g.j==7:
                for t in (.19,.826):
                    g.slab(g.length*t,h+.214,.173,.392,12.903,STONE,-6.477,12)
                    skylight(g,g.length*t,3.281,h,2.82)
        fs[3].slab(f.c,h+.684,2.647,.412,4.29,STONE,-2.763,12)
    # Porch, narrow classical capitals and return in the plan. The number
    # sign, frames and one active door belong to entries.decorate.
    x,z,r=entries.frame_at(i,*entries.SPECS[i][0][:2])
    landing=entries.Local(x,z,r,*o['pos'])
    width=entries.SPECS[i][0][3]
    for k in (-1,1):
        u=k*(width*.5-.359)
        p=landing.p(u,2.214,2.383)
        cyl(*p,.212,3.504,'f0efe6',12,.182,17)
        solid(*p,.408,3.508,.412,r)
        for ry,h0,rad in [(.52,.21,.338),(.748,.143,.294),(3.516,.113,.284),(3.661,.076,.366)]:
            cyl(*landing.p(u,ry,2.383),rad,h0,'e8e2d9',12,kind=12)
    landing.slab(0,4.341,1.617,width+1.411,.147,2.971,TRIM,12)
    if not is3:
        for j in range(7):
            landing.slab((j-3)*.87,3.492,2.571,.557,.109,.657,WHITE,12)

def six(o):
    """B13. Two blank end walls and inset light slots from the approved
    lift sheet, plus a light well in the round corner of the site plan.
    """
    import dormsites as ds
    h=o['cap_y'];o['end_layout']='dorm-lifts: E and S returns'
    for f in sides(o):
        if f.j in (1,9):
            w=f.length
            s=.531 if f.j==1 else .611
            # One narrow vertical stair strip on either gable. At the south
            # end two lines of windows return around the corner to the flank.
            f.slab(f.c,h*.484,w+.083,h*1.08,.363,'e4d5b2',.134,17)
            f.slab(w*s,10.019,3.43,h+.853,.211,'e9e0cd',.352,17)
            for low in (3.711,h-5.131,h-.067):
                f.slab(f.c,low,w+.238,.233,.794,TRIM,.264,12)
            for side in (-1.,1.):
                a=1.122 if side<0 else w-1.122
                if f.j==1:
                    for row in range(5):
                        y=o['base_y']+(row+.511)*3.14
                        f.slab(a,y,2.094,2.832,.32,'cec7b6',.254,17)
                        f.pane(a,y,1.976,2.165,.428,GLASS[row],16)
                        f.slab(a,y-.913,2.236,.277,.59,WHITE,.282,17)
                pipe(f,a+side*.831,f.level,h,.633)
        if f.j in (8,10):
            # Use a small shadow reveal to read the long wings as
            # groups of rooms and circulation bays.
            for u in np.linspace(4.23,f.length-4.148,8):
                a,_,b=f.pt(u,0.,.44)
                x=a+o['pos'][0];z=b+o['pos'][2]
                if abs((x-ds.CX)*ds.C+(z-ds.CZ)*ds.S)<6.25:continue
                pipe(f,u,ground(x,z)-o['pos'][1],h,.782)
            for k in range(9):
                u=9.363+k*(f.length-18.52)/8
                f.slab(u,h+.087,.139,.173,6.767,'a79976',-3.941,12)
                if f.j==10:
                    for xx in (u-.431,u+.486):
                        cyl(*f.pt(xx,h+.42,-1.747),.157,.886,'817e76',8)
                        cyl(*f.pt(xx,h+.907,-1.747),.267,.108,'bcbcb6',8)
    wx,wz=ds.plan(-66.08,8.64)
    xx=wx-o['pos'][0];zz=wz-o['pos'][2]
    for j in range(48):
        def p(k,y,r):
            a=2*pi*k/48.
            return xx+r*cos(a),y,zz+r*sin(a)
        beam(p(j,h+.731,8.752),p(j+1,h+.731,8.752),.075,TRIM,6)
        quad(p(j,h+.472,8.694),p(j,h+.711,8.694),p(j+1,h+.711,8.694),p(j+1,h+.472,8.694),'b4aa9b',12)
    cyl(xx,h+.592,zz,2.247,.221,'a6aca9',32,kind=12)
    cyl(xx,h+.748,zz,1.993,.182,'697a81',32,kind=37)
    for j in range(5):
        beam(p(j*4.8,h+.858,1.993),p(j*4.8+24,h+.858,1.993),.024,IRON,5)


def arrival(place,paint,ways):
    from north_sites import Site
    from shapely.geometry import Polygon
    street=unary_union([r.buffer(w*.5+.167)for w,r in ways if w>=6])
    for i,count,back in [(174336460,10,7.864),(174336461,13,11.939)]:
        x,z,angle=entries.frame_at(i,*entries.SPECS[i][0][:2])
        f=entries.Local(x,z,angle,0,0,0)
        s=Site('court-'+str(i),names[i]+' · 楼前停车区',x,z,place,paint)
        s.rec['evidence']='dorm-before: bicycle apron and yellow guidance mesh. Counts and position provisional.'
        def floor(v,kind):
            p=Polygon([f.plan(u,d)for u,d in v]).difference(street)
            paint(p,kind)
        left=-22.152 if i==174336460 else -15.25
        floor([(left,-1.58),(18.673,-1.58),(18.673,back-4.19),(11.557,back),(left+4.457,back),(left,back-2.17)],15)
        if i==174336460:
            floor([(-7,4.3),(8,4.3),(8,9.8),(-7,9.8)],14)
            for d in [4.365,8.579]:
                s.outline(LineString([f.plan(-5.962,d),f.plan(6.01,d)]),.082,'d0ab6a')
            for k in range(6):
                u=-6.+2*k
                for end in (-1.,1.):
                    a=u+(2 if end<0 else 0.)
                    s.outline(LineString([f.plan(a,4.412),f.plan(a+end*2.,8.55)]),.063,'d1ad6f')
            col=[(-14.67,3.111,9),(7.411,3.412,8)]
        else:
            col=[(4.947,2.619,10),(5.291,5.383,8),(-11.38,2.439,5)]
        for u,d,n in col:
            corners=[f.plan(u0,k) for u0 in [u-.36,u+(n-1)*.903+.36] for k in (d-1.038,d+1.038)]
            assert not Polygon([corners[t]for t in (0,1,3,2)]).intersects(street),i
            pos=f.plan(u,d)
            s.bike_row(*pos,n,angle-pi*.5,electric=False)
            for j in range(n+1):
                x0=u+(j-.5)*.903
                s.outline(LineString([f.plan(x0,d-.921),f.plan(x0,d+.961)]),.063,'efeee4')
            s.outline(LineString([f.plan(u-.43,d+.96),f.plan(u+(n-.5)*.903,d+.96)]),.087,'f1e9d5')
        s.report()

