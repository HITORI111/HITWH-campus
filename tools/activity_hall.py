"""B67, student activity centre. The north return is open above level 3.
230.9 s and 232.4 s of 358853967 show different end walls, a low curved
coffee bar, the high entrance beam, paired piers and two separate flights.
The ground boundary uses the original simplified footprint.
"""
from architecture import *
ID=657768297
H=17.776
LOW=8.933
GAP=13.733
MESH='ad5160'
SAND='ded4c9'
DECK=1.462
LIP=17.998

def _forecourt(o):
    # Keep rock ledges beside the route, not across the steps.
    x,y,z=o['pos']
    for start,base,height,depth,ledge in [
            (-285.49,.017,.71,1.978,4.407),(-279.105,.727,.735,1.94,24.949)]:
        stair(o,start,-588.982,33.684,depth,height,5,-pi*.5,'c2b5a4',ledge,base)
    # Low side gardens beyond the covered part of the courtyard.
    for a in (-599.94,-578.27):
        for u,span in [(-272.03,7.22),(-262.158,9.47)]:
            box(*local(o,u,DECK+.036,a),span,.288,3.79,'b5ad9c',12)
            box(*local(o,u,DECK+.205,a),span-.32,.091,3.48,'736843',12)
            for side in (1,-1):
                box(*local(o,u,DECK+.433,a+1.43*side),span-.337,.653,.68,'55742b',4)
            for dx in (-.34,.31):
                cyl(*local(o,u+dx*span,DECK+.65,a),.93,1.02,'608441',10,.783,4)
            solid(*local(o,u,DECK+.29,a),span,.77,3.8)
    for s in (-1,1):
        # Freestanding lamp arches between the inner beds.
        a=-589.16+s*7.12
        for u in (-269.,-258.96):
            col='43514f'
            cyl(*local(o,u,DECK+1.821,a),.053,3.762,col,8)
            cyl(*local(o,u,DECK+.266,a),.104,.652,col,8)
            for k in (-1.,1.):
                beam(local(o,u,DECK+3.521,a),local(o,u+.332*k,DECK+3.929,a),.036,col,5)
                cyl(*local(o,u+.347*k,DECK+3.882,a),.105,.31,'ffe7b3',8,.131,2)
                cyl(*local(o,u+.347*k,DECK+4.092,a),.163,.178,col,6,.034)
            solid(*local(o,u,DECK+1.71,a),.182,3.8,.182)
    # The upper flight meets the circular cafe platform at its leading edge.
    # Extend only the visible feet of the arc toward the building.
    cx,cz=-239.929,-587.203
    def pt(a,r,h):return local(o,cx-r*cos(a),h,cz+r*sin(a))
    start=len(o['verts'])
    for j in range(54):
        a,b=[-1.168+t*2.336/54 for t in [j,j+1]]
        for i in range(4):
            h=DECK+.108*i
            r=16.818-.361*i
            quad(pt(a,r,h),pt(a,11.,h),pt(b,11.,h),pt(b,r,h),'cbc1af',36)
            quad(pt(a,r,h-.131),pt(a,r,h),pt(b,r,h),pt(b,r,h-.131),'95897e',36)
        quad(pt(a,16.818,DECK),pt(a,16.818,-1.17),pt(b,16.818,-1.17),pt(b,16.818,DECK),'b8aa99',12)
    o['tread_faces'].append([start,len(o['verts'])])
    # Collision uses narrow sectors. The floor sampler takes the maximum of
    # the overlapping segments, keeping all stairs attached if the hall moves.
    for a in np.linspace(-1.134,1.134,37):
        for low,high,r0,r1 in [(DECK,DECK,16.91,11.53),(DECK,DECK+.324,16.843,15.73),
                               (DECK+.324,DECK+.324,15.73,12.073)]:
            if r1<=12.073 and low==DECK:continue
            r=(r0+r1)*.5
            o['walk_surfaces'].append(dict(center=[cx-r*cos(a),cz+r*sin(a)],yaw=-pi*.5-a,
                span=[1.184,r0-r1+.009],y=y+.5*(low+high),slope=(high-low)/(r0-r1)))
    o.update(west_flights=[5,5],west_piers=[-595.77,-579.933],court_level=DECK)

