"""B19, N building. Derived from 04, 32 and the 151–157 s and
233–237 s winter / summer orbits, relative map metres. The low round room,
long projection and large service terrace differ from ordinary classroom bays.
"""
from architecture import *
ROOF=16.6
HALL=10.93

def volume(o,p,base):
    o.update(name='宁学楼 · N 楼',levels=4,roofline=ROOF,fidelity='N / court and lower round annex',
         source='04 32 / 358853967 @ 156, 233.9, 236.9',
         circular_height=HALL,lecture_centre=[-386.48,-653.91],
         stepped_facade=True)
    shell(o,p,base,HALL,WHITE,'b8b1a5',True)
    raised=p.intersection(rect(-489.,-630.,-310.,-545.))
    for panel in parts(raised):shell(o,panel,HALL,ROOF,WHITE,'b8aba1')

def south(o,f):
    """Long south wall. Index along the edge increases towards the sea.
    Aerial 04 has a tall colonnade near the west end. The first cantilever
    facing the garden and the deeper loggia behind it are visible at 236.9.
    """
    L=f.length
    for j in range(4):
        low,high=.717+j*4.096,3.22+j*4.096
        for lo,hi,count in [(1.177,36.75,19),(42.03,81.11,22),(101.5,L-1.243,7)]:
            if j==0 and lo<2:continue
            if lo<2 and j in (1,2):
                panes(f,lo,7.97,low,high,5,1,.089)
                panes(f,30.51,hi,low,high,4,1,.089)
                continue
            panes(f,lo,hi,low,high,count,1,.155)
            f.slab((hi+lo)/2,low-.131,hi-lo+.171,.242,.706,WHITE,.357,17)
            f.slab((hi+lo)/2,high+.078,hi-lo+.149,.179,.354,TRIM,.164,12)
        panes(f,36.94,41.69,low,high,3,1,.094)
        f.slab(39.32,low-.184,5.328,.349,1.992,WHITE,1.01,12)
        if j:
            f.slab(39.32,low+.257,5.328,.763,.192,WHITE,1.957,17)
            f.slab(39.32,low+.663,5.377,.042,.33,METAL,1.963,12)
    # The suspended reading-room box is not solid down to the garden.
    a,b=1.034,26.873
    width=b-a
    centre=(a+b)/2
    f.slab(centre,5.793,width,3.326,3.878,'485761',1.93,17)
    for y,hh,skin in [(4.333,.949,WHITE),(7.723,1.176,IVORY),(8.328,.139,TRIM)]:
        f.slab(centre,y,width+.453,hh,4.966,skin,2.36,17)
    for u in [a,b]:
        f.slab(u,6.027,.449,4.662,4.89,WHITE,2.41,17)
    panes(f,a+.231,b-.231,4.803,7.146,13,2,3.934)
    for i in range(12):
        x=a+.77+i*2.196
        f.slab(x,8.868,.048,1.268,.058,METAL,4.711,12)
    for y in [8.534,9.44]:
        f.slab(centre,y,width+.09,.07,.086,METAL,4.71,12)
    for lo,hi in [(1.287,6.893),(7.314,13.087),(13.593,21.879),(22.373,26.516)]:
        panes(f,lo,hi,8.789,11.545,5,1,.104)
    for x in (.99,7.106,13.36,22.114,26.769):
        f.slab(x,9.951,.438,3.917,2.318,WHITE,1.089,17)
    # On the garden wall the terrace sits inside the top strip of
    # windows. The bottom of the projecting box is open to the beds.
    f.slab(18.632,12.66,36.049,1.563,2.731,WHITE,1.297,17)
    f.slab(18.632,16.364,36.049,1.687,2.75,WHITE,1.306,17)
    panes(f,1.216,36.55,13.293,15.614,21,1,2.003)
    f.slab(1.092,14.313,.814,4.66,2.843,WHITE,1.357,17)
    for x in (15.26,17.14,32.37,36.288):
        f.slab(x,14.411,.402,3.513,2.699,WHITE,1.33,17)
    f.slab(15.846,1.803,30.971,4.062,.305,'2a383f',.088,17)
    panes(f,.594,30.536,.178,3.552,16,2,.255,16)
    for x in (6.032,23.612):
        f.slab(x,1.323,.489,5.413,.506,'626468',1.816,17)
    for x in (.427,31.62):
        f.slab(x,10.295,.917,13.196,1.451,WHITE,.497,17)
    for j in range(3):
        y=3.642+j*4.071
        f.slab(61.474,y,39.289,1.201,1.951,WHITE,.907,17)
        for x in ((50.,63.357,68.332) if j==1 else (47.083,60.389,73.124)):
            f.slab(x,y-1.565,1.082,3.818,1.734,WHITE,.817,17)
    for x in (41.827,81.19):
        f.slab(x,8.436,.547,15.67,2.016,WHITE,.921,17)
    # The western high hall and its six deep ribs, not four ribbons.
    f.slab(91.193,7.934,19.983,16.555,.625,'263844',.261,17)
    panes(f,81.69,100.718,.07,15.876,18,8,.661)
    for j in range(7):
        u=81.601+j*3.194
        a,_,b=f.pt(u,0,.949)
        ground0=ground(a+o['pos'][0],b+o['pos'][2])-o['pos'][1]
        top=16.452;foot=ground0-.237
        jamb(o,f,u,(top+foot)*.5,.695,top-foot,2.41,.919,WHITE)
        f.slab(u,ground0+.174,.888,1.137,2.502,'888882',1.,12)
    f.slab(91.189,4.256,20.429,.393,2.416,STONE,1.327,17)
    f.slab(91.189,14.574,20.429,.601,2.239,WHITE,1.24,17)
    # At the west end the terrain is almost one storey lower. The
    # glazing and access are grounded there, not at the east portal datum.
    y0=ground(-431.204,-556.984)-o['pos'][1]
    panes(f,81.71,100.614,y0-.521,.311,18,2,.798,16)
    for x in (89.594,92.787):
        doors(f,x,y0+.162,2.416,3.076,2,.967)
    f.slab(91.189,y0+3.583,18.926,.387,2.969,'406a75',1.467,12)

