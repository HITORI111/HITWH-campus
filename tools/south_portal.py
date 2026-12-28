"""South approach. Image 07 and 814528380 @ 00:00. The inherited 28.3 m
top width fixes the scale of the two-camera fit, not an observed dimension.
Local origin at (0, 6, 390). Glass is recessed between real masonry returns.
"""
from math import pi, cos, sin, hypot
from buildkit import box, quad, cyl, beam, solid, node, sign
import lettering

Z=390.
CREST=13.24
DEPTH=5.666
WIDTH=28.30
PANEL=9.184
LINTEL=12.038
ARCH=9.611
WING=21.81
PARAPET=8.814
OUTER=13.28
INNER=6.703
PEAK=6.658
IVORY='f7f3e7'
CHALK='fffdf4'
WALL='e5c997'
GOLD='d5b581'
SAND='c6b8a6'
INK='303b42'
SLATE='56636a'

def _room(s):
    left,right=13.97,21.576
    center=(left+right)*.5
    span=right-left
    windows=(15.37,18.94)
    # The two apertures visible either side of each red board in image 07
    # are rectangular. Keep an air gap behind each jamb and sill.
    box(center*s,2.966,0,span,7.35,8.12,WALL)
    solid(center*s,3.494,0,span,8.321,9.414)
    for y,h,d,tone in [(.135,.396,9.416,SAND),(.396,.076,9.478,IVORY),
                       (5.188,1.42,9.326,WALL),(5.85,.174,9.492,GOLD),
                       (5.976,.103,9.53,IVORY),(6.91,1.795,9.248,WALL)]:
        box(center*s,y,0,span,h,d,tone)
    for edge in (1.,-1.):
        def slab(u,y,d,w,h,b,col,k=0):box(s*u,y,edge*d,w,h,b,col,k)
        for low,hi in [(-.207,2.338),(4.16,5.176)]:
            slab(center,(hi+low)*.5,4.318,span,hi-low,.591,WALL)
        for low,hi in [(left,windows[0]-.55),(windows[0]+.55,windows[1]-.55),(windows[1]+.55,right)]:
            slab((low+hi)*.5,3.249,4.318,hi-low,1.822,.591,WALL)
        for j,u in enumerate(windows):
            slab(u,3.255,4.118,1.105,1.818,.073,INK)
            for section in (-1.,1.):
                slab(u+.251*section,3.108,4.177,.458,1.316,.048,'254356' if j else '1b3946',16)
                slab(u+.486*section,3.243,4.202,.057,1.693,.11,SLATE)
                slab(u+.601*section,3.249,4.648,.098,1.932,.142,IVORY)
            slab(u,3.103,4.207,.046,1.364,.082,SLATE)
            slab(u,3.984,4.171,1.0,.23,.051,'2a485c',16)
            slab(u,3.806,4.197,1.089,.055,.091,SLATE)
            slab(u,2.323,4.453,1.413,.126,.823,IVORY)
            slab(u,4.18,4.63,1.305,.13,.214,IVORY)
        if edge==1:
            # Printed lines cannot be read at this distance. Retain the
            # plate and its metal rim without speculative text.
            slab(17.186,4.043,4.637,1.732,.646,.081,'c6ab65')
            slab(17.186,4.043,4.689,1.656,.569,.045,'96382d')
            if s<0:
                slab(17.157,4.647,4.661,1.754,.398,.083,'364c69')
                slab(14.38,2.982,4.658,.463,.915,.08,'243e6d')
    # Recessed roof with a return along three edges and a continuous cap.
    for y,h,w,d,color in [(7.559,.148,span+.131,9.521,GOLD),
                            (7.74,.255,span+.357,9.68,IVORY),
                            (7.898,.081,span,9.466,SLATE)]:
        box(center*s,y,0,w,h,d,color)
    for edge in (-1,1):
        box(center*s,8.337,edge*4.609,span,.883,.268,WALL)
        box((right-.10)*s,8.31,0,.254,.866,9.433,WALL)
        box(center*s,PARAPET-.056,edge*(DEPTH-.83-.207),2*(WING-center),.112,.414,IVORY)
    box((WING-.212)*s,PARAPET-.056,0,.424,.112,(DEPTH-.83)*2,IVORY)
    # The open covered link to the boundary (the foreground trees interrupt
    # its line in both views). Cap and inner curb meet the end pillar.
    a,b=(21.466,-.534),(45.20,10.4)
    slope=.4317
    cx,cz=(a[0]+b[0])/2,(a[1]+b[1])/2
    length=hypot(b[0]-a[0],b[1]-a[1])
    for h,up,depth,col in [(5.11,.488,3.111,WALL),(5.395,.116,3.304,IVORY),(5.497,.11,3.069,SAND),
                            (.166,.533,1.1,SAND)]:
        box(cx*s,h,cz,length+.11,up,depth,col,rot=slope*s)
    solid(cx*s,.183,cz,length+.03,.77,1.03,slope*s)
    for i in range(1,7):
        x=(a[0]+(b[0]-a[0])*i/6)*s
        z=a[1]+(b[1]-a[1])*i/6
        w=2.36 if i==6 else .667
        box(x,2.321,z,w,5.34,w,WALL,rot=slope*s)
        box(x,4.78,z,w+.272,.249,w+.253,IVORY,rot=slope*s)
        box(x,.417,z,w+.225,.862,w+.19,SAND,rot=slope*s)
        solid(x,2.387,z,w,5.4,w,slope*s)
        if i==6:box(x,5.556,z,2.686,.28,3.67,IVORY,rot=slope*s)
    # The flight at 1.2 s shows daylight behind the thin columns on both
    # flanks. Retain a physical gallery edge even where one can see through.
    x,z=cx+.469,cz-1.046
    a=slope*s
    def v(u,y):return x*s+u*cos(a),y,z+u*sin(a)
    box(x*s,.378,z,length+.48,.863,.414,SAND,12,a)
    box(x*s,.834,z,length+.52,.134,.492,IVORY,12,a)
    for y in (.968,2.316,2.641):
        box(x*s,y,z,length+.23,.079,.094,INK,12,a)
    for k in range(123):
        u=(k/122-.5)*length
        h=1.924 if k%4==0 else 1.713
        box(*v(u,.918+h*.5),.039,h,.049,INK,12,a)
        if k%4==0:cyl(*v(u,2.876),.057,.149,SLATE,6,.012,12)
    solid(x*s,1.347,z,length+.38,2.758,.263,a)
    # Return bay visible next to the arch. Use a simple inset reveal
    # where the shot is too shallow to determine the actual opening.
    for z in (-1.893,1.457):
        box(s*13.937,3.227,z,.112,1.788,1.341,INK,12)
        box(s*13.872,3.205,z,.071,1.619,1.207,'365460',37)
        for z0 in (-.64,.0,.64):
            box(s*13.804,3.217,z+z0,.11,1.863,.067,IVORY,12)
        box(s*13.811,3.574,z,.11,.073,1.292,IVORY,12)
        box(s*13.803,2.261,z,.233,.178,1.607,IVORY,12)
    # Shallow arched cap over the inner window on the outside of each wing.
    u=windows[0]
    for k in range(19):
        phi=k*pi/18.
        q=(s*u+.72*cos(phi),4.203+.49*sin(phi),4.676)
        if k:beam(p,q,.038,IVORY,5)
        p=q

