"""Exterior shells of the research building and east wing.

The four tall middle courses, stepped bases and arcaded attics follow
the day flights and the sweep from 338 to 350 s. The map's storey data
stays in metadata. Facade rows need not equal internal floor numbers.
"""
from math import cos,sin,pi
from architecture import body,shell,layer,local,ground,box,beam,cyl,quad,tri,solid,doors,Skin
from facades import Wall
from yanxue import CHALK,PORCELAIN,STONE,BAND,REVEAL,GLASS,IRON
import research_plan as rp

WEST,EAST=rp.WEST,rp.EAST
IDS=rp.IDS
apply=rp.apply
H0=rp.HALL
H1=rp.BAR
COOL='eae9e1'
SKIRT='c9c2b7'
BASE='a9a299'
TINT=('264659','42586a','435a71','40586c','375461','3f5769','425260')
HAZE='c6c9c3'
PLATE='bfb8ab'
CAP='938c7f'

def face(o,j,a,b):
    f=Skin(o,0,[a,b])
    f.j=j
    return f

def slit(f,u,y,w,h,close,k=0,q=.336,n=2,large=False):
    # The return, dark frame and sill remain in the distant model.
    # Muntins sit in front of the glass but back from the outer reveal.
    d=q-.153
    if not close:
        f.recess(u,y,w,h,d-.023,q,'afa99f')
        f.face(u,y,w+.031,h+.041,'35454d',d-.018,12)
        f.pane(u,y,w-.094,h-.105,d,TINT[(k*3+f.j*7+round(u))%len(TINT)],16)
        l,r=u-w*.5,u+w*.5
        a=y-h*.5
        quad(f.pt(l-.074,a-.024,q+.094),f.pt(r+.074,a-.024,q+.094),
             f.pt(r+.074,a+.001,d),f.pt(l-.074,a+.001,d),CHALK,12)
        f.face(u,a-.074,w+.154,.105,PORCELAIN,q+.093,12)
        if large:
            for x in (l-.072,r+.072):f.slab(x,y,.16,h+.258,.247,PORCELAIN,q-.017,17)
        return
    for j in range(1,n):f.face(u+(j/n-.5)*w,y,.052,h,IRON,d+.055,12)
    f.face(u,y+h*.206,w,.049,IRON,d+.062,12)
    f.face(u,y+h*.206-.028,w,.012,CHALK,d+.066,12)
    f.face(u,y-h*.5-.124,w+.106,.024,'848789',q+.104,12)
    if large:
        f.slab(u,y+h*.5+.099,w+.397,.157,.278,CHALK,q-.015,12)
        f.slab(u,y-h*.5-.152,w+.307,.153,.36,BAND,q-.016,12)

def arch(f,u,sill,head,width,rise,close,q=.377,deep=False):
    # Both vertical jambs return into the arch.
    count=15 if deep else 9
    a=width*.5
    trim=.152 if deep else .097
    depth=.21 if deep else .127
    back=q-depth
    def arc(j,e,d):
        angle=pi*j/count
        return f.pt(u+(a+e)*cos(angle),head+(rise+e)*sin(angle),d)
    if not close:
        f.face(u,(sill+head)*.5,width+.036,head-sill+.045,REVEAL,back-.026,12)
        f.pane(u,(sill+head)*.5,width-.079,head-sill-.075,back,GLASS,37)
        for j in range(count):
            tri(f.pt(u,head-.011,back),arc(j,0.,back),arc(j+1,0.,back),GLASS,1)
            quad(arc(j,0.,back),arc(j+1,0.,back),arc(j+1,.008,q),arc(j,.008,q),REVEAL,12)
            quad(arc(j,.008,q),arc(j+1,.008,q),arc(j+1,trim,q+.028),arc(j,trim,q+.028),PORCELAIN,17)
        for s in (-1.,1.):
            f.slab(u+s*(a+trim*.5),.5*(sill+head),trim,head-sill+.047,depth+.079,CHALK,back+depth*.49,17)
        f.slab(u,sill-.068,width+.329,.147,.277,STONE,q-.026,12)
        return
    f.face(u,head,width,.063,IRON,back+.039,12)
    if deep:
        for j in range(1,4):
            k=round(j*count/4)
            beam(f.pt(u,head,back+.04),arc(k,0.,back+.042),.031,IRON,4)
            f.face(u-a+width*j/4.,(sill+head)*.5,.067,head-sill,IRON,back+.046,12)
        f.face(u,sill+(head-sill)*.64,width,.091,IRON,back+.054,12)
        for j in range(1,count,2):
            beam(arc(j,.004,q+.029),arc(j,trim,q+.043),.009,BAND,4)
    else:
        f.face(u,(sill+head+rise)*.5,.044,head+rise-sill,IRON,back+.041,12)

