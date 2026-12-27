"""B67, student activity centre. The north return is open above level 3.
230.9 s and 232.4 s of 358853967 show different end walls, a low curved
coffee bar, the high entrance beam, paired piers and two separate flights.
The ground boundary uses the original simplified footprint.
"""
from architecture import *
ID=657768297
H=17.776
LOW=8.933
GAP=13.733
MESH='ad5160'
SAND='ded4c9'
DECK=1.462
LIP=17.998

from activity_grade import WEST_DROP

# Coordinates follow the external wall ring. The positions of the two piers
# and the curved frontage are independent from the two approaching flights.
# Avoid widening these steps across the west faces of the wings.
STAIR_Z=-588.982
STAIR_WIDTH=33.684
CAFE=(-239.929,-587.203)
R_GLASS=13.581
ARC=(-1.188,1.025)


def _benches(o,x,z,facing):
    def seat(u,h,d,w,t,depth,col):
        box(*local(o,x+u,DECK+h,z+facing*d),w,t,depth,col,12)
    for k in (-1.,1.):
        seat(.755*k,.198,0.,.143,.402,.612,'a79d8b')
        seat(.755*k,.451,.259,.093,.686,.069,'675f54')
    for k in range(4):
        seat(0.,.449,(k-1.5)*.129,2.044,.082,.116,'936849')
    for k in range(2):seat(0.,.646+k*.135,.278,2.041,.116,.074,'a47b56')
    solid(*local(o,x,DECK+.341,z),2.028,.707,.536)


