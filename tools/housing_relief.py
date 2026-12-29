"""Local ground transitions and facade returns around dormitories 1–6.

All plan coordinates in this module use quarter.ORIGIN. A low step or a
door on a diagram does not establish that a particular entry is used today.
"""
from architecture import *
from shapely.affinity import rotate
from open_stairs import Landing
from quarters_detail import register,pipe,condenser
from quarter import KEY,project,shape
from east_wings import opening
import dormsites as six
import entries
ALUM='838d90';SILVER='b6b7b3';PLATE='d9d1bd';APRON='c9c0b1';BUFF='e8dac0'
GLAZE=['2c4955','284958','334853','3b5259','354d60','405766']
def blocks_six(o,f):
    if f.j==0:return [(.462,f.length-.577,5)]
    # Do not draw through the existing bowed stair and middle opening.
    x,_,z=f.pt(0.,0.,0.)
    a=(six.CX-o['pos'][0]-x)*f.dx+(six.CZ-o['pos'][2]-z)*f.dz
    return [(1.088,a-4.573,14),(a+4.589,f.length-1.282,13)]

def gallery(o,f,detail):
    """B13. The balcony edges turn the corner above the lower windows.
    Keep a narrow lip, separated panels, transoms and real partition depth.
    The rear wing uses a different window pattern. Both faces stop at the
    opening, even without the optional detail mesh.
    """
    h=o['cap_y']; low=o['base_y']; pitch=(h-low)/5
    total=0
    for a,b,n in blocks_six(o,f):
        if b<=a:continue
        total+=n
        step=(b-a)/n
        front=1.012 if f.j==10 else .758
        if not detail:
            # Upper spandrels project. Nothing extends into the passage.
            for y in (low+.141,h-.227):
                f.slab((a+b)/2,y,b-a+.191,.232,front+.374,TRIM,.464,17)
            for k in range(n+1):
                u=a+k*step
                heavy=k in (0,n) or k%4==0
                w=.344 if heavy else .141
                d=front+.135 if heavy else front-.047
                f.slab(u,.5*(low+h),w,h-low+.09,d,TRIM if heavy else WHITE,d*.48,17)
                if heavy:
                    f.slab(u,h-.297,w+.032,.366,d+.146,WHITE,d*.521,17)
                    f.slab(u,h+.291,w+.065,.83,.369,WHITE,front-.084,17)
            for r in range(5):
                y=low+pitch*r
                f.slab((a+b)*.5,y+.173,b-a,.169,front+.157,WHITE,front*.5,17)
                f.slab((a+b)*.5,y+.292,b-a,.087,.218,SILVER,front-.01,12)
                f.slab((a+b)*.5,y+.541,b-a,.577,.218,BUFF,front-.176,17)
                f.slab((a+b)*.5,y+.841,b-a,.091,.286,WHITE,front-.133,12)
            for k in range(n):
                u=a+(k+.5)*step
                for r in range(5):
                    y=low+r*pitch
                    # Glass is behind the front column, never flush with it.
                    wide=step-(.344 if k%4==0 else .213)
                    f.slab(u,y+1.81,wide+.087,2.697,.112,'45515c',.351,12)
                    f.pane(u,y+1.813,wide-.067,2.064,.429,GLAZE[(k+3*r+int(f.j))%len(GLAZE)],16)
                    f.slab(u,y+2.914,wide+.03,.218,.485,PLATE,.523,17)
                    f.panel(u,y+2.451,wide,.063,ALUM,.476,12)
                x0,_,z0=f.pt(u,0.,0.)
                floor=ground(x0+o['pos'][0],z0+o['pos'][2])-o['pos'][1]
                # Cover only the yard-side undercroft. The road-side short
                # rectangular windows still follow the original ground grid.
                f.slab(u,(floor+low)*.5-.439,step+.012,low-floor+.887,.394,'c4b69d',.211,17)
                H=min(2.255,low-floor-1.228)
                if H>1.04:opening(f,u,floor+.931+H*.5,step*.638,H,False,.634,3,16)
                else:register(f,u,low-.86,step*.531,.648,.49)
        else:
            for k in range(n):
                u=a+(k+.5)*step
                for r in range(5):
                    y=low+pitch*r
                    for side in (-1.,1.):
                        f.slab(u+side*step*.146,y+1.845,.047,2.119,.089,ALUM,.483,12)
                    # Distinguish solid mullions and the thin frame transom.
                    f.slab(u,y+2.451,step-.252,.051,.091,SILVER,.491,12)
                    f.recess(u,y+1.813,step-.324,2.073,.429,front-.187,'c3bbad')
                    if k%4==1 and r in (1,3):
                        f.slab(u-step*.341,y+1.854,.083,1.621,.077,WHITE,front-.209,12)
            for k in (1,n-2):
                pipe(f,a+k*step,low+.291,h-.144,front+.321,SILVER)
    return total