def air_box(f,u,y,q,near):
    # Isolated fan housings and conduit based on the north side in 230.
    if not near:
        f.slab(u,y,.91,.646,.43,'d1cfc8',q+.163,17)
    else:
        for t in range(6):f.face(u-.038,y+(t-2.5)*.077,.637,.038,'777d7b',q+.389,12)
        for s in (-1.,1.):f.slab(u+s*.305,y-.377,.054,.083,.53,IRON,q+.151,12)
        beam(f.pt(u+.361,y-.089,q+.34),f.pt(u+.519,y-.466,q-.105),.024,STONE,5)

def rim(f,h,close,court=True):
    # Keep the major facade work inside the 0.52 m clearance at the
    # southwest corner. Upper trim overhangs only above the walk.
    l=f.length;c=f.c
    if not close:
        for y,d,w,offset,tint in [(h-.308,.357,.339,.091,CHALK),
                       (h-.071,.13,.52,.161,PORCELAIN),
                       (h+.204,.41,.214,.013,STONE),(h+.435,.143,.341,.025,PLATE)]:
            f.slab(c,y,l+.063,d,w,tint,offset,12 if y>h else 17)
        if court:
            f.slab(c,h-4.376,l+.075,.359,.414,CHALK,.138,17)
            f.slab(c,h-4.651,l+.084,.191,.489,PORCELAIN,.178,12)
    elif court:
        for y in (h-4.896,h-5.044,h-.567):
            f.face(c,y,l,.049,BAND,.28,12)

def plinth(f,close,ground_course=True):
    l=f.length
    if not close:
        f.slab(f.c,2.91,l+.059,11.385,.117,SKIRT,.033,17)
        f.slab(f.c,-1.373,l+.105,2.937,.219,BASE,.071,12)
        for y,d,w,q,t in [(8.613,.276,.343,.144,CHALK),(8.876,.149,.512,.176,PORCELAIN),
                          (9.087,.21,.364,.126,STONE)]:
            f.slab(f.c,y,l+.109,d,w,t,q,12)
    else:
        for y in (-1.03,-.626,-.228,.481,.716,3.655,4.154,7.379,7.867):
            f.face(f.c,y,l,.021,BASE if y>.15 else REVEAL,.114 if y>0 else .197,12)
        if ground_course:f.face(f.c,8.302,l,.031,REVEAL,.163,12)

def courses(f,u,close,h,paired=False,wide=False,lo=0,seed=0,q=.313,shade=True):
    # Lower two rows differ both in glass and sill height. A tall entrance
    # or return may occupy both of these rows.
    main_width=2.252 if wide else 1.548
    if not lo:
        for k,(y,b)in enumerate([(2.338,2.079),(6.256,1.513)]):
            slit(f,u,y,min(1.598,main_width),b,close,seed+k,q,2)
    pitch=(h-4.846-9.12)*.25
    for j in range(4):
        if lo and 9.12+pitch*j<lo-.268:continue
        y=9.12+pitch*(j+.492)
        if paired:
            for s in (-1,1):slit(f,u+s*.815,y,1.293,pitch*.713,close,j+seed,.351,2,True)
            if not close:f.face(u,y,.169,pitch+.018,CHALK,.266,12)
        else:
            slit(f,u,y,main_width,pitch*.638,close,j+seed,q,3 if wide else 2,wide)
    if shade:
        arch(f,u,h-3.937,h-2.618,1.526,.873,close,q+.033)
    elif paired:
        for s in (-1,1):slit(f,u+s*1.434,h-2.342,1.358,2.052,close,seed,q-.008,2)
    else:
        slit(f,u,h-2.338,main_width,1.943,close,seed,q,2)