def _forecourt(o):
    x,y,z=o['pos']
    # 230.9 s resolves two flights, separated by a deep landing under
    # the two piers. Approximate count from the nearest (south) edge.
    rise=(WEST_DROP+DECK)/15
    front=-286.12
    second=-279.105
    for start,base,count,ledge in [
            (front,-WEST_DROP,8,second-front-8*.344),
            (second,8*rise-WEST_DROP,7,-223.285-second-7*.344)]:
        stair(o,start,STAIR_Z,STAIR_WIDTH,.344*count,count*rise,count,-pi*.5,'c2b5a4',ledge,base)
    # Return the two exposed flanks to grade. Keep the centreline open.
    for s in (-1.,1.):
        a=STAIR_Z+s*(STAIR_WIDTH*.5+.059)
        box(*local(o,-270.752,-.269,a),16.39,2.662,.14,'bcb5a9',12)
        for xo,base,count in [(front,-WEST_DROP,8),(second,8*rise-WEST_DROP,7)]:
            for k in range(count):
                h=base+(k+1)*rise
                u=xo+(k+.5)*.344
                box(*local(o,u,(h-1.)*.5,a),.346,h+1.34,.182,'c5b9a7',12)
        end=front+8*.344
        box(*local(o,.5*(end+second),-.524,a),second-end,1.977,.182,'c5b9a7',12)
        solid(*local(o,-269.453,.277,a),19.07,2.412,.167)
    # Flat lawn beds, four lamp points, benches and small round shrubs
    # are visible at 230.9 s. Keep the central axis and side aisles clear.
    for s in (-1.,1.):
        a=-589.16+s*7.884
        lo=-274.564
        hi=-259.813
        mid=(lo+hi)*.5
        width=6.806
        span=hi-lo
        box(*local(o,mid,DECK+.034,a),span,.095,width,'a7a297',12)
        box(*local(o,mid,DECK+.065,a),span-.227,.053,width-.224,'70833b',4)
        for q in (-1,1):
            box(*local(o,mid,DECK+.122,a+q*(width*.5-.08)),span,.125,.152,'c3b9a5',12)
            box(*local(o,mid+q*(span*.5-.08),DECK+.122,a),.157,.125,width,'c3b9a5',12)
        for j,(u,d,r) in enumerate([(-272.51,.62,1.23),(-260.836,1.91,.712),(-265.16,2.1,.531)]):
            v=a+s*d
            cyl(*local(o,u,DECK+.75*r,v),.765*r,1.14*r,'547331',12,r,4)
            cyl(*local(o,u,DECK+1.48*r,v),r,.385*r,'5d8340',12,.612*r,4)
            solid(*local(o,u,DECK+.652*r,v),r*1.254,r*1.356,r*1.264)
        for face in (-1.,1.):
            for u in (-268.711,-264.963):
                _benches(o,u,a+s*face*(width*.5-.29),-s*face)
        for u in (-274.041,-260.591):
            v=a-s*2.972
            col='43514f'
            cyl(*local(o,u,DECK+1.821,v),.053,3.762,col,8)
            cyl(*local(o,u,DECK+.266,v),.104,.652,col,8)
            for k in (-1.,1.):
                beam(local(o,u,DECK+3.521,v),local(o,u+.332*k,DECK+3.929,v),.036,col,5)
                cyl(*local(o,u+.347*k,DECK+3.882,v),.105,.31,'ffe7b3',8,.131,2)
                cyl(*local(o,u+.347*k,DECK+4.092,v),.163,.178,col,6,.034)
            solid(*local(o,u,DECK+1.71,v),.182,3.8,.182)
        # Three treads leading to the two side doors in the court.
        zstep=-603.486 if s<0 else -574.508
        face=pi if s<0 else 0.
        stair(o,-267.117,zstep,7.327,1.068,.405,3,face,'cfc6b6',1.12,DECK)
    start=len(o["verts"])
    for x0 in np.arange(-276.1,-256.,1.577):
        box(*local(o,x0,DECK+.005,-589.04),.022,.011,7.932,'9f9589',12)
    for a0 in np.arange(-592.8,-585.,1.792):
        box(*local(o,-266.1,DECK+.004,a0),20.868,.009,.022,'a09889',12)
    o["tread_faces"].append([start,len(o["verts"])])
    # Circular café stair. Cull the horizontal overlaps under the higher
    # treads, leaving one continuous top landing and no hidden double faces.
    cx,cz=CAFE
    def pt(a,r,h):return local(o,cx-r*cos(a),h,cz+r*sin(a))
    start=len(o['verts'])
    angles=np.linspace(*ARC,55)
    for a,b in zip(angles,angles[1:]):
        for i in range(4):
            h=DECK+.108*i
            r=16.818-.361*i
            inner=r-.361 if i<3 else 11.394
            quad(pt(a,inner,h),pt(a,r,h),pt(b,r,h),pt(b,inner,h),'cbc1af',36)
            base=h-.108 if i else -1.17
            quad(pt(a,r,base),pt(b,r,base),pt(b,r,h),pt(a,r,h),'95897e',36)
        for edge in (a,b):
            if edge not in (angles[0],angles[-1]):continue
            for i in range(4):
                r=16.818-.361*i
                inner=r-.361 if i<3 else 11.394
                top=DECK+.108*i
                q=(pt(edge,r,-1.17),pt(edge,r,top),pt(edge,inner,top),pt(edge,inner,-1.17))
                quad(*(q if edge==angles[0] else q[::-1]),'b8aa99',12)
    o['tread_faces'].append([start,len(o['verts'])])
    # Sectors overlap slightly. Walk_surfaces takes the highest support
    # across sector boundaries on these portable collision ramps.
    for a in np.linspace(ARC[0]+.021,ARC[1]-.021,37):
        for low,high,r0,r1 in [(DECK,DECK+.324,16.843,15.73),
                               (DECK+.324,DECK+.324,15.73,12.073)]:
            r=(r0+r1)*.5
            o['walk_surfaces'].append(dict(center=[cx-r*cos(a),cz+r*sin(a)],yaw=-pi*.5-a,
                span=[1.184,r0-r1+.009],y=y+.5*(low+high),slope=(high-low)/(r0-r1)))
    o.update(west_flights=[8,7],west_piers=[-595.77,-579.933],court_level=DECK)


