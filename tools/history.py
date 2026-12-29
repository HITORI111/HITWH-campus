"""B70. A small museum with different plans at grade, gallery and roof.

Keep the approved cream render, dark slate and bronze glazing. Match the
aerial silhouettes separately from the published 2021 entrance photographs.
Dimensions and wall details that are not directly visible are estimates.
"""
from architecture import *
from math import sqrt
from landmarks import _row,_pillar,_order,_ring
from museum_plan import (X,Z,LEFT,RIGHT,NORTH,SOUTH,WEST,ELBOW,CX,CZ,TX,TZ,TR,RI,RO,
        ARCH,GALLERY,EAVE,HATCH,TREAD,point,global_point,openings,ANGLES)
from shapely.affinity import translate
IVORY='f4e3be';WHITE='faf4df';WALL='ebd4a4';SLATE='596370';HAZE='b6b4aa'
TRIM='f7e9ce';MORTAR='ccc2ad';BRASS='927856';GREY='899095';GLAZE='354859'
COPING='828993';SHADOW='51473c'

def facade(o,a,b):
    return Skin(o,0,[global_point(*a),global_point(*b)])
def band(p,y0,y1,c,k=17):
    x,z,w,d=p.bounds
    box((x+w)*.5,(y0+y1)*.5,(z+d)*.5,w-x,y1-y0,d-z,c,k)
def roof_face(points,c=SLATE):
    # The exterior shell always winds its upward faces out, including hips
    # beside the old notch. Omit only truly degenerate fan segments.
    a=points[0]
    for b,v in zip(points[1:-1],points[2:]):
        if (b[0]-a[0])*(v[2]-a[2])>(v[0]-a[0])*(b[2]-a[2]):tri(a,v,b,c,12)
        else:tri(a,b,v,c,12)

def hipped_roof():
    # The roof in the overhead recording is L-shaped. The northern return
    # has its own ridge. The eaves at the south end extend over a terrace.
    a=(WEST-.388,EAVE,NORTH-.467);b=(RIGHT+.42,EAVE,NORTH-.467)
    c=(RIGHT+.42,EAVE,SOUTH+.549);d=(LEFT-.435,EAVE,SOUTH+.549)
    e=(LEFT-.435,EAVE,ELBOW+.353);f=(WEST-.388,EAVE,ELBOW+.353)
    r=(6.587,12.362,-15.476);s=(6.587,12.362,16.679);l=(a[0],12.302,-15.476)
    for face in [(a,b,r,l),(b,c,s,r),(c,d,s),(d,e,r,s),(e,f,l,r)]:roof_face(face)
    tri(a,f,l,IVORY,17)
    for u,v in [(a,l),(b,r),(c,s),(d,s),(e,r),(f,l),(r,l),(s,r)]:beam(u,v,.084,COPING,6)
    # Fine folded seams land at exactly the matching ridge, never fly
    # above the triangular part of a hip on its way into the corner.
    for u,v,s0,s1 in [(a,b,l,r),(b,c,r,s),(d,e,s,r),(e,f,r,l)]:
        a1,b1,p0,p1=map(np.array,(u,v,s0,s1))
        n=round(np.linalg.norm(a1-b1)/.414)
        for k in range(1,n):
            f=k/n
            at=(1.-f)*a1+f*b1+[0.,.009,.0]
            vec=p1-p0
            t=np.clip(np.dot(at-p0,vec)/np.dot(vec,vec),0,1)
            q=(1.-t)*p0+t*p1+[.0,.009,.0]
            beam(at,q,.022,'687481',4)