def _cafe(o,fs):
    # Only two storeys are uninterrupted along the curved side in the film.
    x,y,z=o['pos']
    for j in range(7,14):
        f=fs[j]
        L=f.length
        lo=1.78
        f.slab(f.c,1.126,L+.148,1.618,.274,'7d4449',.144,12)
        panes(f,.004,L-.004,lo,5.418,max(3,round(L/1.194)),3,.633)
        for u in [.09,L-.09]:f.slab(u,3.5,.212,3.787,.412,TRIM,.58,17)
        f.slab(f.c,5.566,L+.42,.51,.446,'ede6db',.767,17)
        f.slab(f.c,6.197,L+.396,.931,.496,'8c414c',.735,17)
        f.slab(f.c,7.766,L+.511,2.394,.262,'763640',.487,17)
        for k in range(7):f.slab(f.c,6.887+k*.31,L+.693,.158,.26,MESH,.883,17)
        f.slab(f.c,8.987,L+.733,.217,.714,WHITE,.624,12)
        for c in range(5):
            f.slab(.116+(L-.232)*c/4.,7.792,.068,2.225,.084,'4c3537',.769,12)
        solid(*f.pt(f.c,4.86,.414),L+.151,8.576,.96,f.angle)
        if j==10:
            doors(f,f.c,1.782,4.927,3.491,6,.776)
            # Small latin sign visibly flanks a dark circular medallion.
            for label,du in [('wowo',1.627),('coffee',-1.917)]:
                sign(label,*f.pt(f.c+du,6.217,1.012),.934,'fff4df',f.angle+pi)
            p=f.pt(f.c,6.198,.987)
            for i in range(36):
                def rim(k,r,q):return f.pt(f.c+r*cos(k*pi/18),6.198+r*sin(k*pi/18),q)
                tri(p,rim(i,.67,.992),rim(i+1,.67,.992),'1f2d2d',12)
                beam(rim(i,.6,1.011),rim(i+1,.6,1.011),.019,'f8f0dc',4)
            for v,width in [(-.187,.753),(.102,.523),(.18,.412)]:f.slab(f.c,6.198+v,width,.056,.052,'f8e8c8',1.02,12)
            for i in range(16):
                def cup(t):return f.pt(f.c+.273*cos(pi*(1.+t/16)),6.234+.21*sin(pi*(1.+t/16)),1.044)
                beam(cup(i),cup(i+1),.024,'eee1cd',5)
    o['amenity']='窝窝咖啡'
    o['cafe_front']=[-253.36,-587.6]

def _runs(f):
    if f.j in (0,2):
        # Five narrow south-end slots and eight on the far end. The
        # central columns in the two perspectives are checked separately.
        L=f.length
        short=17.92
        if f.j==2:
            a,b=2.67,L-short-1.369
            edge=[L-4.189-i*2.74 for i in range(5)]
        else:
            a,b=short+.812,L-2.256
            edge=[2.499+i*2.76 for i in range(5)]
        return a,b,9,edge
    return 1.266,f.length-1.266,max(3,round((f.length-2.52)/4.29)),[]

def wall(f,o,fine):
    a,b,count,edge=_runs(f)
    pitch=(b-a)/count
    for j in range(count):
        u=a+(j+.5)*pitch
        W=pitch-.793
        if fine:
            for r in range(4):
                f.window(u,3.279+3.913*r,W-.108,2.434,.634,r,j,4,16,.151)
        else:
            for r in range(4):
                panes(f,u-W*.5,u+W*.5,2.01+3.913*r,4.59+3.913*r,4,1,.202,16)
                f.slab(u,5.172+3.913*r,W+.066,1.274,.252,SAND,.211,17)
    if fine:
        for k,u in enumerate(edge):
            for j in range(4 if f.j==2 else 3):
                f.window(u,3.268+3.927*j,1.347,2.629,.654,j,k,2,16,.13,False)
        return
    for i in range(count+1):
        f.slab(a+i*pitch,9.248,.837,16.349,.941,MESH,.32,17)
    for u in edge:
        for j in range(4 if f.j==2 else 3):
            f.slab(u,3.09+j*3.927,1.38,3.977,.164,SAND,.205,17)
            panes(f,u-.69,u+.69,1.968+j*3.927,4.626+j*3.927,2,1,.357,16)
    f.slab((a+b)*.5,16.898,b-a+2.21,1.828,.888,MESH,.346,17)
    if f.j==0:f.slab(9.316,13.276,17.43,.695,.923,MESH,.309,17)
    if f.j in (0,2):
        f.slab(f.c,.114,f.length+.225,2.296,.389,'a79787',.154,17)
        for r in range(4):f.slab(f.c,.039+r*.349,f.length+.221,.037,.086,'d7cbb4',.391,12)
        f.slab(f.c,1.289,f.length+.23,.173,.483,'e1d8c9',.137,12)

