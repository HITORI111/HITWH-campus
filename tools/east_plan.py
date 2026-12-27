"""One coordinate frame for the two sides of the courtyard east of A.

The road, high bar and low bar are mapped. The one-level link is visible
from the courtyard in album plate 17 and as a narrow roof on the 1 s
flight frame. Its position and the court grade remain provisional.
"""
from geo import B,names
from shapely.geometry import Polygon
from shapely.geometry.polygon import orient
import numpy as np
HIGH=287735950
LOW=287735548
A=174337032
LONG=287735661
# Local non-OSM ID. It is appended after all legacy addresses, so that
# B01..B84 from the manual archive never shift on an incremental rebuild.
CORNER=85001
C=252143266
E=252143256
F=252143267
BLUE=252143242
TANK=1226934976
MOTOR=1226934977
# Two oblique flights give a northern edge around z=80..82, not 75.
# Both flights and aerial 03 retain the cut at the southwest corner.
BLUE_SHAPE=orient(Polygon([(202.022,80.474),(251.684,80.954),(251.298,111.076),
                          (212.577,110.618),(212.621,104.018),(201.719,103.894)]),1)
# Keep an independent stair pitch and projection on each row. The peer
# plan is only used to check the ordering and where the yard opens.
def classroom_outline(i,offset,span,bump_n,bump_s):
    p=list(orient(B[i],1).exterior.coords)
    a,b,c,d=[np.asarray(a)for a in p[:4]]
    la=np.linalg.norm(b-a)
    vx=(b-a)/la
    vz=np.array([-vx[1],vx[0]])
    v=offset/la;w=(offset+span)/la
    p0=a+(b-a)*v;p1=a+(b-a)*w
    q0=d+(c-d)*v;q1=d+(c-d)*w
    return orient(Polygon([a,p0,p0-bump_n*vz,p1-bump_n*vz,p1,b,c,q1,q1+bump_s*vz,
                           q0+bump_s*vz,q0,d]),1)
C_PLAN=classroom_outline(C,9.437,10.461,.703,1.874)
E_PLAN=classroom_outline(E,9.813,10.146,1.837,.929)
A_GROUND=list(orient(B[A].simplify(.35),1).exterior.coords)[:-1]
A_HIGH=Polygon([A_GROUND[0],A_GROUND[1],(115.432,-38.808),*A_GROUND[7:9],(74.01,-32.361)])
ROW=list(orient(B[LONG].simplify(.35),1).exterior.coords)[:-1]
# The end of the short eastern arm at the back of the long classroom row.
# Two camera directions resolve the projecting stair separately from the
# long horizontal window band; see the private comparison sheet.
ROW_SHAPE=orient(Polygon([ROW[0],(187.568,36.033),(187.42,28.416),
              (193.357,28.348),(193.48,35.956),ROW[1],ROW[2],
              (165.027,48.468),(165.05,50.503),(158.449,50.573),
              (158.392,48.533),ROW[3]]),1)
COURT_RETURN=orient(Polygon([(217.668,19.998),(225.212,19.89),
    (225.463,39.717),(238.335,39.529),(238.246,33.874),(246.463,33.77),
    (246.658,48.139),(218.079,48.562)]),1)
TOP=orient(B[HIGH].simplify(.35),1)
SOUTH=orient(B[LOW].simplify(.35),1)
LIP=4.763
def apply():
    # Retain the recessed southeastern lobby on A. Two low service roofs
    # are visible on the west in the first second of the flight. Only the
    # principal high rectangle has two independently visible long faces.
    # The 25.13 s southern approach shows the service roof turns across
    # the first three bays. It stops at the mapped stair, not in its run.
    B[A]=Polygon([*A_GROUND[:9],(86.797,-32.098),(86.677,-27.618),
                  (63.087,-28.078),(63.221,-39.286),
                  (60.459,-39.342),(60.767,-47.134),(74.096,-46.917)])
    B[LONG]=ROW_SHAPE
    B[C]=C_PLAN
    B[E]=E_PLAN
    B[BLUE]=BLUE_SHAPE
    if not names[BLUE]:names[BLUE]='C 楼东侧 · 蓝顶车间'
    B[CORNER]=COURT_RETURN
    names[CORNER]='槐云路东端 · 折角楼'
    assert all(B[i].is_valid for i in (A,LONG,CORNER))
    # Keep the inner faces at the measured offsets. End only the eastern
    # part of the new arm at the low wing; its gap is a construction joint.
    a,b,c,d=list(TOP.exterior.coords)[:4]
    k,l=list(SOUTH.exterior.coords)[:2]
    def between(x,p,q):
        return (x,p[1]+(x-p[0])*(q[1]-p[1])/(q[0]-p[0]))
    def inner(x):
        u,v=between(x,k,l)
        return (u,v-.081)
    end=inner(189.019)
    west=inner(184.754)
    elbow=between(185.105,c,d)
    B[HIGH]=orient(Polygon([a,b,c,end,west,elbow,d]),1)
    assert B[HIGH].is_valid and B[HIGH].distance(SOUTH)>.07
    # A site description stays useful even if the inferred academic name
    # later changes. Do not overwrite upstream names or add a guessed plaque.
    for i,label in [(HIGH,'主楼东院 · 北侧高楼'),(LOW,'主楼东院 · 南侧矮楼'),(LONG,'槐云路东段长楼')]:
        if not names[i]:names[i]=label

def grades(h,x,z):
    # The raw DEM climbs through the two wings by over 3 m, sufficient to
    # bury a whole sill. Bench the apron. Keep the road crown unmodified,
    # grade up from that curb over the first 17 m and fade into the bank
    # behind the building. The northern path follows the foot of the bank.
    sl=np.s_[1100-88:1100-6,800+137:800+253]
    u=x[:,sl[1]]
    v=z[sl[0],:]
    def smooth(t):
        t=np.clip(t,0,1)
        return t*t*(3.-2.*t)
    mask=smooth((u-137.89)/8.76)*smooth((251.77-u)/19.86)
    mask=mask*smooth((v+86.66)/16.8)*smooth((-7.51-v)/12.87)
    surface=12.15+.0084*(u-161.15)-.0064*(v+43.)
    surface+=.294*smooth((-v-60.6)/8.2)
    surface-=.683*smooth((154.5-u)/13.19)
    surface+=.211*smooth((u-183.)/13.87)
    h[sl]+=mask*(surface-h[sl])
    # Former industry yard. Avoid projecting the broad DEM gradient
    # through parked cars and the glazed return on the west end.
    sl=np.s_[1100-1:1100+63,800+132:800+257]
    u=x[:,sl[1]];v=z[sl[0],:]
    mask=smooth((u-133.27)/13.8)*smooth((256.2-u)/9.73)
    mask=mask*smooth((v+.24)/11.4)*smooth((62.41-v)/12.6)
    bench=10.966+.0098*(u-171.)-.0094*(v-39.)
    h[sl]+=mask*(bench-h[sl])
