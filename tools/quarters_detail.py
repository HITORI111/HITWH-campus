"""B03,14,02,15,08,39,40 in the repair sheet.
Resolved walls are independent from the finer skin. Unknown finishes stay
editable here; no roof number or guessed business signs on unidentified wings.
"""
from architecture import *
from quarter import KEY,TRACE,STAIRS,project
import entries,elevations as elev
from shapely.geometry import LineString
D1=KEY[3];D2=KEY[14];D5=KEY[2];ANNEX=KEY[15];EAT=KEY[8];LAB=KEY[39];SHED=KEY[40]
TYPES={
 D1:(4,13.281,'eee5d0','一公寓 · 正中梯段与西端梯段，开间按远景估计'),
 D2:(5,16.28,'ecdeb9','二公寓 · 两段错位长墙，门厅浅色竖带'),
 D5:(6,19.86,'f1ebdd','五公寓 · 分段拱廊、角窗、檐口和短面山花'),
 ANNEX:(1,4.286,'d8d3c4','窄楼 · 图版 27 里只有低矮屋面，入口与侧窗待核'),
 EAT:(2,9.56,'e7dcc0','学苑餐厅 · 转角与前台阶来自总平，立面拟合'),
 LAB:(2,8.841,'dbd8cb','陶瓷实验室 · 错台轮廓，渐退平台与檐带'),
 SHED:(2,7.65,'d1d3c7','陶瓷实验室旁小楼 · 体量及门窗拟合'),
}

def _courses(f,base,cap,tone):
    # Slightly rough coping, spaced apron vents, separate drip edge.
    f.slab(f.c,base-.951,f.length+.051,2.85,.138,tone,.053,12)
    f.slab(f.c,base+.474,f.length+.104,.115,.2,'bab6aa',.087,12)
    f.slab(f.c,cap-.284,f.length+.149,.361,.431,WHITE,.166,17)
    f.slab(f.c,cap-.511,f.length+.069,.122,.335,'aca79d',.128,12)
    parapet(f,cap,WHITE,.039,.417)

def pipe(f,x,low,high,q=.347,tone='868886'):
    # A drainage stack turns into the gutter and drains ahead of the plinth.
    beam(f.pt(x,low+.113,q+.225),f.pt(x,low+.338,q),.073,tone,7)
    beam(f.pt(x,low+.338,q),f.pt(x,high-.259,q),.072,tone,7)
    beam(f.pt(x,high-.259,q),f.pt(x,high-.096,.107),.068,tone,7)
    for y in np.arange(low+1.032,high-.29,3.162):
        f.slab(x,y,.173,.078,.193,'a3a3a1',q-.021,12)
def coping(f,low,high,q=.517):
    for x in (.207,f.length-.21):
        f.slab(x,(low+high)*.5,.369,high-low,q,WHITE,.15,17)
    for x in (.416,f.length-.408):f.slab(x,(low+high)*.5,.031,high-low,.065,'b4b1a6',.201,12)

def gable(f,h,rate=.22,rise=1.371,q=.353,base=.213):
    a=f.c
    for u in (-1.,1.):
        def pt(t,d,k):return f.pt(a+t*u*rate*f.length,h+base+(1.-t)*rise+d,k)
        # Two-sided tray, solid returns. The gable is continuous with the cap.
        A,B,C=pt(.0,-rise,q),pt(0.,0.,q),pt(1.,0,q)
        tri(*( (A,B,C) if u>0 else (C,B,A)),WHITE,17)
        A,B,C=pt(0.,-rise,-.274),pt(0.,0.,-.274),pt(1.,0.,-.274)
        tri(*( (C,B,A) if u>0 else (A,B,C)),STONE,12)
        quad(pt(.0,.034,q),pt(1.,.034,q),pt(1.,.034,-.276),pt(0.,.034,-.276),'a8a39a',12)
        for j,w in [(0.,.131),(-.212,.069)]:
            beam(pt(.0,j,q+.042),pt(1.,j,q+.042),w,TRIM if j==0 else 'cec9b7',5)
    f.slab(a,h+base,2*f.length*rate+.314,.177,.804,WHITE,.161,12)