def _arch(center,span,peak,edge_y,front,spring,n=28):
    # The spring line is a roof slab, with an unbroken reveal below.
    def pt(j,z,h=None):
        t=j*2./n-1.
        return (center+span*t,peak-(peak-edge_y)*t*t if h is None else h,z)
    for j in range(n):
        for edge in (-1,1):
            z=front*edge
            a,b=pt(j,z),pt(j+1,z)
            face=(a,b,pt(j+1,z,spring),pt(j,z,spring))
            quad(*(face if edge>0 else face[::-1]),WALL)
            # Raised, splayed archivolt with a separate lower drip.
            for y0,y1,depth,tone in [(-.046,.043,.083,IVORY),(.05,.123,.055,CHALK),(.127,.185,.027,GOLD)]:
                def out(p,h,depth=depth):return (p[0],p[1]+h,p[2]+edge*depth)
                side=(out(a,y0),out(b,y0),out(b,y1),out(a,y1))
                quad(*(side if edge>0 else side[::-1]),tone)
            # Raised, curved beads cast a narrow shadow along the archivolt.
            for rise,r,layer,tone in [(.036,.056,.071,IVORY),(.181,.034,.028,CHALK)]:
                beam(out(a,rise,layer),out(b,rise,layer),r,tone,6)
            for layer in (.377,front-.61):
                beam(out(a,-.037,-layer),out(b,-.037,-layer),.052,IVORY,5)
        quad(pt(j,-front),pt(j+1,-front),pt(j+1,front),pt(j,front),SAND)
    for j in (0,n):
        quad(pt(j,-front),pt(j,front),pt(j,front,spring),pt(j,-front,spring),WALL)

