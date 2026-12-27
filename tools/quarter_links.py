"""Low shelter, service court and secondary roof returns in the housing plan."""
from architecture import *
from quarters_detail import register,pipe,skylight,archivolt
from shapely.affinity import rotate
import entries
TINY=1226934978
CENTRE=6302554

def _pavilion_axis():
    # Follow both long edges of the recorded extent. The drawing labels
    # the garden, not the number of roofs or the precise column positions.
    p=orient(B[TINY].simplify(.35),1)
    corners=np.asarray(p.exterior.coords[:4])
    ends=[(corners[0]+corners[3])*.5,(corners[1]+corners[2])*.5]
    centres=[tuple(ends[0]*(1.-t)+ends[1]*t) for t in (.214,.5,.786)]
    return p,ends,centres

def cover():
    p,ends,centres=_pavilion_axis()
    x,z=p.centroid.coords[0]
    o=node(TINY,'三元亭 · 位置参考',x,z)
    o.update(levels=1,fidelity='three separate pavilions proposed; footprint, post spacing and form estimated',
        evidence='B75 repair plan names the vicinity only, OSM shelter extent',
        passage=list(p.exterior.coords)[:-1],base_y=0.,cap_y=5.2,roofline=5.2,
        pavilion_count=len(centres),
        pavilions=[],walk_surfaces=[],test_span=[q.tolist()for q in ends])
    for j,(cx,cz) in enumerate(centres):
        u,v=cx-x,cz-z
        side=5.18
        e=side*.5
        deck=ground(cx,cz)-o['pos'][1]+.103
        top=deck+3.154
        area=rect(cx-e,cz-e,cx+e,cz+e)
        assert p.covers(area)
        # One load-bearing ring per pavilion. No invisible continuous
        # volume in the gaps. The small upper returns also block flight.
        shell(o,area,deck+2.716,top,'776058','6c5562',not j)
        o['pavilions'].append(dict(center=[cx,cz],side=side,deck=deck,peak=top+.863))
        o['walk_surfaces'].append(dict(center=[cx,cz],span=[side,side],y=o['pos'][1]+deck,yaw=0.,slope=0.))
        box(u,deck-.146,v,side,.291,side,'c9c3b7',12)
        for sx in (-1,1):
            for sz in (-1,1):
                px,pz=u+sx*2.118,v+sz*2.118
                cyl(px,deck+1.386,pz,.159,2.735,'725845',12,.133)
                solid(px,deck+1.382,pz,.332,2.762,.332)
        corners=[(u+a*e,top,v+b*e)for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)]]
        apex=(u,top+.863,v)
        for i,q in enumerate(corners):
            tri(q,corners[i-1],apex,['6a5361','715a66','62505e','765c67'][i],12)
        for level in range(3):
            w=side*(1.-(level+1.)/4)
            shell(o,rect(cx-w*.5,cz-w*.5,cx+w*.5,cz+w*.5),top+level*.205,top+(level+1)*.205,'6a5361','6a5361')
    o['roofline']=max(e['peak'] for e in o['pavilions'])
    return o

def cover_detail(o):
    rec=layer(o,'三元亭 · 亭檐与柱座，数量与尺度暂拟')
    rec.update(pavilion_count=3,fidelity='projected centres and detail dimensions estimated')
    for i,r in enumerate(o['pavilions']):
        cx,cz=r['center'];x,z=cx-o['pos'][0],cz-o['pos'][2]
        y=r['deck'];e=r['side']*.5
        points=[(x+sx*e,y+3.154,z+sz*e) for sx,sz in [(-1,-1),(1,-1),(1,1),(-1,1)]]
        apex=(x,r['peak'],z)
        for k,q in enumerate(points):
            b=points[k-1]
            beam(q,b,.061,'443d43',8)
            beam(q,apex,.052,'453843',8)
            for j in range(1,10):
                t=j/10
                edge=tuple(q[u]*t+(1-t)*b[u]for u in range(3))
                beam(edge,apex,.019,'8f7277',5)
        for sx in (-1,1):
            for sz in (-1,1):
                px,pz=x+sx*2.118,z+sz*2.118
                cyl(px,y+.169,pz,.227,.342,'928a7e',12,.196)
                cyl(px,y+2.616,pz,.242,.214,'694c3c',12,.271)
                for a,b in [(sx,0),(0,sz)]:
                    beam((px,y+2.091,pz),(px-.692*a,y+2.727,pz-.692*b),.061,'77513b',6)
        for s in [-1,1]:
            box(x,y+2.915,z+s*e,2*e+.06,.076,.082,'8b6c58',12)
            box(x+s*e,y+2.915,z,.082,.076,2*e+.06,'8b6c58',12)
        rec['walls'].append(i)
    return rec