def skylight(f,x,width,h,depth=3.31):
    # Small maintenance upstand on the inner side; roof tones are estimates.
    f.slab(x,h+.377,width,.728,depth,'b6b4a9',-depth*.5-1.821,12)
    f.slab(x,h+.786,width+.316,.111,depth+.274,'d3d0c5',-depth*.5-1.821,12)
    for j in range(max(1,int(width))):
        f.panel(x+.898*(j-(int(width)-1)*.5),h+.391,.708,.426,'647170',-1.773,12)
def register(f,x,y,span,h,dep,tone='c3c1b7'):
    f.slab(x,y,span,h,.11,'454d50',dep-.024,12)
    for j in range(5):
        f.slab(x,y+h*(j/5.-.401),span+.025,h*.094,.104,tone,dep+.071,12)
    for s in (-1,1):f.slab(x+s*span*.496,y,.062,h+.103,.081,tone,dep+.073,12)
def condenser(f,x,y,q):
    f.slab(x,y,.809,.609,.342,'d1d0c5',q+.169,17)
    for j in range(6):
        f.panel(x-.067,y+(j-2.5)*.082,.523,.037,'80878a',q+.35,12)
    for side in (-1.,1.):
        f.slab(x+.274*side,y-.34,.049,.058,.515,IRON,q+.138,12)
    beam(f.pt(x+.341,y-.128,q+.349),f.pt(x+.55,y-.437,q+.096),.021,STONE,5)

def _early(o,f,i,detail):
    # Aerials 09 and 13: pale double block with a narrow glazed spine at 2,
    # wider dark openings and a continuous capping beam behind it.
    w=f.length;h=f.h;one=i==D1
    primary=f.j==1
    num=o['levels']
    back=(f.j==3 if one else f.j in(5,7))
    short=(f.j in (0,2) if one else f.j in (0,4))
    if detail and w>10.:
        pipe(f,w-.526,f.level,h,.366)
    if not detail:
        _courses(f,f.level,h,'928779' if one else 'ac9484')
        if w>4.:coping(f,f.level+.37,h)
    if w<4:return 0
    if primary:
        e,fract,_,width,_=entries.SPECS[i][0]
        centre=w*fract
        span=7.49 if one else 6.829
    else:centre=span=0.
    if short:
        # End stairs are visible on the plan, not necessarily public doors.
        # Keep their access terraces and blank landings distinct from the foyer.
        end_stair=f.j==2 if one else f.j==4
        if end_stair:
            if not detail:
                from open_stairs import fire_escape
                fire_escape(o,f,one)
                for r in range(1,num):
                    f.pane(w*.317,r*3.201+1.51,1.121,1.681,.156,GLASS[r%6],16)
            return 1
        is_step=(not one and f.j==0)
        mid=w*(.72 if one else .531)
        if not detail:
            for sign in (-1.,1.):
                f.slab(mid+sign*1.641,h*.51,.387,h,.374,WHITE,.159,17)
            if is_step:
                x,_,z=f.pt(mid,0.,3.368)
                x+=o['pos'][0];z+=o['pos'][2]
                base=ground(x,z)-o['pos'][1]
                stair(o,x,z,5.615,1.876,.531,4,f.angle,'c3b6a5',1.51,base)
                f.slab(mid,base+3.702,5.512,.144,2.172,STONE,1.069,12)
                f.slab(mid,base+3.816,5.781,.103,2.337,WHITE,1.079,12)
                # Ground vent in the unverified stair bay. Keep the room
                # count and all signed entrances independent of this guess.
                register(f,mid,base+2.497,1.693,.536,.164)
        for r in range(1,num):
            y=r*h/num+.337
            if not detail:
                panes(f,mid-.989,mid+.989,y-.86,y+.86,2,1,.182)
                f.slab(mid,y-.933,2.401,.169,.418,WHITE,.182,17)
            else:f.window(mid,y,1.975,1.701,.441,r,1,2,16,.217)
        return 1
    if one:n=12 if primary else 13
    else:n={1:8,3:9,5:6,7:8}.get(f.j,max(1,round(w/3.341)))
    step=(w-1.447)/n
    for r in range(num):
        y=(r+.532)*h/num
        for k in range(n):
            x=.721+(k+.5)*step
            if primary and abs(x-centre)<span*.5+step*.317:continue
            L=step*(.784 if one else .567)
            H=1.987 if one else 1.864
            if detail:
                f.window(x,y,L,H,.467,r,k,3 if one else 2,16,.238)
                if not one and (k+3*f.j)%3==1 and r>0:
                    condenser(f,x-step*.341,y-.539,.48)
            else:
                if one:
                    # The light vertical joints stop at the continuous sill.
                    if r>0:f.slab(x,y,step-.053,H+.461,.164,'e7e5dd',.094,17)
                else:
                    if k%3==0:f.slab(x-step*.5, y,.178,3.294,.197,'dfc791',.086,17)
                f.pane(x,y,L,H,.204,GLASS[(k+r+f.j)%6],16)
                f.slab(x,y-H*.5-.04,L+.214,.087,.282,'c4c0b4',.189,12)
        if not detail and one:
            f.slab(f.c,(r+1)*h/num-.175,w-.299,.223,.581,WHITE,.212,17)
    if primary and not detail:
        h0=4.642
        f.slab(centre,(h+h0)/2,span,h-h0,.827,'e5d6ba' if one else 'e8e8e4',.28,17)
        for s in (-1,1):
            f.slab(centre+s*span*.491,(h+h0)/2,.511,h-h0+.3,1.148,WHITE,.542,17)
        for row in range(1,num):
            for k in range(3):
                x=centre+(k-1.)*span*.273
                y=h*(row+.577)/num
                if y<5.2:continue
                panes(f,x-.68,x+.68,y-.945,y+.941,2,1,.888,16)
            f.slab(centre,h*(row+1)/num-.144,span+.056,.198,1.191,WHITE,.542,12)
        if one:gable(f,h,.087,1.046,.569,.404)
    return n


