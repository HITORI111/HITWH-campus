"""Seat shells and table joinery in indoor metres, +depth toward the desk.

The 2020/2022 Xuezi views, M104/M204, N335, G202, and library reading
and auditorium views inform the families and colours. Radii, thicknesses,
feet and upholstery seams are estimates. Model.instance reuses the shapes.
The calling room owns the collision, tray and interaction coordinates.
"""
from math import cos, sin, sqrt
import numpy as np
from .model import ALU, DARK, INK, OAK, WOOD, pi

# Shared with indoor.gdshader. Never infer a material from mesh names.
PLASTIC, FABRIC, COATED, VENEER, LAMINATE, RUBBER = range(20,26)


def _smooth(points,normals,colors):
    """Angle-weighted corner normals for the small curved surfaces.

    Coincident sides of different materials stay independent. A 48 degree
    crease limit on the ply preserves the thickness and hole in a chair
    back. Averaging by corner angle removes bias from triangulated quads.
    """
    keep=np.isin(colors[:,3],[PLASTIC,FABRIC,VENEER,LAMINATE,COATED])
    # Keep broad, planar timber and laminate tops perfectly flat. If
    # these share averaged normals with the bevel the triangle fan
    # produces a star-shaped highlight across the entire desktop.
    up=np.abs(normals[::3,1])
    keep&=~(np.isin(colors[:,3],[VENEER,LAMINATE,COATED]) & (up>.999))
    p=points[keep]
    a=np.roll(p,1,axis=1)-p
    b=np.roll(p,-1,axis=1)-p
    weights=np.arctan2(np.linalg.norm(np.cross(a,b),axis=2),(a*b).sum(axis=2))
    index={}
    for i,(v,col) in enumerate(zip(p,colors[keep])):
        for j,xyz in enumerate(v):
            index.setdefault((*xyz,*col),[]).append(3*i+j)
    selected=np.flatnonzero(keep.repeat(3))
    weight=weights.ravel()
    for tag,corners in index.items():
        if len(corners)<2:continue
        slots=selected[corners]
        n=normals[slots]
        # The moulded pan bends into the back in one continuous curve.
        limit=.45 if tag[-1]==PLASTIC else .669
        adjacent=np.einsum("ij,kj->ik",n,n)>limit
        curved=np.einsum("ik,k,kj->ij",adjacent,weight[corners],n)
        normals[slots]=curved/np.linalg.norm(curved,axis=1)[:,None]


def _rim(w,d,r,y,arcs=2,midpoints=False):
    """Counterclockwise fillets with straight run-outs on the four sides."""
    x,z=w*.5,d*.5
    r=min(r,x-.0006,z-.0006)
    rim=[]
    for i,(sx,sz) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
        for j in range(arcs+1):
            a=(i+j/arcs)*pi*.5
            rim.append((sx*(x-r)+r*cos(a),sz*(z-r)+r*sin(a),y))
        if midpoints:
            rim.append((.0,sz*z,y) if i%2==0 else (sx*x,.0,y))
    return rim


def _padded(m,w,d,radius,profile,project,colour,kind,back=None,welt=None):
    """Join rounded cross sections between the two centres of a cushion.

    The optional narrow welt separates the upholstery from the
    reverse panel. Keep the edge tangent continuous on each side of it.
    """
    m.shading[m.key0]=_smooth
    rings=[]
    for cut,t in profile[1:-1]:
        loop=_rim(w-2*cut,d-2*cut,radius-cut,t,5 if welt else 4,True)
        rings.append([project(x,z,h)for x,z,h in loop])
    bottom=project(0,0,profile[0][1])
    top=project(0,0,profile[-1][1])
    for j in range(len(rings[0])):
        m.tri(bottom,rings[0][j],rings[0][j-1],colour,kind)
        m.tri(top,rings[-1][j-1],rings[-1][j],back or colour,kind)
        for i,(a,b) in enumerate(zip(rings,rings[1:])):
            tone=colour
            if welt:
                if i==3:tone=welt
                elif i>3:tone=back or colour
            m.quad(a[j-1],a[j],b[j],b[j-1],tone,kind)