def flank(f,n,close,h,ornament=True,west=False):
    step=f.length/n
    pitch=(h-4.846-9.12)*.25
    for k in range(n):
        u=step*(k+.5)
        courses(f,u,close,h,seed=k+f.j,shade=ornament)
        if not close:
            if k:
                v=u-step*.5
                f.slab(v,9.111+pitch*2.,.494,pitch*4+.066,.46,PORCELAIN,.196,17)
                f.slab(v,9.414,.714,.468,.53,STONE,.231,17)
                f.slab(v,h-5.342,.697,.326,.56,PORCELAIN,.246,17)
            # Window jambs run to the belt, stopping short of the attic arch.
            for side in (-1,1):
                f.face(u+side*.972,9.111+pitch*2.,.087,pitch*4-.286,'c7bfb5',.155,12)
            if k%2==1:f.slab(u,9.111+pitch*2.,2.283,pitch*4-.056,.119,CHALK,.044,17)
        if west and (f.j+k)%4!=0:
            y=9.12+pitch*((f.j+3*k)%3+.294)
            air_box(f,u+1.162,y,.254,close)
            if close and (k+f.j)%3==2:
                f.slab(u+1.433,y+1.238,.057,3.133,.093,STONE,.317,12)
    return n

def end_wall(f,kind,close,h):
    # The two west stair towers have a single paired stack. The recessed
    # return beside each tower is broad blank stone in 228.58.
    w=f.length
    if kind=='blank':
        if not close:
            f.slab(f.c,17.411,w-.168,16.665,.169,CHALK,.061,17)
        if close:
            for u0 in (.44,w-.44):
                f.slab(u0,17.42,.316,16.96,.316,PORCELAIN,.175,17)
            for y in (11.458,15.477,19.724,23.903):f.face(f.c,y,w-.139,.031,STONE,.194,12)
        # The narrow slit belongs to the return beside the featureless
        # part of each stair core, visible behind the foreground tower.
        u=w-.947 if f.j==2 else .963
        for j in range(4):
            slit(f,u,11.11+j*4.246,.941,2.074,close,j,.394,1)
        arch(f,u,h-3.921,h-2.724,1.148,.698,close,.436)
        if not close:
            f.slab(u,4.114,1.661,.139,1.163,BAND,.533,12)
            f.slab(u,4.232,1.763,.127,1.242,CHALK,.536,12)
            f.slab(u,17.565,.915,15.932,.189,HAZE,.084,17)
        slit(f,u,6.417,1.056,1.397,close,0,.386,1)
        return 1
    if kind=='shaft':
        for r in range(4):
            slit(f,w*.43,11.22+4.164*r,min(1.216,.517*w),2.233,close,r,.284,2)
        if w>2.87:arch(f,w*.43,h-3.834,h-2.673,1.303,.678,close,.291)
        return 1
    if kind=='paired':
        courses(f,f.c,close,h,paired=True,q=.304,shade=False)
        if not close:
            for s in (-1.,1.):
                u=f.c+s*w*.36
                f.slab(u,17.411,.523,16.442,.263,CHALK,.147,17)
                for y,span,d in [(25.218,.632,.201),(25.472,.784,.143),(25.723,.902,.211)]:
                    f.slab(u,y,span,d,.379,PORCELAIN,.206,17)
        return 2
    return 0

def high_pair(f,k,close,h):
    # Paired tall window stacks above the side arches of a porch.
    for side in (-1,1):
        u=f.c+side*min(1.733,f.length*.188)
        courses(f,u,close,h,wide=True,lo=8.35,seed=k,shade=False)
    arch(f,f.c,.24,5.583,4.003,1.989,close,.485,True)
    if not close:
        for s in (-1,1):
            f.slab(f.c+s*(f.c-.21),17.444,.548,16.386,.426,CHALK,.231,17)
    return 2

def steel(f,u,start,end,width,close,lower=False):
    """Transoms align the three central shafts vertically. Place actual
    glass behind the paired columns, leaving deep shadow lines.
    """
    h=end-start
    if not close:
        # The recess itself is unobstructed. Above the entrance transom
        # the glazing has deep double jambs, leaving each light visible.
        f.slab(u,(start+end)*.5,width+.186,h+.091,.093,REVEAL,.046,12)
        rows=2 if lower else 4
        for j in range(rows):
            f.pane(u,start+h*(j+.5)/rows,width-.068,h/rows-.077,.112,
                   '16282d' if not lower else '1b3039',19)
            if j:
                # A spandrel at each gallery floor instead of one continuous mirror.
                f.face(u,start+h*j/rows,width,.36,'2f4145',.171,12)
        for j in range(1,rows):
            f.slab(u,start+h*j/rows,width+.124,.119,.19,IRON,.228,12)
        for j in range(1,5):
            f.slab(u+width*(j/5-.5),.5*(start+end),.067,h,.166,IRON,.198,12)
        for s in (-1.,1.):
            f.slab(u+s*(width*.5+.098),.5*(start+end),.154,h,.781,STONE,.437,12)
        for side in (-1,1):
            f.slab(u+side*(width*.5+.093),.5*(start+end),.25,h+.16,.693,PORCELAIN,.351,17)
    else:
        rows=5 if lower else 12
        for k in range(1,rows):
            f.face(u,start+h*k/rows,width,.053,IRON,.282,12)
        if not lower:
            for k in range(4):
                y=start+h*(k+.48)/4.
                for s in (-1,1):f.slab(u,y+s*.464,width*.758,.067,.111,'858b8a',.298,12)
                for j in range(4):
                    f.face(u+(j-1.5)*width*.214,y,.054,.931,'858b8a',.354,12)



