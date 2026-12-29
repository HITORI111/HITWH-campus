"""Small residential groups, individually keyed profiles. Geometry remains
reversible at the building level. Angles hidden by the rows are inferred.
Two classes of roof from 16, 15, 02 and 39456868193 at 00:07.5.
"""
from architecture import *
from quarters_detail import pipe,condenser,register
from geo import t,w
# primary eave index, number of long frontage groups, profile, roof tint, wall
ROW={
 287735363:(2,3,'pair','bb6647','e6e6dd'),  # 24
 287735368:(2,3,'pair','a9684b','deded3'),  # 25
 287735510:(2,2,'cell','ab5c4a','e4ded5'),  # 27
 287735569:(2,3,'strip','c16545','e1e4df'), # 29
 287735597:(2,3,'strip','b86847','ece7de'), # 30
 287735746:(0,4,'cell','b4564a','e1ded4'),  # 34
 287735763:(2,3,'cell','b4594a','e2dfda'),  # 35
 287735976:(2,4,'bay','bb5349','edede6'),   # 38
}
# The nine numbers are anchored to the specific OSM footprints; 41, 49,
# 50 are the longer strips on the garden edge. Short houses have two
# roof openings per eave, not a repeated seven-floor apartment texture.
HILL={
 288411832:(3,'c65638','e5e3cf',.49),  # 41
 288411958:(2,'c56235','e2e0d7',.475), # 43
 288412043:(2,'d16338','e7ddca',.503), # 44
 288412132:(2,'c65731','e6e4d8',.518), # 45
 288412172:(2,'c9653e','e9e3d9',.502), # 46
 288412232:(2,'bb542c','e0ded0',.46),  # 47
 288412257:(2,'ca6239','e7dfd2',.482), # 48
 288412264:(3,'c55436','e7e3da',.513), # 49
 288412330:(3,'bd5031','e9e5dc',.49),  # 50
}
TEAL='334a51';ASH='918e86';GREY='bfc4c2';LIME='f7f6e9'
def main_id(i):return i in ROW or i in HILL