def _cafe(o,fs):
    # Keep the surveyed polygon inside an independent rounded cladding
    # and parapet. Angles increase towards the south, y is relative.
    cx,cz=CAFE
    def point(a,r,h):return local(o,cx-r*cos(a),h,cz+r*sin(a))
    def strip(a,b,lo,hi,r,tone,kind=17):
        quad(point(a,r,lo),point(b,r,lo),point(b,r,hi),point(a,r,hi),tone,kind)
    def ledge(a,b,h,inside,outside,tone,top=True):
        q=(point(a,inside,h),point(a,outside,h),point(b,outside,h),point(b,inside,h))
        quad(*(q if top else q[::-1]),tone,12)
    # The medallion is slightly north of the middle of the visible arc.
    # A straight door under the rounded light band provides a contact plane.
    az=-.158
    hf=.195
    lo,hi=-1.31,1.476
    ends=[np.linspace(lo,az-hf,6),np.linspace(az+hf,hi,8)]
    bottom=DECK+.324
    for span in ends:
        for a,b in zip(span,span[1:]):
            for t in ([a,b] if b==span[-1] else [a]):
                post=point(t,R_GLASS+.081,3.537)
                box(*post,.225,3.698,.365,'ece5da',17,pi*.5-t)
            ts=np.linspace(a,b,4)
            for k,(u,v) in enumerate(zip(ts,ts[1:])):
                strip(u,v,.564,2.034,R_GLASS+.033,'873e48')
                strip(u,v,2.034,2.806,R_GLASS+.012,'ccd2ca',12)
                strip(u,v,2.806,5.521,R_GLASS,GLASS[(u<0)+k],37)
                for h in (2.808,4.195,5.12):
                    strip(u,v,h-.038,h+.038,R_GLASS+.069,DARK,12)
                box(*point(u,R_GLASS+.053,3.782),.073,3.432,.104,IRON,12,pi*.5-u)
                solid(*point(.5*(u+v),R_GLASS-.186,3.482),R_GLASS*(v-u)+.019,3.471,.346,pi*.5-(u+v)*.5)
    for aa,bb in zip([hi,lo],[7,13]):
        p=point(aa,R_GLASS+.073,.414)
        inner=fs[bb].pt(0,.414,.0)
        e,f=point(aa,R_GLASS+.073,LOW+.127),fs[bb].pt(0,LOW+.127,0.)
        quad(p,inner,f,e,MESH,17)
    # The two side returns between the round end and the covered galleries.
    for j in (6,13):
        f=fs[j]
        panes(f,.104,f.length-.096,2.121,5.333,max(3,round(f.length/1.33)),3,.217)
        for r in range(7):f.slab(f.c,6.792+r*.329,f.length+.081,.154,.151,MESH,.321,17)
        f.slab(f.c,5.579,f.length+.244,.481,.629,'ede6db',.314,17)
        f.slab(f.c,8.956,f.length+.266,.213,.643,WHITE,.318,12)
    def global_pt(t):
        p=point(t,R_GLASS,0.)
        return p[0]+o['pos'][0],p[2]+o['pos'][2]
    door=Skin(o,0,[global_pt(az+hf),global_pt(az-hf)])
    door.slab(door.c,3.662,door.length+.025,3.912,.224,IRON,.076,12)
    doors(door,door.c,bottom,door.length-.107,3.528,6,.23)
    # A stepped cornice and seven thin round louvres. Keep true gaps so
    # the sunlit edges remain legible when seen from directly below.
    for a,b in zip(np.linspace(lo,hi,53),np.linspace(lo,hi,53)[1:]):
        strip(a,b,5.297,5.822,14.192,'ece6da')
        ledge(a,b,5.298,13.,14.192,'c8c2b9',False)
        strip(a,b,5.821,6.765,14.066,'843e48')
        strip(a,b,6.762,8.948,13.754,'61383e')
        for k in range(7):
            h=6.842+k*.313
            strip(a,b,h-.081,h+.081,14.094,MESH)
            ledge(a,b,h+.082,13.748,14.094,'bb6b72')
            ledge(a,b,h-.081,13.748,14.094,'763b41',False)
        strip(a,b,8.867,9.061,14.242,WHITE)
        ledge(a,b,9.061,10.083,14.242,WHITE)
        strip(a,b,8.771,9.061,10.083,SAND)
    # In photo 27 the semicircle below the gallery has a low white
    # upstand, inset from the outer rim and open to the rear.
    for a,b in zip(np.linspace(lo,hi,29),np.linspace(lo,hi,29)[1:]):
        strip(a,b,9.059,9.812,11.943,WHITE)
        strip(b,a,9.059,9.812,11.633,IVORY_STONE)
        ledge(a,b,9.812,11.633,11.943,TRIM)
        box(*point(a,11.621,9.42),.127,.794,.211,SAND,12,pi*.5-a)
    for label,delta in [('wowo',-.139),('coffee',.157)]:
        t=az+delta
        sign(label,*point(t,14.188,6.278),.732,'fff4df',pi*.5-t)
    def badge(u,h,d=.0):
        return point(az+u/14.21,14.21+d,6.252+h)
    for i in range(36):
        def rim(k,r,q):return badge(r*cos(k*pi/18),r*sin(k*pi/18),q)
        tri(badge(0.,0.),rim(i,.607,.005),rim(i+1,.607,.005),'1f2d2d',12)
        beam(rim(i,.568,.026),rim(i+1,.568,.026),.021,'f8f0dc',4)
    for v,w in [(-.187,.741),(.123,.513),(.194,.424)]:
        beam(badge(-w*.5,v,.044),badge(w*.5,v,.044),.023,'eee1cd',4)
    for j in range(16):
        def cup(k):return badge(.251*cos(pi*(1.+k/16)),.082+.203*sin(pi*(1.+k/16)),.052)
        beam(cup(j),cup(j+1),.028,'eee1cd',5)
    o['amenity']='窝窝咖啡'
    o['cafe_front']=list(global_pt(az))
    o['cafe_arc']=dict(center=CAFE,from_angle=lo,to_angle=hi,radius=R_GLASS,door=az)