def archivolt(f,centre,spring,r,rise,front,back,style=0):
    """Segmental arch cut around a pedestrian bay, with an actual soffit."""
    n=16 if r>=1.34 else 11
    def q(j,t,d):
        a=pi*j/n
        return f.pt(centre+(r+t)*cos(a),spring+(rise+t)*sin(a),d)
    for j in range(n):
        a,b=q(j,0,front),q(j+1,0,front)
        c,d=q(j,.188,front),q(j+1,.188,front)
        quad(a,b,q(j+1,0,back),q(j,0,back),'8a8174',12)
        quad(a,c,d,b,TRIM if j%2 else WHITE,17)
        quad(c,(c[0],spring+rise+.231,c[2]),(d[0],spring+rise+.231,d[2]),d,WHITE,17)
        if style:
            tri(f.pt(centre,spring-.063,back+.05),q(j+1,0,back+.05),q(j,0,back+.05),'283d4a',37)
            if j in (2,5,8):
                beam(f.pt(centre,spring+.009,back+.083),q(j,0,back+.081),.021,BRONZE,5)

def _envelope5():
    """Recess the lower arcade under both long elevations, preserving
    the route to the rear landing. The outer upper-floor perimeter is
    still the one in the plan, used by the chart and the cap audit.
    """
    p=orient(B[D5].simplify(.35),1)
    x,z=B[D5].centroid.coords[0]
    o=node(D5,names[D5],x,z)
    levels,H,walls,style=TYPES[D5]
    soffit=4.667
    o.update(levels=levels,roofline=H,fidelity=style,
        source='dorm-before, dorm-repair, 09, 13',
        arcade_sides=[0,5,6],thresholds=[])
    shell(o,p,soffit,H,walls,'a29d93',True)
    ground_shell=p
    # The excess length beyond the corner is deliberate. It eliminates
    # unwalkable splinters at the intersection of the two inset planes.
    for f in sides(o):
        if f.j not in o['arcade_sides']:continue
        def at(u,t):
            a,_,b=f.pt(u,0,t)
            return a+x,b+z
        slot=Polygon([at(u,d) for u,d in [(0.,.12),(f.length,.12),(f.length,-2.22),(0.,-2.22)]])
        ground_shell=ground_shell.difference(slot)
        o['thresholds'].append(dict(outline=list(slot.exterior.coords)[:-1],ceiling=soffit))
    low=min(ground(u,v) for u,v in p.exterior.coords)-o['pos'][1]-1.73
    assert ground_shell.geom_type=='Polygon' and ground_shell.is_valid
    o.update(ground_sections=[],ground_base=low)
    shell(o,ground_shell,low,soffit,'c4bba8',STONE)
    lower=o.pop('upper_tiers')[0]
    o['ground_sections'].append(lower['roof_triangles'])
    return o