def garden(place,paint,path):
    p,ends,centres=_pavilion_axis()
    paint(p.buffer(.32),9)
    paint(p,15)
    path([tuple(q)for q in ends],2.813,17)
    for cx,cz in centres:paint(rect(cx-2.648,cz-2.648,cx+2.648,cz+2.648),15)
    for x,z in [(-421.5,-232.0),(-421.,-239.2),(-386.,-232.2),(-386.4,-239.4),(-409.,-244.2),(-397.,-244.2)]:
        place('bush',x,z,.58,(x+z)*.11)

def _through_ends(o,f):
    """Two short changes of level around a shared, unobstructed landing.
    The repair plan only constrains the pads. The east end must stay short
    of the registered road, the inside return is inferred from snow/20.
    """
    west=f.j==0
    reach=4.463 if west else 2.766
    width=6.973
    def at(q,u=.0):
        x,_,z=f.pt(f.c+u,0.,q)
        return x+o['pos'][0],z+o['pos'][2]
    def base(q):
        return min(ground(*at(q,u))-o['pos'][1] for u in np.linspace(-width*.5,width*.5,7))
    inside=LineString(B[CENTRE].interiors[0]).distance(Point(at(0)))
    top=.224
    first,last=base(reach),base(-inside-1.415)
    run=.89
    stair(o,*at(reach),width,run,top-first,2,f.angle,'c2b7a8',reach-run+inside,first)
    stair(o,*at(-inside-1.415),width,.809,top-last,2,f.angle+pi,'c2b7a8',.607,last)
    for s in (-1.,1.):
        u=f.c+s*(width*.5+.152)
        for j in range(2):
            d=reach-(j+.5)*run/2.
            h=first+(top-first)*(j+1)*.5+.125
            f.slab(u,h-.251,.284,.502,run*.5+.022,'a79c91',d,12)
        f.slab(u,.119,.286,.458,reach-run+.036,'aaa094',(reach-run)*.5,12)
        f.slab(u,.354,.325,.061,reach-run+.052,'ded1c2',(reach-run)*.5,12)
        solid(*f.pt(u,.121,reach*.5),.28,.464,reach,f.angle)
    o.setdefault('court_landings',[]).append(dict(end='west' if west else 'east',
          exterior=at(reach),interior=at(-inside-1.415),deck_height=top,width=width))