def build():
    p=orient(B[ID].simplify(.35),1)
    ring=list(p.exterior.coords)
    # West end of the northern arm terminates one floor below the beam.
    upper=Polygon(ring[:6]+ring[14:17])
    assert upper.is_valid and p.buffer(.001).covers(upper)
    o=body(ID,H,4,'Aerial 27,28 / 358853967 @ 230.9, 232.4',MESH,'d8cdbf',
           (LOW,Polygon()))
    # Split the upper ring to leave a physical daylight slit.
    shell(o,upper,LOW,GAP,MESH,'cec6bc')
    top=upper.difference(rect(-286.,-622.,-264.6,-604.))
    for shape in parts(top):shell(o,shape,GAP,H,MESH,'dfd6c6')
    fs=sides(o)
    for j in (0,1,2,4,15):wall(fs[j],o,False)
    for j in [3,16]:
        f=fs[j]
        cap=H if j==3 else GAP
        f.slab(f.c,(cap+.957)*.5,f.length+.13,cap-.91,.262,MESH,.093,17)
        f.slab(f.c,.349,f.length+.181,1.836,.42,'a39487',.17,17)
        for r in range(4):f.slab(f.c,.063+r*.32,f.length+.283,.032,.077,SAND,.418,12)
        if j==16:
            for k in range(4):
                u=(k+.5)*2.41+1.442
                f.slab(u,7.619,1.331,11.892,.17,IVORY_STONE,.312,17)
                for r in range(3):panes(f,u-.668,u+.668,2.141+r*3.924,4.659+r*3.924,2,1,.436,16)
            f.slab(f.c,GAP+.016,f.length+.263,.169,1.113,WHITE,.31,12)
            for j0 in range(11):
                f.slab(.673+j0*1.165,GAP+.427,.056,.911,.088,IRON,.267,12)
            f.slab(f.c,GAP+.886,f.length,.051,.068,IRON,.266,12)
    for a0,b0 in zip(top.exterior.coords,list(top.exterior.coords)[1:]):
        from facades import Wall
        f=Wall(a0,b0,*o['pos'][::2])
        f.slab(f.length*.5,H+.13,f.length+.071,.26,.25,MESH,.0,17)
        f.slab(f.length*.5,H+.317,f.length+.116,.109,.312,WHITE,.0,12)
    for x,z,w,d in [(-281.158,-589.977,2.471,59.776),(-272.584,-619.058,17.644,2.092),
                     (-272.584,-606.533,17.644,1.759)]:
        box(*local(o,x,H-1.012,z),w,2.447,d,MESH,17)
        box(*local(o,x,H+.283,z),w+.126,.135,d+.113,TRIM,12)
    for z in [-595.77,-579.933]:
        box(*local(o,-281.17,8.887,z),2.11,16.827,2.056,MESH,17)
        solid(*local(o,-281.17,8.887,z),2.11,16.827,2.056)
        box(*local(o,-281.17,1.026,z),2.246,.565,2.182,STONE,12)
    # The western column on the return rises above the lower wing.
    box(*local(o,-281.214,15.138,-618.55),1.733,4.66,1.791,MESH,17)
    box(*local(o,-281.214,15.138,-606.561),1.233,4.66,1.277,MESH,17)
    box(*local(o,-282.257,3.697,-579.933),.111,4.816,.971,'b4946c',12)
    for k,glyph in enumerate('大学生活动中心'):
        sign(glyph,*local(o,-282.341,5.372-k*.567,-579.933),.441,'312d2a',pi/2)
    _forecourt(o)
    _cafe(o,fs)
    return o

IVORY_STONE='e4dbc9'
def detail(o):
    rec=layer(o,'大活 · 南侧五窄窗、九宽跨与北侧退台',5)
    fs=sides(o)
    for k in [0,1,2,4,15]:
        wall(fs[k],o,True)
        rec['walls'].append(k)
        rec['bays'].append(_runs(fs[k])[2])
    return rec