def roof(o,f,i,colour,mode,n):
    # Place both sloping pitches in the true non-orthogonal ring, inset
    # the flat rear part. Sub-structure is a closed watertight cap.
    h=o['cap_y'];x,y,z=o['pos']
    verts=np.array(orient(B[i],1).exterior.coords[:4])
    a,b,c,d=np.roll(verts,-f.j,axis=0)
    L=f.length
    width=.5*(np.linalg.norm(a-d)+np.linalg.norm(b-c))
    hip=mode in ('cell','bay')
    rise=1.827 if i in ROW else 1.561
    limit=HILL[i][3] if i in HILL else (.455 if mode=='strip' else .521)
    t0=limit*width
    end=min(3.03,t0*.52)
    def point(u,v,up=0.):
        t=u/L
        p=(a*(1.-t)+b*t)*(1.-v/width)+(d*(1.-t)+c*t)*v/width
        return p[0]-x,h+.136+up,p[1]-z
    def patch(q0,q1,q2,q3,tone,kind=45):
        if np.cross(np.subtract(q1,q0),np.subtract(q2,q0))[1]<0:q0,q1,q2,q3=q3,q2,q1,q0
        quad(q0,q1,q2,q3,tone,kind)
    # A red weathering strip turns down over the front and both short ends.
    # The skyward half of 29, 24 and the hill group is grey in 7.5 and 16.
    p0,p1=point(-.249,-.332),point(L+.249,-.332)
    r0,r1=point(end,t0,rise),point(L-end,t0,rise)
    patch(p0,p1,r1,r0,colour)
    edge=point(-.247,width+.207),point(L+.247,width+.207)
    if hip:
        patch(edge[0],edge[1],r1,r0,colour)
        tri(p0,r0,edge[0],colour,45);tri(p1,edge[1],r1,colour,45)
        for v,ridge in zip(edge,(r0,r1)):beam(v,ridge,.094,'9f4435',6)
        for u in [0,L]:beam(point(u,width+.244),point(u,-.287),.118,LIME,6)
    else:
        for u,s,front in ((0,1,p0),(L,-1,p1)):
            v=end if s==1 else L-end
            ridge=r0 if s==1 else r1
            tail=point(u-.23*s,width+.207)
            rear=point(v,width+.046,.209)
            inner=point(v,t0+.081,.208)
            quad(ridge,inner,rear,tail,'ab6850',28)
            patch(front,ridge,rear,tail,colour)
            tri(ridge,rear,inner,'9f8875',17)
            beam(point(v,width-.039,.289),point(v,t0+.01,rise+.084),.079,'b59d82',6)
        patch(point(end,t0,.21),point(L-end,t0,.21),point(L-end,width,.21),point(end,width,.21),'9c9e96',12)
        quad(r0,r1,point(L-end,t0,.152),point(end,t0,.152),'ddd1b9',17)
        # The return in 15/16 is substantially lower than the roof
        # ridge. Turn the flashing onto the terrace, not over the vents.
        for v,up,depth,ink in ((t0+.119,.264,.087,'928f84'),
                               (width-.095,.311,.113,'b9b9ae')):
            beam(point(end,v,up),point(L-end,v,up),depth,ink,6)
        for k in range(n):
            u=end+(k+.5)*(L-2*end)/n
            cap=.68*width+.32*t0
            for delta in (-.67,.67):
                box(*point(u,cap+delta,.336),1.906,.18,.105,'817f75',12,f.angle)
            for j in range(4):
                box(*point(u,cap-.601,.401+.105*j),1.424,.041,.073,'626663',12,f.angle)
            box(*point(u,cap,.934),1.922,.06,1.276,'cccbc1',12,f.angle)
        for u in np.linspace(end+1.724,L-end-1.661,max(2,int(L/4.987))):
            beam(point(u,t0,.312),point(u,width-.239,.326),.054,'858581',5)
        for k in range(n):
            u=end+(k+.5)*(L-2*end)/n
            v=t0+(width-t0)*.68
            r=point(u,v,.529)
            box(*r,1.751,.587,1.196,'bcbbb0',12,f.angle)
            box(*point(u,v,.866),1.867,.112,1.244,'777c76',12,f.angle)
            cyl(*point(u+.611,v-.83,.843),.093,1.093,'908675',8)
    for r,q in ((p0,r0),(p1,r1),(r0,r1)):
        beam(r,q,.112,'a94e37',6)
    for q0,q1 in ((p0,p1),edge):
        beam(q0,q1,.134,LIME,6)
    f.slab(f.c,h-.013,L+.592,.223,.595,LIME,.079,17)
    f.slab(f.c,h-.259,L+.259,.11,.512,'b6b5a9',.104,12)
    # Thin half-round gutter and eave return. Follow the actual edge
    # even on the skewed blocks instead of aligning with the map axes.
    beam(point(-.21,-.385,-.121),point(L+.21,-.385,-.121),.064,'827768',6)
    f.slab(f.c,h+.038,L+.449,.079,.141,'ab5741',.369,12)
    # Each opening has a short vertical face, two cheeks and two roof
    # planes. Its silhouette is smaller than an additional storey.
    count=n if mode not in ('cell','pair','bay') else max(1,n-1)
    if mode in ('strip','bay'):windows=[]
    elif mode=='pair':windows=[L*(k+1)/n+u for k in range(n-1) for u in (-1.652,1.652)]
    elif mode=='cell':windows=[L*(k+1)/(count+1)for k in range(count)]
    else:windows=[L*(k+.5)/count for k in range(count)]
    o['dormer_count']=len(windows)
    for u in windows:
        span=1.346 if mode!='hill' else 1.189
        peak=1.647 if mode!='hill' else 1.445
        v=peak*t0/rise
        for s in (-1,1):
            f.slab(u+span*s*.76,h+.376,.095,1.018,1.483,'e6e4d5',-.406,17)
            tri(f.pt(u,h+peak,.24),f.pt(u,h+.73,.24),f.pt(u+s*span,h+.704,.24),LIME,17)
            patch(f.pt(u,h+peak+.071,.421),f.pt(u+s*span,h+.768,.423),
                  f.pt(u+s*span,h+.768,-v),f.pt(u,h+peak+.071,-v),colour)
            beam(f.pt(u,h+peak+.075,.442),f.pt(u+s*span,h+.769,.445),.07,TRIM,5)
            # Close the triangular cheek where a dormer emerges from
            # the slope. Stop precisely at the parent pitch.
            edge_u=u+s*span*.881
            at=(.768-.136)*(t0+.332)/rise-.332
            tri(f.pt(edge_u,h+.743,.324),f.pt(edge_u,h+.14,.324),
                f.pt(edge_u,h+.743,-at),'ddd9c8',17)
            f.slab(u+s*.614*span,h+.431,.093,.795,.127,TRIM,.391,12)
        beam(f.pt(u,h+peak+.081,.45),f.pt(u,h+peak+.081,-v),.051,'ad513b',6)
        f.slab(u,h+.411,span*1.584,.913,1.846,LIME,-.542,17)
        f.pane(u,h+.437,span*1.066,.683,.404,TEAL,16)
        f.slab(u,h+.447,.064,.797,.116,TRIM,.438,12)
    o['roof_profile']='pitched / flat terrace' if not hip else 'two pitches'
    o['ridge_u']=[f.j,round(float(t0),3),rise]