def light(f,u,y,w,h,arched=False,d=.231):
    f.slab(u,y,w+.271,h+.228,.138,WHITE,.062,17)
    f.panel(u,y,w,h,'463f3a',.156,12)
    f.pane(u,y,w-.149,h-.124,.175,GLAZE,37)
    f.recess(u,y,w,h,.144,d+.084,'c2bba9')
    f.slab(u,y-h/2-.069,w+.298,.138,.403,WHITE,.194,12)
    for t in (-.5,.5):
        f.slab(u+w*t,y,.079,h+.094,.211,WHITE,d-.011,17)
    if w>.855:f.slab(u,y,.057,h-.058,.079,'95846f',.236,12)
    f.slab(u,y+h*.194,w,.052,.069,BRASS,.242,12)
    if arched:
        r=w*.51
        def arc(k,dr,q):
            a=pi*k/20.
            return f.pt(u+cos(a)*(r+dr),y+h*.5+sin(a)*(r+dr),q)
        for i in range(20):
            tri(f.pt(u,y+h*.5,.169),arc(i+1,.0,.169),arc(i,.0,.169),GLAZE,37)
            quad(arc(i,0,.318),arc(i+1,0,.318),arc(i+1,.112,.318),arc(i,.112,.318),WHITE,17)
            quad(arc(i,0,.166),arc(i+1,0,.166),arc(i+1,0,.317),arc(i,0,.317),HAZE,12)
        beam(f.pt(u,y+h*.5,.236),arc(10,.0,.236),.019,BRASS,4)

def hall(o):
    # A small inset bay toward the court replaces the former solid rectangle.
    sections=[rect(LEFT,NORTH,RIGHT,16.346),rect(WEST,NORTH,LEFT,ELBOW),
              rect(-4.761,-6.17,LEFT,-.379)]
    for j,v in enumerate(sections):
        a,b,c,d=v.bounds
        band(v,-.858,9.748,WALL)
        solid((a+c)*.5,4.456,(b+d)*.5,c-a,10.611,d-b)
        for h,t,e,col in [(.21,.637,.131,HAZE),(.678,.153,.192,IVORY),
                         (4.728,.146,.186,IVORY),(9.16,.284,.21,IVORY),
                         (9.482,.318,.363,WHITE),(9.705,.144,.462,SLATE)]:
            ext=v.buffer(e,join_style=2)
            band(ext,h-t*.5-j*.003,h+t*.5-j*.003,col,12)
    hipped_roof()
    # North gable: three related groups and a mostly blank lower course
    # are visible at the end of the foggy flight.
    north=facade(o,(WEST,NORTH),(RIGHT,NORTH))
    for u,n in ((3.184,2),(8.692,3),(14.866,2)):
        for j in range(n):light(north,u+1.209*(j-(n-1)/2),6.863,.748,2.138)
    for n in (.244,north.length-.269):north.slab(n,4.543,.471,9.311,.391,IVORY,.188,17)
    # Long eastern face on the walk to the main building. The porch is
    # centred in the longitudinal ridge, off the axis of the tower.
    front=facade(o,(RIGHT,NORTH),(RIGHT,20.078))
    for side in (-1.,1.):
        for k in range(4):
            u=HATCH-NORTH+side*(7.646+k*(2.656 if side>0 else 3.066))
            if side<0 or k<3:light(front,u,6.776,1.247,2.405)
            light(front,u,2.514,1.334,2.211)
    inner=facade(o,(LEFT,6.78),(LEFT,-.417))
    for j in range(3):light(inner,1.284+2.35*j,6.613,.916,2.361)
    short=facade(o,(WEST,ELBOW),(WEST,NORTH))
    # Four exterior cooling units on the small pad seen in snow.
    for j in range(4):
        u=1.52+2.408*j
        short.slab(u,.316,1.838,.738,2.043,'aca99c',1.062,12)
        cyl(*short.pt(u,.81,1.086),.696,.213,'d1cdc4',16,kind=12)
        cyl(*short.pt(u,.938,1.086),.572,.085,'5a6266',16,kind=12)
        for k in (-2,-1,0,1,2):
            t=k*.177
            r=sqrt(.526**2-t*t)
            beam(short.pt(u-r,.995,1.086+t),short.pt(u+r,.995,1.086+t),.018,GREY,5)
        solid(*short.pt(u,.426,1.021),1.849,.97,2.083,short.angle)
    # Low projection seen inside the court. Cover the recess where its
    # roof enters the higher hipped volume.
    roof_face([(-4.99,9.81,-6.31),(1.753,10.46,-6.31),(1.753,10.46,-.119),(-4.99,9.81,-.119)])
    for z in np.arange(-6.19,-.174,.36):beam((-4.913,9.819,z),(1.75,10.483,z),.024,COPING,4)
    f=facade(o,(-4.765,-.397),(-4.765,-6.146))
    for s in (-1.,1.):
        light(f,f.c+s*1.131,6.913,1.104,1.955)
    doors(f,f.c,.24,2.17,2.61,2,.203)
    # Local path and a few shallow steps. Their two ends meet paving,
    # not the lower road outside the building.
    x,z=global_point(-7.254,-3.11)
    stair(o,x,z,2.991,1.276,.219,2,-pi/2,HAZE,1.194,0.)