def _cushion(m,w,d,top,tone):
    # Full cushion over the rigid frame. A small centre crown leaves
    # the old seating datum unchanged at the intended contact point.
    profile=[(0,-.091),(.025,-.09),(.007,-.082),(.0,-.064),(.0,-.042),
             (.006,-.025),(.019,-.012),(.047,-.006),(0,0)]
    _padded(m,w,d,.062,profile,lambda x,z,h:(x,z,top+h),tone,FABRIC)


def _padded_back(m,tone,library):
    def bend(x,h,q):
        # The seat is viewed from +depth. The top sweeps back and the
        # sides turn toward the sitter. Bow the crest over the shoulders.
        a=x/.238
        t=h/.249
        y=.724+h+.011*t*(1.-a*a)
        return x*(1.+.024*t),-.187-.024*t+.036*a*a+.012*(1.-t*t)-q,y
    profile=[(0,-.054),(.059,-.049),(.027,-.043),(.008,-.03),
             (.0,-.003),(.0,.001),(.004,.016),(.017,.029),(.04,.036),(0,.04)]
    _padded(m,.471,.498,.092,profile,bend,tone,FABRIC,
            '27303c' if library else tone,'c79e69' if library else '562439')


def _armcap(m,reading):
    # Bullnose at both ends. Smaller sections under and above the
    # main rim preserve a soft edge even in a grazing side view.
    col,kind=(INK,COATED) if reading else ('694935',VENEER)
    levels=[(.008,.601),(.0,.609),(.0,.645),(.008,.654)]
    rings=[_rim(.063-2*r,.375-2*r,.029-r,y,3)for r,y in levels]
    for j in range(len(rings[0])):
        m.tri((0,0,.601),rings[0][j],rings[0][j-1],col,kind)
        m.tri((0,0,.656),rings[-1][j-1],rings[-1][j],col,kind)
        for a,b in zip(rings,rings[1:]):
            m.quad(a[j-1],a[j],b[j],b[j-1],col,kind)


def _slab(m,w,d,top,thick,tone,kind,r=.027,bevel=.008,edge=None):
    """Closed panel with a thin rolled edge, local centre in plan."""
    cap=_rim(w-2*bevel,d-2*bevel,r*.8,top)
    rim=_rim(w,d,r,top-bevel)
    foot=_rim(w,d,r,top-thick)
    for i in range(len(cap)):
        m.tri((0,0,top),cap[i-1],cap[i],tone,kind)
        m.quad(rim[i-1],rim[i],cap[i],cap[i-1],tone,kind)
        m.quad(foot[i-1],foot[i],rim[i],rim[i-1],edge or tone,kind)
        m.tri((0,0,top-thick),foot[i],foot[i-1],edge or tone,kind)


def _shell(m,section,tone,kind,edge=None,rear=None,handle=False,compact=False):
    """Extrude a bent section across the seat with a transverse camber.

    Each section lists depth, height, half-width, lateral wrap, corner drop
    and the two offsets to the underside. Section order runs from the front
    lip to the top of the back, so the top normals point up and then forward.
    """
    # Reserve finer subdivisions for the front rows in a dining set.
    # The compact version is repeated thousands of times in classrooms.
    m.shading[m.key0]=_smooth
    across=(-1.,-.455,.455,1.) if compact else (-1.,-.72,-.39,.0,.39,.72,1.)
    if handle:across=(-1.,-.794,-.5,.0,.5,.794,1.)
    front=[];back=[]
    for d,h,x,wrap,drop,dd,dy in section:
        band=[]
        for u in across:
            if handle and .811<=h<=.855 and abs(u)==.5:
                # The slot edge follows two semicircles. Its ends are
                # real rims visible from the back and through the slot.
                radius=sqrt(max(.0,.022**2-(h-.833)**2))
                u=2*u*(.091+radius)/x
            band.append((u*x,d+wrap*u*u,h-drop*u**4))
        front.append(band)
        back.append([(a,b+dd,c+dy)for a,b,c in band])
    # The carry slot in the library back is a hole through both surfaces.
    # Complete the walls on its four sides just like the outside boundary.
    border={}
    for j in range(len(section)-1):
        for i in range(len(across)-1):
            if handle and .811<=section[j][1]<.855 and i in (2,3):continue
            cell=((j,i),(j+1,i),(j+1,i+1),(j,i+1))
            m.quad(*(front[a][b]for a,b in cell),tone,kind)
            m.quad(*(back[a][b]for a,b in reversed(cell)),rear or tone,kind)
            for n,p in enumerate(cell):
                q=cell[n-1]
                if (p,q) in border:del border[p,q]
                else:border[q,p]=True
    for (i,j),(k,l) in border:
        m.quad(front[k][l],front[i][j],back[i][j],back[k][l],edge or tone,kind)