def _soffit(w,pt,center,span,depth,apex):
    """Return the curved fascia into the two jambs. Radial seams are
    estimated. Keep this trim in the near mesh, off the collision hull."""
    for j in range(20):
        t=pi*((j+.5)/20.-.5)
        a=pt(t,apex-1.105,.19)
        x=center+(span-.19)*.18*sin(t)
        b=w.pt(x,apex-1.105,1.17+(depth-.19)*.18*cos(t))
        beam(a,b,.025,'928678',4)
    for i in range(40):
        a=pi*(i/40.-.5)
        b=a+pi/40.
        for low,high,q,tone,kind in [(-1.025,-.945,-.128,'675f56',12),
                                    (-.84,-.778,-.031,'ffdb91',22)]:
            quad(pt(a,apex+low,q),pt(b,apex+low,q),
                 pt(b,apex+high,q),pt(a,apex+high,q),tone,kind)
        if i%2==0:
            beam(pt(a,apex-.89,-.025),pt(a,apex-.286,-.025),.022,'82766a',4)
    # Raised perimeter curb and two equipment covers seen above the porch.
    for j in range(20):
        a,b=pi*(j/20.-.5),pi*((j+1)/20.-.5)
        beam(pt(a,apex+.169,.46),pt(b,apex+.169,.46),.062,STONE,5)
    for s in (-1,1):
        u=center+span*.753*s
        w.slab(u,apex+.216,1.753,.36,2.411,'cabfae',1.745,12)
        for k in range(6):
            w.face(u,apex+.117+k*.042,1.503,.021,'645d58',2.965,12)