def _gallery(o,f,detail=False):
    """B76 courtyard hypothesis, after the two-storey court in snow/20.
    Full-width lower opening through both short sides. Keep the two
    balconies at the ends joined to both long sides without crossing the sky.
    """
    short=f.length<26.
    edge=1.764
    inset=edge if short else 0.
    lo,hi=inset,f.length-inset
    W=hi-lo
    start,stop=edge,f.length-edge
    n=4 if short else 16
    step=(stop-start)/n
    if detail:
        # The fine iron bars are the only part of the railing that can
        # disappear in the distant setting. Both handrails stay continuous.
        count=round((stop-start)/.136)
        for j in range(count):
            u=start+(j+.5)*(stop-start)/count
            f.panel(u,4.481,.036,.857,'38434a',edge+.011,12)
        for k in range(n+1):
            u=start+k*step
            f.slab(u,7.247,.219,.264,1.824,'ebe2d0',.854,17)
            if k%2==0:
                f.slab(u+.455,7.281,.481,.042,.426,'fff8de',.98,2)
                f.slab(u+.455,3.479,.432,.042,.396,'fff8de',.967,2)
        return
    for top in (3.831,7.557):
        f.slab(f.c,top,W+.035,.449,edge+.114,'e3dbc9',edge*.5,17)
        f.slab(f.c,top-.247,W+.016,.054,.196,'ad9e84',edge-.041,12)
        f.slab(f.c,top+.23,W+.042,.062,edge+.191,'d3c9b9',edge*.5,12)
    f.slab(f.c,4.991,stop-start+.09,.068,.086,IRON,edge,12)
    f.slab(f.c,4.877,stop-start+.064,.035,.054,IRON,edge,12)
    f.slab(f.c,4.117,stop-start+.064,.055,.078,IRON,edge,12)
    for j in range(n*2+1):
        u=start+j*step*.5
        f.slab(u,4.541,.061,.974,.069,IRON,edge,12)
    for j in range(n):
        u=start+(j+.5)*step
        if j%4==1 or short and j==3:
            doors(f,u,4.077,1.271,2.382,1,.103)
        else:
            sash(f,u,5.547,1.617,1.55,.269,2)
        if j%2==0:
            f.slab(u-step*.5,5.827,.258,3.539,.309,'e1d7c0',.109,17)
        if short:continue
        f.slab(u-step*.5,1.817,.334,3.711,.477,'e5dcc6',.189,17)
        f.slab(u-step*.5,.394,.395,.571,.504,'a9a094',.202,12)
        if (j+f.j)%5 in (0,2):
            doors(f,u-.451,.226,1.277,2.458,2,.123)
            sash(f,u+.816,1.906,.838,1.247,.254,1)
        elif (j+f.j)%5==3:
            doors(f,u,.226,step-.438,2.651,3,.097)
            # No readable shop names have been identified in the frame.
            f.slab(u,3.124,step-.285,.404,.488,'4c6159',.179,12)
        else:
            sash(f,u,2.104,1.872,1.427,.278,2)
            f.slab(u,.831,1.868,1.043,.089,'615e57',.072,12)
            f.panel(u,.836,1.728,.926,('778079','6b858a','707884')[j%3],.128,12)
    if short:
        for side in (-1.,1.):
            u=f.c+side*5.31
            sash(f,u,2.081,1.416,1.436,.23,2)
        return
    # Edge of the raised pavement, clear of the main walking line. Its
    # support follows the host even when the service building is moved.
    run=.584
    ledge=1.128
    foot=edge+.137
    mid=f.pt(f.c,0,foot)
    xx,zz=mid[0]+o['pos'][0],mid[2]+o['pos'][2]
    base=min(ground(a+o['pos'][0],b+o['pos'][2])-o['pos'][1]
             for a,_,b in (f.pt(u,.0,foot) for u in (1.,f.c,f.length-1.)))
    stair(o,xx,zz,f.length-.36,run,.224-base,2,f.angle,'bcae9d',ledge,base)
    for u in (1.22,f.length-1.22):
        pipe(f,u,.241,7.367,.348)
    # Leave the west-east line unfurnished, even if future imagery moves
    # the benches to the opposite side of the court.
    if f.j==0:
        for u in (8.51,21.271,34.17,46.923):
            q=3.487
            x,_,z=f.pt(u,0,q)
            y=ground(x+o['pos'][0],z+o['pos'][2])-o['pos'][1]
            cyl(x,y+1.5,z,.054,3.11,IRON,8)
            cyl(x,y+.319,z,.092,.676,IRON,8,.075)
            solid(x,y+1.538,z,.177,3.154,.177)
            for side in (-1.,1.):
                dest=f.pt(u,y+3.127,q+.458*side)
                beam(f.pt(u,y+2.968,q),dest,.04,IRON,6)
                beam(dest,f.pt(u,y+3.013,q+.496*side),.041,IRON,6)
                cx,cy,cz=f.pt(u,y+2.913,q+.496*side)
                cyl(cx,cy,cz,.149,.192,'fff0d0',10,.134,2)
                cyl(cx,cy-.134,cz,.056,.083,'fff0d0',10,.151,2)
    else:
        for u in (17.791,21.152):
            q=3.844
            x,_,z=f.pt(u,0,q)
            y=ground(x+o['pos'][0],z+o['pos'][2])-o['pos'][1]
            wood='8f4031'
            for k in range(7):
                f.slab(u,y+.75,1.912,.058,.112,wood,q+(k-3)*.119,28)
            for side in (-1.,1.):
                seat=q+side*.873
                for k in range(4):f.slab(u,y+.416,1.793,.056,.103,wood,seat+(k-1.5)*.109,28)
                for t in (-.775,.775):
                    f.slab(u+t,y+.332,.093,.789,.095,wood,q+side*.307,28)
                    f.slab(u+t,y+.203,.085,.481,.433,wood,seat,28)
                for k in range(13):
                    f.slab(u+(k-6)*.139,y+.692,.069,.511,.056,wood,seat+side*.193,28)
                f.slab(u,y+.936,1.794,.072,.079,wood,seat+side*.193,28)
                solid(*f.pt(u,y+.445,seat),1.806,.996,.454,f.angle)
            solid(x,y+.346,z,1.912,.827,.846,f.angle)