def annex(o):
    x,y,z=o['pos'];cx,cz=o['lecture_centre']
    a,b=cx-x,cz-z
    def polar(t,r,h):return (a+r*sin(t),h,b+r*cos(t))
    # Sweep a flaring lower white drum around the surveyed outline; a
    # separate inner parapet surrounds a lower, recessed deck.
    for j in range(84):
        t=j*tau/84.;u=t+tau/84.
        for r1,h1,r2,h2,color in [(11.949,-2.728,12.266,3.581,'e9e8e0'),
               (12.266,3.581,12.376,4.441,WHITE),(12.376,4.441,12.973,10.712,IVORY),
               (12.973,10.712,13.191,11.079,'b4bec0')]:
            quad(polar(t,r1,h1),polar(u,r1,h1),polar(u,r2,h2),polar(t,r2,h2),color,17)
        # Narrow groups of three or four above the broad ground-floor lights.
        if cos(t)<.284:
            if j%4!=0:
                t0,t1=t+.013,u-.012
                quad(polar(t0,12.568,4.417),polar(t1,12.568,4.417),
                     polar(t1,13.013,9.654),polar(t0,13.013,9.654),'31485e',37)
            if j%4==2:
                t0,t1=t-.04,t+.131
                quad(polar(t0,12.317,.311),polar(t1,12.317,.311),
                     polar(t1,12.487,2.832),polar(t0,12.487,2.832),'3b4954',16)
        beam(polar(t,13.122,11.127),polar(u,13.122,11.127),.069,IRON,4)
    # Two small glazed stair bays, most legible in the 156 s winter orbit.
    for t in (1.702,4.449):
        dx,_,dz=polar(t,12.3,0.)
        cyl(dx,3.84,dz,1.772,10.9,'3b5660',16,kind=37)
        cyl(dx,9.384,dz,1.913,.26,'a2acaf',16,kind=12)
        for k in range(10):
            ang=k*tau/10
            cyl(dx+1.78*sin(ang),4.361,dz+1.78*cos(ang),.047,9.876,METAL,5)
        solid(dx,3.47,dz,3.002,11.,3.112)
    for r,h,height,tone in [(13.198,11.056,.541,'adb4b1'),(13.757,11.439,.316,'75a2ac'),
                            (13.368,11.668,.117,TRIM),(11.935,11.747,.084,METAL),
                            (11.54,11.832,.113,'d1cabe')]:
        cyl(a,h,b,r,height,tone,84,kind=12)
    for j in range(84):
        t=j*pi/42.
        beam(polar(t,11.811,12.329),polar(t+pi/42.,11.811,12.329),.076,'2d494f',5)
        beam(polar(t,11.811,11.745),polar(t,11.811,12.329),.046,'515e5f',4)
    # Glazed stair returns mark the junction with the lower north wing.
    for x0,z0,rx,rz in [(-419.,-665.1,5.89,8.74),(-406.91,-638.77,6.418,6.144)]:
        box(*local(o,x0,5.184,z0),rx,13.35,rz,IRON,37)
        for row in range(4):
            box(*local(o,x0,row*3.472+1.192,z0),rx+.17,.194,rz+.17,METAL,12)
        box(*local(o,x0,12.01,z0),rx+.465,.304,rz+.245,WHITE,12)