def colonnade(o,w,kind,detail):
    # Keep four western and six side columns. The canopy stops well
    # before the outer arc of the steps and the roadway beyond it.
    west=kind=='west'
    south=kind=='south'
    span=13.64 if west else 14.782
    depth=14.65 if west else 9.711 if south else 9.38
    apex=9.926 if west else 9.763 if south else 9.578
    floor=rp.STAIRS*rp.STEP if south else .0
    center=w.c
    def pt(t,y,inset=0.):
        return w.pt(center+(span-inset)*sin(t),y,(depth-inset)*cos(t)+1.15)
    if not detail:
        for k in range(40):
            a,b=pi*(k/40.-.5),pi*((k+1)/40.-.5)
            tri(w.pt(center,apex,.172),pt(a,apex),pt(b,apex),PLATE,12)
            tri(w.pt(center,apex-1.091,.172),pt(b,apex-1.091),pt(a,apex-1.091),'c3b9ab',12)
            for low,high,bump,col in [(-1.092,-.91,-.093,PORCELAIN),(-.91,-.27,.0,'d5cbbf'),
                                      (-.27,-.203,-.058,BAND),(-.203,.056,-.115,PORCELAIN)]:
                quad(pt(a,apex+low,bump),pt(b,apex+low,bump),
                     pt(b,apex+high,bump),pt(a,apex+high,bump),col,12)
            beam(pt(a,apex+.093,.014),pt(b,apex+.093,.014),.07,STONE,5)
        # Close the horizontal chord where the ellipse returns to the body.
        w.slab(center,apex-.563,span*2,1.092,1.092,CHALK,.626,17)
        for s in (-1.,1.):
            w.slab(center+s*(span-.106),apex-.53,.249,1.037,1.189,CHALK,.62,17)
    angles=(-1.,-.342,.342,1.) if west else (-1.101,-.635,-.18,.18,.635,1.101)
    for t in angles:
        x,_,z=pt(t,0.,1.15)
        here=ground(x+o['pos'][0],z+o['pos'][2])-o['pos'][1]
        high=apex-1.024
        if not detail:
            for y0,y1,r,r2,tint in [(here-.172,here+.219,.923,.913,BAND),
                 (here+.219,here+.415,.846,.793,CHALK),
                 (here+.415,here+.561,.751,.677,PORCELAIN),
                 (here+.561,high-.59,.648,.571,CHALK),
                 (high-.59,high-.362,.658,.72,PORCELAIN),
                 (high-.362,high-.16,.746,.782,STONE),
                 (high-.16,high,.839,.864,CHALK)]:
                cyl(x,(y0+y1)*.5,z,r,y1-y0,tint,16,r2,17)
            solid(x,.5*(here+high),z,1.193,high-here,1.193,w.angle)
            solid(x,here+.218,z,1.521,.491,1.521,w.angle)
        else:
            for j in range(11):
                a=2*pi*j/11.
                beam((x+.645*cos(a),here+.667,z+.645*sin(a)),
                     (x+.571*cos(a),high-.761,z+.571*sin(a)),.012,BAND,4)
    if not detail:
        # Three inset doors under the portico. Crossbars and side lights
        # stay attached to the parent in either rendering preset.
        pitch=7.544 if west else 6.081
        for k in (-1,0,1):
            u=center+pitch*k
            w.slab(u,floor+1.67,pitch-.189,3.361,.274,IRON,.135,12)
            doors(w,u,floor+.036,pitch-.627,3.134,6,.439)
            w.slab(u,floor+3.318,pitch-.073,.233,.191,IRON,.496,12)
            # Glazed door pairs, pull handles and the stone threshold.
            for leaf in range(6):
                step=(pitch-.627)/6.
                centre=u+(leaf-2.5)*step
                v=centre+step*(.33 if leaf%2==0 else -.33)
                w.slab(v,floor+1.38,.042,.831,.111,'cfc3a8',.564,12)
                w.face(centre,floor+.273,step-.089,.314,IRON,.48,12)
            w.slab(u,floor+3.596,pitch-.167,.107,.713,STONE,.522,12)
            for j in range(4):
                w.slab(u+(j-1.5)*pitch/4,floor+3.269,.09,.182,.07,STONE,.633,12)
            solid(*w.pt(u,floor+1.637,.251),pitch-.397,3.591,.512,w.angle)
    for k in (-1,0,1):
        u=center+k*(7.544 if west else 6.081)
        steel(w,u,floor+3.403,apex-1.104,6.694 if west else 5.336,detail,True)
    if not detail:
        for u in (-1.,1.):
            for k in range(2):
                v=center+u*(6.631+1.267*k)
                w.slab(v,apex+.536,1.018,1.026,.594,STONE,1.274,12)
                w.face(v,apex+.552,.831,.817,IRON,1.594,12)
                for j in range(5):
                    w.slab(v,apex+.267+.135*j,.81,.042,.06,'8b8c85',1.632,12)
    else:
        _soffit(w,pt,center,span,depth,apex)
        # Narrow perimeter fixture, visible from the upper approaches
        # and in the evening flight. Follow the ellipse without filling it.
        for j in range(40):
            a,b=pi*(j/40.-.5),pi*((j+1)/40.-.5)
            quad(pt(a,apex-.882,-.081),pt(b,apex-.882,-.081),
                 pt(b,apex-.796,-.081),pt(a,apex-.796,-.081),'f7cf87',22)
        for j in range(8):
            t=(j/7.-.5)*2.302
            cyl(*pt(t,apex-1.132,2.627),.143,.08,'f9deaf',9,kind=2)

def central(o,f,which,close,h):
    western=which=='west'
    rim(f,h,close)
    span=7.924 if western else 6.421
    base=9.92 if western else 9.684
    stop=h-4.748
    for k in (-1,0,1):
        u=f.c+span*k
        steel(f,u,base+.107,stop,span*.677,close)
        if western:arch(f,u,h-3.934,h-2.611,span*.586,1.495,close,.556,True)
        else:slit(f,u,h-2.078,span*.691,1.718,close,k,.458,4,True)
    if not close:
        course=[(base+.052,.217,.881,.32,PORCELAIN),(base+.215,.113,.938,.351,BAND),
                (stop,.447,1.166,.409,CHALK),(stop+.291,.121,1.274,.456,PORCELAIN)]
        for y,t,d,q,c in course:f.slab(f.c,y,f.length+.131,t,d,c,q,12)
        for k in (-1.5,-.5,.5,1.5):
            for a in (-.517,.517):
                u=f.c+k*span+a
                x,y,z=f.pt(u,(base+stop)*.5,1.106)
                cyl(x,y,z,.446,stop-base+.04,CHALK,14,.389,17)
                for yy in (base+.286,stop-.308):
                    cyl(x,yy,z,.553,.306,PORCELAIN,14,kind=17)
                    cyl(x,yy+.085,z,.565,.076,CHALK,14,kind=12)
    if western:
        for s in (-1,1):
            c=f.c+s*17.188
            arch(f,c,.16,5.41,4.216,2.162,close,.667,True)
            for t in (-1,1):
                for k in range(4):
                    slit(f,c+t*1.383,11.815+4.031*k,1.671,2.537,close,k,.461,2,True)
            slit(f,c,h-2.148,4.261,1.811,close,0,.394,4)
    colonnade(o,f,which,close)
    return 7 if western else 3