def arcade(o):
    """B76. Light rim, stepped end friezes and a continuous open well.
    Retain the through street and omit unverified shop names.
    """
    c=sides(o)
    for f in c:
        f.slab(f.c,3.819,f.length+.032,.378,.687,'e5ded2',.345,17)
        f.slab(f.c,3.58,f.length+.103,.117,.64,'716358',.362,12)
        f.slab(f.c,7.294,f.length+.146,.081,.261,'dfd3b9',.36,12)
        parapet(f,7.63,TRIM,.064,.541)
        if f.j in (0,2):
            _through_ends(o,f)
            # Four large terminal lights in the east elevation in 09 / 13.
            for u in (.467,f.length-.467):
                f.slab(u,4.184,.794,8.012,.916,WHITE,.287,17)
            f.slab(f.c,7.62,11.923,.392,1.083,WHITE,.394,17)
            for side in (1,-1):
                u=f.c+side*5.841
                f.slab(u,5.686,.565,4.016,.754,'ece5d4',.495,17)
            f.slab(f.c,7.812,f.length+.139,.63,.724,TRIM,.244,17)
            for k in range(4):
                x=f.c+(k-1.5)*2.783
                f.slab(x,5.746,2.778,3.649,.15,'e2ddce',.502,17)
                f.pane(x,5.684,1.924,1.669,.624,GLASS[(k+2)%6],16)
                archivolt(f,x,6.453,.954,.467,.953,.674,1)
            for s in (-1.,1.):
                x=f.c+s*4.698
                jamb(o,f,x,1.817,.742,3.882,1.636,.774,'ded7c8')
                f.slab(x,.146,.861,.726,1.748,'988e7e',.774,12)
                f.slab(x,3.431,.842,.324,1.837,'eee5d9',.851,17)
        else:
            for s in (.214,.751):
                u=f.length*s
                f.slab(u,5.897,5.117,4.288,.829,'dfd7c7',.42,17)
                panes(f,u-2.142,u+2.142,4.634,6.907,3,1,.946,16)
                f.slab(u,8.111,5.447,.175,1.106,TRIM,.446,17)
                f.slab(u,4.102,5.273,.389,1.523,TRIM,.619,17)
            if f.j==3:
                # The small southern projection is distinct from the
                # two public portals. A single threshold without a sign.
                u=f.length-5.374
                x,_,z=f.pt(u,0.,3.562)
                x+=o['pos'][0];z+=o['pos'][2]
                bottom=ground(x,z)-o['pos'][1]
                stair(o,x,z,5.704,1.191,.224-bottom,3,f.angle,'c4b9a9',2.096,bottom)
                f.slab(u,1.766,5.756,3.856,.247,'e0d7c4',.331,17)
                doors(f,u,.224,3.658,2.726,4,.474)
                f.slab(u,3.297,5.853,.181,2.516,'d7d3c8',1.131,12)
                for side in (-1.,1.):
                    xx=u+side*2.678
                    jamb(o,f,xx,1.712,.281,3.038,.284,2.163,'d7d3c8')
                    beam(f.pt(xx,.963,2.223),f.pt(xx,bottom+.735,3.531),.041,METAL,6)
                    f.slab(xx,bottom+.356,.083,.789,.083,METAL,3.531,12)
    # The two longer sides and two upper returns enclose an open well.
    inner=list(orient(B[CENTRE],1).interiors[0].coords)
    for j in range(4):
        _gallery(o,Skin(o,j,inner))
    o.update(fidelity='2 floors and through street observed. Plan rim traced. Internal fit provisional.',
             gallery_basis='Snow 20: courtyard attribution tentative, railing, shop fronts and seating estimated',
             court_size=list(np.round([c[1].length,c[0].length],3)),
             light_well=list(np.round([max(LineString(seg).length for seg in zip(inner,inner[1:])),min(LineString(seg).length for seg in zip(inner,inner[1:]))],3)))