def _base(f,h):
    f.slab(f.c,f.level-.621,f.length+.009,2.573,.074,'9e958c',.011,12)
    for y,d,a,c in [(.69,.237,.154,'beb5ad'),(h,.311,.216,WHITE),(h-.16,.105,.247,'a9a69e')]:
        f.slab(f.c,y,f.length+.076,d,a,c,.065,12)
    for s in (.152,f.length-.157):
        f.slab(s,h*.516,.218,h*.971,.183,'f5f1e5',.069,17)

def _end(f,o,i,detail):
    w=f.length
    h=o['cap_y']
    if not detail:
        _base(f,h)
        for y in [.817,h-.271]:
            f.slab(f.c,y,w+.163,.166,.356,WHITE,.115,17)
    # A single slot or a blank end in both the sports field and hill
    # shots. Use a small reveal where wall-to-lane clearance is tight.
    slot=i in ROW or (i in HILL and (f.j==3 or HILL[i][0]==3))
    if slot:
        n=o['levels']
        x=w*(.584 if f.j==3 else .375)
        for k in range(n):
            y=1.292+(k+.389)*(h-1.)/n
            if detail:f.window(x,y,.893,1.318,.286,k,0,1,16,.132)
            else:f.pane(x,y,.901,1.321,.117,GLASS[(k+f.j)%6],16)
    if detail:
        pipe(f,w-.549,f.level,h,.224,'8e9392')
        register(f,.961,h-1.004,.644,.457,.104)
    return int(slot)

def _rail(f,a,b,y,q):
    for h in (.243,.987):
        f.slab((a+b)*.5,y+h,b-a,.054,.078,'736c65',q,12)
    for k in range(9):
        f.slab(a+(b-a)*k/8,y+.604,.032,.762,.047,'797c79',q,12)

def _entrance(o,f,u,wide):
    # Peg each unit to its own toe, not the grade at mid-facade.
    a,_,b=f.pt(u,0.,1.02)
    x0,y0,z0=o['pos']
    foot=ground(a+x0,b+z0)-y0
    wide=bool(wide)
    span=2.856 if wide else 2.286
    depth=1.293 if wide else .924
    top=foot+2.713
    leaf=span-.591
    f.slab(u,foot+1.143,span+.065,3.288,depth,'bcb7ab',depth*.5-.133,17)
    doors(f,u,foot+.098,leaf,2.453,2,depth+.018)
    for s in (-1.,1.):
        f.slab(u+s*(span*.5-.136),foot+1.146,.286,3.151,depth+.163,WHITE,depth*.5,17)
        f.slab(u+s*(span*.5-.136),foot+.21,.303,.685,depth+.214,'a9a197',depth*.5,12)
    f.slab(u,top,span+.498,.211,depth+1.172,'b9b4a9',depth*.5+.432,12)
    f.slab(u,top+.111,span+.618,.081,depth+1.271,'777b75',depth*.5+.449,12)
    # The gallery apron is a shallow cantilever. Support it off
    # the two cheeks; leave the physical walk and headroom intact.
    f.slab(u,top-.064,span+.457,.077,.138,'81796e',depth+1.012,12)
    f.slab(u,top-.129,span+.56,.067,.117,'f1eee2',depth+.972,12)
    f.slab(u,top-.132,.497,.043,.193,'fff0c3',depth+.51,22)
    for side in (-1.,1.):
        col=u+side*(span*.5-.155)
        beam(f.pt(col,top-.582,depth+.091),f.pt(col,top-.141,depth+.831),.048,'686457',6)
    # Short plinth follows the local walk. Keep its outside end on grade.
    f.slab(u,foot-.18,span+.263,.532,depth+.824,STONE,depth*.5+.302,12)
    o.setdefault('unit_faces',[]).append(dict(wall=f.j,point=[x0+a,z0+b],normal=[f.dz,-f.dx],toe=foot+y0,width=leaf))

