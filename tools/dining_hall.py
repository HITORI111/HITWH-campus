"""B05. Xuezi dining hall. Keep the canted, stepped footprint and the
single entrance axis opposite 9. West-facing wings, eastern return, four
courses and raised barrel strip are not interchangeable dormitory bays.
"""
from architecture import *
from addresses import DINING,axis
from canteen_fit import PICK
from quarters_detail import pipe,condenser,register
import foodfront
LIGHT='ebdfc1'
WALL='e8d9b8'
INK='293a47'
AGO='9c5546'
def glass(o,f,tower=False,detail=False):
    w=f.length;cap=o['cap_y']
    if tower:
        # 04:18.83: three narrow panes on the return, six on the long
        # face. The sill and white bands must survive the low setting.
        n=3 if f.j==15 else 6
        q=.215
        span=w/(n-.088)
        bounds=PICK[4:]-o['pos'][1]
        left=-.214;right=w+.214
        if f.j==15:left=.0
    else:
        n=max(3,round((w-.29)/1.443))
        q=.774
        span=w/n
        bounds=np.array([.294,5.315,9.862,14.214,cap+.096])
        left=.175;right=w-.175
    middle=(left+right)*.5
    span=(right-left)/n
    base=bounds[0]
    if not detail:
        f.slab(middle,base-1.961,right-left+.115,3.944,q+.177,AGO,(q-.18)*.5,17)
        for j in range(7):
            f.slab(middle,base-.196-j*.315,right-left+.039,.018,.053,'713c31',q+.023,12)
    for idx,(low,high) in enumerate(zip(bounds,bounds[1:])):
        h=high-low
        c=(low+high)*.5
        if not detail:
            panes(f,left,right,low+.181,high-.163,n,1,q,43,INK,.019)
            f.slab(middle,low,right-left+.09,.355,.249,WHITE,q+.073,17)
            f.slab(middle,low-.19,right-left+.095,.039,.247,'7c7970',q+.089,12)
        for k in range(n):
            x=left+span*(k+.5)
            if detail:
                # Thin rails and mullions are distinct from the broad white
                # floor bands. Keep the continuous glazing behind both.
                if k==0:f.slab(left,c,.101,h,.146,'716e70',q+.029,12)
                for y in (low+h*.216,high-h*.221):
                    f.slab(x,y,span+.026,.047,.078,'687475',q+.034,12)
                f.slab(x+span/2,c,.057,h-.221,.082,'8a8d8d',q+.037,12)
                f.pane(x,c,span-.057,h-.387,q+.018,('193045','1d3445','23384b','163245')[(idx//2+k)%4],43)
            elif k:f.slab(x-span*.5,c,.054,h,.078,'67747d',q+.032,12)
        if tower and not detail:
            for r in (.197,.682):
                f.slab(middle,low+h*r,right-left,.062,.084,'6f787c',q+.043,12)
            if f.j==16:
                f.slab(.026,c,.126,h,.157,TRIM,q+.056,12)
            if f.j==16 and idx==1:
                f.slab(middle,low+.479,right-left,.761,.063,'65707b',q+.049,12)
    if detail:
        for row,y in enumerate(bounds[:-1]):
            # Recessed blue-black spandrels and cast covers under each slab.
            if row:
                f.face(middle,y-.318,right-left,.246,'424d57',q+.103,12)
                f.slab(middle,y-.444,right-left,.083,.084,METAL,q+.152,12)
            for k in range(0,n,3):
                f.slab(left+k*span+.041,(y+bounds[row+1])/2,
                       .09,bounds[row+1]-y-.30,.104,'aab2b2',q+.118,12)
    if not detail:
        f.slab(middle,bounds[-1],right-left+.11,.418,.338,TRIM,q+.051,17)
        for j in range(5):
            f.slab(middle,bounds[-1]+.367+j*.193,right-left+.106,.083,.095,'a8afb4',q+.076,12)
        for k in range(n+1):f.slab(left+k*span,bounds[-1]+.589,.078,1.241,.149,WHITE,q+.033,12)
        if not tower:
            for x in (.124,w-.124):
                f.slab(x,cap*.5,.282,cap+.512,.954,TRIM,.437,17)
    return n

def north_bay(o,f):
    """The north return seen at 04:17–19.5 has glazing above a second
    short rise. It does not locate another signed entrance or displace
    the central axis. Treads and landing share the movable host.
    """
    width=4.033
    center=2.604
    height=float(PICK[4])-o['pos'][1]
    base=.292
    run=3.17
    ledge=1.423
    reach=run+ledge+base
    toe=np.array(f.pt(center,0.,reach))[::2]+np.array(o['pos'])[::2]
    low=ground(*toe)-o['pos'][1]
    stair(o,*toe,width,run,height-low,9,f.angle,'c6bbae',ledge,low)
    # Sloping low stone walls terminate at the red plinth on the other
    # side of the glazed stair corner. Deck planes carry the walk, while
    # these two raised copings retain their own collision.
    for side in (-1.,1.):
        u=center+side*(width*.5+.102)
        for d0,d1,h0,h1 in ((reach,reach-run,low,height),(reach-run,base,height,height)):
            def corners(k):
                return (f.pt(u+k,low-.136,d0),f.pt(u+k,h0+.344,d0),
                        f.pt(u+k,h1+.344,d1),f.pt(u+k,low-.136,d1))
            aa,bb=corners(-.112),corners(.112)
            quad(*aa,'b4aa9d',12)
            quad(*bb[::-1],'b4aa9d',12)
            quad(aa[1],bb[1],bb[2],aa[2],'e8dfd5',12)
            quad(aa[0],bb[0],bb[1],aa[1],'b4aa9d',12)
            for k in (-.092,.092):
                beam(f.pt(u+k,h0+.367,d0),f.pt(u+k,h1+.367,d1),.041,TRIM,6)
            n=6 if h0!=h1 else 1
            for j in range(n):
                top=h0+(h1-h0)*(j+.5)/n+.36
                solid(*f.pt(u,(low+top)*.5,d0+(d1-d0)*(j+.5)/n),
                      .215,top-low+.03,(d0-d1)/n+.006,f.angle)
    # Blue warning strip and transom on the glass in the return. Five
    # narrow sections can be separated in the unobstructed video frames.
    n=5
    left=center-width/2
    right=left+width
    step=width/n
    panes(f,left,right,height+.036,height+2.368,n,1,.406,16,METAL,.049)
    panes(f,left,right,height+2.383,height+2.723,n,1,.406,16,METAL,.049)
    for j in range(n+1):
        f.slab(left+j*step,height+1.376,.071,2.742,.098,'64717a',.444,12)
    for r in (.056,2.363,2.714):
        f.slab(center,height+r,width+.065,.098,.128,'617279',.45,12)
    for j in range(n):
        x=left+step*(j+.5)
        f.slab(x,height+1.035,step-.055,.147,.045,'1f487b',.509,12)
        for k in (-1,0,1):
            f.slab(x+k*.142,height+1.039,.071,.046,.014,'e3e1d8',.537,12)
    o['north_glazing']=dict(toe=toe.tolist(),run=run,landing=ledge,
         direction=[-f.dz,f.dx],width=width,rise=height-low,count=9,
         source='358853967 257-259.533, return width and tread count inferred')

def roof(o,fs):
    # 22 shows a cool strip, wavy in the long direction. Its far end
    # and the low ventilator count remain estimates.
    f=fs[0];h=o['cap_y']
    x1=10.613;x2=f.length-10.604
    mid=(x1+x2)*.5
    L=x2-x1
    a,b=-2.599,-13.753
    f.slab(mid,h+1.353,L,2.901,a-b,'d2bf99',.5*(a+b),17)
    panes(f,x1+.248,x2-.247,h+.749,h+2.337,33,1,a+.062,37)
    for v in (a,b):
        f.slab(mid,h+.307,L+.233,.599,.645,STONE,v,12)
        f.slab(mid,h+2.815,L+.367,.233,.543,METAL,v,12)
    n=4
    for j in range(n):
        def p(k,v,dy=0):
            return f.pt(x1+(j+k/14.)*L/n,h+2.823+1.05*sin(k*pi/14)+dy,v)
        for k in range(14):
            tone=('98b0bc','8fa8b3','8aa5b0','8da6b4')[k%4]
            quad(p(k,a+.484),p(k,b-.432),p(k+1,b-.432),p(k+1,a+.484),tone,28)
            for v in (a+.481,b-.43):
                beam(p(k,v),p(k+1,v),.111,METAL,6)
                for seg in (k,k+1):
                    x=x1+(j+seg/14.)*L/n
                    if seg==k:left=f.pt(x,h+2.721,v)
                    else:right=f.pt(x,h+2.721,v)
                quad(left,p(k,v),p(k+1,v),right,'849099',12)
            beam(p(k,a+.509,.044),p(k,b-.521,.044),.032,'b4c6cb',5)
    f.slab(mid,h+.111,L+1.214,.173,3.874,'81827c',b-1.881,12)
    # Rooftop air handlers run mostly along the far edge of the sheet.
    for j in range(6):
        u=13.031+j*6.976
        f.slab(u,h+.691,3.961,1.372,2.364,'b6b8ad',-25.422,12)
        for m in (-1.,1.):
            v=f.pt(u+m*.944,h+1.452,-25.423)
            cyl(*v,.665,.32,'777c76',14,kind=12)
            cyl(v[0],v[1]+.176,v[2],.541,.096,'404849',14,kind=12)
        f.slab(u+2.613,h+.867,1.551,.458,.727,'b7b5a7',-25.517,12)
    for k in range(3):
        f.slab(39.418,h+.704+k*.306,37.684,.249,.295,'9a9a93',-27.362,12)
    g=fs[1]
    g.slab(g.length-2.29,h+.868,4.45,1.81,6.057,WHITE,-2.937,17)
    g.slab(g.length-2.27,h+1.774,4.584,.155,6.116,'9d9b93',-2.941,12)
    # Corner riser at the loading end.
    fs[2].slab(fs[2].length*.317,h+.634,4.991,1.31,8.671,'c9b79d',-4.465,12)


def service_return(f,detail):
    """Narrow western fold beside the stair. Continue the stair palette.
    The precise locations of the slit windows are inferred from the return.
    No public door or new landing is implied on this side.
    """
    if f.j==18:
        if not detail:
            for y in (5.315,9.862,14.214,18.77):
                f.slab(f.c,y,f.length,.207,.331,TRIM,.15,12)
        return
    for lo,hi in ((.91,4.72),(5.71,9.34),(10.22,13.74),(14.59,18.47)):
        if f.j==19:
            # Recessed stair lights, in pairs on one shared vertical axis.
            start=.78
            span=f.length-1.56
            if not detail:
                panes(f,start,start+span,lo+.61,hi-.4,4,1,.18,43,INK,.07)
                f.slab(f.c,lo+.47,span+.27,.22,.466,TRIM,.209,12)
                for q in (-1,1):
                    f.slab(f.c+q*(span/2+.093),.5*(lo+hi),.229,hi-lo,.473,WHITE,.161,17)
            else:
                f.face(f.c,hi-.88,span,.072,METAL,.233,12)
        elif f.j==20:
            # The blank end facing the forecourt has a vertical service joint.
            if not detail:
                f.slab(f.c,lo-.29,f.length+.026,.243,.441,TRIM,.17,12)
                register(f,f.c,lo+.765,2.286,.673,.17)
                for u in (.325,f.length-.325):
                    f.slab(u,(lo+hi)*.5,.157,hi-lo+.25,.225,WHITE,.107,17)


def return_courses(f,detail):
    """Preserve the nine-bay grouping visible on the east end in 22."""
    if f.j==1:
        # The endmost wall is largely blind. Preserve both blank fields.
        for i in (0,3,6,9):
            u=10.49+(i-.5)*3.839
            if not detail:
                f.slab(u,9.77,.543,18.71,.54,WHITE,.221,17)
                f.slab(u,18.57,.816,.41,.741,TRIM,.252,12)
        if not detail:
            for y in (5.32,14.17,18.77):
                f.slab(f.c,y,f.length,.214,.414,'e7daca',.179,12)
            for x in (.63,f.length-.52):
                pipe(f,x,.29,18.94,.368)
        else:
            for x in (5.56,f.length-6.06):
                for y in (5.32,14.17):
                    register(f,x,y+.47,2.017,.582,.153)


def north_return(o,f,detail):
    """Four roof waves bound the broad glazed bands in aerial 22.
    Grouping below their spring lines is inferred from the west glass
    and the east slots. Keep all posts on the same axes across floors.
    """
    left=10.613
    right=f.length-10.604
    pitch=(right-left)/16.
    assert 3.6<pitch<4.1
    # The west end turns into the glass stair. At the east end two
    # narrow lights lead into the predominantly blind end wall.
    caps=(4.667,9.41,13.935,18.018)
    if not detail:
        for k in range(5):
            u=left+4*k*pitch
            f.slab(u,9.864,.687,18.51,.691,TRIM,.281,17)
            f.slab(u,18.379,.943,.42,.813,WHITE,.297,17)
        for u in (.371,f.length-.381):pipe(f,u,f.level,18.91,.53)
        for y in (5.315,9.862,14.214,18.662):
            f.slab(f.c,y,f.length+.084,.24,.622,WHITE,.245,17)
            f.slab(f.c,y-.162,f.length+.046,.083,.331,'9b8e7d',.288,12)
        f.slab(f.c,18.906,f.length+.179,.196,.721,WHITE,.295,17)
        for s in (-1,1):
            f.slab(4.78+s*2.786,9.674,.31,18.492,.59,WHITE,.344,17)
    else:
        for k in (1,3):pipe(f,left+4*k*pitch,.71,18.39,.706)

    rows=[]
    for row,head in enumerate(caps):
        # Each four-module span is either split at its centre or
        # has one long middle light flanked by two shorter ones.
        sill=(1.42,6.781,11.214,15.498)[row]
        runs=[]
        for section in range(4):
            lengths=(2,2) if row==0 or (section in (1,2) and row==3) else (1,2,1)
            axis=section*4
            for length in lengths:
                a=left+axis*pitch+.498
                b=left+(axis+length)*pitch-.498
                assert b>a and (not runs or a-runs[-1][1]>.96)
                runs.append((a,b,length*3))
                axis+=length
            assert axis==4*(section+1)
        for k,(a,b,bars) in enumerate(runs):
            u=(a+b)*.5
            c=(head+sill)*.5
            if not detail:
                panes(f,a,b,sill,head,bars,1,.199,43,INK,.043)
                f.slab(u,sill-.123,b-a+.24,.168,.493,'c6bca9',.201,12)
                f.slab(u,head+.041,b-a+.13,.091,.326,'afa394',.161,12)
                # The continuous transom remains in the distance mesh.
                f.slab(u,head-.61,b-a,.069,.123,'778182',.246,12)
            else:
                f.recess(u,c,b-a,head-sill,.193,.454,'948978')
                for x in (a,b):f.slab(x,c,.084,head-sill+.087,.176,METAL,.249,12)
                if bars==6:
                    f.slab(u,c,.127,head-sill,.203,'a5a49c',.249,12)
                    f.slab(u,sill+.129,b-a,.073,.14,INK,.234,12)
        rows.append([[round(a,3),round(b,3)]for a,b,_ in runs])
        if not detail:
            panes(f,2.211,7.346,sill-.244,head+.218,4,1,.337,43,INK,.078)
            f.slab(4.777,sill-.391,5.603,.202,.663,TRIM,.314,12)
            f.slab(4.777,head-.539,5.131,.083,.121,METAL,.388,12)
            for u in (right+2.868,right+5.836):
                f.pane(u,head-.943,1.417,1.881,.196,GLASS[3],16)
                f.slab(u,head-2.012,1.628,.174,.498,TRIM,.215,12)
        else:
            for u in (right+2.868,right+5.836):
                f.window(u,head-.943,1.417,1.881,.493,row,1,2,16,.209)
    if not detail:
        o['north_window_groups']=rows
        o['north_window_basis']='Aerial 22: long upper light and east end. Four bay groups inferred.'
    return max(map(len,rows))+3


def air_units(f,h):
    # Two intakes per roof unit. Keep the fan grilles and risers out of
    # the walkable footprint and below the height of the barrel roof.
    for i in range(6):
        station=13.031+i*6.976
        for u in (station-.944,station+.944):
            for k in range(4):
                a=k*pi/4
                x,z=.53*cos(a),.53*sin(a)
                beam(f.pt(u-x,h+1.685,-25.423-z),f.pt(u+x,h+1.685,-25.423+z),.024,METAL,4)
        for side in (-1,1):
            register(f,station+side*.91,h+.694,1.49,.82,-24.204)
        f.slab(station,h+.123,4.262,.186,2.733,'76726b',-25.43,12)
    for k in range(8):
        u=20.917+k*5.14
        f.slab(u,h+.794,.167,1.481,.167,METAL,-27.24,12)
        f.slab(u,h+.11,.43,.178,.84,STONE,-27.24,12)


def outside(o,f,detail):
    j=f.j;w=f.length;h=f.h
    if j==10:return 0
    if j in (7,8,9,11):return glass(o,f,False,detail)
    if j==12:
        if not detail:
            f.slab(f.c,h*.475,w+.144,h*1.107,.739,'e4d6b8',.303,17)
            for y in (4.926,14.402):
                panes(f,.177,w-.178,y+.086,y+3.134,3,1,.695,39)
                f.slab(f.c,y,w+.417,.251,1.122,TRIM,.677,12)
                for k in range(10):f.slab(.143+k*(w-.282)/9.,y+.576,.04,1.093,.067,METAL,1.199,12)
                f.slab(f.c,y+1.082,w+.375,.087,.102,IRON,1.197,12)
        return 0
    if j in (15,16):return glass(o,f,True,detail)
    if not detail:
        parapet(f,h,LIGHT,.027,.375)
        f.slab(f.c,f.level-.75,w+.03,2.305,.247,AGO,.064,17)
        f.slab(f.c,f.level+.338,w+.184,.208,.366,'ae6853',.161,17)
    if j in (13,14):
        if not detail:
            f.slab(f.c,h*.5,w+.105,h+.153,.391,LIGHT,.128,17)
            if j==14:
                # The narrow steel balcony and lower lobby by the corner
                # are visible in the last frame. No second address marker.
                north_bay(o,f)
                for r in (6.029,14.272):
                    panes(f,.713,w-.44,r+.102,r+3.161,4,1,.373,39)
                    f.slab(f.c+.223,r,w-.36,.277,1.238,TRIM,.83,12)
                    for y in np.linspace(r+.25,r+1.054,5):
                        f.slab(f.c+.22,y,w-.369,.049,.104,METAL,1.439,12)
                    for k in range(10):
                        f.slab(.45+k*(w-.475)/9,r+.594,.033,.961,.057,METAL,1.447,12)
            if j==13:
                pipe(f,w-.39,f.level,h,.518)
        return 0
    if j in (18,19,20):
        service_return(f,detail)
        return 0
    if w<4.98:return 0
    if j==0:return north_return(o,f,detail)
    return_courses(f,detail)
    if j==1:
        # EAST: nine large square bays plus a single stack of slots next
        # to the blank return. No uniformly glazed end wall.
        xs=[(10.49+k*3.839,2.221) for k in range(9)]+[(w-1.776,1.282)]
    else:
        n={2:4,3:3,4:10,5:1,6:2,17:3}.get(j,2)
        xs=[((k+.5)*w/n,min(w/n*.643,2.711))for k in range(n)]
    y=ground(f.x+o['pos'][0]+f.dx*f.c,f.z+o['pos'][2]+f.dz*f.c)-o['pos'][1]
    for k,(u,width) in enumerate(xs):
        for row in range(4):
            if row==0 and j in (2,3,4):continue
            high=(4.667,9.41,13.935,18.018)[row]
            hh=(2.591,2.464,2.462,2.484)[row]
            lo=high-hh if row else max(.641,y+.661)
            if width<1.49:lo=high-1.435
            if detail:
                f.window(u,(lo+high)*.5,width,high-lo,.508,row,k,2 if width<2.3 else 3,16,.216)
                if j==1 and row in (1,2) and k in (2,3,4,5,6,7):condenser(f,u-.667,high-hh-.363,.408)
            else:
                f.pane(u,(lo+high)/2,width,high-lo,.192,GLASS[(row+k)%6],16)
                if j!=1:
                    f.slab(u,lo-.216,width+.133,.243,.454,'c4b8a5',.162,12)
    if not detail:
        if j in (2,3,4):
            f.slab(f.c,4.586,w-.221,.191,1.961,'a09b8e',.896,12)
            for k in range(max(1,int(w/5.))):
                n=max(1,int(w/5.))
                x=(k+.5)*w/n
                a,_,b=f.pt(x,0,.0)
                sill=ground(a+o['pos'][0],b+o['pos'][2])-o['pos'][1]
                if k%3==0:
                    hh=4.101-sill
                    f.slab(x,sill+hh/2,3.353,hh,.281,'77716c',.135,12)
                    for a in range(11):f.slab(x,sill+hh*(a+.5)/11,3.316,.051,.113,'878881',.303,12)
                else:register(f,x,3.095,2.484,1.244,.114)
        if j!=1 and w>9.:
            f.slab(f.c,h-.379,w+.263,.393,.772,WHITE,.329,17)
            f.slab(f.c,5.369,w+.22,.216,.433,'e8e5d5',.268,17)
            for u in (.317,w-.267):pipe(f,u,y,h,.516)
    return len(xs)
def build():
    p=B[DINING]
    x,z=p.centroid.coords[0];Y=ground(x,z)
    h=float(PICK[-1])-Y
    o=body(DINING,h,4,'Xuezi corner 255.533–259.533 / aerial 22, central entrance across 9',LIGHT,'a39e95')
    o['tower_corner']=PICK.tolist()
    o['front_start']=list(axis(44.76))
    o['roof_waves']=4
    fs=sides(o)
    assert len(fs)==21
    for f in fs:outside(o,f,False)
    foodfront.approach(o)
    roof(o,fs)
    return o

def detail(o):
    rec=layer(o,'学子餐厅 · 玻璃转角、东西侧窗组与弧顶',5)
    fs=sides(o)
    air_units(fs[0],o['cap_y'])
    for f in fs:
        n=outside(o,f,True)
        if n:
            rec['walls'].append(f.j)
            rec['bays'].append(n)
    return rec

