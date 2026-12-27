"""Activity centre court, planting and the circular café within its recessed front."""
from buildkit import *
from shapely.geometry import box as rect

def _retaining(place,paint):
    """Two retaining walls, planted middle strip and blue picket at the
    outer corner. The curved lower return is visible in 232.4 s. Follow
    the same one-metre samples and taper at both ends before the roads.
    """
    import activity_grade as site
    rec=node('activity-retaining','大活与球馆 · 叠级挡墙',-206,-586,'landmark')
    x0,y0,z0=rec['pos']
    def pt(x,y,z):return x-x0,y-y0,z-z0
    def q(k,z,dx=0.,dy=0.):
        x=site.edges(z)[k]
        return pt(x+dx,ground(x+1.673,z)+dy,z)
    northern=-629.
    southern=-545.
    steps=np.arange(northern,southern+1.)
    def bank(u,v,l,r):
        return Polygon([(float(site.edges(z)[u])+l,z) for z in steps]+
                       [(float(site.edges(z)[v])+r,z) for z in steps[::-1]])
    paint(bank(0,1,-.38,1.524),9)
    paint(bank(0,1,1.247,-.494),0)
    counts=[]
    for k in (0,1):
        count=0
        for j,(a,b) in enumerate(zip(steps,steps[1:])):
            xa,xb=site.edges(a)[k],site.edges(b)[k]
            def p(z,offset,h):return q(k,z,offset,h)
            def base(z):
                x=site.edges(z)[k]
                return pt(x-.348,ground(x-.814,z)-.46,z)
            ta,tb=p(a,-.348,.019),p(b,-.348,.019)
            quad(base(a),base(b),tb,ta,'b4b1aa',12)
            quad(ta,tb,p(b,1.362,.019),p(a,1.362,.019),'aba99f',12)
            a0,a1=p(a,-.442,.112),p(a,.054,.112)
            b0,b1=p(b,-.442,.112),p(b,.054,.112)
            quad(a0,b0,b1,a1,'d4cdc0',12)
            quad(a0,p(a,-.442,-.073),p(b,-.442,-.073),b0,'c5beae',12)
            if j==0 or j==len(steps)-2:
                t=a if j==0 else b
                cap=(base(t),p(t,-.348,.019),p(t,1.362,.019),p(t,1.362,-.954))
                quad(*(cap if j==0 else cap[::-1]),'aba89c',12)
            # Close the return behind the interpolated terrain.
            quad(p(a,1.362,.019),p(b,1.362,.019),p(b,1.362,-.571),
                 p(a,1.362,-.571),'9a9c97',12)
            # Stone joints follow the cap, including the sloping end.
            da,db=ta[1]-base(a)[1],tb[1]-base(b)[1]
            for r in range(int((min(da,db)-.274)/.374)):
                t=-.144-r*.374
                quad(p(a,-.352,t),p(b,-.352,t),p(b,-.352,t+.019),p(a,-.352,t+.019),'8f8d82',12)
                start=a+(.521 if r%2 else .069)
                def block(d,t0):
                    x=xa+(xb-xa)*(d-a)
                    y=ta[1]+(tb[1]-ta[1])*(d-a)
                    return x-.353-x0,y+t0,d-z0
                quad(block(start,t),block(start+.014,t),block(start+.014,t+.353),block(start,t+.353),'918e85',12)
            x=(xa+xb)*.5
            z=(a+b)*.5
            d=max(da,db)
            if d>.678:
                solid(x+.476-x0,max(ta[1],tb[1])-.5*d,z-z0,1.771+abs(xb-xa),d+.117,1.023)
                count+=1
            if not k and d>.84:
                loc=x+.523*(site.edges(z)[1]-x)+.422
                place('bush',loc,z,.693+.206*abs(sin(j*1.214)),j*.42)
        counts.append(count)
    rec['terraces']=counts
    # Blue posts line the upper edge in both 27 and 232.4 s. Retain
    # the complete lower rail even where the approach has a crossfall.
    zs=-562.098
    profile=[(-192.713+i*1.421,zs) for i in range(16)]
    for i,(x,z) in enumerate(profile):
        y=ground(x,z)
        box(*pt(x,y+.714,z),.115,1.532,.139,'477898',12)
        box(*pt(x,y+1.483,z),.143,.068,.164,'7dabbc',12)
        if i==0:continue
        a,b=profile[i-1]
        h=ground(a,b)
        for v in (.204,.393,1.421):
            beam(pt(a,h+v,b),pt(x,y+v,z),.032,'537c96',5)
        solid((a+x)*.5-x0,(y+h)*.5-y0+.713,z-z0,x-a+.126,1.486+abs(h-y),.123)
    rec['rail_count']=len(profile)-1