def _field_side(f,o,detail):
    """B38 south face. 7.5 s resolves four repeating bays, a row of
    segmental heads and the low dark openings below the six window bands.
    No raised dormers on this roof. Repeated return depths are estimates.
    """
    from quarters_detail import archivolt
    L,H=f.length,f.h
    if not detail:
        _base(f,H)
        o['street_bays']=4
        o['window_bands']=6
        f.slab(f.c,.421,L+.01,2.663,.288,'a69c8e',.121,17)
    n=4
    step=(L-.772)/n
    pitch=(H-1.967)/6
    for j in range(n):
        # Paired projecting windows alternate with narrow set-backs.
        core=.386+step*(j+.5)
        sign0=-1. if j%2 else 1.
        if not detail:
            f.slab(core,.812,3.183,1.806,.943,'d3c9b7',.447,17)
            f.slab(core,.824,2.812,1.525,.097,'5b5e5c',.948,12)
            for k in range(5):
                f.slab(core,.313+.239*k,2.78,.033,.039,'8e8d80',1.001,12)
            for side in (-1,1):
                u=core+side*step*.491
                f.slab(u,H*.504,.25,H-.132,.462,WHITE,.204,17)
            f.slab(core,H*.528,3.224,H-.882,.555,'eae6de',.242,17)
        else:pipe(f,core+step*.481,f.level,H,.337)
        for r in range(6):
            y=1.853+pitch*r
            for idx,(pos,width) in enumerate([(-.384,.197),(-.177,.148),(.004,.116),(.17,.156),(.363,.218)]):
                u=core+sign0*pos*step
                wid=width*step
                projected=idx in (0,4)
                top=r==5
                q=(1.137 if projected else .682 if idx==2 else .256)
                if projected and not detail:
                    # A chamfered outer light and staggered balcony plate,
                    # read from 218.5 s toward the south corner of the track.
                    f.slab(u,y+pitch*.48,wid+.339,pitch+.031,.925,'c3c0b8',.429,17)
                    f.slab(u,y+.414,wid+.463,.717,1.333,WHITE,.614,17)
                    f.slab(u,y+pitch-.079,wid+.471,.189,1.446,TRIM,.637,17)
                    for side in (-1,1):
                        f.slab(u+side*(wid*.5+.086),y+pitch*.5,.161,pitch,1.057,WHITE,.461,17)
                    if r==0:
                        f.slab(u,.856,wid+.163,1.584,.694,'bab4a7',.319,17)
                        register(f,u,1.08,wid*.586,.731,.72)
                center=y+1.506
                height=1.43 if not top or projected else 1.054
                if detail:
                    f.window(u,center,wid,height,q+.189,r,idx,4 if projected else 2,16,.141)
                    if top and not projected:
                        archivolt(f,u,center+.47,wid/2,.437,q+.327,q+.128,1)
                    if projected and (r+j+idx)%5==2:
                        _rail(f,u-wid*.484,u+wid*.484,y+.206,q+.294)
                else:
                    f.pane(u,center,wid,height,q,GLASS[(r+idx+3*j)%len(GLASS)],16)
                    if not projected:f.slab(u,center-height*.5-.102,wid+.175,.153,.311,TRIM,q+.056,12)
    return n