def _disc(m,x,d,h,col):
    # Through-fastener visible from the back of a formed timber shell.
    m.pipe((x,d,h),(x,d-.009,h),.011,col,ALU,6)


def _moulded(m,col,compact=False):
    # Low, continuous waterfall edge and open sides of the curved pan.
    _shell(m,[(.209,.441,.186,-.018,-.002,-.022,-.012),
              (.202,.465,.205,-.015,-.002,-.016,-.026),
              (.181,.477,.213,-.015,-.006,-.009,-.033),
              (-.116,.462,.218,.002,-.013,.0,-.036),
              (-.151,.471,.209,.013,-.005,-.015,-.031),
              (-.178,.498,.199,.023,-.002,-.027,-.018),
              (-.191,.553,.192,.032,.002,-.031,-.004),
              (-.193,.728,.213,.047,.006,-.031,.0),
              (-.201,.848,.214,.037,.001,-.029,.0),
              (-.204,.879,.205,.035,.006,-.028,-.001),
              (-.205,.891,.181,.031,.006,-.028,-.002)],col,PLASTIC,compact=compact)


def _leg(m,x,d,y,x1,d1,wood):
    # The same angled axis runs through the shoe ferrule and frame.
    r=.022 if wood else .015
    m.pipe((x,d,.021),(x1,d1,y),r,OAK if wood else INK,WOOD if wood else COATED,6,r+.005)
    m.cyl(x,d,.014,r+.003,.028,DARK,RUBBER,6)
    m.foot(x,d,2*r,2*r)


def _loose(m,col,reading=False,top=.478):
    """Window-side timber chairs and the library's steel reading chairs."""
    if reading:
        # Deep seat pad, exposed pale ply edge around the black hand slot.
        _cushion(m,.453,.416,top,col)
        _shell(m,[(-.162,.456,.213,.012,.0,-.024,.0),
                  (-.192,.744,.22,.044,.0,-.022,.0),
                  (-.204,.811,.22,.045,.0,-.022,.0),
                  (-.205,.817,.22,.044,.0,-.022,.0),
                  (-.207,.833,.219,.044,.0,-.022,.0),
                  (-.209,.849,.216,.043,.0,-.022,.0),
                  (-.210,.855,.213,.042,.0,-.022,.0),
                  (-.213,.878,.204,.04,.005,-.022,.0),
                  (-.215,.887,.181,.034,.006,-.021,.0)],
               '353b41',LAMINATE,'b5895e',handle=True)
    else:
        _slab(m,.437,.41,top,.048,col,VENEER,.046,.011,'b0885a')
        _shell(m,[(-.187,.657,.184,.036,.007,-.032,.0),
                  (-.2,.834,.219,.047,.0,-.03,.0),
                  (-.201,.872,.21,.044,.008,-.03,.0),
                  (-.202,.889,.181,.043,.012,-.03,.0)],
               col,VENEER,'b28250')
    for side in (-1,1):
        for end in (-1,1):
            _leg(m,.193*side,.171*end,top-.026,.162*side,.145*end,not reading)
        if not reading:
            m.pipe((side*.151,-.148,.411),(side*.151,-.193,.769),.019,
                   'b98957',WOOD,6,.023)
            _disc(m,.151,-.202,.759,'6d5441')
        m.b(.154*side,0,top-.065,.039,.335,.046,INK if reading else 'b18350',
            COATED if reading else WOOD)