def _gallery(o,fs,upper):
    # At 230.9 s the gym behind the upper gallery can be seen through it.
    # The centre stairwell has five narrow windows and projects above the
    # common coping. Its sides account for the apparent break in photo 27.
    north=upper.intersection(rect(-290.,-628.,-215.,-606.0))
    south=upper.intersection(rect(-290.,-575.21,-215.,-555.))
    stairwell=upper.intersection(rect(-236.,-595.692,-216.,-584.496))
    corner=rect(-286.,-622.,-264.6,-604.)
    wings=[south,north.difference(corner),north.intersection(corner),stairwell]
    for wing,high in zip(wings,[H,H,GAP,H+1.263]):
        assert not wing.is_empty and wing.geom_type=='Polygon'
        shell(o,wing,LOW,high,MESH,'dfd6c6')
    for p in (south,north.difference(corner),stairwell):
        for a,b in zip(p.exterior.coords,list(p.exterior.coords)[1:]):
            from facades import Wall
            f=Wall(a,b,*o['pos'][::2])
            height=H+1.263 if p is stairwell else H
            f.slab(f.length*.5,height+.13,f.length+.071,.26,.25,MESH,.0,17)
            f.slab(f.length*.5,height+.317,f.length+.116,.109,.312,WHITE,.0,12)
    amin,amax=-606.18,-575.064
    # Two open gallery levels, each with its own beams and rail.
    for a,b in [(amin,-595.592),(-584.596,amax)]:
        mid=.5*(a+b)
        size=b-a
        for y,h,col in ((LOW+.071,.218,SAND),(13.132,.483,SAND),(16.873,1.814,MESH)):
            box(*local(o,-221.277,y,mid),6.522,h,size+.182,col,17)
            solid(*local(o,-221.277,y,mid),6.514,h,size+.171)
        box(*local(o,-221.277,H+.148,mid),6.536,.403,size+.153,MESH,17)
        box(*local(o,-221.277,H+.349,mid),6.778,.118,size+.238,WHITE,12)
        for x in (-224.432,-218.236):
            for y in (LOW+.161,13.341):
                for h in (.192,.865,1.029):
                    box(*local(o,x,y+h,mid),.083,.066,size,IRON,12)
                for k in range(16):
                    box(*local(o,x,y+.508,a+size*k/15),.043,1.012,.047,IRON,12)
            box(*local(o,x,12.96,mid),.436,8.121,.394,MESH,17)
            box(*local(o,x,16.221,mid),.581,.612,.55,MESH,17)
    # Four rows in photo 27. The lower pair is behind the café on the west.
    for west in (False,True):
        if west:pts=[(-224.25,-584.496),(-224.25,-595.692)]
        else:pts=[(-218.133,-595.692),(-218.133,-584.496)]
        f=Skin(o,0,pts)
        f.slab(f.c,10.013,11.193,18.02,.662,MESH,.335,17)
        f.slab(f.c,19.022,11.225,.151,.727,TRIM,.354,12)
        for k in range(5):
            c=f.c+(k-2)*1.554
            for r in range(2 if west else 0,4):
                y=3.592+r*3.921
                sash(f,c,y,1.006,2.491,.939,1)
    # Continue the two arms to their outer returns. Align the horizontal
    # edges across the real gap in each of the two upper gallery floors.
    f=fs[1]
    for a,b in [(.437,13.3),(44.757,f.length-.26)]:
        size=b-a
        for k in range(3):
            u=a+(k+.5)*size/3.
            for j in range(4):
                y=3.296+3.901*j
                panes(f,u-1.242,u+1.242,y-1.24,y+1.24,3,1,.242,16)
                f.slab(u,y-1.922,2.491,1.345,.238,SAND,.178,17)
            f.slab(u,16.698,2.781,1.063,.492,MESH,.346,17)
    for a,b in [(13.33,23.94),(35.09,44.76)]:
        for y in (3.368,7.166):
            panes(f,a,b,y-1.244,y+1.244,7,1,.115,16)
            f.slab(.5*(a+b),y-1.725,b-a,.802,.222,SAND,.174,17)
    o['gallery']=dict(openings=[[amin,-595.692],[-584.496,amax]],caps=[LOW,13.132,H],stair_bays=5)