def extra(o):
    rec=layer(o,'大服 · 内廊、端墙及横向门厅')
    inner=list(orient(B[CENTRE],1).interiors[0].coords)
    for j in range(4):_gallery(o,Skin(o,j,inner),True)
    for f in sides(o):
        rec['walls'].append(f.j)
        if f.j in (0,2):
            for k in range(4):
                x=f.c+(k-1.5)*2.783
                f.window(x,5.672,1.943,1.673,.921,1,k,3,16,.269)
        else:
            for i in range(32):
                f.slab(f.length*(i+.5)/32,7.788,.086,.387,.468,'c5c0ae',.213,12)
        for x in (.93,f.length-.984):pipe(f,x,f.level,7.886,.488)
    return rec


def returns34(o,i):
    """Entrance wall at Three has one continuous band across the door.
    Four has a high projecting centre and an unusually shallow canopy.
    Do not extend the generic entrance cladding through these bands.
    """
    fs=sides(o)
    is3=i==174336460
    f=fs[1 if is3 else 3]
    h=o['cap_y']
    o.update(source='dorm-before / dorm-repair, central stair',reference_count=18 if is3 else 16)
    if is3:
        # A continuous railing about one bay behind the main coping and
        # the small centre pediment on the roof.
        for j in (1,3):
            g=fs[j]
            for x in (1.239,g.length-1.189):pipe(g,x,g.level,h,.79)
            for t in (.328,.689):
                g.slab(t*g.length,h+.102,.22,.211,12.378,'aca494',-6.482,12)
        g=fs[3]
        for a in np.linspace(1.746,g.length-1.705,9):
            g.slab(a,h+.317,.542,.681,.782,'bcb6ac',-1.89,12)
            g.slab(a,h+.681,.694,.067,.863,'8c8a86',-1.89,12)
    else:
        # The original east end has six tall stair lights next to a column
        # of short horizontal ones. Mask the generic wrap on this end.
        e=fs[0]
        o['stair_windows']=[[0,.402,6]]
        e.slab(e.c,(h+e.level-.4)*.5,e.length+.043,h-e.level+.4,.293,'e4d3b2',.124,17)
        for row in range(6):
            level=(row+.509)*h/6.
            e.window(e.length*.402,level,1.23,1.89,.474,row,0,2,16,.149)
            e.window(e.length*.232,level+.297,1.75,.71,.472,row,1,2,16,.145)
            if row>0:
                e.slab(e.c,h*row/6,e.length+.094,.104 if row>1 else .252,.492,WHITE,.189,17)
        for k in range(19):
            e.slab((k+.5)*e.length/19,h+.212,.263,.364,.118,'aca99b',.292,12)
        # Cornice steps around the central bay. Conceal the old
        # one-dimensional entry strip with the four openings on the riser.
        f.slab(f.c,10.811,f.length,15.034,.535,'e8d6b7',.601,17)
        for k in range(4):
            u=f.length*(k+.5)/4
            f.pane(u,5.118,1.328,1.683,.924,GLASS[(k+3)%6],16)
        for g in [fs[k]for k in (1,5,7)]:
            pipe(g,.711,g.level,h,.836)
            pipe(g,g.length-.683,g.level,h,.836)
            if g.j==7:
                for t in (.19,.826):
                    g.slab(g.length*t,h+.214,.173,.392,12.903,STONE,-6.477,12)
                    skylight(g,g.length*t,3.281,h,2.82)
        fs[3].slab(f.c,h+.684,2.647,.412,4.29,STONE,-2.763,12)
    # Porch, narrow classical capitals and return in the plan. The number
    # sign, frames and one active door belong to entries.decorate.
    x,z,r=entries.frame_at(i,*entries.SPECS[i][0][:2])
    landing=entries.Local(x,z,r,*o['pos'])
    width=entries.SPECS[i][0][3]
    for k in (-1,1):
        u=k*(width*.5-.359)
        p=landing.p(u,2.214,2.383)
        cyl(*p,.212,3.504,'f0efe6',12,.182,17)
        solid(*p,.408,3.508,.412,r)
        for ry,h0,rad in [(.52,.21,.338),(.748,.143,.294),(3.516,.113,.284),(3.661,.076,.366)]:
            cyl(*landing.p(u,ry,2.383),rad,h0,'e8e2d9',12,kind=12)
    landing.slab(0,4.341,1.617,width+1.411,.147,2.971,TRIM,12)
    if not is3:
        for j in range(7):
            landing.slab((j-3)*.87,3.492,2.571,.557,.109,.657,WHITE,12)