def portal(o):
    # The published frontal photographs show four columns, a fanlight,
    # entrance pediment and tall splayed stone cheeks, not a curved door.
    f=facade(o,(RIGHT,HATCH-6.),(RIGHT,HATCH+6.))
    u=f.c
    x,z=global_point(RIGHT+7.927,HATCH)
    low=ground(x,z)-o['pos'][1]
    stair(o,x,z,8.749,4.047,TREAD-low,9,f.angle,'b1aba0',3.873,low)
    for side in (-1.,1.):
        v=u+side*4.808
        # Top coping follows the shallow decline of the cheeks.
        def face(d,w,bias=0.):
            return f.pt(v+w,3.16-.716*d+bias,3.129+4.656*d)
        # The stone cap is a continuous inclined slab, with fine seam
        # lines between courses instead of a second staircase on the cheeks.
        f.slab(v,1.014,.713,2.766,4.656,'a7a092',5.457,12)
        quad(face(0.,-.357,-.774),face(0.,.357,-.774),face(.0,.357),face(.0,-.357),'a7a092',12)
        for s in (-1.,1.):
            xx=s*.357
            a,b=face(0.,xx),face(1.,xx)
            quad(a,b,face(1.,xx,-.057),face(0.,xx,-.774),'a7a092',12)
            quad(face(.0,s*.421,.122),face(1.,s*.421,.122),face(1.,s*.421),face(.0,s*.421),'d5cbbb',12)
        for y in np.arange(.36,2.439,.379):
            f.slab(v,y,.718,.011,4.652,'8c837a',5.457,12)
        for d in (0.,1.):
            quad(face(d,-.421),face(d,.421),face(d,.421,.122),face(d,-.421,.122),'d5cbbb',12)
        quad(face(0.,-.421,.122),face(.0,.421,.122),face(1.,.421,.122),face(1.,-.421,.122),'d5cbbb',12)
        for k in range(1,6):
            beam(face(k/6,-.419,.125),face(k/6,.419,.125),.009,'9c9386',4)
        solid(*f.pt(v,1.227,5.337),.804,2.987,4.996,f.angle)
        for d in (3.518,.548):
            for delta in (-.491,.491):
                v=u+side*3.924+delta
                px,_,pz=f.pt(v,TREAD,d)
                if d>2:
                    _order(px,pz,TREAD,8.151,.412,WHITE)
                    cyl(px,TREAD+.104,pz,.652,.349,IVORY,16)
                else:
                    f.slab(v,4.622,.642,7.879,.593,WHITE,d,17)
                solid(px,4.33,pz,.813,8.351,.831)
        # Wall return and paneled margins next to the central door.
        for off in (2.518,2.902):
            f.slab(u+side*off,4.271,.119,7.624,.721,IVORY,.304,17)
    # Dark frame with two central leaves, glazed sidelights and fan ribs.
    f.slab(u,3.192,4.279,3.911,.685,'42352c',.306,12)
    f.slab(u,3.251,3.785,3.821,.227,'4d392a',.618,12)
    for i in range(4):
        v=u+(i-1.5)*.867
        f.slab(v,TREAD+.186,.838,.316,.229,'866538',.696,12)
        f.slab(v,TREAD+1.969,.794,3.019,.169,'55412b',.716,12)
        f.pane(v,TREAD+2.054,.669,2.968,.831,'283d46',37)
        for y in (.739,2.842):
            f.slab(v,TREAD+y,.816,.062,.086,'896c41',.86,12)
    for i in range(5):
        f.slab(u+(i-2)*.867,3.151,.092,3.554,.169,'634a32',.841,12)
    f.slab(u,4.904,4.189,.162,.237,'62442b',.783,12)
    for off in (-.144,.144):
        f.slab(u+off,2.714,.061,1.212,.111,'ab8d5b',.966,12)
    solid(*f.pt(u,3.13,.548),4.39,4.142,.78,f.angle)
    for j in range(30):
        def p(k,r,offset):
            a=k*pi/30
            return f.pt(u+cos(a)*r,4.894+sin(a)*r,offset)
        tri(f.pt(u,4.874,.716),p(j+1,1.894,.716),p(j,1.894,.716),'2b353b',37)
        quad(p(j,1.894,.789),p(j+1,1.894,.789),p(j+1,2.121,.921),p(j,2.121,.921),'e6ca92',17)
        quad(p(j,2.121,.924),p(j+1,2.121,.924),p(j+1,2.247,.954),p(j,2.247,.954),WHITE,17)
        if j%3==0:beam(f.pt(u,4.914,.787),p(j,1.879,.79),.019,'a78b57',5)
    for height,width,dep,thick,c0 in [(8.101,10.327,4.21,.213,IVORY),
         (8.538,10.598,4.293,.698,WALL),(8.996,10.967,4.61,.224,WHITE),
         (9.174,11.125,4.789,.136,MORTAR)]:
        f.slab(u,height,width,thick,dep,c0,dep*.5-.13,17)
    for side in (-1.,1.):
        a=u+side*5.536
        roof_face([f.pt(a,9.227,-.644),f.pt(a,9.227,4.727),
                   f.pt(u,11.05,4.727),f.pt(u,11.05,-.644)])
        for k in [0.,-.24]:
            beam(f.pt(a,9.24+k,4.734),f.pt(u,11.071+k,4.734),.097,WHITE,6)
    tri(f.pt(u+5.572,9.201,4.611),f.pt(u-5.572,9.201,4.611),f.pt(u,11.127,4.611),IVORY,17)
    sign('哈尔滨工业大学（威海）校史馆',*f.pt(u,8.547,4.222),.473,'51462f',-pi*.5)
    o['stairs_main']=dict(top=TREAD+o['pos'][1],line=[global_point(RIGHT+8.183,HATCH),global_point(RIGHT+1.791,HATCH)])