def _five(o,f,detail):
    j=f.j;w=f.length;h=f.h;foot=f.level
    # Long walls, gables and two wings have different room counts. On
    # the return the last two windows are narrower than the centre ones.
    n=(16,2,12,6,1,10,4)[j]
    pier=(j in [1,4,6])
    ground_top=4.667
    pitch=(h-ground_top)/5.
    if not detail:
        parapet(f,h,WHITE,.067,.587)
        for y,b,depth,col in [(h+.119,.471,.99,WHITE),(h-.361,.114,.67,'c4bfb2'),
             (h-pitch-.021,.217,.454,WHITE),(ground_top+.139,.368,1.125,WHITE)]:
            f.slab(f.c,y,w+.261,b,depth,col,depth*.369,17)
        for s in (.139,w-.139):
            f.slab(s,(h+ground_top)/2,.291,h-ground_top,.263,WHITE,.106,17)
        if j in (1,6):
            gable(f,h,.48,1.657,.631,.73)
        if j==4:
            # A single narrow shaft of stair windows, flat perforated parapet
            # and an arched top light in the original north-side photograph.
            o['stair_windows']=[[j,.581,6]]
            f.slab(w*.581,(h+foot)*.5,3.14,h-foot,.173,'e6dfd5',.046,17)
            for k in range(18):
                f.slab((k+.5)*w/18,h+.18,.253,.32,.067,'a79d92',.287,12)
        if not pier:
            for u in (.63,w-.632):
                f.slab(u,h-.48,.224,.361,.671,STONE,.247,17)
        if j in o['arcade_sides']:
            # Shop windows sit at the rear of the arcade, separated from
            # the room grid. The broad ground arches span pairs of upper bays.
            count=8 if j==0 else (5 if j==5 else 1)
            edge=.617 if j!=6 else w*.188
            step=(w-edge*2.)/count
            for k in range(count):
                centre=edge+step*(k+.5)
                rise=.633 if j!=6 else .397
                u,_,v=f.pt(centre,0.,-.881)
                g=ground(u+o['pos'][0],v+o['pos'][2])-o['pos'][1]
                spring=ground_top-.365-rise
                if j!=6:
                    wall=f.pt(centre,0,0)
                    o.setdefault('arcade_checks',[]).append([wall[0]+o['pos'][0],wall[2]+o['pos'][2],f.dz,-f.dx])
                    archivolt(f,centre,spring,step*.5-.324,rise,.508,-.587)
                    f.slab(centre,ground_top-.064,step+.02,.172,1.053,TRIM,.021,17)
                else:
                    f.slab(centre,ground_top-.242,step+.248,.382,1.754,'933a3e',-.271,17)
                panes(f,centre-step*.5+.128,centre+step*.5-.128,g-.199,ground_top-.12,
                      max(3,round(step/1.336)),2,-2.146,16)
                f.slab(centre,g+.178,step+.126,.516,.248,'998f8a',-2.101,17)
            for k in range(count+1):
                u=edge+step*k
                a,_,b=f.pt(u,0.,-.01)
                g=ground(a+o['pos'][0],b+o['pos'][2])-o['pos'][1]-.322
                jamb(o,f,u,(g+ground_top)/2,.671,ground_top-g,1.127,-.016,WHITE)
                for yy,clr in [(ground_top-1.107,'c9c8be'),(ground_top-.796,TRIM),(g+.539,'938d80')]:
                    f.slab(u,yy,.887,.188,1.193,clr,.016,12)
            if j==6:
                for d in (-1,1):
                    f.slab(f.c+d*w*.405,1.619,w*.188,5.94,1.267,WHITE,-.184,17)
        else:
            # Side and rear at grade. No duplicate doors on the same wall.
            f.slab(f.c,(ground_top+foot-2.)/2,w+.056,ground_top-foot+2.,.177,'cabba6',.063,17)
            if j==2:
                for u in np.linspace(2.5,w-2.4,11):
                    if abs(u-w*.411)>4.3:panes(f,u-.961,u+.961,foot+.841,ground_top-.767,2,1,.243)
            elif j==4:
                f.window(w*.581,foot+2.073,1.337,1.819,.407,0,0,2,16,.154)
            elif j==1:
                register(f,w*.318,foot+2.068,1.256,1.62,.334)
    else:
        # The alternating cornice blocks and pipes are near details.
        count=max(1,round(w/.688))
        for k in range(count):
            f.slab((k+.5)*w/count,h-.139,.239,.206,.506,TRIM,.519,17)
        if not pier:
            for x in (.583,w-.583):pipe(f,x,ground_top,h,.471)
    for row in range(5):
        y=ground_top+(row+.491)*pitch
        for k in range(n):
            u=w*.581 if j==4 else 1.018+(w-2.036)*(k+.5)/n
            width=min(1.797,(w-2.036)/n*.573)
            if j==0 and k in (0,1):width=1.118
            if pier and j!=6:width=1.331
            hh=1.602 if row==4 else 1.697
            if detail:
                if row==4:
                    f.window(u,y-.209,width,hh-.491,.405,row,k,2,16,.165)
                    archivolt(f,u,y+.339,width/2,.437,.461,.246,1)
                    f.slab(u,y+.358,width,.054,.118,IRON,.31,12)
                else:
                    f.window(u,y,width,hh,.401,row,k,2,16,.167)
                    if j in (2,3) and (k+2*row)%4==0:condenser(f,u+width*.651,y-.665,.432)
            else:
                if row==4:
                    f.pane(u,y-.197,width,hh-.52,.193,GLASS[(k+row)%6],16)
                    for t in range(8):
                        def at(a):return f.pt(u+width*.5*cos(a*pi/8),y+.341+.449*sin(a*pi/8),.196)
                        tri(f.pt(u,y+.241,.196),at(t+1),at(t),GLASS[(k+row)%6],37)
                else:f.pane(u,y,width,hh,.19,GLASS[(k+row)%6],16)
    if j==6 and not detail:
        for x in (w*.25,w*.5,w*.75):
            f.slab(x,h*.573,.426,.783*h,.634,WHITE,.266,17)
            f.slab(x,h-1.99,.538,.281,.792,TRIM,.291,17)
        for row in range(5):
            f.slab(f.c,ground_top+pitch*row,w*.472,.298,.689,'deddd6',.281,17)
    return n


