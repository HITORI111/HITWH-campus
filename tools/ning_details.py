"""B19, N building. Derived from 04, 32 and the 151–157 s and
233–237 s winter / summer orbits, relative map metres. The low round room,
long projection and large service terrace differ from ordinary classroom bays.
"""
from architecture import *
from ning_approach import RISE
ROOF=16.6+RISE
HALL=10.93
GALLERY=4.47
# The strip between the two courts remains a full-height cross-wing.
# Its narrower western court has a lower floor than the old flat cap.
# Neither the floor level nor the exact parapet setback is surveyed.
WELL=rect(-428.14,-604.842,-395.864,-580.286)
IVORY='e3e2dc'

def volume(o,p,base):
    o.update(name='宁学楼 · N 楼',levels=4,roofline=ROOF,fidelity='N / two courts and lower round annex',
         source='04 32 / 358853967 @ 156, 233.16, 233.9, 234.96, 236.9',
         circular_height=HALL,lecture_centre=[-386.48,-653.91],
         rear_court=list(WELL.exterior.coords),rear_floor=GALLERY,stepped_facade=True)
    shell(o,p,base,GALLERY,WHITE,'b8b1a5',True)
    block=p.intersection(rect(-489.,-630.,-310.,-545.))
    assert block.contains(WELL)
    for panel in parts(block.difference(WELL)):shell(o,panel,GALLERY,ROOF,WHITE,'b8aba1')
    for panel in parts(p.intersection(rect(-489.,-684.,-310.,-630.))):shell(o,panel,GALLERY,HALL,WHITE,'b8b1a5')
    assert len(o['upper_tiers'])==2

def lattice(f,a,b,y0,y1,n,m,q):
    """A large recessed screen viewed through a frame or gallery."""
    f.grid(a,b,y0,y1,n,m,q=q)
    for j in range(1,n):
        f.slab(a+(b-a)*j/n,(y0+y1)/2,.053,y1-y0,.074,IRON,q+.073,12)
    for j in range(1,m):
        f.slab((a+b)/2,y0+(y1-y0)*j/m,b-a,.049,.088,IRON,q+.073,12)

def square_bank(f,u,w,n,levels,width=1.305,h=2.218,q=.141):
    for y in levels:
        for k in range(n):
            x=u+(k+.5)*w/n
            f.face(x,y,width+.116,h+.124,'94948d',q,12)
            f.face(x,y,width,h,GLASS[(k*5+int(y))%7],q+.024,16)
            f.slab(x,y+.363,width,.049,.072,IRON,q+.071,12)
            f.slab(x,y-h*.5-.075,width+.212,.086,.275,TRIM,q+.093,12)

def court_walls(o):
    # Aerial 04 resolves separate small lights on both long inner walls.
    # Keep the broad glass across the rear of the public opening.
    for z,a,b in [(-605.,-346.,-389.),(-580.,-389.,-349.91)]:
        f=Skin(o,0,[(a,z),(b,z)])
        square_bank(f,.817,f.length-1.634,12,(2.72,6.651,10.622,14.64),2.124,2.303)
        for h in (4.651,8.617,12.609):
            f.slab(f.c,h,f.length,.156,.293,IVORY,.126,12)
    x0,z0,x1,z1=WELL.bounds
    corners=[(x0,z0),(x0,z1),(x1,z1),(x1,z0),(x0,z0)]
    for j in range(4):
        f=Skin(o,j,corners)
        for y in (GALLERY+.095,ROOF+.277):
            f.slab(f.c,y,f.length+.091,.597,.339,WHITE,.01,17)
        if j%2:
            square_bank(f,.83,f.length-1.66,10,(6.659,10.641,14.658),1.974,2.199)
        else:
            for row in range(3):
                lo=5.12+4.147*row
                panes(f,.714,f.length-.715,lo,lo+2.612,14,1,.141,37)
                for k in range(4):
                    f.slab(.557+k*(f.length-1.114)/3,lo+.922,.407,4.262,.497,WHITE,.189,17)
    for j in range(9):
        z=z0+(z1-z0)*(j+1)/10
        box(*local(o,(x0+x1)/2,GALLERY+.013,z),x1-x0-.37,.027,.042,'988b80',12)

