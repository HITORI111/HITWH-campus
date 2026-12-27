"""E and C face the same court with non-identical stair elevations.

Use the actual roof outline at each tier. The direction of the rectangular
lights, divisions at the tall stair and levels come from the two flights.
Dimensions below are image fits on the current local grid, not survey data.
"""
from architecture import *
from east_plan import C,E,F,BLUE,TANK,MOTOR
from east_wings import opening,datum,ring,IVORY,SEP,BAND,PLINTH,SHADOW,EDGE,SLATE,STEEL
from east_academic import stoop
from quarters_detail import pipe,register,condenser
from open_stairs import Landing
CHALK='f1ece1'
STRAW='e4d5af'
SAND='d5c299'
STONEGREY='939995'
ROOF='98958a'
SEAM='8a9091'
GLINT='b3c6ce'
ALLOY='536875'
SKY='5784a8'
# high/low in roof coordinates. The stair is not a fifth classroom level.
ROOMS={C:(16.083,19.348,'e9ddc5'),E:(15.841,18.637,'e8dec5')}
SHEDS={F:(7.141,10.277),BLUE:(6.312,7.719),TANK:(8.786,10.399),MOTOR:(6.233,7.703)}
IDS=set(ROOMS)|set(SHEDS)
def rowbody(i):
    h,top,col=ROOMS[i]
    edge=list(orient(B[i].simplify(.35),1).exterior.coords)
    assert len(edge)==13
    core=Polygon([edge[2],edge[3],edge[8],edge[9]])
    o=body(i,top,4,'358853967 at 56.4 s and 142.86 s; 39456868193 at 1 s',col,ROOF,(h,core))
    o['visible_courses']=4
    o['stairs_envelope']=[list(p)for p in core.exterior.coords]
    o['fidelity']='four facade courses, upper stair, railing and ground approach inferred'
    return o

def return_wall(f,h,is_c,detail):
    """Short ends have little glazing. Preserve the visible blank area."""
    x=f.c;w=f.length;east=f.j==5
    datum(f,h,detail,.418)
    n=2 if not east else 1
    if not detail:
        for s in (.342,w-.348):
            f.slab(s,h/2,.622,h,.258,IVORY,.129,17)
    for r in range(4):
        for k in range(n):
            if east and r==0:
                if not detail:register(f,x,2.679,2.231,.672,.209)
                continue
            pivot=x+(k-.5)*(w*.384) if n==2 else w*(.36 if is_c else .621)
            opening(f,pivot,(r+.55)*h/4,2.751 if n>1 else 1.709,1.642,detail,.264,3 if n>1 else 2,16)
    if detail:pipe(f,w-.841,.193,h,.322)
    return n

def wall(o,f,h,is_c,detail):
    j=f.j;w=f.length
    long=j in (4,6)
    north=j in (0,4)
    n=(7 if is_c else 5) if long else 2
    pitch=(w-1.014)/n
    datum(f,h,detail,.438,.337,True,IVORY)
    # Photographed white frames run the full height of each pale bay.
    # On C, behind the taller stair, an uninterrupted band turns the corner.
    if not detail:
        for k in range(n+1):
            u=.507+pitch*k
            breadth=.417 if k not in (0,n) else .652
            f.slab(u,.5*h,breadth,h+.213,.471,WHITE,.193,17)
            if long and k not in (0,n):
                f.slab(u,h+.331,breadth+.011,.922,.791,WHITE,.083,17)
        for k in range(1,4):
            f.slab(f.c,h*k/4,w+.034,.158,.241,SEP,.104,12)
        for k in (0,1):f.slab(f.c,h+.224+.269*k,w,.084,.297,WHITE,.017,12)
    if detail:
        for u in (.232,w-.296):pipe(f,u,.292,h,.361)
    for k in range(n):
        x=.507+pitch*(k+.5)
        for r in range(4):
            y=(r+.559)*h/4
            # Tan spandrels between the upper rectangular, lower ribbon
            # courses. Different division count on the broader bays of E.
            if is_c and not north and r in (1,2):
                width=pitch-.062
                if not detail:f.slab(x,y,pitch+.01,1.989,.583,'566775',.235,12)
                opening(f,x,y,width,1.729,detail,.673,4,37,WHITE)
            elif is_c and north and long and k==1:
                for side in (-1.,1.):opening(f,x+side*.974,y,1.211,1.784,detail,.351,2,16)
            else:
                width=min(pitch-.916,3.656 if not is_c else 2.816)
                opening(f,x,y,width,1.877 if r else 2.019,detail,.352,3 if width>2.15 else 2,16,WHITE,True)
            if detail and long and r in (1,2,3) and not (is_c and not north) and (k+r*2+int(north))%4==0:
                condenser(f,x+.636,y-1.519,.149)
        if not detail and long:
            # Pipes and individual short rooftop terminals behind the parapet.
            if k%2==0:
                f.slab(x,h+.27,1.176,.889,1.179,SEP,-1.027,12)
                cyl(*f.pt(x,h+.813,-1.027),.163,.571,EDGE,8,kind=12)
                cyl(*f.pt(x,h+1.083,-1.027),.234,.102,WHITE,8,kind=12)
            if k not in (0,n-1):
                for t in (1.11,2.481):
                    f.slab(x,h+.457,.3,.218,.788,'c5c4bd',-t,12)
                beam(f.pt(x,h+.718,-.198),f.pt(x,h+.348,-3.695),.088,WHITE,6)
    return n