def gallery(o):
    # The west side is a return gallery with a continuous high sill on the
    # inside. Its soffit leaves a sheltered route across the lawn.
    _ring(CX,CZ,RI,RO,ARCH,GALLERY-ARCH,IVORY,SLATE,pi,2*pi,72)
    _ring(CX,CZ,RI-.092,RI+.137,GALLERY-.04,2.011,WHITE,WHITE,pi,2*pi,72)
    for r0,r1,h,t,tone in [(RO-.028,RO+.119,9.06,.161,IVORY),
        (RO-.052,RO+.233,9.226,.117,WHITE),(RO-.024,RO+.285,9.341,.135,SLATE),
        (RI-.147,RI+.189,11.27,.153,WHITE)]:
        _ring(CX,CZ,r0,r1,h,t,tone,tone,pi,2*pi,72)
    def xyz(a,r,y):
        x,z=point(a,r)
        return x,y,z
    def roof(a,r):
        return xyz(a,r,11.201-(r-RI)*.376)
    # Short tile courses follow the curve and end at the horizontal
    # eaves; they do not extend across the open middle of the U.
    for j,(a,b) in enumerate(zip(ANGLES,ANGLES[1:])):
        roof_face([roof(a,RI+.046),roof(a,RO+.283),roof(b,RO+.283),roof(b,RI+.046)])
        beam(roof(a,RI+.084),roof(a,RO+.262),.023,'73808a',4)
        for r in [RI+.342,RI+1.226,RI+2.111,RI+2.996,RI+3.875,RO+.194]:
            beam(roof(a,r),roof(b,r),.022,'65717c',4)
    for side in (-1.,1.):
        z=CZ+side*(RI+RO)*.5
        d=RO-RI
        stop=1.141
        for lo,hi,u,v,col in [(ARCH,GALLERY,-d*.5,d*.5,IVORY),
                        (GALLERY-.041,11.275,-d*.5-.092,-d*.5+.137,WHITE),
                        (11.237,11.405,-d*.5-.151,-d*.5+.177,WHITE),
                        (9.017,9.203,d*.5-.016,d*.5+.137,IVORY),
                        (9.239,9.422,d*.5-.086,d*.5+.251,SLATE)]:
            box((stop+CX)*.5,(lo+hi)*.5,z+side*(u+v)*.5,stop-CX,hi-lo,v-u,col,17)
        def at(x,r):return x,11.201-(r-RI)*.376,CZ+side*r
        # Allow the straight slate sides to intersect the main ridge cleanly.
        roof_face([at(CX,RI+.046),at(CX,RO+.283),at(5.498,RO+.283),at(5.498,RI+.046)])
        box(-1.761,10.298,CZ+side*RI,15.301,2.106,.192,WHITE,17)
        for x in np.arange(CX,4.863,.428):
            beam(at(x,RI+.127),at(x,RO+.271),.024,'79818b',4)
        # Vertical window groups facing into the courtyard.
        for x in [-7.537,-6.191,-4.837]:
            z0=CZ+side*(RI-.127)
            box(x,7.219,z0,.71,2.364,.126,WHITE,17)
            box(x,7.219,z0-side*.074,.547,2.169,.094,GLAZE,37)
            box(x,7.41,z0-side*.135,.549,.054,.089,BRASS,12)
    count=7
    # Seven equal arch bays span the semicircle. Their mouldings are
    # blind relief in the upper wall. Below, leave only the square piers.
    for j in range(count+1):
        phi=pi+pi*j/count
        x,z=point(phi,RO-.326)
        a=-phi
        box(x,2.276,z,.709,5.222,.733,IVORY,17,a)
        solid(x,2.214,z,.736,5.366,.792,a)
        for y,w,h,tone in [(.064,.932,.555,HAZE),(.379,.811,.174,WHITE),
                (4.497,.891,.231,IVORY),(4.703,1.073,.156,WHITE),
                (4.863,.969,.191,MORTAR)]:
            box(x,y,z,w,h,w,tone,12,a)
        if j==count:continue
        def section(s,h,d=.0):
            return xyz(phi+(s*.916+.042)*pi/count,RO+d,h)
        for k in range(18):
            a=k/18;b=(k+1)/18
            def arc(t):return 5.355+2.422*sqrt(max(0,1-(2*t-1)**2))
            for p,q,c in [(.0,.127,WHITE),(.127,.235,MORTAR)]:
                quad(section(a,arc(a)+p,.109),section(b,arc(b)+p,.11),
                     section(b,arc(b)+q,.119),section(a,arc(a)+q,.119),c,17)
            quad(section(a,arc(a),.007),section(b,arc(b),.007),
                 section(b,arc(b),.171),section(a,arc(a),.171),HAZE,12)
        a=(j+.5)*pi/count+pi
        box(*xyz(a,RO+.163,7.904),.336,.626,.361,WHITE,17,-a)
    # The inner edge has individual tall narrow lights following the
    # balcony wall. Do not map a rectangular facade onto the half-cylinder.
    for k in range(13):
        phi=pi+(k+.5)*pi/13
        for z,y,w,h,d,col,mat in [(0.,7.173,.932,2.473,.146,WHITE,17),
            (-.109,7.183,.712,2.286,.113,GLAZE,37),(-.18,7.49,.707,.073,.078,BRASS,12),
            (-.137,5.97,.938,.133,.359,MORTAR,12)]:
            box(*xyz(phi,RI+z,y),w,h,d,col,mat,-phi)
    for side in (-1,1):
        x=CX+4.271;z=CZ+side*(RO-.33)
        if side>0:
            # The southern gallery end meets the tower wall and has
            # a visible gap under the last span.
            box(x,2.116,z,.636,5.26,.662,IVORY,17)
            solid(x,2.116,z,.672,5.269,.695)
            box(x,4.496,z,.827,.371,.821,WHITE)
        for j in range(2):
            bx=CX+2.78+4.14*j
            box(bx,ARCH-.037,CZ+side*(RI+RO)*.5,.208,.226,d+.12,TRIM,17)
    # Seams on the covered floor and the diagonal court line are ground
    # paint, preserving the local collision plane.
    o['arcade_axis']=[global_point(-21.657,CZ),global_point(-10.434,CZ)]
    o['gallery_axis']=[global_point(-8.22,-13.526),global_point(-8.22,12.193)]