IRON='19242a'
BRONZE='aa874a'
BLUE='195177'
BRASS='d49932'

def _linework(points,width=.028,ink=IRON):
    """Flat-bar iron, with a narrow edge. All points in the gate plane."""
    for (x,y,z),(u,v,w) in zip(points,points[1:]):
        length=hypot(x-u,y-v,z-w)
        if length<1e-5:continue
        if abs(x-u)>abs(z-w):a,b,c=(y-v)/length*width,(u-x)/length*width,0
        else:a,b,c=0,(w-z)/length*width,(y-v)/length*width
        quad((x-a,y-b,z-c),(x+a,y+b,z+c),(u+a,v+b,w+c),(u-a,v-b,w-c),ink,12)

def _scroll(x,y,z,s,scale=1.):
    pts=[]
    for k in range(27):
        a=k*pi/17.
        r=(.291-.0078*k)*scale
        pts.append((x+s*(r*sin(a)+.067),y+r*cos(a),z))
    _linework(pts,.019*scale)
    return pts[0]

def _finial(x,y,z,r):
    cyl(x,y+.055,z,r*1.42,.11,IRON,8,r*1.12,12)
    cyl(x,y+.136,z,r*.9,.058,BRONZE,8,kind=12)
    cyl(x,y+.211,z,r*1.12,.116,IRON,8,r*.45,12)
    cyl(x,y+.355,z,r*.48,.179,IRON,6,.004,12)

def _arch_screen():
    # Metalwork stays folded against the piers. Keep the full through width.
    z=3.597
    def at(x,h=0.):return (x,4.641+1.323*(1.-(x/5.79)**2)+h,z)
    for h,r in [(.0,.052),(.476,.029),(.957,.049)]:
        q=[at((j/24-1.)*5.793,h) for j in range(49)]
        for a,b in zip(q,q[1:]):beam(a,b,r,IRON,5)
    for j in range(-4,5):
        c=j*1.314
        for side in (-1,1):
            x=c+side*.196
            beam(at(x),at(x,.957),.028,IRON,5)
            for y0 in (.244,.714):
                pts=[at(c+.177*sin(k*pi/8.),y0+.214*cos(k*pi/8.)) for k in range(17)]
                _linework(pts,.018)
                _linework([at(c,y0+.189*side),at(x,y0),at(c,y0-.189*side)],.015)
            x,y,_=at(c,.937)
            initial=_scroll(x+.139*side,y+.081,z,side,.62)
            _linework([at(x,.991),initial],.016)
        cyl(c,at(c,.941)[1]+.056,z,.056,.111,BRONZE,8)
    # Central fleur-de-lis, its foot and the scrolls are readable in silhouette.
    x,y,z=at(0,.953)
    for s in (-1,1):
        _linework([(0,y+.097,z),(.58*s,y+.699,z),(0,y+1.213,z)],.032)
        for u,v,size in [(.587,.363,1.16),(.284,.727,.85),(.114,1.052,.54)]:
            t=_scroll(u*s,y+v,z,s,size)
            _linework([(0,y+.052,z),t],.026)
        _linework([(0,y+.491,z),(.209*s,y+.709,z),(0,y+1.054,z)],.019)
    cyl(0,y+.586,z,.052,1.233,IRON,8)
    _finial(.0,y+1.097,z,.073)
    for s in (-1,1):
        # A narrow fixed keeper and vertical lock rails with strap hinges.
        for z0 in [-3.391,3.604]:
            box(5.768*s,2.887,z0,.118,5.747,.139,IRON,12)
            _finial(5.768*s,5.716,z0,.091)
            for h in (1.,3.134,4.295):cyl(5.768*s,h,z0,.112,.103,BRONZE,8)
        for x,z0,z1,high,low in [(5.768,-3.39,3.61,4.34,3.63),(12.44,-3.452,3.614,4.193,3.74)]:
            # Inner side leaves stay clear of the turnstile lanes.
            for h in (.149,.503,.842,3.28):
                box(s*x,h,(z0+z1)/2,.089,.064,z1-z0,IRON,12)
            for j in range(36):
                u=z0+(z1-z0)*j/35
                top=high+(low-high)*sin(pi*j/35.)
                box(s*x,top*.5+.046,u,.04,top-.092,.038,IRON,12)
                if j:
                    beam((s*x,last,prev),(s*x,top,u),.043,IRON,5)
                    if j%2:
                        _linework([(s*x,.849,prev),(s*x,.69,u),(s*x,.525,prev),(s*x,.342,u),(s*x,.15,prev)],.018)
                if not j%5:_finial(s*x,top,u,.041)
                prev,last=u,top
        _island(s)