def six(o):
    """B13. Use only the original end walls, before the proposed works."""
    import dormsites as ds
    h=o['cap_y'];o['end_layout']='dorm-lifts: before photos, east and south landings'
    import housing_relief
    for face in sides(o):
        if face.j in (0,10):housing_relief.gallery(o,face,False)
    for f in sides(o):
        if f.j in (1,9):
            w=f.length
            s=.531 if f.j==1 else .611
            # One narrow vertical stair strip on either gable. At the south
            # end two lines of windows return around the corner to the flank.
            f.slab(f.c,h*.484,w+.083,h*1.08,.363,'e4d5b2',.134,17)
            # Vertical reveal in the plaster, dark narrow stair windows.
            o.setdefault('stair_windows',[]).append([f.j,s,6])
            f.slab(w*s,(h+f.level)*.5,2.243,h-f.level,.094,'d4cab0',.351,17)
            for sign0 in (-1,1):
                f.slab(w*s+1.14*sign0,(h+f.level)*.5,.171,h-f.level,.449,WHITE,.474,17)
            for j in range(6):
                yy=o['base_y']+(j-.54)*3.14 if j else f.level+1.84
                f.window(w*s,yy,1.086,1.893,.631,j,0,2,16,.182)
            for low in (3.711,h-5.131,h-.067):
                f.slab(f.c,low,w+.238,.233,.794,TRIM,.264,12)
            for side in (-1.,1.):
                a=1.122 if side<0 else w-1.122
                if f.j==1:
                    for row in range(5):
                        y=o['base_y']+(row+.511)*3.14
                        f.slab(a,y,2.094,2.832,.32,'cec7b6',.254,17)
                        f.pane(a,y,1.976,2.165,.428,GLASS[row],16)
                        f.slab(a,y-.913,2.236,.277,.59,WHITE,.282,17)
                pipe(f,a+side*.831,f.level,h,.633)
        if f.j in (8,10):
            # Use a small shadow reveal to read the long wings as
            # groups of rooms and circulation bays.
            for u in np.linspace(4.23,f.length-4.148,8):
                a,_,b=f.pt(u,0.,.44)
                x=a+o['pos'][0];z=b+o['pos'][2]
                if abs((x-ds.CX)*ds.C+(z-ds.CZ)*ds.S)<6.25:continue
                pipe(f,u,ground(x,z)-o['pos'][1],h,.782)
            for k in range(9):
                u=9.363+k*(f.length-18.52)/8
                f.slab(u,h+.087,.139,.173,6.767,'a79976',-3.941,12)
                if f.j==10:
                    for xx in (u-.431,u+.486):
                        cyl(*f.pt(xx,h+.42,-1.747),.157,.886,'817e76',8)
                        cyl(*f.pt(xx,h+.907,-1.747),.267,.108,'bcbcb6',8)
    wx,wz=ds.plan(-66.08,8.64)
    xx=wx-o['pos'][0];zz=wz-o['pos'][2]
    for j in range(48):
        def p(k,y,r):
            a=2*pi*k/48.
            return xx+r*cos(a),y,zz+r*sin(a)
        beam(p(j,h+.731,8.752),p(j+1,h+.731,8.752),.075,TRIM,6)
        quad(p(j,h+.472,8.694),p(j,h+.711,8.694),p(j+1,h+.711,8.694),p(j+1,h+.472,8.694),'b4aa9b',12)
    cyl(xx,h+.592,zz,2.247,.221,'a6aca9',32,kind=12)
    cyl(xx,h+.748,zz,1.993,.182,'697a81',32,kind=37)
    for j in range(5):
        beam(p(j*4.8,h+.858,1.993),p(j*4.8+24,h+.858,1.993),.024,IRON,5)