def tower(o):
    # Four narrow faces meet a fluted drum, recessed lights, crown and
    # an elongated dome. The previous generic hemisphere fell below its tip.
    box(TX,7.912,TZ,2*TR,16.421,2*TR,IVORY,17)
    solid(TX,7.812,TZ,2*TR,16.517,2*TR)
    for j in range(4):
        a=j*pi/2
        def pt(t,r,y):return TX+t*cos(a)+r*sin(a),y,TZ-t*sin(a)+r*cos(a)
        if j in (0,3):
            box(*pt(.0,TR+.038,13.312),1.906,1.861,.194,WHITE,17,-a)
            for k in (-1,0,1):
                box(*pt(k*.551,TR+.179,13.312),.478,1.626,.131,'73828b',37,-a)
                box(*pt(k*.551,TR+.259,13.561),.498,.064,.071,WHITE,12,-a)
        for s in (-1,1):
            box(*pt(s*(TR-.22),TR+.022,12.274),.398,5.562,.114,WHITE,17,-a)
    for y,w,h,col in [(15.096,8.628,.333,MORTAR),(15.404,8.821,.331,WHITE),
                         (15.852,8.548,.621,IVORY),(16.207,8.998,.219,TRIM),
                         (16.37,9.156,.157,WHITE),(16.492,9.253,.121,SLATE)]:
        box(TX,y,TZ,w,h,w,col,12)
    # West face of the tower has two lights under the arcade.
    for v in (-.663,.663):
        box(TX-TR-.07,2.717,TZ+v,.173,2.032,.903,WHITE,17)
        box(TX-TR-.176,2.717,TZ+v,.073,1.862,.682,GLAZE,37)
    cyl(TX,18.205,TZ,3.32,3.877,WALL,48,kind=17)
    for j in range(12):
        a=j*pi/6
        box(TX+3.328*sin(a),18.494,TZ+3.328*cos(a),.639,2.579,.133,'324657',37,-a)
        box(TX+3.432*sin(a),18.969,TZ+3.432*cos(a),.668,.068,.081,BRASS,12,-a)
        _pillar(TX+3.497*sin(a+pi/12),TZ+3.497*cos(a+pi/12),16.512,3.699,.219,WHITE,12)
    # The tower in aerial 15 has a shallow projecting lip with white
    # brackets. Align these with the twelve uprights, not the lights.
    for j in range(12):
        a=(j+.5)*pi/6
        for y,r,width,h,d,tone in [(19.611,3.572,.471,.216,.463,IVORY),
                                   (19.774,3.631,.553,.107,.677,WHITE)]:
            box(TX+r*sin(a),y,TZ+r*cos(a),width,h,d,tone,17,-a)
    for y,h,r,col in [(19.856,.151,3.869,TRIM),(20.087,.271,4.078,IVORY),
                         (20.278,.162,4.163,WHITE),(20.412,.129,3.947,SLATE)]:
        cyl(TX,y,TZ,r,h,col,48,kind=12)
    for j in range(12):
        a=j*pi/6
        box(TX+3.711*sin(a),20.461,TZ+3.711*cos(a),.911,.491,.365,IVORY,17,-a)
    def radius(t):return 3.637*max(.006,cos(t))**.794
    def cap(t):return 20.361+5.347*sin(t)
    for j in range(20):
        a=j*pi/40;b=(j+1)*pi/40
        cyl(TX,(cap(a)+cap(b))*.5,TZ,radius(a),cap(b)-cap(a),'344b55',48,radius(b),12)
        for k in range(12):
            u=k*pi/6
            def dome(t):return TX+radius(t)*sin(u),cap(t),TZ+radius(t)*cos(u)
            beam(dome(a),dome(b),.021,'52666c',4)
    for y,h,r,c in [(25.72,.159,.457,SLATE),(25.87,.172,.242,'aa905d'),(26.403,1.033,.041,'735a39')]:
        cyl(TX,y,TZ,r,h,c,12,kind=12)