def build(place,paint,path):
    # Transverse granite bands aligned to the frontage, not a lawn inside the frame.
    paint(rect(-307,-622,-218.5,-559),11)
    paint(rect(-294,-604,-250,-576),15)
    for x in range(-304,-252,6):
        paint(rect(x,-619,x+.44,-562),9)
    for z in [-609,-603,-597,-591,-585,-579,-573]:
        paint(rect(-306,z,-249,z+.38),9)
    paint(rect(-290,-599,-259,-580),11)
    for z in [-599,-580,-576,-603]:path([(-295,z),(-250,z)],.52,3)
    # Keep the open arcade frame flush and mark both front doorways.
    # Walk through the roof-frame posts without hitting invisible walls.
    node('activity_yard','大学生活动中心 · 石砖广场',-280,-590,'landmark')
    Y=ground(-280,-590)
    for z in [-614,-566]:
        for x in [-302,-294]:
            y=ground(x,z)-Y
            paint(rect(x-2,z-4,x+2,z+4),0)
            box(x+280,y+.12,z+590,4.3,.58,8.5,'a39889')
            box(x+280,y+.42,z+590,4.44,.131,8.64,'d9d0bc')
            box(x+280,y+.51,z+590,3.81,.055,7.96,'62533f')
            solid(x+280,y+.2,z+590,4.42,.65,8.66)
            place('tree',x,z,1.09,.2)
            for j in range(-3,4):
                for off in [-1.14,1.14]:place('bush',x+off,z+j,.81,j*.86)
        for x in [-299,-287]:
            place('plaza_light',x,z+(-6 if z>-590 else 6),.925,0)
    # The 232.4 s view distinguishes the two paved colours on the
    # south return. Keep the service apron separate from the through lane
    # with a rounded, planted shoulder instead of a dead strip of grass.
    paint(rect(-286.,-624.,-210.79,-551.969),11)
    paint(rect(-282.09,-561.3,-211.,-549.595),11)
    paint(rect(-279.8,-560.1,-218.5,-558.451),0)
    for i in range(61):place('bush',-279.339+i,-559.175,.76,i*.416)
    for s in (-1.,1.):
        z=-588.994+23.881*s
        paint(rect(-285.917,z-4.021,-282.202,z+3.774),0)
        for j in range(7):place('bush',-284.274,z-3.153+j*1.033,.727,j*.713)
        if s>0:
            for j in range(5):place('bush',-283.929+j,-559.532,.754,j*.451)
    turn=LineString([(-255.187,-552.78),(-255.179,-544.42),(-254.031,-538.112),
                     (-251.268,-533.804)]).buffer(2.62)
    paint(turn.difference(roads[110496027].buffer(3.602)),17)
    path([(-255.187,-551.346),(-252.771,-552.81),(-219.331,-552.672)],4.794,17)
    for u in (-254.479,-252.157):
        cyl(u+280,ground(u,-548.2)-Y+.012,41.8,.31,.023,'5e615e',12,kind=12)
    # The sports hall entrance at the upper level is reached from the
    # street up the reddish apron in aerial 27 and 232.4 s. The western
    # planted verge is split at the small flight under the slotted face.
    paint(rect(-207.417,-624.37,-193.4,-572.67),11)
    paint(rect(-203.31,-579.816,-121.,-564.746),11)
    paint(rect(-202.39,-570.641,-163.287,-562.092),11)
    for u,v in [(-199.683,-191.061),(-181.39,-159.781)]:
        island=rect(u,-574.473,v,-569.928).buffer(.684)
        paint(island.buffer(.238),9)
        paint(island,0)
        for x in np.arange(u+.33,v,.996):
            place('bush',x,-573.166,.782,x)
        for x in (u+.343,v-.584):
            for z in np.arange(-572.09,-569.425,.897):place('bush',x,z,.844,-z)
    paint(rect(-189.949,-576.21,-182.452,-570.83),15)
    for x in [-191.568,-178.511,-172.73,-166.784]:
        place('tree',x,-571.728,.529,.653*x)
    paint(Polygon([(-158.594,-576.83),(-143.613,-576.83),
                   (-141.856,-555.517),(-158.692,-551.29)]),12)
    paint(rect(-141.7,-575.522,-122.263,-566.),0)
    for j in range(14):place('bush',-141.061+1.372*j,-573.182,.791,j)
    # A line of low crowns sits on the crest beside the blue railing.
    for j in range(4):place('tree',-199.36,-573.611+j*4.035,.624,j*.789)
    _retaining(place,paint)
    import foodfront
    foodfront.build(place,paint)