def long_return(o,f):
    """Long north wall behind the circular hall in the winter frame.
    Three staggered white piers divide the bands, the shallow strip at
    the foot is much shorter than a classroom storey.
    """
    for j in range(4):
        y=2.18+j*3.973
        panes(f,1.859,f.length-1.422,y,y+2.501,40,1,.161)
        f.slab(f.c,y-.118,f.length-2.866,.231,.396,TRIM,.212,12)
        f.slab(f.c,y+2.539,f.length-3.07,.071,.243,METAL,.133,12)
        joints=[9.04,17.58,33.96,47.356,58.858] if not j else [
            [11.771,29.747,48.048,59.176],
            [12.441,22.836,47.723,61.472],
            [13.713,29.614,44.646,62.229]][j-1]
        for u in joints:
            f.slab(u,y+1.117,.814 if j else .641,3.48,.487,WHITE,.189,17)
    panes(f,1.868,f.length-5.914,.113,1.13,43,1,.226,16)
    for j in range(10):
        f.slab(2.018+j*(f.length-8.025)/9,.655,.433,1.524,.439,WHITE,.271,17)
    for u in (24.324,46.982):
        f.slab(u,9.314,1.246,16.016,.478,WHITE,.153,17)
        f.slab(u,11.41,.917,11.181,.11,DARK,.454,37)
        for j in range(3):
            y=7.975+j*3.979
            f.slab(u,y,1.018,.132,.17,TRIM,.487,12)
    for j in range(3):
        y=5.177+j*3.945
        f.slab(26.661,y,6.01,.263,2.046,WHITE,.977,17)
        f.slab(26.661,y+.439,5.938,.762,.127,IVORY,1.912,17)
        f.slab(26.661,y+.934,6.05,.076,.211,METAL,1.924,12)