def _runs(f):
    if f.j in (0,2):
        # Five narrow south-end slots and eight on the far end. The
        # central columns in the two perspectives are checked separately.
        L=f.length
        short=17.92
        if f.j==2:
            a,b=2.67,L-short-1.369
            edge=[L-4.189-i*2.74 for i in range(5)]
        else:
            a,b=short+.812,L-2.256
            edge=[2.499+i*2.76 for i in range(5)]
        return a,b,9,edge
    return 1.266,f.length-1.266,max(3,round((f.length-2.52)/4.29)),[]

def wall(f,o,fine):
    a,b,count,edge=_runs(f)
    pitch=(b-a)/count
    door_u=(-267.117-f.x-o['pos'][0])/f.dx if f.j in (4,15) else None
    for j in range(count):
        u=a+(j+.5)*pitch
        W=pitch-.793
        if fine:
            for r in range(4):
                f.window(u,3.279+3.913*r,W-.108,2.434,.634,r,j,4,16,.151)
        else:
            for r in range(4):
                panes(f,u-W*.5,u+W*.5,2.01+3.913*r,4.59+3.913*r,4,1,.202,16)
                f.slab(u,5.172+3.913*r,W+.066,1.274,.252,SAND,.211,17)
    if fine:
        for k,u in enumerate(edge):
            for j in range(4 if f.j==2 else 3):
                f.window(u,3.268+3.927*j,1.347,2.629,.654,j,k,2,16,.13,False)
        return
    for i in range(count+1):
        u=a+i*pitch
        # The canopy takes over at the side doors. A full-height pier
        # through the glass would hide the middle pair of door leaves.
        over_door=door_u is not None and abs(door_u-u)<2.76
        foot=5.31 if over_door else .991
        f.slab(u,(13.101+foot)*.5,.842,13.101-foot,.906,MESH,.427,17)
        f.slab(u,14.54,.835,3.012,.683,SAND,.381,17)
        f.slab(u,13.061,.878,.159,.952,TRIM,.429,12)
        if not over_door:f.slab(u,1.132,.988,.344,1.126,'ded0bf',.462,12)
    for u in edge:
        for j in range(4 if f.j==2 else 3):
            f.slab(u,3.09+j*3.927,1.38,3.977,.164,SAND,.205,17)
            panes(f,u-.69,u+.69,1.968+j*3.927,4.626+j*3.927,2,1,.357,16)
    f.slab((a+b)*.5,16.898,b-a+2.21,1.828,.888,MESH,.346,17)
    if f.j==0:
        for j in range(4):
            u=2.489+j*3.855
            f.slab(u,14.609,.172,2.634,1.585,WHITE,-1.337,17)
        for u in (1.827,6.184,11.012,15.424):
            f.slab(u,14.609,.157,2.634,1.261,WHITE,-11.496,17)
    if f.j==0:f.slab(9.316,13.276,17.43,.695,.923,MESH,.309,17)
    if f.j in (0,2):
        f.slab(f.c,.114,f.length+.225,2.296,.389,'a79787',.154,17)
        for r in range(4):f.slab(f.c,.039+r*.349,f.length+.221,.037,.086,'d7cbb4',.391,12)
        f.slab(f.c,1.289,f.length+.23,.173,.483,'e1d8c9',.137,12)