def _island(s):
    # Two low stone traffic islands, one glazed attendant's booth.
    x=s*6.511
    box(x,.087,.294,1.531,.191,15.469,'aeaa99',12)
    solid(x,.125,.294,1.481,.282,15.26)
    for d in (-1,1):
        u=x+s*.681*d
        for h in [.252,.852]:box(u,h,.441,.059,.055,14.882,'bda371',12)
        for k in range(8):
            v=-6.938+k*2.101
            box(u,.594,v,.071,.917,.071,BRASS,12)
            cyl(u,1.043,v,.074,.116,BRASS,7,.02,12)
            if k==7:continue
            for j in range(1,11):box(u,.537,v+.191*j,.024,.572,.026,'e4e3d3',12)
    if s>0:
        panel='39596a'
        box(x,1.42,-.406,1.476,2.67,2.825,'688086',12)
        box(x,1.896,-.406,1.498,1.305,2.855,'264759',37)
        for y,w,h,t in [(.293,1.537,.23,SLATE),(1.061,1.565,.146,panel),(1.217,1.646,.122,IVORY),
                        (2.521,1.576,.092,IVORY),(2.711,1.766,.283,panel),(2.806,1.784,.058,'98afac')]:
            box(x,y,-.406,w,h,1.518+w,t,12)
        for u in (-.746,0,.746):
            box(x+u,1.904,1.05,.05,1.231,.053,'d0d9d4',12)
        for j in range(4):
            box(x-.762,1.90,1.041-.961*j,.049,1.273,.068,'adb9b9',12)
        box(x-.76,2.238,-.406,.042,.061,2.879,TRIM_GATE,12)
        solid(x,1.433,-.406,1.538,2.83,3.061)
    # Raised barrier arms and collapsed accordion fences.
    box(x,.694,5.528,.522,1.243,.477,BRASS,12)
    box(x,1.326,5.528,.543,.109,.514,IRON,12)
    for j in range(6):box(x,.487+j*.052,5.771,.266,.015,.016,INK,12)
    beam((x-.501*s,1.14,5.528),(x+.343*s,1.14,5.528),.131,'afb8b7',8)
    for k in range(11):
        box(x-s*(.502+.014*k),1.39+.296*k,5.528,.092,.296,.109,'ba4632' if k%2==0 else TRIM_GATE,12)
    for k in range(6):
        u=x+s*(k-2.5)*.208
        box(u,.655,7.538,.067,.914,.08,BRASS,12)
        cyl(u,1.146,7.538,.062,.153,BRASS,8,.019,12)
        if k:
            for d in (-1,1):
                beam((u-s*.208,.619+d*.338,7.575),(u,.619-d*.338,7.575),.034,IRON,5)
    solid(x,.735,6.565,1.504,1.12,2.433)
    # Standing pedestrian sign, outside the clear lane by the column.
    u=7.669*s
    box(u,.745,5.511,.772,1.45,.068,'bfc5c3',12)
    box(u,.745,5.551,.703,1.364,.033,BLUE,12)
    sign('人行通道',u,.99,5.578,.148,TRIM_GATE)
    box(u,.564,5.578,.364,.055,.021,TRIM_GATE)
    for d in (-1,1):beam((u+.199*s,.564,5.585),(u+.068*s,.564+d*.129,5.585),.027,TRIM_GATE,5)
    solid(u,.748,5.511,.754,1.469,.138)

TRIM_GATE='f4f4e9'