def terrace(o):
    # From the southwest the upper terrace reads as a rectangle of open
    # sky. A slim hip wraps its three exposed edges below the upper portico.
    a,b=LEFT,RIGHT
    u=(a+b)*.5
    # The occupied wall stops short of the terrace. The side door and
    # the three little arched windows are on the return under the lower roof.
    band(rect(a,16.299,b,21.263),-.521,4.732,WALL)
    solid(u,2.079,18.81,b-a,5.274,4.981)
    band(rect(a,16.29,b,26.279),4.728,5.146,IVORY)
    band(rect(a-.047,16.261,b+.052,26.38),5.097,5.184,HAZE,12)
    # Eaves, terrace drip and inside parapet are independent of the slab.
    for k in range(3):
        if k==0:
            box(u,5.513,26.094,b-a+.029,.851,.382,WHITE,17)
            box(u,5.942,26.105,b-a+.114,.095,.536,TRIM,12)
        else:
            x=a+.135 if k==1 else b-.135
            box(x,5.506,23.176,.365,.837,5.976,IVORY,17)
            box(x,5.942,23.205,.427,.099,6.167,TRIM,12)
    roof_face([(a-.44,5.159,26.711),(b+.44,5.159,26.711),
               (b-.348,5.934,25.821),(a+.348,5.934,25.821)])
    for side in (-1,1):
        x0=a if side<0 else b
        roof_face([(x0+side*.44,5.159,26.711),(x0+side*.44,5.159,20.475),
                   (x0-side*.348,5.934,20.475),(x0-side*.348,5.934,25.821)])
        for z in np.arange(20.521,26.,.36):
            beam((x0+side*.438,5.175,z),(x0-side*.335,5.957,z),.018,COPING,4)
        # Exposed outer columns under the deck and the recessed pair above.
        x=x0-side*.827
        for z,base,height,width in [(25.427,-.273,5.034,.773),(21.071,5.164,4.196,.705)]:
            box(x,base+height/2,z,width,height,width,IVORY,17)
            solid(x,base+height/2,z,width+.077,height+.021,width+.077)
            for dz,w in [(.113,.979),(height-.241,1.09),(height-.085,1.192)]:
                box(x,base+dz,z,w,.19,w,WHITE,12)
    box(u,9.352,20.794,b-a+.046,.48,1.278,WHITE,17)
    box(u,9.672,18.953,b-a+.56,.318,5.336,IVORY,17)
    for side in (-1,1):
        box(u+side*5.368,9.351,18.742,.815,.484,4.946,WHITE,17)
        box(u+side*5.579,5.766,18.364,.371,1.196,4.102,IVORY,17)
        box(u+side*5.452,7.812,16.407,.622,4.224,.493,WHITE,17)
    # The pale coping returns around the recessed upper portico.
    # Preserve the open view through the two columns and the door below.
    for side in (-1,1):
        xx=u+side*5.437
        box(xx,6.397,18.364,.508,.115,4.261,WHITE,12)
        box(xx,9.155,18.689,.904,.134,5.003,TRIM,12)
    for k in range(19):
        box(u+(k-9)*.581,9.093,21.114,.14,.237,.486,TRIM,17)
    box(u,9.283,21.476,b-a+.174,.115,.239,TRIM,12)
    box(u,9.411,21.444,b-a+.197,.06,.188,'baac91',12)
    for j in range(27):
        x=a+.243+j*(b-a-.519)/26
        beam((x,5.177,26.689),(x,5.969,25.833),.021,COPING,4)
    # The balcony above is kept entirely free of solid infill.
    for x in (2.248,5.607,9.348):
        box(x,6.894,16.411,1.214,2.91,.157,GLAZE,37)
        box(x,6.894,16.506,.066,2.985,.084,WHITE,17)
        box(x,7.273,16.506,1.222,.066,.084,WHITE,17)
    box(-.791,2.115,15.612,1.935,2.936,.217,'4a463f',12)
    box(-.791,2.121,15.763,1.718,2.762,.192,GLAZE,37)
    for j in range(3):
        x=-.791+.821*(j-1)
        box(x,2.253,15.909,.069,2.775,.093,BRASS,12)
    # Descend from the square tower onto the narrow slate return.
    x,z=global_point(-.718,19.544)
    stair(o,x,z,2.634,2.855,.854,6,pi,HAZE,.991,.0)
    for u in (-2.099,.657):
        for k in range(6):
            h=.973-k*.133
            box(u,h*.5,16.798+.469*k,.153,h,.496,TRIM,12)
    f=facade(o,(LEFT,21.159),(LEFT,15.817))
    for j in range(3):light(f,1.181+j*1.418,2.196,.782,1.31,True)
    o['balcony_axis']=[global_point(-2.712,23.19),global_point(15.92,23.19)]