def stair_face(o,f,h,H,is_c,detail):
    u=f.c;w=f.length
    north=f.j==2
    entrance=(is_c and not north)or(not is_c and north)
    # C's front is inset below three stair windows. On the facing E block
    # the narrow vertical glazing reaches the canopy and leaves a plain pier.
    datum(f,H,detail,.364,.234,True,CHALK)
    if not detail:
        f.slab(u,H*.5-.311,w-.135,H+.379,.229,STRAW,.106,17)
        for s in (-1.,1.):
            f.slab(u+s*(w*.5-.16),H*.5,.397,H+.176,.397,CHALK,.193,17)
    if entrance:
        if not detail:
            stoop(o,f,u,5.14,'C' if is_c else 'E',3.829,2.438)
            for s in (-1.,1.):
                x=u+s*(w*.5-.578)
                jamb(o,f,x,2.33,.961,5.261,1.391,.638,STRAW)
                f.slab(x,.492,1.056,.989,1.516,PLINTH,.651,12)
        if is_c:
            if not detail:
                f.slab(u,6.046,w-.343,4.18,.412,'3c4e55',.226,12)
                panes(f,.57,w-.57,4.393,7.394,8,2,.472,37,SLATE)
                f.slab(u,7.85,w,.347,.592,STRAW,.224,17)
                for v in (-1,1):f.slab(u+v*2.441,5.976,.48,4.053,.54,WHITE,.348,17)
            for k in [-1,0,1]:
                for r in [2,3]:opening(f,u+k*2.971,(r+.618)*h/4,1.776,1.954,detail,.534,2,16,WHITE,True)
        else:
            for r in range(1,4):
                opening(f,u+2.281,(r+.478)*h/4,3.496,3.517,detail,.486,3,37)
                opening(f,u-2.306,(r+.556)*h/4,.934,.697,detail,.415,1,16)
            if not detail:
                f.slab(u+.307,10.131,.353,12.129,.409,IVORY,.248,17)
                f.slab(u,4.164,w,.439,.644,SEP,.213,17)
        return 3
    if is_c:
        for k in range(7):
            opening(f,u-1.711,1.884+k*1.984,1.724,.369,detail,.489,1,37)
        for k in range(4):
            opening(f,u+3.539,2.319+k*3.869,1.474,1.758,detail,.455,2)
        if not detail:
            f.slab(u+2.352,h*.5,.316,h,.429,WHITE,.226,17)
            f.slab(u+3.572,h-.227,2.713,.351,.478,WHITE,.191,17)
            # The shallow roof over a secondary opening sits beside the stair.
            f.slab(w+2.174,3.658,5.486,.253,1.626,'798187',.825,12)
            f.slab(w+2.174,3.861,5.54,.148,1.686,CHALK,.829,12)
    else:
        for r in range(4):
            for side in (-1.,1.):
                opening(f,u+side*3.663,2.128+r*3.772,1.282,1.922,detail,.448,1)
        if not detail:
            register(f,u,H-.793,3.518,.926,.322)
            f.slab(u,h+.952,w-.431,.192,.269,WHITE,.18,17)
    if detail:pipe(f,w-.531,.349,H,.398)
    return 2