def _other(o,f,i,detail):
    # Only the footprint and stair positions are traced on this block.
    # Window rhythms are reversible interpretations of the adjoining campus.
    w=f.length;j=f.j;h=f.h
    dining=i==EAT;lab=i==LAB
    if not detail:
        _courses(f,f.level,h,'9b9180' if dining else '938c84')
    if w<3.34:return 0
    if detail and w>8.12:pipe(f,.412,f.level,h,.37)
    if dining:
        if j==7:return 0
        step0=(4.8 if j in (0,9) else 4.513)
        n=max(1,round((w-1.22)/step0))
        step=(w-1.47)/n
        if not detail:
            f.slab(f.c,4.411,w+.165,.612,.79,'9c7150',.372,17)
            f.slab(f.c,4.083,w+.231,.149,1.065,WHITE,.422,12)
            f.slab(f.c,h-.461,w+.591,.29,1.19,WHITE,.434,17)
            if j in (4,5,6,9):
                # A stepped dining room has a darker lower course, visible
                # below the window sills towards the foot of the incline.
                f.slab(f.c,.323,w+.02,4.946,.218,'ab9176',.091,17)
            if j in (3,5):
                for z in (.319,w-.319):f.slab(z,h*.5,.578,h,.748,WHITE,.333,17)
        for row in (0,1):
            for k in range(n):
                x=.735+(k+.5)*step
                a,_,b=f.pt(x,.0,.0)
                base=ground(a+o['pos'][0],b+o['pos'][2])-o['pos'][1]
                low=base+.924 if not row else 5.127
                high=3.959 if not row else 8.369
                l=step*.791
                if high-low<1.076:
                    if not detail:register(f,x,base+.736,max(.61,l-.76),.639,.303)
                    continue
                if detail:
                    f.window(x,(low+high)/2,l,high-low,.626,row,k,4,16,.207)
                    f.slab(x,high+.13,l+.412,.164,1.038,'e2d9c3',.598,17)
                else:
                    panes(f,x-l/2,x+l/2,low,high,4,1,.342,16)
                    f.slab(x,low-.183,l+.299,.254,.571,'cebb9e',.31,12)
                    if row and j not in (3,4):
                        f.slab(x+step*.5,4.258,.279,9.772,.589,WHITE,.291,17)
        if not detail and j==3:
            # North service apron lines on the plan. Their height and doors
            # are estimated. Do not add a second public nameplate.
            for x in (.18*w,.823*w):
                a,_,b=f.pt(x,0.,2.773)
                xx,zz=a+o['pos'][0],b+o['pos'][2]
                g=ground(xx,zz)-o['pos'][1]
                stair(o,xx,zz,4.71,1.29,.418,3,f.angle,'b9ae9e',1.49,g)
                f.slab(x,g+2.065,4.311,3.851,.636,'776454',.438,12)
                doors(f,x,g+.401,3.714,3.182,4,.806)
                f.slab(x,g+3.811,4.672,.194,2.671,'938673',1.302,12)
        return n
    if lab:
        n=max(1,round((w-1.419)/4.762))
        for k in range(n):
            step=(w-1.16)/n
            x=.58+(k+.5)*step
            if not detail:
                f.slab(x+step*.5,h*.494,.465,h,.655,'efeddf',.301,17)
            for r in range(o['levels']):
                if j==2 and abs(x-.496*w)<5.52 and not r:continue
                y=2.501+r*4.013
                if detail:
                    f.window(x,y,step*.711,2.229,.557,r,k,3,16,.244)
                    if j==1 and r==o['levels']-1:register(f,x,y+1.541,step*.631,.489,.334)
                else:
                    f.pane(x,y,step*.711,2.229,.204,GLASS[(r+k)%6],16)
                    f.slab(x,y-1.27,step,.323,.47,'aaa799',.237,12)
        if not detail:
            f.slab(f.c,3.914,w+.252,.459,.955,'8b6657',.434,17)
            if j==4:
                f.slab(f.c,3.477,w,.816,1.098,WHITE,.526,12)
                panes(f,.273,w-.271,f.level+.14,3.06,6,2,.291,16)
            if j==0:
                a,_,b=f.pt(w*.378,0,3.141)
                xx,zz=a+o['pos'][0],b+o['pos'][2]
                g=ground(xx,zz)-o['pos'][1]
                stair(o,xx,zz,3.512,1.592,.453,3,f.angle,'bcb8b1',1.512,g)
                doors(f,w*.378,g+.423,2.916,3.276,4,.599)
                f.slab(w*.378,g+3.861,4.287,.207,2.214,'757e82',1.237,12)
        return n
    if i==SHED:
        # Keep the short-volume proxy distinct from the larger labs.
        n=max(2,round(w/3.956))
        if not detail:
            for y in (3.661,h-.066):f.slab(f.c,y,w+.271,.446,.647,'8b968e',.261,17)
            if j==1:
                register(f,f.c,f.level+2.035,3.088,2.772,.149)
                f.slab(f.c,4.176,4.632,.27,2.016,'6e8389',.932,12)
        for k in range(n):
            for r in (0,1):
                if not r and j==1:continue
                x=w*(k+.5)/n
                y=5.86 if r else 2.391
                l=w/n*.682
                if detail:f.window(x,y,l,1.645,.47,r,k,2,16,.203)
                else:f.pane(x,y,l,1.645,.216,GLASS[(j+k+r)%6],16)
        return n
    n=10 if w>20 else 2
    for row in range(o['levels']):
        for k in range(n):
            x=w*(k+.5)/n
            width=min(2.47,w/n*.646)
            y=1.78+row*h/o['levels']
            if w>20 and k==1:
                if not detail:
                    f.slab(x,y,width+.462,3.536,.379,'aa9d8b',.21,17)
                    panes(f,x-.831,x+.831,y-.995,y+1.133,2,2,.419,16)
                continue
            if detail:
                f.window(x,y,width,1.994,.467,row,k,3,16,.194)
                if k%3==1:condenser(f,x-.599,y-.929,.472)
            else:
                f.pane(x,y,width,1.994,.226,GLASS[(j+k*2+row)%6],16)
                f.slab(x,y-1.111,width+.261,.161,.376,'bfbbae',.201,12)
    if not detail:
        f.slab(f.c,3.52,w+.12,.36,.75,'d1baa9',.306,12)
        if j==3:
            f.slab(w*.15,3.369,5.042,.216,2.43,'59676b',1.261,12)
            doors(f,w*.15,f.level+.084,2.987,3.2,4,.653)
    return n