def build():
    o=node('museum','哈尔滨工业大学（威海）校史馆',X,Z)
    o.update(levels=2,roofline=26.928,cap_y=EAVE,source='winter at 10.07s, aerial 15, campus aerials 50.6 and 81s',
             fidelity='measured roof ratios, inferred wall faces; main entrance facing the path to H')
    openings(o)
    hall(o)
    portal(o)
    gallery(o)
    tower(o)
    terrace(o)
    return o

def site(place,paint,path):
    from north_sites import Site
    site=Site('museum_garden','校史馆 · 内庭与侧廊',X,Z,place,paint)
    site.rec['category']='museum_path'
    path([(12,-162),(11,-132),(10,-72)],4.45,3)
    # Apron and intersecting narrow slate strips visible from both flights.
    def walkway(points,w,k):
        p=LineString([global_point(x,z)for x,z in points])
        paint(p.buffer(w*.5+.173,cap_style=2),9)
        paint(p.buffer(w*.5,cap_style=2),k)
    def pad(p,k):paint(translate(p,X,Z),k)
    pad(rect(RIGHT-.272,HATCH-5.948,24.366,HATCH+5.944),15)
    pad(Polygon([(19.166,HATCH-5.33),(23.67,HATCH-5.827),(28.843,HATCH-3.114),
                 (29.017,HATCH+3.48),(23.66,HATCH+5.762),(19.168,HATCH+5.31)]),15)
    # Small round beds with a stone course at the entrance.
    for side in (-1.,1.):
        x=X+23.38;z=Z+HATCH+side*6.657
        p=Point(x,z).buffer(1.33)
        paint(p.buffer(.19),9)
        paint(p,0)
        place('bush',x,z,1.277,side*.55)
        for k in range(20):
            a=tau*(k+.5)/20
            site.part(x+1.401*sin(a),z+1.401*cos(a),.078,.448,.251,.146,'c4c1b3',-a)
    # Side pads join to the pavement and to the flagged garden, without
    # a square blank slab projecting past the historic arcade entrance.
    walkway([(14.4,20.07),(20.11,20.22),(24.35,18.703),(29.526,18.221)],2.827,17)
    walkway([(-.688,19.196),(-.688,22.562),(2.042,23.281),(5.097,23.166)],1.994,11)
    walkway([(-8.996,-6.361),(-8.347,-1.111),(-7.53,4.286),(-7.565,9.083)],1.762,11)
    walkway([(-8.523,-3.107),(-4.4,-3.107)],2.117,11)
    walkway([(-10.199,-10.49),(-11.801,-17.317),(-19.248,-22.447),(-27.321,-21.977)],1.73,17)
    # Protect grass inside the half-ring. The entrance is on the other side.
    p=Point(X+CX,Z+CZ).buffer(RI-1.176)
    paint(p.difference(LineString([global_point(-9.,-6.45),global_point(-7.381,5.52)]).buffer(1.097)),0)
    for x in [2.03,10.835]:
        for j in range(12):
            pad(rect(x-.961,26.821+j*.679,x+.961,27.161+j*.679),11)
    for x in [16.126,21.843]:
        for j in range(11):
            pad(rect(x-.913,11.68+j*.69,x+.913,12.028+j*.69),11)
    for j in range(11):
        x=11.74-.0345*(6.7*j);z=-158+6.7*j
        paint(Polygon([(x-.821,z),(x,z+.821),(x+.821,z),(x,z-.821)]),12)
        if abs(z-Z-HATCH)>7.:
            place('pine',x+4,z,.946+.105*sin(j),j)
            if j%3==0:place('lamp',x-2.778,z,.7,0)
    for k in range(7):
        x=-3.881+k*1.516
        place('bush',x,-143.322,.836,.858*k)
    for k in range(5):place('bush',-35.717-1.68*k,-146.928+.416*k,.74+.151*sin(k),k)
    site.report()
def prune(instances):
    from museum_plan import OUTLINE
    free=unary_union([translate(OUTLINE,X,Z).buffer(.951),rect(-10.,-135.1,9.826,-123.96),
                     rect(-42.62,-133.,-22.96,-127.09),rect(-24.8,-107.42,-3.84,-100.53)])
    for name in ['tree','blossom','pine','willow','bush','goldleaf','lamp','avenue_light','bench','gardenlamp']:
        if name in instances:
            instances[name]=[p for p in instances[name] if not free.contains(Point(p[0],p[2]))]