def row(o,i,detail):
    if detail:rec=layer(o,('C 楼 · 高梯间与连续窗带'if i==C else 'E 楼 · 北面入口和两侧长窗'))
    h,H,_=ROOMS[i]
    fs=sides(o)
    core=o['stairs_envelope']
    for f in fs:
        j=f.j
        if j in (0,4,6,10):n=wall(o,f,h,i==C,detail)
        elif j in (5,11):n=return_wall(f,h,i==C,detail)
        elif j in (2,8):n=stair_face(o,f,h,H,i==C,detail)
        else:
            if not detail:
                f.slab(f.c,h*.493,f.length,h+.293,.174,STRAW,.081,17)
            continue
        if detail:
            rec['walls'].append(j);rec['bays'].append(n)
    if detail:return rec
    for j in (1,3):
        f=Skin(o,j,core)
        f.slab(f.c,(h+H)*.5,f.length,H-h,.251,STRAW,.089,17)
        f.slab(f.c,H+.133,f.length+.1,.346,.297,WHITE,.118,12)
        for k in range(3):
            opening(f,3.175+k*3.976,h+1.371,1.806,1.114,False,.337,2,37)
    f=fs[2]
    f.slab(f.c,H+.059,f.length-.34,.104,11.937,SLATE,-7.131,12)
    for k in range(7):f.slab(f.c+(k-3)*1.232,H+.119,.056,.057,11.792,SEP,-7.117,12)
    if i==C:
        # Visible dark pad and a second low light court on the opposite end.
        f=fs[4]
        for off in (-1.,1.):
            f.slab(25.442,H-2.845,6.054,.776,.321,EDGE,-5.923+off*2.008,12)
        f.slab(25.442,h+.177,6.57,.453,4.813,'616a6c',-5.923,12)
    else:
        f=fs[4]
        for k in range(4):
            x=4.264+6.11*k
            f.slab(x,h+.469,2.74,.912,2.19,'b3ae9f',-4.361,12)
            register(f,x,h+.527,2.329,.556,-3.244)
    return o

def shed_body(i):
    h,H=SHEDS[i]
    upper=None
    if i==F:
        # A white raised strip of small, high openings at the rear.
        p=orient(B[F],1)
        upper=(h,p.intersection(rect(213.,160.082,256.,179.)))
    o=body(i,H if i==F else h,2 if i==F else 1,
        'aerial 03 and 56.4 s north view', 'd4d1c6' if i!=BLUE else 'b7c0c2',
        '948e84' if i not in (MOTOR,BLUE) else '4388ae',upper)
    o['roofline']=H
    o['fidelity']='industrial span and position from map, openings and attachments approximate'
    return o