def _turnstile(x):
    """One fixed lane separator. Metal cheeks, cap, reader and status LEDs."""
    for y,width,height,depth,tone in [(.064,.284,.128,1.614,INK),(.511,.221,.878,1.518,'97a5a6'),
                                     (.934,.257,.076,1.597,IRON),(1.016,.263,.092,1.613,'b4c1bf')]:
        box(x,y,1.966,width,height,depth,tone,12)
    for s in (-1,1):
        box(x+s*.117,.531,1.966,.018,.607,1.01,'355b67',12)
        box(x+s*.132,.539,1.966,.018,.542,.951,'6e9ca9',37)
        box(x,.539,1.966+s*.773,.18,.809,.027,BLUE,12)
        box(x,.87,1.966+s*.795,.147,.026,.024,'47caac',2)
        for h in (.32,.518,.709):
            for a in [-1,1]:
                beam((x,.044+h,1.966+s*.792),(x+.059*a,h,1.966+s*.792),.009,'e4f4ec',4)
    cyl(x,1.133,2.464,.044,.237,SLATE,8)
    box(x,1.357,2.464,.247,.321,.09,IRON,12)
    box(x,1.359,2.516,.196,.251,.027,'87c9d9',2)
    box(x,1.431,2.541,.089,.022,.013,'cef7ee',2)
    solid(x,.582,1.966,.268,1.169,1.614)