def _long(f,o,i,detail):
    front,group,mode,r,_=ROW[i]
    L=f.length;H=f.h
    prominent=f.j==front
    if prominent and mode=='bay':return _field_side(f,o,detail)
    strip=mode in ('pair','strip')
    modules=group
    bay=(L-1.36)/modules
    pitch=(H-1.418)/6
    if not detail:_base(f,H)
    for m in range(modules):
        centre=.68+(m+.5)*bay
        core=centre+bay*(.279 if m%2 else -.251)
        if prominent and strip:
            core=centre+bay*.321
        ledge=centre-(core-centre)*.466
        long=prominent and strip
        if not detail:
            f.slab(core,H*.52,3.522,H-.676,.672,'f2eee6',.344,17)
            f.slab(core-1.916,H*.541,.871,H-.997,.279,'b5b3aa',.141,17)
            if not prominent:
                _entrance(o,f,core,True)
            else:
                register(f,ledge,.839,1.872,.575,.117)
        for k in range(6):
            level=1.33+k*pitch
            y=level+pitch*.511
            if k or prominent:
                if detail:f.window(core,y,1.594,1.317,.874,k,m,2,16,.177)
                else:f.pane(core,y,1.605,1.32,.698,GLASS[(m+2*k)%6],16)
            # Balcony strips are articulated in local coordinates. Some
            # have solid spandrels, some retain metalwork behind glazing.
            if long:
                span=bay*.681
                u=centre-bay*.137
                a=span/2
                if not detail:
                    f.slab(u,y,span,pitch+.008,.821,'bcbdb6',.386,17)
                    f.slab(u,level+.411,span+.041,.794,1.174,'eeeae5',.577,17)
                    panes(f,u-a+.04,u+a-.04,level+.852,level+pitch-.171,8,1,.84,16)
                    for v in (u-a,u,u+a):f.slab(v,y,.147,pitch,.332,WHITE,.943,17)
                    f.slab(u,level+pitch-.086,span+.152,.167,1.338,WHITE,.612,17)
                    # Thin return slot between each pair of balcony stacks.
                    f.pane(centre+bay*.457,y,1.099,1.78,.14,GLASS[(m+k)%6],16)
                else:
                    for j in range(8):
                        x=u-a+span*(j+.5)/8
                        f.glazing_bar(x,level+pitch-.598,span/8,.046,1.026,False)
                        f.glazing_bar(x-span/16,y+.353,.062,pitch-.993,.996,True)
                    if mode=='pair' and (k+m)%4==1:
                        _rail(f,u-a+.121,u-.116,level+.431,1.154)
                continue
            width=bay*.147
            for j in range(5):
                x=centre+(j-2)*bay*.191
                if abs(x-core)<2.147:continue
                projecting=prominent and ((m+j)%2==0)
                pane_width=width*(1.123 if projecting else .821)
                q=.843 if projecting else .185
                if detail:
                    f.window(x,y,pane_width,1.664,q+.253,k,j,3,16,.176)
                    if projecting and k==5:
                        from quarters_detail import archivolt
                        archivolt(f,x,y+.769,.499*pane_width,.379,q+.361,q+.091,1)
                    if k%3==1 and not projecting and (j+m)%3==0:condenser(f,x-.433,y-.843,.234)
                else:
                    if projecting:
                        f.slab(x,y,width+.573,pitch+.054,.85,'d6d6cb',.379,17)
                        f.slab(x,level+.311,width+.689,.809,.963,WHITE,.483,17)
                    f.pane(x,y,pane_width,1.664,q,GLASS[(k*3+j+m)%6],16)
                    f.slab(x,y-.933,pane_width+.198,.142,.265,WHITE,q+.062,12)
        if detail:
            pipe(f,centre+bay*.476,f.level+.012,H,.345)
    return modules