def roof(o):
    # Shoulder bands, expansion joints, raised service boxes and short
    # railings are aligned to the broad strips actually visible from above.
    for x,z,dx,dz in [(-352.33,-570.24,6.61,11.73),(-358.32,-613.18,6.556,12.987),
                      (-403.22,-565.47,7.993,10.112),(-429.64,-609.52,4.377,6.247)]:
        box(*local(o,x,17.843,z),dx,2.657,dz,WHITE,17)
        box(*local(o,x,19.224,z),dx+.164,.123,dz+.165,'a7a8a1',12)
        for k in [-1.,1.]:
            box(*local(o,x,18.128,z+k*(dz*.5+.021)),dx*.527,1.585,.063,'39444c',12)
        for k in [0.,.81]:
            cyl(*local(o,x+.19*dx,20.175,z+k),.054,2.48,IRON,6)
    for z,x1,x2,width in [(-568.44,-454.,-341.,19.6),(-615.26,-442.,-334.,19.2)]:
        for j in range(11):
            v=z+(j/10.-.5)*width
            box(*local(o,(x1+x2)*.5,16.611,v),x2-x1,.027,.049,'907f6e',12)
        for x in np.arange(x1+4,x2,10.22):
            box(*local(o,x,16.617,z),.064,.029,width,'968576',12)
        for x in (-421.334,-376.074):
            box(*local(o,x,16.717,z),.33,.215,width+.484,STONE,12)
    # A leaning access bridge between the arms in the overhead. It
    # spans the inner roof well, leaving free passage under the link.
    box(*local(o,-399.24,16.742,-592.36),5.748,.359,26.712,'aea295',12)
    for x in (-402.08,-396.42):
        box(*local(o,x,17.021,-592.36),.131,.552,26.718,WHITE,12)

IVORY='e3e2dc'