def build():
    p=orient(B[ID].simplify(.35),1)
    ring=list(p.exterior.coords)
    # West end of the northern arm terminates one floor below the beam.
    upper=Polygon(ring[:6]+ring[14:17])
    assert upper.is_valid and p.buffer(.001).covers(upper)
    o=body(ID,H,4,'Aerial 27,28 / 358853967 @ 230.9, 232.4',MESH,'d8cdbf',
           (LOW,Polygon()))
    fs=sides(o)
    _gallery(o,fs,upper)
    for j in (0,2,4,15):wall(fs[j],o,False)
    for j in [3,16]:
        f=fs[j]
        cap=H if j==3 else GAP
        f.slab(f.c,(cap+.957)*.5,f.length+.13,cap-.91,.262,MESH,.093,17)
        f.slab(f.c,-.051,f.length+.181,2.687,.42,'a39487',.17,17)
        for r in range(6):
            y0=-.611+r*.32
            f.slab(f.c,y0,f.length+.283,.032,.077,SAND,.418,12)
            for i in np.arange(.273+(r%2)*.438,f.length,.876):
                f.panel(i,y0+.164,.018,.291,'c9c0b7',.425,12)
        if j==16:
            for k in range(4):
                u=(k+.5)*2.41+1.442
                f.slab(u,7.619,1.331,11.892,.17,IVORY_STONE,.312,17)
                for r in range(3):panes(f,u-.668,u+.668,2.141+r*3.924,4.659+r*3.924,2,1,.436,16)
            f.slab(f.c,GAP+.016,f.length+.263,.169,1.113,WHITE,.31,12)
            for j0 in range(11):
                f.slab(.673+j0*1.165,GAP+.427,.056,.911,.088,IRON,.267,12)
            f.slab(f.c,GAP+.886,f.length,.051,.068,IRON,.266,12)
    for x,z,w,d in [(-281.158,-589.977,2.471,59.776),(-272.584,-619.058,17.644,2.092),
                     (-272.584,-606.533,17.644,1.759)]:
        box(*local(o,x,H-1.012,z),w,2.447,d,MESH,17)
        box(*local(o,x,H+.283,z),w+.126,.135,d+.113,TRIM,12)
    for z in [-595.77,-579.933]:
        box(*local(o,-281.17,8.887,z),2.11,16.827,2.056,MESH,17)
        solid(*local(o,-281.17,8.887,z),2.11,16.827,2.056)
        box(*local(o,-281.17,1.026,z),2.246,.565,2.182,STONE,12)
    # The western column on the return rises above the lower wing.
    box(*local(o,-281.214,15.138,-618.55),1.733,4.66,1.791,MESH,17)
    box(*local(o,-281.214,15.138,-606.561),1.233,4.66,1.277,MESH,17)
    box(*local(o,-282.257,3.697,-579.933),.111,4.816,.971,'b4946c',12)
    for k,glyph in enumerate('大学生活动中心'):
        sign(glyph,*local(o,-282.341,5.372-k*.567,-579.933),.441,'312d2a',pi/2)
    for x0,x1,z0 in [(-278.22,-218.76,-569.83),(-263.4,-218.86,-612.183)]:
        for x in np.arange(x0,x1,3.933):
            cyl(*local(o,x,H+.109,z0),.046,.216,METAL,6,kind=12)
    # At ground level the two side doors and their stair aprons face
    # one another across the planted seats.
    for k in (4,15):
        f=fs[k]
        u=(-267.117-f.x-o['pos'][0])/f.dx
        doors(f,u,DECK+.402,4.875,3.204,6,.719)
        f.slab(u,5.167,5.272,.137,.991,IRON,.897,12)
        f.slab(u,5.329,5.711,.095,1.601,TRIM,1.171,12)
    _forecourt(o)
    _cafe(o,fs)
    return o

IVORY_STONE='e4dbc9'
def detail(o):
    rec=layer(o,'大活 · 东翼连廊、南侧五窄窗与北侧退台',5)
    fs=sides(o)
    for k in [0,2,4,15]:
        wall(fs[k],o,True)
        rec['walls'].append(k)
        rec['bays'].append(_runs(fs[k])[2])
    return rec