def build(order,pillar):
    rec=node('gate','南校门',0,Z)
    rec.update(front_panel=[PANEL,LINTEL],view_contacts='814528380/000.jpg · 航拍 07',
               peak=[ARCH,PEAK],top_width=WIDTH,wing_return=WING)
    for s in (-1.,1.):
        _room(s)
        for e in (-1.,1.):
            for x in (INNER,OUTER):
                order(x*s,e*(DEPTH-1.3),.041,6.16,.484,IVORY)
                solid(x*s,3.,e*(DEPTH-1.30),1.243,8.,1.243)
                box(x*s,6.391,e*(DEPTH-1.3),1.631,.556,1.608,IVORY)
        # The lateral arches run all the way from street to campus.
        _arch(s*9.994,3.115,PEAK,5.386,DEPTH-1.11,7.213,22)
        for h,r,w,d,c in [(6.98,.294,8.482,10.451,IVORY),(7.206,.149,8.694,10.681,CHALK),
                          (7.396,.184,8.458,10.38,'ebddc8'),(9.013,3.057,7.673,9.754,WALL)]:
            box(s*9.962,h,0,w,r,d,c)
        for e in (-1.,1.):
            for dx in (-1.42,0.,1.42):
                x=s*(9.889+dx)
                # Two inset fields per bay and a raised cream fillet.
                for yc,h in [(9.228,2.544),(11.307,.926)]:
                    box(x,yc,e*4.899,.861,h,.118,IVORY)
                    box(x,yc,e*4.968,.643,h-.178,.092,'e2c99c')
                    for d in (-1,1):
                        box(x+d*.356,yc,e*5.031,.044,h-.057,.067,CHALK)
                    box(x,yc-h*.5+.059,e*5.024,.773,.117,.074,CHALK)
            for x in (6.31,13.223):pillar(s*x,e*4.982,7.451,4.611,.364,CHALK,14)
    box(0,10.328,0,27.373,.723,9.747,WALL)
    for s in (-1,1):
        box(0,11.238,s*4.742,27.373,1.787,.268,WALL)
        box(s*13.514,11.247,0,.358,1.763,9.547,WALL)
    _arch(0.,6.199,ARCH,7.126,4.883,10.068)
    for e in (-1,1):
        # Width relative to the cornice is ~0.325 in both views.
        box(0,11.223,e*5.068,PANEL,LINTEL*2-22.446,.462,CHALK)
        box(0,10.374,e*5.18,PANEL+.113,.099,.356,IVORY)
        for j in (-1,1):box(j*(PANEL-.054)*.5,11.199,e*5.313,.108,1.659,.063,'e4dcd0')
    lettering.build(0.,11.233,5.302,8.185,1.067,.055,'534436','392f27')
    # The centre is a sunken service roof. Only the perimeter has the
    # full cornice profile. A solid slab here used to hide the entire well.
    level=10.866
    box(0,level-.174,0,27.21,.352,9.731,'a3a29a',12)
    rec['deck_top']=level
    rec['rim_top']=CREST
    for j in range(-5,6):box(j*2.332,level+.013,0,.055,.019,9.38,'838681',12)
    for y,w,d,h,tone in [(12.088,27.493,10.,.217,IVORY),(12.317,27.77,10.36,.245,GOLD),
                          (12.492,28.249,11.021,.201,IVORY),(12.649,28.014,10.909,.117,'dfc9a0')]:
        for side in (-1.,1.):
            rw=(w-26.478)/2;rd=(d-9.172)/2
            box(0,y,side*(d-rd)/2,w,h,rd,tone)
            box(side*(w-rw)/2,y,0.,rw,h,9.217,tone)
    # Thin rods stand at the back of the eave, visible above the coping
    # in both front-on views. Fit only the silhouette.
    for i in range(-5,6):
        x=i*2.46
        h=4.427 if i else 5.632
        cyl(x,10.984+h*.5,3.883,.031,h,'848580',7,.022,12)
        cyl(x,11.073,3.883,.084,.362,'626664',8,kind=12)
    for side in (-1,1):
        box(0,12.448,side*4.719,27.204,.895,.317,WALL)
        box(side*13.461,12.443,0.,.342,.893,9.359,WALL)
    for side in (-1,1):
        box(0,12.933,side*5.37,27.762,.53,.422,IVORY)
        box(0,CREST-.081,side*(DEPTH-.277),WIDTH,.162,.554,CHALK)
        box(13.672*side,12.926,0,.456,.541,10.886,IVORY)
        box((WIDTH/2-.274)*side,CREST-.081,0,.548,.162,DEPTH*2,CHALK)
    _arch_screen()
    # Vertical plaque on the east column. The main name retains the
    # previously traced calligraphy. The small signs use the game font.
    box(INNER,3.156,5.08,.921,4.136,.091,'806539',12)
    box(INNER,3.156,5.139,.838,4.066,.041,'e2c78f',12)
    sign('哈\n尔\n滨\n工\n业\n大\n学\n︵\n威\n海\n︶',INNER,3.162,5.174,.221,'39291b')
    for side in (-1,1):
        # Side-door glazing looks onto the pedestrian bays.
        x=13.716*side
        box(x,1.34,.161,.122,2.643,1.319,INK,12)
        box(x-side*.064,1.43,.161,.067,2.27,1.149,'33536a',37)
        box(x-side*.092,2.838,.161,.088,.321,1.413,'20445e',12)
        sign('门 卫 值 班 室',x-side*.151,2.84,.161,.144,IVORY,side*pi/2)
        for t in (-.44,.717):
            box(x-side*.126,1.378,t,.06,2.62,.075,'bdc2bf',12)
        box(x-side*.14,1.234,.583,.061,.487,.041,TRIM_GATE,12)
        # Thin paired courses and pilaster returns on the guard rooms.
        for u in [14.226,20.992]:
            for h,w,d,t in [(.49,.514,.971,SAND),(3.272,.343,4.48,'f2d9ab'),(5.563,.587,.237,IVORY)]:
                box(side*u,h,4.696,w,d,.187,t,12)
        sign('禁止鸣笛',17.188*side,4.048,4.727,.292,TRIM_GATE)
        for z in (-4.733,4.733):
            for i in range(4):
                box(side*17.812,6.295+.32*i,z,7.329,.027,.063,'c6ac84',12)
        for z in (-3.4,0,3.4):
            for x in [9.959,3.031]:
                ceiling=PEAK-.036 if x>5 else ARCH-(ARCH-7.126)*(x/6.199)**2-.024
                cyl(side*x,ceiling-.026,z,.219,.117,SLATE,12,kind=12)
                cyl(side*x,ceiling-.094,z,.158,.026,'fff0c6',12,kind=2)

    # The small lane guides sit beside the pedestrian centreline. All
    # three through routes remain open at player-capsule height.
    for s in (-1.,1.):
        for x in (8.045,9.327,10.681,11.958):
            _turnstile(s*x)
        for y in (5.144,6.736):
            box(s*17.746,y,4.713,7.318,.098,.171,IVORY,12)
        for t in [-1,1]:
            box(s*21.007,4.284,4.376*t,.248,7.583,.20,'d4c5ac',12)
    return rec