def span(o,corners,h,H,surface,ribs,lights=False,arc=False,sub=(0.,1.)):
    """Ruled metal vault or folded truss roof on four as-built corners.
    Intersecting bays share the same line. Ridge/edge flanges are geometric.
    """
    A,B0,C0,D=np.array(corners)
    def crown(u):
        s=sub[0]+u*(sub[1]-sub[0])
        return (4*s*(1-s) if arc else (1.-abs(s*2-1.)))
    def pt(u,v,bias=.0):
        p=((1-u)*A+u*B0)*(1-v)+((1-u)*D+u*C0)*v
        return local(o,p[0],h+.122+(H-h)*crown(u)+bias,p[1])
    edges=18 if arc else 2
    for k in range(edges):
        s,t=k/edges,(k+1)/edges
        quad(pt(s,0),pt(s,1),pt(t,1),pt(t,0),surface,12)
        for y in (0,1):
            q=[pt(s,y),pt(t,y),pt(t,y,-(H-h)*crown(t)-.21),
               pt(s,y,-(H-h)*crown(s)-.21)]
            quad(*(q if y==0 else q[::-1]),'d0d3cc',17)
            beam(pt(s,y,.014),pt(t,y,.014),.081,STEEL,6)
    for u in (0,1):
        a,b=pt(u,0),pt(u,1)
        aa=(a[0],h-.31,a[2]);bb=(b[0],h-.31,b[2])
        quad(*([a,aa,bb,b] if u==0 else [b,bb,aa,a]),'839095',12)
    for k in range(ribs+1):
        u=k/ribs
        r=.084 if k in (0,ribs,ribs//2) else .022
        beam(pt(u,0,.014),pt(u,1,.014),r,'8094a0' if not lights else '79a6b9',5)
    if lights:
        for j in (.231,.483,.735):
            for start,stop in ((.176,.493),(.507,.816)):
                quad(pt(start,j,.051),pt(start,j+.046,.051),pt(stop,j+.046,.051),pt(stop,j,.051),GLINT,37)
                for v in (j,j+.046):beam(pt(start,v,.06),pt(stop,v,.06),.028,'b4c1bc',5)

def roofs_for(o,i):
    h,H=SHEDS[i]
    if i==BLUE:
        # Three strips. The dark cut on the west is in the roof and in
        # the wall/physics footprint; the clear service space stays open.
        a,b,c,d,e,f=orient(B[i],1).exterior.coords[:-1]
        a0=(212.841,80.58);a1=(223.452,80.687);b0=(244.656,80.888)
        d1=(223.119,110.751);c0=(244.339,110.998)
        span(o,[a,a0,e,f],h,H-.435,'3989b9',12,sub=(0.,.5))
        span(o,[a0,a1,d1,d],h,H-.435,'3989b9',12,sub=(.5,1.))
        span(o,[a1,b0,c0,d1],h,H,'378bb8',22,True)
        span(o,[b0,b,c,c0],h,H-.891,'5b97b1',8)
        # Light strips continue down the first span across the notch.
        for p in [((202.7,86.7),(212.65,86.8),(222.66,86.9)),
                  ((202.7,93.2),(212.65,93.3),(222.66,93.4)),
                  ((202.7,100.),(212.65,100.1),(222.66,100.2))]:
            for a,b in zip(p,p[1:]):
                def at(x,z,y):return local(o,x,h+.187+(H-.435-h)*(1.-abs(x-212.68)/10.56),z)
                quad(at(a[0],a[1],h+.347),at(a[0],a[1]+.883,h+.347),
                     at(b[0],b[1]+.883,h+.347),at(b[0],b[1],h+.347),GLINT,37)
    if i==MOTOR:
        a,b,c,d=orient(B[i],1).exterior.coords[:-1]
        # Photo 08 shows two pitches side by side.
        K=(231.092,208.35);R=(231.229,229.205)
        span(o,[a,K,R,d],h,H,'4ba8bc',24,False,True)
        span(o,[K,b,c,R],h,H,'51a5b6',24,False,True)
    if i==TANK:
        a,b,c,d,e,g=orient(B[i],1).exterior.coords[:-1]
        m0=(171.374,207.714);m1=(171.10,261.286);end=(195.763,261.247)
        span(o,[a,m0,m1,g],h,H-.532,'aaa59a',22)
        span(o,[m0,b,end,m1],h,H-.532,'ada89e',22)
        # Roof ridge over the long tank runs perpendicular to the west hall.
        span(o,[d,e,end,c],h,H,'afa99e',20)
        for k in range(24):
            x=153.12+k*5.042
            z=256.113+.025*(x-152.8)
            box(*local(o,x,H-.864,z),.597,.693,.627,'83827d',12)
    if i==F:
        a,b,c,d=orient(B[i],1).exterior.coords[:-1]
        # The lower production roof terminates before the taller rear face.
        span(o,[a,b,(253.38,160.102),(215.92,160.102)],h,h+.686,'a8a399',24)
        for x in (220.,224.832,241.285,246.148):
            box(*local(o,x,H+.347,168.469),2.733,.714,2.991,STONE,12)
            box(*local(o,x,H+.739,168.469),2.887,.128,3.09,STEEL,12)

def rolling(f,x,width,head,detail,base):
    face=.237
    height=head-base
    c=(base+head)*.5
    if not detail:
        f.slab(x,c,width+.327,height+.251,.171,'52606b',.086,12)
        f.recess(x,c,width,height,.114,face)
        f.panel(x,c,width-.098,height-.096,'8c9393',face-.055,12)
        f.slab(x,head+.106,width+.579,.337,.455,SEP,.192,12)
        f.slab(x,base+.143,width+.143,.381,.177,STEEL,.144,12)
        for s in (-1.,1.):f.slab(x+s*width*.504,c,.108,height+.09,.17,STEEL,.215,12)
    else:
        for y in np.arange(base+.357,head-.064,.226):
            f.panel(x,y,width-.062,.029,'606d72',face-.022,12)
        for k in range(3):
            opening(f,x+(k-1)*width*.287,base+.599*height,width*.244,.534,True,.319,1,37)
            f.pane(x+(k-1)*width*.287,base+.599*height,width*.23,.496,.277,SHADOW,37)
        f.slab(x,base+.776,.429,.095,.141,'45515b',.208,12)

def industrial(o,i,f,detail):
    j=f.j;w=f.length;h,H=SHEDS[i]
    a=Landing(o,f)
    if i==F:
        if j==2:h=H
        if not detail and j in (1,3):
            u=w-6.353 if j==1 else 6.587
            f.slab(u,(H+h)*.5,12.967,H-h,.18,CHALK,.082,17)
            f.slab(u,H,13.041,.145,.384,EDGE,.162,12)
            register(f,u,H-1.55,2.839,.706,.263)
    datum(f,h,detail,.143,.327,False,IVORY)
    if w<2.593:return 0
    pitch=6.29 if i!=TANK else 6.53
    count=max(1,round(w/pitch))
    if i==F and j==0:count=4
    if i==TANK and j==2:count=12
    gap=(w-.618)/count
    if not detail:
        for k in range(count+1):
            u=.31+k*gap
            f.slab(u,h*.477,.339,h+.367,.316,'d7d6ce',.168,17)
            f.slab(u,.284,.446,1.821,.404,PLINTH,.179,12)
        if i==TANK and j in (2,4):
            f.slab(f.c,h-1.628,w,.196,.397,WHITE,.155,12)
        for s in (.37,w-.361):f.slab(s,h-.294,.203,.997,.335,SEP,.181,17)
    for k in range(count):
        u=.306+(k+.5)*gap
        base=a.grade(u,.697)
        gate=(i==MOTOR and j==3 and k==1)or(i==F and j==0 and k in (1,3))or(
            i==BLUE and (j==5 and k==1 or j==0 and k==count-2))or(i==TANK and j in (0,5) and k==1)
        if gate:
            rolling(f,u,min(4.828,gap*.772),min(h-.833,5.652),detail,base-.046)
            continue
        if i==TANK and j in (2,4):
            # Tall vertical ribs with a short dark clerestory, not rows of classrooms.
            if not detail:
                f.slab(u,3.752,gap-.872,7.11,.132,'bfbeb5',.14,17)
                f.slab(u,3.462,gap-1.268,6.081,.173,'d1cfc5',.196,17)
            opening(f,u,h-1.159,gap*.645,.91,detail,.441,4,37,head=True)
        elif i==F and j==2:
            opening(f,u,H-1.847,gap*.421,.998,detail,.319,2,37)
            if k%2==0:opening(f,u,3.15,gap*.684,1.89,detail,.331,3)
        elif i==F and j==0:
            opening(f,u,3.77,2.776,3.112,detail,.289,3,37)
        elif i==MOTOR or i==BLUE:
            if w>8.19:
                opening(f,u,h-1.814,gap*.683,1.552,detail,.307,3,37)
            elif not detail:register(f,u,h-1.423,min(2.98,w-.544),.916,.212)
        elif w>5.94:
            opening(f,u,h-2.216,gap*.702,2.285,detail,.313,4,37)
        if detail and k%3==1:pipe(f,u-.5*gap+.312,.178,h,.357)
    return count

def create(o,i,detail):
    if i in ROOMS:return row(o,i,detail)
    if detail:rec=layer(o,'湖东路实验楼 · 独立屋跨、卷帘和高侧窗')
    for f in sides(o):
        n=industrial(o,i,f,detail)
        if detail and n:
            rec['walls'].append(f.j)
            rec['bays'].append(n)
    if not detail:
        roofs_for(o,i)
        if i==F:
            corners=[(215.93,160.09),(253.37,160.09)]
            rear=Skin(o,0,corners)
            for k in range(6):
                opening(rear,3.33+k*6.137,9.121,1.825,.721,False,.291,2,37)
            rear.slab(rear.c,10.39,rear.length,.121,.286,SEP,.101,12)
    return rec if detail else o

def build(i):return create(rowbody(i) if i in ROOMS else shed_body(i),i,False)
def detail(o):return create(o,int(o['id']),True)

def grounds(ways,paint,place):
    from north_sites import Site
    from east_wings import corners
    # Historical frame 56.4 and newer tree cover show the two facing bars
    # separated by generous planted areas. Plate 03 constrains the narrow
    # middle crossing as distinct from the two wider apron approaches.
    lane=unary_union([g.buffer(.5*w+.064) for w,g in ways if w>=6.])
    def area(p,k):paint(p.difference(lane),k)
    def walk(p,width,k=17):
        line=LineString(p)
        area(line.buffer(width*.5+.191,cap_style=2,join_style=1),9)
        area(line.buffer(width*.5,cap_style=2,join_style=1),k)
    site=Site('ce_court','C、E 楼间 · 对向门厅和树院',162.,145.,place,paint)
    site.rec['category']='academic_yard'
    area(Polygon([(143.84,120.423),(197.65,119.13),(200.26,125.56),(146.27,128.51)]),17)
    area(Polygon([(144.451,162.441),(197.807,160.759),(197.01,168.38),(145.08,169.358)]),17)
    area(Polygon([(153.217,120.962),(168.891,120.602),(168.34,141.468),(169.17,147.496),
                  (168.839,168.827),(152.98,168.96)]),15)
    walk([(127.469,144.887),(159.799,144.673),(188.535,144.023),(207.198,143.514)],5.134)
    walk([(127.469,113.632),(138.142,113.732),(143.09,118.248),(145.689,121.378)],2.883)
    walk([(144.285,105.047),(187.629,103.635),(196.714,102.34),(201.225,102.29)],3.273)
    walk([(127.51,178.523),(141.756,178.628),(143.897,184.181),(146.51,187.193)],3.681)
    walk([(141.674,102.479),(143.197,145.474),(142.983,185.41)],2.421)
    walk([(187.,125.84),(187.731,144.153),(188.004,162.648)],2.873)
    # Door-landings retain matching local grid. No fictitious extra door on
    # the lower wall where the photo merely shows a shed roof.
    for z in (128.742,132.179,135.616,153.635,157.072,160.509):
        area(rect(153.032,z-.125,168.918,z+.125),11)
    for v in [137.764,151.47]:
        for x in [151.817,170.696]:
            corners(site,x,v,1.071,5.336)
    site.bays(190.144,158.008,6,pi/2-.012,{0,2,3,4},2.923)
    site.bike_row(174.842,131.269,7,-pi/2-.017,False)
    for x,z in [(149.34,132.49),(179.112,137.84),(149.391,156.773),(191.886,136.021),
                (181.011,152.327),(138.022,128.375),(140.826,164.966)]:
        area(Point(x,z).buffer(1.665),0)
        site.tree(x,z,.868+.044*cos(x),False)
    # Truck turning space along the workshops and two small covered connections.
    walk([(191.34,78.984),(200.634,78.764),(209.617,78.927),(243.145,79.279),
          (256.97,75.523)],5.421,14)
    walk([(198.47,76.121),(198.773,114.763),(206.421,124.331),
          (206.772,175.193),(204.447,199.984),(191.275,201.996)],5.162,14)
    area(Polygon([(198.066,105.24),(212.711,104.285),(212.644,110.284),
                  (252.437,110.314),(253.987,119.899),(247.887,120.873),
                  (216.075,121.028),(210.581,133.077),(198.224,132.559)]),14)
    area(rect(212.061,118.15,215.777,172.181),17)
    walk([(192.509,189.145),(209.535,188.799),(245.717,189.818)],5.473,14)
    walk([(132.008,194.297),(146.884,194.133),(190.01,194.08),(213.718,189.486)],4.891,15)
    walk([(161.112,185.093),(161.235,207.944)],4.373,17)
    walk([(191.314,187.031),(192.153,209.044)],2.51)
    area(rect(146.12,199.405,204.447,208.366),14)
    area(rect(195.907,198.753,214.143,243.443),14)
    area(rect(210.023,231.896,257.067,237.204),14)
    walk([(230.785,186.031),(230.526,208.717)],5.127)
    site.bays(210.384,130.19,8,.013,{0,1,3,6},2.744)
    for k in range(7):
        x=150.212+k*6.642
        z=102.841-.024*x
        area(Point(x,z).buffer(1.671),0)
        site.tree(x,z,.927+.108*cos(k),False)
    site.rec['walk_line']=[[160.821,131.395],[160.962,158.78]]
    site.rec['walk_across']=[[134.907,144.723],[202.34,143.697]]
    site.report()

def prune(instances):
    for k in ['tree','goldleaf','blossom','bush','willow','pine','lamp','gardenlamp','avenue_light','bench']:
        if k not in instances:continue
        def kept(x,z):
            if 153.114<x<168.87 and 119.511<z<169.761:return False
            if 127.25<x<207.371 and 141.539<z<146.782:return False
            if 140.28<x<199.571 and 190.12<z<196.053:return False
            if 195.948<x<201.061 and 77.164<z<104.072:return False
            return True
        instances[k]=[p for p in instances[k] if kept(p[0],p[2])]