def _auditorium(m,tone,reading):
    # G202 has dark red padded backs. In the library the contrasting
    # reveal follows both sides and the top of the black rear panel.
    _cushion(m,.472,.426,.504,tone)
    _padded_back(m,tone,reading)
    for side in (-1,1):
        u=side*.244
        m.b(u,-.014,.324,.041,.133,.586,INK,COATED)
        with m.frame(u,-.028):
            _slab(m,.063,.371,.041,.041,'343b40',COATED,.022,.007,DARK)
            m.foot(0,0,.063,.371)
        m.pipe((u-.024,-.108,.454),(u+.024,-.108,.454),.032,'414348',ALU,6)
        m.b(u,-.134,.539,.038,.123,.171,INK,COATED)
        with m.frame(u,-.007):
            _armcap(m,reading)
    m.b(0,-.021,.384,.508,.179,.069,INK,COATED)


def chair(m,tone,style=0):
    """Shared geometry for teaching, reading, lounge and banquet seats."""
    if style:
        _auditorium(m,tone,m.key=='lib')
    elif m.key=='lib':
        _loose(m,'9e3644' if tone=='593338' else tone,True,.504)
    elif m.key=='food':
        _loose(m,tone,top=.504)
    else:
        # Preserve the fixed base and orientation of every lecture seat.
        # Differentiate the wood-backed M wings from blue classroom shells.
        wood=tone in ('bb965d','cca975')
        if wood:
            _slab(m,.465,.422,.504,.051,tone,VENEER,.032,.011,'a47c50')
            _shell(m,[(-.159,.572,.225,.027,.0,-.034,.0),
                      (-.205,.799,.23,.038,.0,-.029,.0),
                      (-.206,.832,.222,.037,.006,-.03,.0),
                      (-.207,.845,.203,.035,.007,-.03,.0)],
                   tone,VENEER,'a5804d',compact=True)
        else:
            with m.frame(y=.036):_moulded(m,tone,True)
        for side in (-1,1):
            x=side*.168
            m.b(x,-.068,.0235,.056,.316,.047,DARK,RUBBER)
            m.foot(x,-.068,.056,.316)
            m.b(x,-.049,.235,.043,.102,.418,'424c52',COATED)
            m.b(x,-.015,.452,.039,.306,.056,'434c4f',COATED)
            if wood:
                m.b(x,-.209,.584,.032,.033,.361,'424c52',COATED)


def _worktop(m,w,d,h,col,kind,frame):
    # Keep the reference upper face. A shadow line separates the thin
    # edge band from the supporting frame under the board.
    _slab(m,w,d,h,.043,col,kind,.029,.006)
    m.b(0,0,h-.065,w-.066,d-.099,.047,frame,COATED)


def table(m,w,d,col,metal=INK,h=.765):
    light=col in ('d5d9d6','e2e6e5')
    _worktop(m,w,d,h,col,LAMINATE if light else VENEER,metal)
    if d<.46:
        # Long narrow lecture bench, two T bases under the beam.
        for side in (-1,1):
            x=side*(w*.5-.162)
            m.b(x,0,.023,.079,d-.028,.046,metal,COATED)
            m.foot(x,0,.079,d-.028)
            m.b(x,0,(h-.041)*.5,.064,.107,h-.107,metal,COATED)
        m.b(0,.082,h-.198,w-.198,.026,.233,col,LAMINATE if light else VENEER)
    else:
        for side in (-1,1):
            for end in (-1,1):
                x=side*(w*.5-.081);z=end*(d*.5-.087)
                m.b(x,z,(h-.045)*.5,.045,.047,h-.103,metal,COATED)
                m.b(x,z,.0185,.049,.051,.037,DARK,RUBBER)
                m.foot(x,z,.049,.051)