def south(o,f):
    """The narrow strip above the garden is recessed behind a thick
    white surround. The terrace above remains open behind its railing.
    """
    L=f.length
    for j in range(4):
        lo,hi=1.326+j*4.131,3.961+j*4.131
        for a,b,count in [(28.181,36.717,5),(42.087,81.154,22),(102.266,L-1.437,7)]:
            if j==3 and a<29:continue
            panes(f,a,b,lo,hi,count,1,.155)
            f.slab((a+b)/2,lo-.13,b-a+.173,.242,.721,WHITE,.367,17)
            f.slab((a+b)/2,hi+.076,b-a+.144,.178,.365,TRIM,.16,12)
        # A dark vertical junction separates the stack of small balconies.
        panes(f,36.941,41.693,lo,hi,3,1,.156)
        f.slab(41.673,9.39,.504,16.741,.168,IRON,.278,12)
        f.slab(39.174,lo-.253,5.294,.361,2.616,WHITE,1.217,12)
        if j:
            f.slab(39.174,lo+.194,5.228,.842,.197,WHITE,2.421,17)
            f.slab(39.174,lo+.667,5.366,.083,.263,METAL,2.426,12)
    # Garden bay. The glass stops well short of the outer white edge
    # making the lower viewing slit continuous along the projection.
    a,b=1.034,26.873
    width=b-a
    centre=(a+b)/2
    f.slab(centre,6.164,width,4.246,3.621,'485761',1.783,17)
    for y,hh,skin in [(4.632,1.286,WHITE),(7.932,1.472,IVORY),(8.736,.161,TRIM)]:
        f.slab(centre,y,width+.536,hh,5.499,skin,2.731,17)
    for u in (a,b):
        f.slab(u,6.307,.439,4.649,5.517,WHITE,2.733,17)
    panes(f,a+.232,b-.231,5.238,7.286,13,1,3.67)
    f.slab(centre,6.164,width-.132,.092,.149,METAL,3.742,12)
    f.slab(centre,5.303,width-.411,.128,1.527,STONE,4.528,12)
    # Deep third-storey loggia with a visible floor and four returns.
    for j,(lo,hi) in enumerate([(1.287,6.893),(7.314,13.087),(13.593,21.879),(22.373,26.516)]):
        panes(f,lo,hi,8.782,12.504,4 if j!=2 else 6,1,.193)
    for u in (.991,7.106,13.36,22.114,26.758):
        f.slab(u,10.545,.459,4.12,2.883,WHITE,1.349,17)
    f.slab(centre,8.811,width-.212,.111,5.337,'b7aea0',2.686,12)
    for u in np.linspace(a+.13,b-.13,12):
        f.slab(u,9.424,.049,1.224,.067,METAL,5.349,12)
    for y in (9.097,10.031):
        f.slab(centre,y,width-.176,.068,.083,METAL,5.351,12)
        for u in (a+.14,b-.14):
            f.slab(u,y,.071,.074,2.632,METAL,4.056,12)
    for j in range(12):
        f.slab(a+(j+.5)*width/12,8.873,.058,.018,5.151,'8e8e89',2.719,12)
    # Top band and two asymmetric dividers in the cantilevered gallery.
    f.slab(18.632,12.953,36.049,1.369,2.786,WHITE,1.344,17)
    f.slab(18.632,17.116,36.049,1.749,2.824,WHITE,1.368,17)
    panes(f,1.226,36.55,13.527,16.315,21,2,2.104)
    f.slab(1.096,14.966,.841,5.22,2.891,WHITE,1.368,17)
    for u in (15.251,17.163,32.361,36.285):
        f.slab(u,14.853,.423,3.541,2.86,WHITE,1.375,17)
    f.slab(15.846,1.461,30.971,4.923,.284,'2a383f',.063,17)
    panes(f,.592,30.536,-.636,3.807,16,2,.254,16)
    for x in (5.494,24.463):
        low=ground(*[f.pt(x,0.,2.174)[a]+o['pos'][a] for a in (0,2)])-o['pos'][1]-.378
        jamb(o,f,x,(4.063+low)/2,.394,4.063-low,.492,2.174,'626468')
    for u in (.388,31.61):
        f.slab(u,10.314,.928,13.196,1.466,WHITE,.492,17)
    for j in range(3):
        y=4.782+j*4.081
        f.slab(61.47,y,39.289,1.105,1.982,WHITE,.911,17)
        for u in ((50.,63.36,68.333) if j==1 else (47.093,60.38,73.113)):
            f.slab(u,y-1.546,1.093,3.771,1.751,WHITE,.82,17)
    for u in (41.828,81.196):
        f.slab(u,8.752,.559,16.761,2.048,WHITE,.961,17)
    # Six deep western bays; the ground falls towards the sea.
    f.slab(91.193,8.529,19.994,17.329,.601,'263844',.266,17)
    panes(f,81.679,100.721,.071,17.266,18,8,.66)
    for j in range(7):
        u=81.601+j*3.194
        a,_,b=f.pt(u,0,.949)
        ground0=ground(a+o['pos'][0],b+o['pos'][2])-o['pos'][1]
        foot=ground0-.237
        jamb(o,f,u,(ROOF+foot)*.5,.689,ROOF-foot,2.468,.919,WHITE)
        f.slab(u,ground0+.174,.884,1.132,2.503,'888882',1.,12)
    f.slab(91.189,4.611,20.429,.395,2.421,STONE,1.322,17)
    f.slab(91.189,15.544,20.429,.615,2.248,WHITE,1.271,17)
    y0=ground(-431.204,-556.984)-o['pos'][1]
    panes(f,81.71,100.614,y0-.508,.317,18,2,.798,16)
    for u in (89.594,92.787):
        doors(f,u,y0+.162,2.416,3.076,2,.967)
    f.slab(91.189,y0+3.583,18.926,.387,2.969,'406a75',1.467,12)
    for x in (-357.51,-374.29,-396.383,-411.566,-429.63,-449.67):
        bottom=ground(x,-557.019)-o['pos'][1]-.211
        box(*local(o,x,bottom*.5,-557.111),.537,.891-bottom,1.485,'666769',12)