FRONTS={5:'west',17:'south',43:'north'}
# Master and reverse angles resolve the distinct corner strips and the
# two stair walls. Back elevations remain estimates. Numbers are OSM
# segment numbers, not building IDs.
PAIRED={0,9,10,23,25,36,37,49}
REVEALS={11,14,16,18,20,22,40,42,44,46,48}
SLOTS={1,8,24,35}
COUNTS={4:5,12:3,13:3,26:2,27:5,28:5,29:5,31:5,32:3,33:7,34:2,38:2}
def west_side(o,f,close,split):
    j=f.j
    if j in FRONTS:return central(o,f,FRONTS[j],close,H0)
    if j==30:
        rim(f,H0,close)
        courses(f,f.c,close,H0,wide=True,lo=rp.LINK,seed=j)
        return 1
    rim(f,H0,close)
    plinth(f,close,j not in REVEALS)
    if j in REVEALS:return 0
    if j in (2,7):return end_wall(f,'blank',close,H0)
    if j in PAIRED:return end_wall(f,'paired',close,H0)
    if j in SLOTS:return end_wall(f,'shaft',close,H0)
    if j in (15,19,41,45):return high_pair(f,j,close,H0)
    n=split or COUNTS[j]
    return flank(f,n,close,H0,True,3<=j<=6 or j in (12,13,21,39,47))

def cap_rooms(o):
    # Two short raised rooms with lower louvres. Positions and widths are
    # visual estimates. Fit inside the roof and keep both ends capped.
    for i,x,z,yaw,w,d in [(0,106.551,306.106,.349,6.637,3.637),
                      (1,108.232,391.03,-.291,6.484,4.112),
                      (2,189.44,389.359,.277,9.631,2.901),
                      (3,193.37,308.775,-.27,8.846,2.817)]:
        x,y,z=local(o,x,H0,z)
        box(x,y+.643,z,w,1.331,d,PLATE,17,yaw)
        box(x,y+1.322,z,w+.248,.153,d+.233,HAZE,12,yaw)
        for j in range(4):
            px,pz=(j-1.5)*w*.206,d*.5+.044
            box(x+px*cos(yaw)-pz*sin(yaw),y+.632,z+px*sin(yaw)+pz*cos(yaw),
                w*.147,.641,.121,IRON,12,yaw)
    # Mechanical return inside the long parapet, visible in 230.
    for z0,z1,s in [(310.771,316.25,-1.),(386.891,380.12,1.)]:
        a,b=(112.412,z0),(127.844,z1)
        w=Wall(a,b,o['pos'][0],o['pos'][2])
        c=w.length*.5
        for k in (-1.,1.):
            w.slab(c,H0+.294,w.length,.658,.174,CHALK,k*2.01,17)
            w.slab(c,H0+.651,w.length+.164,.128,.247,HAZE,k*2.01,12)
        for u in (.082,w.length-.083):
            w.slab(u,H0+.296,.171,.658,4.1,CHALK,.0,17)
        for k in range(5):
            w.slab((k+.5)*w.length/5,H0+.059,.16,.133,3.925,REVEAL,.0,12)
        for k in range(2):
            x,y,z=w.pt(4.681+k*7.638,H0+.458,s*3.167)
            cyl(x,y,z,.278,.957,HAZE,8,kind=12)
            cyl(x,y+.492,z,.372,.116,IRON,8,kind=12)

def finish_west(o,close,part=0):
    if close:
        group='研学楼北翼 · 门廊、转角与西庭窗格' if part==0 else '研学楼南翼 · 侧门拱窗和窗楣'
        rec=layer(o,group,version=6 if part==0 else 7)
    for j,a,b,n in rp.west_segments():
        if close and (0 if (a[1]+b[1])*.5<351 else 1)!=part:continue
        f=face(o,j,a,b)
        count=west_side(o,f,close,n)
        if close and count:
            rec['walls'].append(j);rec['bays'].append(count)
    if close:return rec
    cap_rooms(o)
    o.update(entry_zones=[dict(pos=[128.33,348.68],normal=[-1.,0.]),
            dict(pos=[153.1,309.06],normal=[0.,-1.]),
            dict(pos=[rp.SX,rp.SZ],normal=[-rp.S,rp.C])])
    return o