def service_stair(o,f):
    # Southwest return of the dining hall, separate from the covered upper
    # stairs. A short stepped rectangle is visible in the municipal sheet
    # immediately below u~896 and on the west return at v~866.
    a=Landing(o,f);w=f.length
    j=f.j
    line=.466 if j==9 else .636
    u=w*line
    width=8.235 if j==9 else 4.741
    # The west service entrance falls towards the road. Preserve the
    # existing 1.504 m landing, but let eleven 280 mm treads reach the
    # lower grade. The old three risers here were almost half a metre
    # each. The revised arrangement is inferred, not surveyed.
    run,outer,count=(1.434,3.425,3) if j==9 else (3.080,4.584,11)
    base=a.grade(u,outer)+.019
    deck=a.grade(u,.0)+.367
    if deck<base+.186:deck=base+.316
    if j==10:
        assert 0. < (deck-base)/count < .20, 'B08 west service riser'
    stair(o,*a.world(u,outer),width,run,deck-base,count,f.angle,APRON,outer-run+.024,base)
    if j==9:
        # A small service threshold, not a second public canteen sign.
        f.slab(u,deck+1.988,width-1.133,3.948,.193,'576876',.183,17)
        doors(f,u,deck+.018,4.892,3.177,6,.426)
        for s in (-1.,1.):
            f.slab(u+s*3.441,deck+1.774,.276,3.808,.391,WHITE,.247,17)
        f.slab(u,deck+3.48,width-.93,.186,1.624,WHITE,.779,17)
        f.slab(u,deck+3.581,width-.821,.111,1.828,'79776e',.825,12)
        solid(*f.pt(u,deck+1.48,.281),4.917,3.441,.572,f.angle)
    else:
        f.slab(u,deck+1.967,3.546,3.776,.214,'73828b',.259,17)
        f.slab(u,deck+1.437,3.28,2.789,.127,'8b9394',.443,12)
        for k in range(15):f.panel(u,deck+.158+k*.174,3.279,.037,'5b6870',.522,12)
        register(f,u,deck+3.182,3.208,.611,.415)
        solid(*f.pt(u,deck+1.739,.357),3.388,3.747,.312,f.angle)
    o.setdefault('auxiliary_pads',[]).append(dict(wall=j,anchor=a.world(u,0.),width=width,
         landing_y=o['pos'][1]+deck,route=[a.world(u,outer+.261),a.world(u,1.421)],
         evidence='2025 dorm repair general plan, function unconfirmed'))

def west_wing(o,f,detail):
    # Two distinct wall arrangements, with a service opening on the
    # western return instead of a continuous band of identical windows.
    u=f.length*(.466 if f.j==9 else .636)
    gap=3.903 if f.j==9 else 2.289
    if not detail:service_stair(o,f)
    count=0
    for a,b in [(.393,u-gap),(u+gap,f.length-.391)]:
        if b-a<.7:continue
        n=max(1,round((b-a)/1.473))
        x=(a+b)*.5
        opening(f,x,2.721,b-a,2.571,detail,.538,n,37,WHITE,True)
        if not detail:
            f.slab(x,1.231,b-a+.139,.25,.498,'e0ded5',.218,17)
        count+=n
    return count