def annex(o):
    x,y,z=o['pos']
    cx,cz=o['lecture_centre']
    a,b=cx-x,cz-z
    def arc(t,r,h):return (a+r*sin(t),h,b+r*cos(t))
    def wrap(t,u,r,h,s,g,tone,kind=17):
        quad(arc(t,r,h),arc(u,r,h),arc(u,s,g),arc(t,s,g),tone,kind)
    # Lightly flared solid drum, ending at a genuinely lower roof. The
    # horizontal cap overlaps the octagonal conservative collision shell.
    for j in range(96):
        t=j*tau/96
        u=t+tau/96
        for r,h,s,g,tone in [(11.872,-2.718,12.183,3.677,WHITE),
                (12.183,3.677,12.446,4.131,IVORY),(12.446,4.131,12.941,10.717,WHITE),
                (12.941,10.717,13.014,10.916,IRON)]:
            wrap(t,u,r,h,s,g,tone)
    cyl(a,HALL-.049,b,13.029,.184,'b8b1a5',96,kind=12)
    # In the 156 s view four broadly spaced lower lights are visible
    # below groups of slender upper lights, all following the drum.
    def window(t,w,h,g,r,s):
        u,v=t-w/2,t+w/2
        wrap(u,v,r,h,s,g,'31485e',37)
        for k in (u,v):
            for d in (-.0067,.0067):
                quad(arc(k,r,h),arc(k+d,r+.056,h),arc(k+d,s+.056,g),arc(k,s,g),'a4adb1',12)
            beam(arc(k,r+.021,h),arc(k,s+.021,g),.029,IRON,4)
        beam(arc(u,r+.029,h),arc(v,r+.029,h),.038,METAL,4)
        beam(arc(u,s+.031,g),arc(v,s+.031,g),.044,METAL,4)
    for k in range(4):
        t=pi-.176+(k-1.5)*.486
        window(t,.224,.306,2.878,12.097,12.298)
        beam(arc(t,12.137,.311),arc(t,12.343,2.894),.041,IRON,5)
        for j in (-1,0,1):
            v=t+.102*j
            window(v,.056,4.045,9.007,12.526,12.922)
            beam(arc(v-.028,12.753,6.658),arc(v+.028,12.753,6.658),.038,IRON,4)
    for s in (-1.,1.):window(pi-.176+s*1.064,.064,5.622,8.828,12.655,12.93)
    # Curved, full-height glazed wings and an exposed triangular truss.
    # Both meet the narrow solid portions at the back. The individual
    # supports behind the western wing are not resolved in the photos.
    for t0,t1 in [(.261,1.781),(tau-1.781,tau-.261)]:
        n=16
        for j in range(n):
            t=t0+(t1-t0)*j/n
            u=t+(t1-t0)/n
            mid=(u+t)*.5
            wrap(t,u,13.817,-.859,13.817,.172,STONE,12)
            wrap(t,u,13.822,.168,13.822,1.223,'736056',12)
            wrap(t,u,13.957,1.217,13.957,1.41,TRIM,12)
            wrap(t,u,13.786,1.369,13.786,9.437,GLASS[(j//3+2)%len(GLASS)],37)
            wrap(t,u,13.781,1.369,13.795,1.284,IRON,12)
            wrap(t,u,13.991,9.316,13.991,9.586,IVORY,12)
            quad(arc(t,13.966,9.612),arc(u,13.966,9.612),arc(u,12.603,10.381),arc(t,12.603,10.381),'9cb2b7',37)
            for h in (1.435,4.975,8.389,9.342):
                beam(arc(t,13.886,h),arc(u,13.886,h),.051,METAL,4)
            beam(arc(t,13.905,8.422),arc(mid,13.905,9.294),.038,TRIM,4)
            beam(arc(mid,13.905,9.294),arc(u,13.905,8.422),.038,TRIM,4)
            beam(arc(t,13.914,9.508),arc(t,12.63,10.338),.048,TRIM,5)
            for k in ([t,u] if j==n-1 else [t]):
                cyl(*arc(k,13.836,5.323),.082,8.234,IVORY,6,kind=12)
            if j%2==0:
                q=t+(u-t)
                solid(*arc(q,13.26,4.315),2*13.927*sin(u-t)+.078,9.709,1.351,-q)
        for t in (t0,t1):
            quad(arc(t,12.,.139),arc(t,13.853,.139),arc(t,13.853,9.378),arc(t,12.65,10.331),DARK,37)
    # Thin raised hoop, not a thick cylinder or a solid disc. A slatted
    # outer band casts individual shadows on the inner parapet.
    for j in range(84):
        t=j*tau/84
        u=t+tau/84
        wrap(t,u,11.924,10.932,11.924,11.537,'aab3b5',12)
        wrap(t,u,12.021,11.528,12.742,11.528,'728c99',12)
        wrap(t,u,12.752,11.285,12.752,11.511,'467382',12)
        wrap(t,u,13.581,11.289,13.581,11.602,'75a2ac',12)
        wrap(t,u,13.566,11.579,13.913,11.579,TRIM,12)
        wrap(t,u,13.896,11.407,13.896,11.584,'75a2ac',12)
        beam(arc(t,11.921,11.642),arc(u,11.921,11.642),.072,TRIM,4)
        beam(arc(t,12.641,11.434),arc(t,13.786,11.434),.094,'93b4bd',4)
        if j%4==0:
            beam(arc(t,12.711,10.866),arc(t,13.489,11.391),.066,METAL,4)
    # Tall glazed stairs stand on the straight connections, set apart
    # from the circular glass rather than embedded within its wall.
    for x0,z0,rx,rz in [(-419.,-665.1,5.89,8.74),(-384.137,-634.702,5.98,4.082)]:
        yr=ground(x0,z0)-y
        box(*local(o,x0,5.184,z0),rx,13.35,rz,IRON,37)
        solid(*local(o,x0,5.197,z0),rx+.091,13.318,rz+.084)
        corners=[(x0+side*rx*.5,z0+v*rz*.5)for side,v in [(-1,-1),(1,-1),(1,1),(-1,1),(-1,-1)]]
        for j in range(4):
            f=Skin(o,j,corners)
            lattice(f,.019,f.length-.019,yr+.097,11.729,4,7,.108)
            for row in range(3):
                f.slab(f.c,3.216+row*3.686,f.length,.219,.177,METAL,.249,12)
            f.slab(.034,5.57,.196,12.932,.239,BRONZE,.177,12)
            f.slab(f.c,12.198,f.length+.319,.423,.315,WHITE,.123,12)
        box(*local(o,x0,11.966,z0),rx+.424,.331,rz+.339,'a7a8a1',12)
    # At 233.16 and 233.90 the nearer glazed staircase is at the east
    # end of the linking block. A short flight leads to its recessed
    # side entrance. The sizes are constrained by the original neck.
    z_door=-638.547
    x_door=-382.299
    h0=ground(-378.572,z_door)-y
    rise=.752
    stair(o,-378.572,z_door,3.544,1.786,rise,5,pi*.5,'aaa496',1.941,h0)
    f=Skin(o,0,[(x_door,z_door-1.756),(x_door,z_door+1.758)])
    f.slab(f.c,5.231,3.548,11.323,1.419,IVORY,-.573,17)
    doors(f,f.c,h0+rise+.021,2.135,2.749,2,.222)
    for side in (-1,1):
        f.slab(f.c+1.182*side,2.158,.203,2.941,.395,'babdc1',.281,12)
    f.slab(f.c,3.718,2.597,.245,.442,TRIM,.235,12)
    box(*local(o,-382.984,HALL+.062,z_door),1.978,.161,3.774,'b9b5b3',12)
    o['annex_door']=[x_door,z_door]
    # The northern return of the link is sheltered in the winter view.
    # Retain the solid at the back, since the image does not resolve the
    # depth of the recess.
    f=Skin(o,0,[(-414.592,-658.711),(-402.981,-658.711)])
    f.slab(f.c,6.924,11.834,1.882,4.411,IVORY,1.996,17)
    f.slab(f.c,7.878,12.056,.139,4.542,TRIM,2.017,12)
    for edge in (.209,f.length-.209):
        jamb(o,f,edge,2.783,.549,6.535,4.429,1.995,IVORY)
    panes(f,.417,f.length-.417,.113,5.973,8,3,.402)
    # Link on the lower roof and the inward face of the side stair.
    for x,z,w,d in [(-411.84,-644.182,15.427,6.746),(-425.647,-648.691,18.531,23.013)]:
        for s in (-1.,1.):
            box(*local(o,x,HALL+.241,z+s*d/2),w+.096,.536,.245,WHITE,17)
            box(*local(o,x+s*w/2,HALL+.242,z),.255,.537,d+.216,WHITE,17)
    f=Skin(o,0,[(-402.78,-637.846),(-395.154,-637.846)])
    for row in range(3):
        square_bank(f,.243,f.length-.456,3,(1.597+row*3.557,),1.227,2.057)

def roof(o):
    # Two penthouses face each other across the covered court. Separate
    # parapets, access doors and antenna supports replace the floating
    # frames. Western flat roofs are kept free of speculative equipment.
    h=ROOF
    def plant(x,z,w,d,side):
        box(*local(o,x,h+1.343,z),w,2.763,d,WHITE,17)
        box(*local(o,x,h+2.786,z),w+.079,.146,d+.079,'998e80',12)
        for s in (-1.,1.):
            box(*local(o,x,h+3.07,z+s*d*.5),w+.174,.598,.174,TRIM,12)
            box(*local(o,x+s*w*.5,h+3.07,z),.177,.598,d+.171,TRIM,12)
        # Dark door beneath a projecting drip with two brackets.
        face=z+side*d*.5
        door=x+.24
        box(*local(o,door,h+1.056,face+side*.071),1.248,2.18,.161,IRON,12)
        box(*local(o,door,h+1.046,face+side*.164),1.057,2.081,.066,'263d4c',17)
        box(*local(o,door,h+2.371,face+side*.489),1.877,.113,1.1,'a7a8a1',12)
        for s in (-1.,1.):
            beam(local(o,door+s*.731,h+2.06,face),local(o,door+s*.731,h+2.332,face+side*.614),.043,IRON,4)
        u=x+w*.5
        for i in range(2):
            v=z+side*(1.221-i*2.239)
            box(*local(o,u+.193,h+.644,v),.914,1.165,1.952,STONE,12)
            box(*local(o,u+.693,h+.599,v),.094,.912,1.739,IRON,12)
            for k in range(7):
                box(*local(o,u+.748,h+.304+k*.105,v),.062,.023,1.645,METAL,12)
        box(*local(o,u+.082,h+1.131,z-side*(d*.5-.773)),.218,2.354,1.092,'233543',17)
        for j in range(4):
            u=x+(j/3.-.5)*(w-.797)
            v=z+(-1 if j%2 else 1)*(d*.5-.492)
            height=4.761 if j!=1 else 5.417
            cyl(*local(o,u,h+(height+2.858)/2,v),.077,height-2.858,IRON,7)
            box(*local(o,u+.084,h+height-.768,v),.257,1.474,.389,IVORY,12)
        for j in range(2):
            u=x-w*.5+.85+j*1.212
            cyl(*local(o,u,h+3.511,z+.247),.168,1.411,METAL,10)
            cyl(*local(o,u,h+4.183,z+.247),.241,.128,IRON,10)
    plant(-357.014,-574.478,13.769,8.154,1)
    plant(-361.754,-609.923,8.927,8.321,-1)
    for z,x1,x2,width in [(-568.44,-454.,-341.,19.6),(-615.26,-442.,-335.,18.9)]:
        for j in range(11):
            v=z+(j/10.-.5)*width
            box(*local(o,(x1+x2)*.5,h+.019,v),x2-x1,.027,.034,'907f6e',12)
        for x in np.arange(x1+4,x2,10.22):
            box(*local(o,x,h+.024,z),.064,.029,width,'968576',12)
        box(*local(o,-394.712,h+.176,z),.391,.418,width+.677,STONE,12)
        # Stub vents flank the two long service runs.
        p=z+(1 if z>-590 else -1)*3.447
        box(*local(o,(x1+x2)*.5,h+.141,p),x2-x1,.243,.314,STONE,12)
        for x in np.arange(x1+1.48,x2,3.123):
            for s in (-1.,1.):
                cyl(*local(o,x,h+.113,p+s*1.238),.054,.306,BRONZE,6)
                cyl(*local(o,x,h+.291,p+s*1.238),.083,.076,METAL,6)
    # Cross wing roof lies only over the separator of the two real wells.
    box(*local(o,-392.412,h+.044,-592.36),6.671,.176,25.653,'aea295',12)
    for x in (-395.734,-389.186):
        box(*local(o,x,h+.361,-592.36),.184,.635,25.732,WHITE,12)
    box(*local(o,-341.536,h+.028,-574.641),15.612,.058,10.27,'485761',12)
    for j in range(6):
        box(*local(o,-341.587,h+.069,-579.166+1.616*j),15.387,.074,.039,IRON,12)

def portico(o):
    """Narrow windows turn onto both walls of the recessed porch.
    Aerials 233.16 and 234.96 resolve two rows of vertical lights on
    the long cheeks, and three rows of squares on the short turn.
    """
    x=-349.812
    low,high=-605.,-580.
    o['glazed_return']=dict(x=x,opening=5.18,head=3.432+RISE)
    def face(z1,z2,y0,y1,n,m):
        width=z2-z1
        height=y1-y0
        box(*local(o,x,(y0+y1)/2,(z1+z2)/2),.221,height,width,'23303a',12)
        solid(*local(o,x,(y0+y1)/2,(z1+z2)/2),.246,height,width)
        for reverse in (False,True):
            e=[(x,z1),(x,z2)]
            f=Skin(o,0,e[::-1] if reverse else e)
            panes(f,0.,width,y0,y1,n,m,.158,37,'35424a',.048)
            for i in range(n+1):
                f.slab(width*i/n,(y0+y1)*.5,.079,height,.117,'6f7775',.178,12)
            for j in range(m+1):
                f.slab(width*.5,y0+height*j/m,width+.03,.082,.139,'5a666a',.176,12)
            if y0<RISE+.1:
                doors(f,width*.5,RISE+.023,min(width-.17,6.23),3.186,6,.243)
    face(low,-595.09,-.11,RISE+3.436,6,2)
    face(-589.91,high,-.11,RISE+3.436,6,2)
    o.setdefault('overhead_solids',[]).append(len(o['solids']))
    face(low,high,RISE+3.432,RISE+14.921,16,6)
    # The banner is legible as a dark red strip only.
    box(*local(o,x+.441,RISE+3.834,-592.5),.042,.519,8.941,'983c44',17)
    for h in (3.512,7.302,11.138):
        box(*local(o,x,h+RISE,-592.5),.619,.196,25.093,'767f7c',12)
    for z in (-595.24,-589.76):
        box(*local(o,x,RISE+1.785,z),.637,4.162,.27,'4e585c',12)
    # Two inhabited wings have different offsets. Do not fill the centre.
    box(*local(o,-340.56,9.516,-580.631),18.227,10.591,1.581,WHITE,17)
    box(*local(o,-342.834,9.791,-604.283),14.194,10.342,1.171,WHITE,17)
    box(*local(o,-338.823,9.899,-607.833),6.456,10.251,8.312,WHITE,17)
    # Two rows of seven slot windows on each cheek, the inner row on
    # the short northern turn is partly concealed by the square apertures.
    for j,(a,b) in enumerate([((-349.694,-581.433),(-331.583,-581.433)),
                             ((-335.627,-603.651),(-349.52,-603.651))]):
        f=Skin(o,0,[a,b])
        start=.884 if not j else .713
        n=7 if not j else 6
        step=(f.length-start*2)/n
        for i in range(n):
            for row in range(2):
                u=start+(i+.5)*step
                y=6.63+row*4.096
                f.recess(u,y,.596,2.676,.047,.193)
                f.panel(u,y,.595,2.674,IRON,.048,12)
                f.pane(u,y,.439,2.555,.089,DARK,37)
                f.slab(u,y+.24,.492,.046,.078,METAL,.117,12)
                f.slab(u,y-1.375,.692,.083,.261,TRIM,.121,12)
    f=Skin(o,0,[(-335.581,-611.933),(-335.581,-603.643)])
    for row in range(3):
        for col in range(4):
            u=1.04+col*1.656
            y=7.559+row*1.901
            f.recess(u,y,.458,.453,.042,.162)
            f.panel(u,y,.444,.441,IRON,.071,12)
            f.pane(u,y,.35,.355,.089,DARK,37)
    # The terrace is continuous behind the north colonnade, with a
    # short through-depth return to the projecting frame and pillar.
    box(*local(o,-334.209,14.963,-607.959),3.121,.515,8.277,WHITE,17)
    for x,z in [(-333.84,-604.62),(-333.84,-608.83),(-333.84,-613.072)]:
        cyl(*local(o,x,15.091,z),.617,.253,'dadbd6',20,kind=12)

def detail(o):
    """Bind visual trims to the same walls as the base shell. No window
    sheet across the court, slot apertures, stairs or the hanging box.
    """
    rec=layer(o,'N recessed court and galleries',5)
    rec['walls']=[3,4,5,8,44]
    for j,(z,a,b) in enumerate([(-605.,-346.,-389.),(-580.,-389.,-349.91)]):
        f=Skin(o,0,[(a,z),(b,z)])
        for row,y in enumerate((2.72,6.651,10.622,14.64)):
            for k in range(12):
                x=.817+(k+.5)*(f.length-1.634)/12
                f.window(x,y,2.105,2.277,.381,row,k,2,16,.174)
    f=Skin(o,0,[(-389.,-605.),(-389.,-580.)])
    for row in range(4):
        for k in range(18):
            x=.04+(k+.5)*24.92/18
            y=.28+(row+.5)*(ROOF-.764)/4
            f.window(x,y,24.92/18-.118,(ROOF-.764)/4-.472,.368,row,k,2,1,.196,False)
    # Recess, centre bars and narrow returns of the tall projecting glass.
    f=Skin(o,0,[(-333.432,-580.89),(-333.432,-572.129)])
    for k in range(10):
        x=.029+k*(f.length-.058)/9
        f.slab(x,8.189,.067,6.858,.201,METAL,.253,12)
    for j in range(5):
        f.slab(f.c,4.768+j*1.709,f.length,.059,.156,IRON,.237,12)
    f=sides(o)[8]
    for k in range(14):
        f.slab(1.267+(26.409-1.267)*k/13,6.031,.074,1.874,.233,IRON,3.782,12)
    # The weather joints on the south wall stop as the long slot returns.
    for u in [2.232,8.612,14.988,21.363,27.746,34.11]:
        for y in (12.111,16.925):f.slab(u,y,.024,.963,.065,'a4adb1',2.699,12)
    return rec