def arrival(place,paint,ways):
    from north_sites import Site
    from shapely.geometry import Polygon
    street=unary_union([r.buffer(w*.5+.167)for w,r in ways if w>=6])
    for i,count,back in [(174336460,10,7.864),(174336461,13,11.939)]:
        x,z,angle=entries.frame_at(i,*entries.SPECS[i][0][:2])
        f=entries.Local(x,z,angle,0,0,0)
        s=Site('court-'+str(i),names[i]+' · 楼前停车区',x,z,place,paint)
        s.rec['evidence']='dorm-before: bicycle apron and yellow guidance mesh. Counts and position provisional.'
        def floor(v,kind):
            p=Polygon([f.plan(u,d)for u,d in v]).difference(street)
            paint(p,kind)
        left=-22.152 if i==174336460 else -15.25
        floor([(left,-1.58),(18.673,-1.58),(18.673,back-4.19),(11.557,back),(left+4.457,back),(left,back-2.17)],15)
        if i==174336460:
            floor([(-7,4.3),(8,4.3),(8,9.8),(-7,9.8)],14)
            for d in [4.365,8.579]:
                s.outline(LineString([f.plan(-5.962,d),f.plan(6.01,d)]),.082,'d0ab6a')
            for k in range(6):
                u=-6.+2*k
                for end in (-1.,1.):
                    a=u+(2 if end<0 else 0.)
                    s.outline(LineString([f.plan(a,4.412),f.plan(a+end*2.,8.55)]),.063,'d1ad6f')
            col=[(-14.67,3.111,9),(7.411,3.412,8)]
        else:
            col=[(4.947,2.619,10),(5.291,5.383,8),(-11.38,2.439,5)]
        for u,d,n in col:
            corners=[f.plan(u0,k) for u0 in [u-.36,u+(n-1)*.903+.36] for k in (d-1.038,d+1.038)]
            assert not Polygon([corners[t]for t in (0,1,3,2)]).intersects(street),i
            pos=f.plan(u,d)
            s.bike_row(*pos,n,angle-pi*.5,electric=False)
            for j in range(n+1):
                x0=u+(j-.5)*.903
                s.outline(LineString([f.plan(x0,d-.921),f.plan(x0,d+.961)]),.063,'efeee4')
            s.outline(LineString([f.plan(u-.43,d+.96),f.plan(u+(n-.5)*.903,d+.96)]),.087,'f1e9d5')
        s.report()