def short_end(f,close,h):
    # The south end in 349.82 has an arched base with narrower square
    # lights above; the east face itself is not visible from the street.
    count=3
    delta=(f.length-.378)/count
    for j in range(count):
        u=.189+delta*(j+.5)
        slit(f,u,6.446,1.537,1.287,close,j)
        courses(f,u,close,h,lo=8.66,seed=j,shade=True)
        if j:
            if not close:f.slab(u-delta*.5,16.998,.278,15.829,.351,PORCELAIN,.154,17)
    arch(f,f.c,.137,3.11,4.26,1.422,close,.414,True)
    if not close:
        for s in (-1,1):
            f.slab(f.c+s*3.799,2.261,.429,4.377,.408,CHALK,.172,17)
    return count

def main_gate(o,f,close):
    # East entry. Location inferred from the projecting bay and mapped
    # parking side. Keep it editable, omit speculative plaques or fixtures.
    w=f.length
    u=f.c
    x,_,z=f.pt(u,0.,.114)
    base=ground(x+o['pos'][0],z+o['pos'][2])-o['pos'][1]
    if not close:
        f.slab(u,base+2.377,8.362,5.112,.541,REVEAL,.172,17)
        for s in (-1.,1.):
            f.slab(u+s*4.961,4.468,.444,8.919,.772,CHALK,.371,17)
            f.slab(u+s*4.961,.317,.726,1.382,1.074,STONE,.413,12)
        doors(f,u,base+.013,5.296,3.332,6,.643)
        for s in (-1.,1.):
            slit(f,u+s*3.458,base+1.829,1.146,3.36,False,3,.835)
            f.slab(u+s*4.241,base+2.683,.431,5.56,1.072,CHALK,.467,17)
            f.slab(u+s*4.241,base+.448,.66,1.047,1.146,BAND,.51,12)
            solid(*f.pt(u+s*4.241,base+2.566,.486),.461,5.528,1.08,f.angle)
        solid(*f.pt(u,base+1.928,.386),7.988,4.226,.691,f.angle)
        for y,d,width,depth,tint in [(4.127,.269,9.845,3.188,STONE),(4.592,.692,9.766,3.077,CHALK),
                   (4.991,.137,9.947,3.211,PORCELAIN)]:
            f.slab(u,base+y,width,d,depth,tint,depth*.5-.016,12)
        for t in (-1.,0.,1.):
            f.slab(u+2.063*t,base+3.954,.304,.047,.198,'f9deaf',2.367,22)
    for j in range(3):
        slit(f,u+2.358*(j-1),base+6.618,2.02,1.938,close,j,.358,3)
    for s in (-1.,1.):
        arch(f,u+s*7.46,base+.531,base+3.443,2.951,1.28,close,.429,True)
        slit(f,u+s*7.46,base+6.418,1.776,1.361,close,0,.387,2)
    for j in range(5):
        x=u+(j-2)*3.678
        courses(f,x,close,H1,lo=8.84,seed=j,shade=(j in (1,2,3)))
        if not close and j in (0,4):f.slab(x,17.236,3.318,16.447,.158,COOL,.044,17)
    if not close:
        pos=f.pt(u,0.,.0)
        o['entry_zones']=[dict(pos=[pos[0]+o['pos'][0],pos[2]+o['pos'][2]],normal=[f.dz,-f.dx],confirmed=False)]
    return 5

def connector(f,j,close):
    if j==5:return 0
    if j in (4,6):
        # Vertical walls of the low transverse link. Leave the two courts
        # open either side of it. The mapped footprint is continuous.
        rim(f,rp.LINK,close,False)
        n=5
        for k in range(n):
            u=(k+.5)*f.length/n
            for r in (0,1):slit(f,u,2.195+4.092*r,2.454,2.285,close,k,.338,3,True)
        return n
    rim(f,rp.MID,close,False)
    if not close:
        for y,d,h,tint in ((.39,.243,.329,BAND),(4.527,.187,.274,CHALK),
                   (8.744,.357,.432,PORCELAIN),(rp.MID-.918,.169,.351,STONE)):
            f.slab(f.c,y,f.length+.127,d,h,tint,.103,12)
    if f.length<4.06:
        if close:f.slab(f.c,rp.MID*.5,.174,rp.MID-.933,.247,HAZE,.166,12)
        return 0
    n=round(f.length/4.12)
    for k in range(n):
        u=(k+.5)*f.length/n
        for r in range(5):
            slit(f,u,2.065+4.163*r,min(f.length*.583/n,2.188),2.177,close,k,.301,2)
        if not close and k:
            f.slab(u-.5*f.length/n,14.961,.213,12.364,.271,CHALK,.112,17)
    return n

