"""Outdoor courts. Surface marks are baked; fence openings remain traversable.

The east strip follows the 2026 video rather than the old sport tags. World x,z
are used for GIS paint. Every prop belongs to a removable local group in metres.
"""
from math import atan2, ceil, cos, hypot, pi, sin, tau

from shapely.geometry import Point, Polygon, box as rect
from buildkit import node, ground, box, beam, quad, solid
from geo import pts

GREEN, BLUE, WHITE, APRON = 7, 10, 6, 3
IRON, WIRE, TAPE = "18564a", "42665b", "f2efdc"


class Surface:
    def __init__(self, ident, name, origin):
        self.x, self.z = origin
        self.y = ground(*origin)
        node(ident, name, *origin, 'landmark')

    def relative(self, x,z):
        return x-self.x,ground(x,z)-self.y,z-self.z

    def net(self,x,z,volleyball):
        r=5.0 if volleyball else 6.28
        low,high=(1.38,2.37) if volleyball else (.075,1.03)
        xa,ya,za=self.relative(x-r,z)
        xb,yb,zb=self.relative(x+r,z)
        for a,b in [(xa,ya),(xb,yb)]:
            box(a,b+high/2-.07,za,.092,high+.32,.092,IRON)
            box(a,b+.12,za,.30,.29,.40,"338169")
        # Low centre sag and white cloth on the top cord.
        def p(t,h):
            sag=0 if volleyball else .10*(1-(t/r)**2)
            return xa+r+t,ya+(yb-ya)*(t+r)/(2*r)+h-sag*(h-low)/(high-low),za
        for j in range(9):
            y=low+(high-low)*j/8
            for i in range(4):
                q,r1=(i*.5-1)*r,(i*.5-.5)*r
                h=.057 if j==8 else .014
                quad(p(q,y),p(q,y+h),p(r1,y+h),p(r1,y),TAPE if j==8 else "294841")
        m=round(r*11)
        for i in range(1,m):
            q=2*r*i/m-r
            quad(p(q,low),p(q,high),p(q+.012,high),p(q+.012,low),"264238")
        solid((xa+xb)/2,(ya+yb+high)/2,za,2*r+.09,high,.10)

    def hoop(self,x,z,side):
        # On the west side only. Model dimensions are estimates.
        a,b,c=self.relative(x,z+side*.74)
        board=c-side*1.87
        box(a,b+1.25,c,.17,2.86,.18,IRON)
        box(a,b+.21,c,.38,.62,.54,"0d8966")
        beam((a,b+2.54,c),(a,b+3.19,board),.095,IRON,6)
        beam((a,b+1.75,c),(a,b+2.78,c-side*.7),.053,IRON,5)
        box(a,b+3.42,board,1.81,1.06,.088,TAPE)
        for k in (-1,1):
            box(a+.31*k,b+3.28,board-.051*side,.057,.45,.03,"c04b38")
            box(a,b+3.28+.20*k,board-.051*side,.63,.052,.03,"c04b38")
        rim=board-.33*side
        box(a,b+3.05,board-.104*side,.12,.05,.20,"d65329")
        for j in range(12):
            def ring(i,r):
                return a+r*cos(i*tau/12),rim+r*sin(i*tau/12)
            px,pz=ring(j,.231)
            qx,qz=ring(j+1,.231)
            vx,vz=ring(j,.135)
            beam((px,b+3.05,pz),(qx,b+3.05,qz),.021,"e65a29",4)
            quad((px,b+3.04,pz),(px+.012,b+3.04,pz),
                 (vx+.012,b+2.68,vz),(vx,b+2.68,vz),TAPE)
        solid(a,b+1.25,c,.28,2.94,.26)


def build(place,paint,path):
    # Aerial 03, 09 and video 00:08/00:12 resolve the east strip's internal
    # layout more clearly than the 10 m satellite pixels or old map labels.
    east=Surface("eastcourts","湖西路球场",(-157,165))
    import courtgrid
    courtgrid.paint_grounds(paint)
    def stripe(points):
        path(points,.265,WHITE)
    def base(x,z,w,h,col=BLUE):
        p=rect(x-w/2,z-h/2,x+w/2,z+h/2)
        paint(p,col)
        paint(p.boundary.buffer(.139),WHITE)
    def tennis(group,x,z):
        paint(rect(x-5.48,z-11.89,x+5.48,z+11.89),BLUE)
        group.net(x,z,False)
    def volleyball(x,z):
        base(x,z,8.95,17.92)
        for dz in [-3,0,3]:
            stripe([(x-4.47,z+dz),(x+4.47,z+dz)])
        east.net(x,z,True)
    # One small hard court visible by the pale apron, adjacent to the net court.
    base(-149.6,103.35,25.9,15.25,GREEN)
    paint(Point(-149.6,103.35).buffer(1.95),BLUE)
    stripe([(-149.6,95.725),(-149.6,110.975)])
    volleyball(-171.5,103.35)
    for x in (-172.8,-162,-151.2,-140.4):
        volleyball(x,124.4)
    for x,z in courtgrid.E_COURTS:tennis(east,x,z)
    # Basketball court paint and goals on OSM 142940646.
    west=Surface("westcourts","西侧球场",(-386,213))
    for x in (-417,-396.6,-376.2,-355.8):
        for z in (179.4,209.2):
            base(x,z,15,26.8)
            stripe([(x-7.5,z),(x+7.5,z)])
            paint(Point(x,z).buffer(1.80).boundary.buffer(.14),WHITE)
            for side in (-1,1):
                basez=z+side*13.4
                paint(rect(x-2.45,z+side*7.6,x+2.45,basez).boundary.buffer(.14),WHITE)
                paint(Point(x,z+side*7.6).buffer(1.8).boundary.buffer(.14),WHITE)
                stripe([(x+6.75*cos(j*pi/30),basez-side*(1.47+6.75*sin(j*pi/30))) for j in range(31)])
                west.hoop(x,basez,side)
    for x,z in courtgrid.W_COURTS:tennis(west,x,z)
    for side,centres in [('east',courtgrid.E_COURTS),('west',courtgrid.W_COURTS)]:
        courtgrid.frame(side)
        courtgrid.white_lines(side,centres)
    # OSM 657768309 is a small auxiliary pitch, skewed relative to the grid.
    # Keep its recorded outline and leave uncertain equipment out of the scene.
    p=Polygon(pts(657768309))
    paint(p,GREEN)
    paint(p.buffer(-2).boundary.buffer(.14),WHITE)
    mx,mz=p.centroid.coords[0]
    stripe([(mx-3.0,mz-18.7),(mx+3.0,mz+18.7)])
    paint(Point(mx,mz).buffer(5.4).boundary.buffer(.14),WHITE)