def lower_lab(o):
    # Short projecting stair and a narrow return behind B39, visible
    # on the campus survey. Keep an air space between the two addresses.
    f=sides(o)[1];width=f.length
    for v in [1.307,width-1.218]:
        pipe(f,v,f.level+.411,8.772,.649)
    # The step on the eastern side is narrow; avoid the edge of the lane.
    u=width*.267
    a=Landing(o,f);g=a.grade(u,1.98)
    y=a.grade(u,.0)+.303
    if y>g+.081:
        stair(o,*a.world(u,1.98),4.31,.991,y-g,3,f.angle,APRON,1.014,g)
        f.slab(u,y+2.254,3.809,4.554,.641,'ddd9cc',.59,17)
        for k in range(10):f.panel(u,y+.326+k*.263,3.238,.223,'687582',.917,12)
        f.slab(u,y+3.403,4.021,.139,1.563,'a5a6a1',.962,12)
        solid(*f.pt(u,y+1.546,.611),3.71,3.75,.762,f.angle)

# The repair drawing is north-up; use the existing conversion for both
# planting and collision. Protect both ends of the stairs where they meet
# walking paths rather than cutting off the last step of the switchback.
def court(place,paint,ways):
    from north_sites import Site
    roads=unary_union([p.buffer(.5*w+.047)for w,p in ways if w>=6.])
    footprints=unary_union([B[k].buffer(.109)for k in KEY.values()])
    area=Site('residence_walks','学苑生活区 · 铺地、树池和停车架',*project(779,934),place,paint)
    area.rec['category']='housing'
    area.rec['basis']='repair plan 2025 and plate 27 for edge planting and parking typology'
    def patch(p,k):
        if isinstance(p,list):p=shape(p)
        paint(p.difference(roads).difference(footprints),k)
    def line(points,w,k=17):
        t=LineString([project(*p)for p in points])
        patch(t.buffer(w/2+.176,cap_style=2),9)
        patch(t.buffer(w/2,cap_style=2),k)
    # Hard edges around the two separate approaches. Open the central
    # court to the second building, but retain the planted break to No. 5.
    for p in [
        [(575.2,929.6),(623.,931.),(653.7,950.8),(744.4,934.8),
         (766.24,933.34),(772.,980.31),(743.21,1003.42),(618.71,1006.2),
         (600.02,992.4),(574.47,976.4)],
        [(741.62,978.07),(777.495,969.601),(890.521,969.121),(897.107,975.322),
         (898.835,1019.12),(910.483,1038.),(771.34,1040.22),(743.822,1023.193)],
        [(778.721,894.97),(849.61,895.421),(871.839,939.294),(892.178,941.137),
         (887.41,979.487),(784.522,982.003),(765.175,965.12),(765.111,924.676)],
        [(925.,942.22),(930.954,914.54),(941.744,891.812),(1051.414,886.047),
         (1055.424,928.322),(1031.646,942.48)]]:
        patch(p,15)
    # Keep the bicycle apron and a narrow parallel walkway distinct; the
    # final courses terminate at the road buffer, never across the asphalt.
    line([(589.,966.),(721.61,962.13),(752.8,958.47)],2.393,16)
    line([(758.076,990.284),(723.22,990.99),(609.2,995.24)],2.345)
    line([(679.,956.04),(681.05,1004.85)],6.868,11)
    line([(765.782,1024.),(804.114,1021.749),(919.6,1020.293)],2.333)
    # Offset the path and its border together to pass the west fire stair.
    line([(768.81,948.23),(772.98,998.26),(777.248,1029.93)],1.216)
    line([(798.318,878.4),(805.,911.543),(839.46,920.265),(855.287,923.931)],2.682)
    line([(832.441,1013.936),(833.588,1044.92)],6.439,11)
    # Real plan inset below the west block of the dining hall.
    patch([(860.4,850.531),(922.234,851.44),(923.178,911.2),(940.,911.33),
           (938.47,929.142),(878.,929.111),(859.4,914.69)],15)
    line([(894.907,896.843),(894.619,938.244)],6.225,11)
    line([(855.634,868.981),(880.13,868.144)],4.132)
    # Rectangular tree court and smaller boxed edges on the two access axes.
    def planted(u,v,du,dv,trees=(),inset=0):
        p=shape([(u,v),(u+du,v-.021*du),(u+du+.021*dv,v+dv-.021*du),(u+.021*dv,v+dv)])
        p=p.buffer(-.486).buffer(.486,quad_segs=5)
        if roads.intersects(p) or footprints.intersects(p):return
        patch(p.buffer(.213),9)
        patch(p,0)
        wire=p.buffer(-.34)
        if wire.area<=.1:return
        if inset:
            middle=wire.buffer(-inset)
            if middle.area>0.:patch(middle,0)
        border=wire.exterior
        length=border.length
        n=max(4,round(length/.736))
        for j in range(n):
            x,z=border.interpolate(j*length/n).coords[0]
            place('bush',x,z,.613+.041*cos(j*4.26),j*1.36)
        for x,z,a in trees:
            q=project(x,z)
            if p.buffer(-.414).contains(Point(q)):area.tree(*q,a,False)
    planted(773.,893.,36.,35.,[(780,901,.786),(788,919,.837),(799,903,.912)])
    planted(856.,842.,27.,11.)
    planted(800.,804.,15.,4.)
    planted(794.,971.,43.,5.)
    planted(789.,1015.,28.,4.1)
    planted(861.,1013.9,18.,4.342)
    planted(615.,964.77,33.,3.741)
    planted(708.75,955.91,21.116,3.683)
    planted(786.,934.97,17.,18.53,[],1.081)
    planted(830.,937.627,5.51,31.741)
    planted(884.29,919.71,7.,9.682)
    # A narrow row of bicycles faces No. 2, as in the alternate aerial.
    # Open the central flight and leave the approaching tactile line clear.
    for u,v,n in [(623.25,975.94,9),(700.75,973.669,8)]:
        x,z=project(u,v)
        x1,z1=project(u+2.,v-.049)
        yaw=atan2(z1-z,x1-x)
        area.bike_row(x,z,n,yaw-pi/2,electric=False)
        for i in range(n+1):
            a=(i-.5)*.903
            pp=[(x+a*cos(yaw)-r*sin(yaw),z+a*sin(yaw)+r*cos(yaw))for r in (-1.087,1.087)]
            area.outline(LineString(pp),.056,'d6d0be')
    for u,v,size in [(708.7,988.14,.971),(729.44,986.14,.756),(640.14,988.8,.862),(614.,987.84,.798),
                     (799.4,948.33,.853),(897.9,877.2,.904),(878.7,950.7,.933),(982.14,772.6,.75)]:
        x,z=project(u,v)
        if min(roads.distance(Point(x,z)),footprints.distance(Point(x,z)))<1.383:continue
        area.tree(x,z,size,True)
    # Public circulation comes in from two sides. The outlines in the
    # crossing check refer to compatible quiet approaches, not a new road.
    area.rec['court_walks']=[]
    for a,b in [((681.,969.),(681.,999.04)),((772.98,998.26),(768.81,948.23)),
                ((834.16,1039.98),(833.608,1027.21))]:
        area.rec['court_walks'].append([project(*a).tolist(),project(*b).tolist()])
    area.report()

def prune(instances):
    from quarter import back
    for key in ('bush','tree','goldleaf','pine','willow','blossom','lamp','bench'):
        if key not in instances:continue
        def keep(x,z):
            if not -340<x< -120 or not -309<z< -70:return True
            u,v=back(x,z)
            return not ((671.267<u<690.561 and 949.776<v<1010.581)
                     or (766.41<u<782.691 and 942.582<v<1009.689)
                     or (821.86<u<844.634 and 1009.632<v<1043.01)
                     or (884.04<u<909.494 and 892.319<v<911.062)
                     or (861.47<u<879.234 and 856.672<v<876.2))
        instances[key]=[p for p in instances[key] if keep(p[0],p[2])]