def drum(o):
    """Raised circular edge and central bay seen in the new layout study.
    No roof or wall below the clearance of the through passage at Six."""
    import dormsites as ds
    x0,y0,z0=o['pos'];h=o['cap_y']
    base=o['base_y']
    cx,cz=ds.plan(-66.08,8.64)
    def point(j,d,y):
        t=tau*j/56.
        return cx-x0+cos(t)*d,y,cz-z0+sin(t)*d
    for j in range(56):
        for y,d in ((1.814,.108),(2.011,.132)):
            beam(point(j,8.403,h+y),point(j+1,8.403,h+y),d,WHITE,6)
        if j%4==0:beam(point(j,8.403,h+.438),point(j,8.403,h+1.91),.085,WHITE,6)
    for end in (False,True):
        z=14.968 if end else .0
        def p(u,y,d):
            x1,z1=ds.plan(u,z+(d if end else -d))
            return (x1-x0,y,z1-z0)
        for side in (-1,1):
            box(*p(side*4.168,(base+h)/2,.746),.498,h-base,.899,WHITE,17,ds.ANG)
        for j in range(6):
            left,right=-3.986+j*1.329,-3.986+(j+1)*1.329
            def d(u):return .953+.866*(1.-(u/4.0)**2)
            slope=atan2(d(right)-d(left),right-left)*(1 if end else -1)
            for k in range(5):
                y=base+3.14*k
                pts=[p(left,y+.068,d(left)),p(right,y+.068,d(right)),p(right,y+3.161,d(right)),p(left,y+3.161,d(left))]
                quad(*(pts if end else pts[::-1]),GLASS[(k+j)%6],37)
                beam(p(left,y+.09,d(left)),p(left,y+3.171,d(left)),.039,'a8a59b',5)
                box(*p((left+right)/2,y+.143,d((left+right)/2)-.078),1.402,.264,.36,TRIM,12,ds.ANG+slope)
                beam(p(left,y+2.363,d(left)),p(right,y+2.363,d(right)),.042,'a7adad',4)
            quad(p(left,h,.0),p(left,h,d(left)),p(right,h,d(right)),p(right,h,.0),STONE,12)
        for side in (-1.,1.):
            def top(u):return h+.498+1.046*(1.-abs(u/6.68))
            tri(p(0,h-.04,1.089),p(0,top(0),1.093),p(6.68*side,h-.041,1.089),WHITE,17)
            beam(p(.0,top(0),1.122),p(6.68*side,h+.011,1.122),.148,WHITE,7)
        box(*p(.0,base+.832,1.476),8.618,.216,1.358,TRIM,17,ds.ANG)
        for j in range(5):
            p0=(j-2)*1.644
            box(*p(p0,base+.444,1.978),.177,.774,.195,WHITE,17,ds.ANG)
    o['central_bay']='Six: bowed circulation bay over the existing through passage'

def laboratory(o):
    # B39: flat classroom wing, blue return and short raised stack.
    # The smaller neighbour is kept separate because it is covered in 27.
    import quarter
    x,z=o['pos'][::2]
    H=o['cap_y']
    def local_uv(u,v,h):
        a,b=quarter.project(u,v)
        return a-x,h,b-z
    def main(u,v,h,w,l,hh,tone,k=17):
        box(*local_uv(u,v,h),w,hh,l,tone,k,-.477)
    f=sides(o)
    horizontal=f[0]
    for index in (0,1,2,3):
        field=f[index]
        field.slab(field.c,H+.376,field.length+.291,.271,.628,'4e8199',.16,12)
        if index in (1,3):pipe(field,field.length-.942,field.level,H,.464)
    # Rooftop stair enclosure. Offset and slit spacing use the diagram as
    # a silhouette cue only; the entry and rear elevation are unverified.
    main(1133.,832.,H+3.158,6.635,7.416,6.38,'deded7')
    main(1133.,832.,H+6.433,7.018,7.761,.324,'4d7899',12)
    for y in (H+1.661,H+4.23):
        for u,v,a in [(1124.794,832.,pi*.5-.477),(1133.,841.373,-.477)]:
            box(*local_uv(u,v,y),4.273,1.329,.164,INK,19,a)
            for k in range(3):
                k0=(k-1)*1.274
                d=local_uv(u,v,y)
                box(d[0]+k0*cos(a),d[1],d[2]+k0*sin(a),.078,1.31,.197,STONE,12,a)
    x1,h1,z1=local_uv(1133.,832.,H+3.21)
    solid(x1,h1,z1,6.591,6.57,7.441,-.477)
    # Long enclosing canopy across the south facade.
    f=f[2]
    f.slab(f.c,4.604,f.length-.261,.378,2.043,WHITE,.941,17)
    f.slab(f.c,4.382,f.length-.314,.152,2.032,'6791a4',.944,12)
    for k in range(6):
        u=.816+k*(f.length-1.632)/5
        if abs(u-f.c)<4.282:continue
        f.slab(u,2.179,.439,5.212,.732,CREAM,.874,17)
        f.slab(u,6.458,.266,3.938,.487,'b87059',.353,17)
    o['roof_profile']='two low courses, raised return and blue capping inferred from 27'

INK='344954'
CREAM='ebe9dd'