def _short(f,o,i,detail):
    # Three + four + two houses in 16. Short white gables and inward
    # stairs, not repeated institutional ribbon windows.
    n=HILL[i][0]; w=f.length; h=f.h
    front=f.j==0
    step=(w-.477)/n
    floor=h/3.
    if not detail:_base(f,h)
    for j in range(n):
        x=.238+step*(j+.5)
        narrow=i==288412043
        if front and not detail:
            f.slab(x,h*.477,2.697,h-.186,.545,'eee7d7',.26,17)
        if not front:
            # Stair windows above a unit door are short, set inward
            # and aligned to the same jambs on the two upper floors.
            # The reveal is inferred; no extra room or entrance.
            if not detail:
                f.slab(x,h*.633,1.949,h*.636,.076,'c9c4b2',.054,17)
                for side in (-1.,1.):
                    f.slab(x+.928*side,h*.635,.127,h*.639,.189,'efeadd',.095,17)
            else:
                for pos in (1,2):
                    f.slab(x,(pos+.53)*floor-1.,1.677,.126,.361,LIME,.162,12)
                f.slab(x,h-.732,1.997,.123,.328,WHITE,.15,12)
        for k in range(3):
            y=(k+.53)*floor+.061
            if not front and not k:
                if not detail:
                    _entrance(o,f,x,False)
            elif front:
                inset=.287 if narrow and not k else .0
                if not detail:
                    panes(f,x-1.229,x+1.229,y-.752,y+.947,3,1,.604-.051*bool(inset),16)
                    f.slab(x,y-1.017,2.986,.524,.947-inset,'ededdf',.431-.5*inset,17)
                else:
                    f.window(x,y+.101,2.466,1.647,.686 if inset else .826,k,j,3,16,.112 if inset else .182)
                    if k:_rail(f,x-1.3,x+1.3,y-1.123,.989)
            else:
                if detail:f.window(x,y,1.25,1.557,.344,k,j,2,16,.186)
                else:f.pane(x,y,1.25,1.56,.123,GLASS[k],16)
            for s in (-1,1):
                z=x+s*step*.287
                length=1.435 if step<10 else 1.916
                if detail:
                    f.window(z,y,length,1.597,.391,k,j,2,16,.219)
                    if k==1 and j%2 and not front:condenser(f,z+.091,y-1.096,.224)
                else:
                    f.pane(z,y,length,1.597,.12,GLASS[(j+int(s)+k)%6],16)
                    f.slab(z,y-.894,length+.231,.114,.396,'c8c1b9',.164,12)
        if detail:pipe(f,x+step*.436,f.level,h,.279,'a4a099')
    return n

def clad(o,detail):
    i=int(o['id'])
    if detail:
        rec=layer(o,'山坡住宅 · 分段坡檐和短阳台' if i in HILL else '桃苑长楼 · 临路窗带与退台')
    fs=sides(o)
    for f in fs:
        if f.j in (1,3):n=_end(f,o,i,detail)
        elif i in HILL:n=_short(f,o,i,detail)
        else:n=_long(f,o,i,detail)
        if detail:
            rec['walls'].append(f.j)
            rec['bays'].append(n)
    if detail:return rec
    if i in HILL:
        n,color,_,_=HILL[i]
        roof(o,fs[0],i,color,'hill',n)
    else:
        j,n,style,color,_=ROW[i]
        roof(o,fs[j],i,color,style,n)
    return o

def build(i):
    if i in HILL:
        # Roof extent and 3 visible storeys, not evidence of occupancy.
        levels=3;h=10.178 if HILL[i][0]==3 else 10.082
        tone=HILL[i][2];src='Aerial 16/15. Red partial pitched roof; opening positions inferred.'
    else:
        levels=6;h=19.311 if i in (287735976,287735569,287735363) else 18.95
        tone=ROW[i][-1];src='Aerial 02, 39456868193 @ 7.5 s, 358853967 @ 218.5 s; neighbouring wall type used where obscured.'
    o=body(i,h,levels,src,tone,'8b8c85')
    # Reuse the stable survey codes. A provisional group label is safer
    # than assigning an unverified street number or residence name.
    from terrace_sites import ROW as row_keys, HOUSES
    label=(dict(zip(row_keys,(24,25,27,29,30,34,35,38))) if i in ROW
           else dict(zip(HOUSES,(41,43,44,45,46,47,48,49,50))))[i]
    o['name']=('桃苑排楼' if i in ROW else '山坡红顶楼')+' · B%02d'%label
    o['fidelity']='group photographs; partial facade and pitched roof; entrance positions unconfirmed'
    clad(o,False)
    assert len(o['unit_faces'])==(HILL[i][0] if i in HILL else ROW[i][1])
    o['unit_placement']='inferred, only the building group and roof style are photo constrained'
    return o