def finish_east(o,close):
    if close:rec=layer(o,'研究院 · 两面弧墙、山墙拱窗与连廊')
    # The east and west arcs have different pitches. Corners use end
    # windows rather than continuing the long elevation around the bend.
    for side,poly in enumerate(rp.SECTIONS):
        for k,(a,b) in enumerate(zip(poly,poly[1:])):
            index=20*side+k
            f=face(o,index,a,b)
            if side==6:n=connector(f,k,close)
            else:
                rim(f,H1,close)
                plinth(f,close)
                if side in (0,4):
                    if k==1:n=end_wall(f,'shaft',close,H1)
                    else:n=short_end(f,close,H1)
                elif side==2:
                    if k==1:n=main_gate(o,f,close)
                    else:n=end_wall(f,'shaft',close,H1)
                else:
                    bays=4 if side in (1,3) else (4 if k==1 else 3)
                    n=flank(f,bays,close,H1)
            if close and n:
                rec['walls'].append(index);rec['bays'].append(n)
    # Return wall above the lower central wing and the inner face above
    # the transverse passage. Roof and side geometry meet one another.
    for k,(a,b,h,lo,n) in enumerate([(rp.IN_S[-1],rp.IN_N[0],H1,rp.MID,8),
          (rp.MIDDLE[4],rp.MIDDLE[7],rp.MID,rp.LINK,2)]):
        f=face(o,180+k,a,b)
        rim(f,h,close,k==0)
        for j in range(n):
            u=(j+.5)*f.length/n
            if k==0:
                slit(f,u,23.648,1.65,2.156,close,j)
                arch(f,u,h-3.873,h-2.639,1.566,.799,close,.31)
            else:
                for r in range(3):slit(f,u,11.149+r*3.982,1.658,2.036,close,j)
        if close:
            rec['walls'].append(180+k);rec['bays'].append(n)
    if close:return rec
    for x,z,a in [(245.89,314.876,.195),(245.116,383.451,-.182)]:
        q,r=local(o,x,.0,z)[::2]
        box(q,H1+1.096,r,9.824,2.363,9.153,COOL,17,a)
        box(q,H1+2.287,r,10.115,.27,9.531,CHALK,12,a)
        box(q,H1+2.427,r,9.519,.078,8.829,PLATE,12,a)
        for t in (-1.,1.):
            for j in range(3):
                u=(j-1)*1.89;v=t*4.599
                box(q+u*cos(a)-v*sin(a),H1+1.306,r+u*sin(a)+v*cos(a),1.597,.71,.104,IRON,12,a)
            cyl(q+t*6.477,H1+.391,r,.231,.89,HAZE,8,kind=12)
    box(*local(o,218.81,rp.MID+.406,347.73),6.495,.976,4.616,STONE,12)
    box(*local(o,218.81,rp.MID+.927,347.73),6.761,.135,4.826,HAZE,12)
    return o

def build(i):
    if i==WEST:
        o=body(i,H0,7,'day 228.58 / 230 and west-south 338.5–349.82 s',CHALK,CAP)
        o.update(mapped_levels=9,visible_courses=[2,4,1],
             fidelity='wing dimensions estimated, two upper galleries on the separate dome host')
        return finish_west(o,False)
    assert i==EAST
    o=body(i,H1,7,'aerials 02,03,12; 056.40 / 349.82 / 007.50 s, footprint inferred',
           COOL,CAP,(rp.LINK,rp.EAST_BAR))
    shell(o,rp.EAST_MID,rp.LINK,rp.MID,COOL,CAP)
    o.update(mapped_levels=9,visible_courses=[2,4,1],fidelity='east entrance, rear connection and apron are provisional')
    return finish_east(o,False)

def detail(o):
    if o['id']==str(WEST):
        north=finish_west(o,True,0)
        finish_west(o,True,1)
        return north
    return finish_east(o,True)