def dining_set(m,tone,wood=False):
    """Four chairs at the existing tray anchors on either side of a table."""
    _worktop(m,1.52,.83,.790,'d6b482' if wood else 'edeae1',VENEER if wood else LAMINATE,INK)
    for s in (-1,1):
        if wood:
            for t in (-1,1):_leg(m,s*.663,t*.346,.724,s*.616,t*.301,True)
        else:
            # Black Y braces rise from the transverse seat stretcher.
            m.b(s*.396,0,.362,.067,.084,.687,INK,COATED)
            m.b(s*.396,0,.0215,.087,.741,.043,DARK,RUBBER)
            m.foot(s*.396,0,.087,.741)
        for x in (-.386,.386):
            with m.frame(x,s*.719,0,pi if s>0 else 0):
                if wood:_loose(m,tone)
                else:
                    with m.frame(y=.01):_moulded(m,tone)
                    m.b(0,0,.205,.052,.055,.409,INK,COATED)
                    m.b(0,0,.0215,.066,.069,.043,DARK,RUBBER)
                    m.foot(0,0,.066,.069)
                    m.b(0,0,.417,.259,.238,.048,INK,COATED)
                    m.b(0,.354,.371,.049,.74,.056,INK,COATED)
                    m.pipe((0,.231,.369),(0,.554,.714),.029,INK,COATED,5)
    m.b(.0,.03,.861,.136,.131,.141,'b6afa0',ALU)
    m.b(.0,.03,.951,.087,.022,.057,'fffef6',LAMINATE)


def booth_pad(m):
    # A pair of seats on the existing wood carcass. Keep the old
    # .5955 m top, and lean the back toward its timber divider.
    for side in (-1,1):
        with m.frame(.569*side,0):
            _slab(m,1.129,.584,.5955,.075,'806556',FABRIC,.049,.016,'685144')
            _shell(m,[(-.186,.56,.561,.008,.0,-.108,.0),
                      (-.177,.714,.561,.013,.0,-.102,.0),
                      (-.208,1.214,.557,.015,.0,-.076,.0),
                      (-.231,1.269,.537,.012,.008,-.051,-.016)],
                   '705345',FABRIC,'5d443c')


def bench(m,l,col):
    """Continuous timber slats with a shallow recline and two or three supports."""
    for k in range(4):
        with m.frame(0,(k-1.5)*.123):
            _slab(m,l,.11,.473+.004*(k-1.5)**2,.048,col,VENEER,.015,.006)
        m.b(0,.18+.014*k,.577+.102*k,l,.046,.09,col,WOOD)
    for x in ([-.38*l,.0,.38*l] if l>3.0 else [-.38*l,.38*l]):
        m.b(x,0,.411,.061,.458,.056,INK,COATED)
        for side in (-1,1):
            m.pipe((x,.165*side,.018),(x,.123*side,.399),.025,INK,COATED,6)
            m.b(x,.166*side,.017,.071,.074,.034,DARK,RUBBER)
            m.foot(x,.166*side,.071,.074)
        m.pipe((x,.178,.391),(x,.228,.901),.020,INK,COATED,6)


def stool(m):
    _slab(m,.341,.345,.454,.046,'b58250',VENEER,.031,.008,'936338')
    for s in (-1,1):
        for t in (-1,1):
            m.pipe((s*.143,t*.143,.016),(s*.121,t*.121,.419),.021,'886548',WOOD,4,.025)
            m.b(s*.144,t*.144,.0125,.041,.041,.025,DARK,RUBBER)
            m.foot(s*.144,t*.144,.041,.041)
        m.b(0,s*.135,.149,.274,.029,.033,'946536',WOOD)
        m.b(s*.128,0,.293,.029,.271,.037,'946536',WOOD)