def portico(o):
    """233.9 s shows a set-back glazed screen at the far edge of the
    covered part and the stepped tray beyond. Keep a central ground
    opening for traversal; its exact width / doors are provisional.
    """
    x=-349.812
    low,high=-605.,-580.
    o['glazed_return']=dict(x=x,opening=5.18,head=3.432)
    def face(z1,z2,y0,y1,n,m):
        width=z2-z1;h=y1-y0
        box(*local(o,x,(y0+y1)/2,(z1+z2)/2),.25,h,width,'23303a',12)
        solid(*local(o,x,(y0+y1)/2,(z1+z2)/2),.291,h,width)
        for back in (False,True):
            f=Skin(o,0,[(x,z1),(x,z2)][::(1 if not back else -1)])
            panes(f,0.,width,y0,y1,n,m,.171,37,'35424a',.061)
            for i in range(n+1):
                f.slab(width*i/n,(y0+y1)*.5,.096,h,.153,'6f7775',.192,12)
            for j in range(m+1):
                f.slab(width*.5,y0+h*j/m,width+.03,.092,.136,'5a666a',.211,12)
            if y0<1.:
                doors(f,width*.5,.047,min(width-.17,6.19),3.235,6,.242)
    face(low,-595.09,-.11,3.436,7,1)
    face(-589.91,high,-.11,3.436,7,1)
    o.setdefault('overhead_solids',[]).append(len(o['solids']))
    face(low,high,3.432,14.921,18,6)
    # Dark red banner is legible as a colour only, no inferred message.
    box(*local(o,x+.425,3.834,-592.5),.042,.468,8.927,'983c44',17)
    for h in (3.512,7.302,11.138):
        box(*local(o,x,h,-592.5),.663,.204,25.093,'767f7c',12)
    for z in (-595.24,-589.76):
        box(*local(o,x,.991,z),.632,5.308,.278,'4e585c',12)
    # Narrow square reveals in two flanks either side of the glazing.
    for side in (-1,1):
        for i in range(4):
            for j in range(3):
                if side<0:
                    box(*local(o,-345.747,5.632+j*1.889,-606.13-1.443*i),.125,.45,.394,DARK,37)
                else:
                    box(*local(o,-332.62-1.847*i,5.656+j*1.876,-579.947),.422,.496,.136,DARK,37)
    # The north alcove has deep shadows behind projecting floor plates.
    for r in range(3):
        box(*local(o,-334.117,2.212+3.887*r,-613.579),.056,3.324,6.282,'2a3641',12)
        box(*local(o,-333.713,2.006+3.897*r,-614.252),.686,.937,5.748,'deded7',17)
        box(*local(o,-333.47,1.531+3.897*r,-614.252),.691,.366,5.866,'aeadab',12)
    box(*local(o,-334.326,8.035,-606.83),.88,12.571,6.035,'dbdcd7',17)
    for row in range(3):
        for col in range(4):
            box(*local(o,-333.864,7.158+1.813*row,-604.617-col*1.497),.079,.443,.392,'303437',12)
    # Finer exterior panel joints across both sides of the eastern return.
    box(*local(o,-336.575,6.842,-557.298),6.61,19.876,.493,WHITE,17)
    for j in range(15):
        h=-2.003+j*1.362
        box(*local(o,-336.575,h,-557.011),6.583,.038,.097,'969797',12)
    for k in range(5):
        box(*local(o,-339.417+k*1.41,7.366,-557.009),.038,18.351,.098,'a9acaa',12)
    for z,rx,rz in [(-563.796,.847,.321),(-569.91,.308,.398),(-620.741,.771,6.772)]:
        box(*local(o,-332.901,7.181,z),rx,18.786,rz,WHITE,17)
    # A few pilasters and glazed breaks at the grade change on the south wall.
    for x in (-357.51,-374.29,-396.383,-411.566,-429.63,-449.67):
        bottom=ground(x,-557.019)-o['pos'][1]-.211
        box(*local(o,x,bottom*.5,-557.111),.537,.69-bottom,1.485,'666769',12)
    # Service ventilation frames at the back of the bay.
    for x,z,w,d in [(-357.471,-567.274,7.127,8.868),(-354.532,-613.621,4.577,7.867)]:
        for u,v in [(i*w*.5,j*d*.5)for i in (-1.,1.) for j in np.linspace(-1,1,4)]:
            cyl(*local(o,x+u,19.923,z+v),.092,2.668,'acaeaa',6)
        box(*local(o,x,21.199,z),w+.184,.153,d+.184,'c1bfb1',12)
        for j in range(17):
            box(*local(o,x,21.309,z-d*.5+j*d/16),w,.079,.106,METAL,12)