def _front(o,i,detail):
    family=TYPES[i][3]
    if detail:rec=layer(o,family)
    for f in sides(o):
        if i in (D1,D2):count=_early(o,f,i,detail)
        elif i==D5:count=_five(o,f,detail)
        else:count=_other(o,f,i,detail)
        if detail and count:
            rec['walls'].append(f.j)
            rec['bays'].append(count)
    if detail:
        assert rec['walls'] and rec['verts']
        return rec

def build(i):
    levels,h,tone,name=TYPES[i]
    o=_envelope5() if i==D5 else body(i,h,levels,'2025 plan / aerials 09, 13',tone,'a2a39c' if i in (LAB,SHED,EAT) else 'a59b8e')
    no=next(k for k,v in KEY.items()if v==i)
    o.update(fidelity=name,plan_trace=TRACE[no],
        stair_evidence=STAIRS.get(no,[]),height_source='visible courses' if i in (D5,D2) else 'provisional')
    _front(o,i,False)
    x,y,z=o['pos']
    faces=sides(o)
    if i in (D1,D2,D5,ANNEX):
        entries.decorate(o,i,B[i],x,z,h,levels)
        if i==D5:
            for j,us in [(0,(.27,.61)),(5,(.48,))]:
                f=faces[j]
                for x0 in us:
                    for k in (-1,1):
                        f.slab(x0*f.length+2.117*k,h+.316,.483,.647,.719,'928f84',-2.151,12)
            for j in (1,4,6):
                f=faces[j]
                f.slab(f.c,h+.359,1.336,.634,5.695,STONE,-2.93,12)
        elif i==D1:skylight(faces[3],faces[3].length*.209,4.782,h)
        elif i==D2:skylight(faces[1],faces[1].length*.841,6.526,h)
        else:
            f=faces[1]
            f.slab(f.c,h+.1,f.length-.234,.17,11.912,'a8a294',-7.36,12)
            for k in range(7):f.slab((k+.55)*f.length/7,h+.204,.068,.081,13.139,'87867e',-7.302,12)
    elif i in (LAB,EAT):
        elev.portal(o,i)
        if i==EAT:
            # The roof has two distinct rectangles meeting at a transverse
            # line on the plan. Keep mechanical items back from the parapet.
            f=faces[3]
            for u in (6.36,17.172,27.786):
                skylight(f,u,5.174,h,6.183)
                for k in [-1.,1.]:
                    a,b,c=f.pt(u+k*1.183,h+1.243,-5.022)
                    cyl(a,b,c,.558,1.36,'7c8586',12)
                    cyl(a,b+.651,c,.673,.188,'c0c0b9',12)
            f=faces[6]
            f.slab(f.c,h+.043,f.length,.119,13.92,'9f9b91',-7.427,12)
            for k in range(13):f.slab(f.c,h+.113,f.length-.316,.025,.038,'898678',-1.135-k*1.053,12)
        else:
            import quarter_links
            quarter_links.laboratory(o)
            import housing_relief
            housing_relief.lower_lab(o)
            skylight(faces[0],faces[0].c,8.645,h,3.414)
            for j in range(3):
                a,b,c=faces[1].pt(4.725+j*6.996,h+1.248,-5.812)
                cyl(a,b,c,.464,2.472,'a8a99e',12)
                cyl(a,b+1.248,c,.589,.181,'686d6e',12)
    else:
        skylight(faces[0],faces[0].c,6.235,h)
    return o

def detail(o):
    return _front(o,int(o['id']),True)

