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
    across=(-1.,-.43,.43,1.) if compact else (-1.,-.72,-.39,.0,.39,.72,1.)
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
        # Keep the seating datum at 504 mm. Form the nose, shallow dish and
        # shoulder curve independently so the back reads as bent plywood.
        wood=tone in ('bb965d','cca975')
        steel='c6cdca' if wood else '58666e'
        if wood:
            ply='cda873' if tone=='bb965d' else 'd6b882'
            _shell(m,[(.209,.468,.191,-.014,-.006,-.023,-.014),
                      (.192,.499,.223,-.016,-.007,-.012,-.031),
                      (-.073,.504,.232,.0,-.011,.0,-.036),
                      (-.193,.527,.206,.019,-.005,-.011,-.031)],
                   ply,VENEER,'ab804f',compact=True)
            _shell(m,[(-.152,.558,.204,.031,-.008,-.023,.0),
                      (-.164,.586,.226,.038,-.006,-.024,.0),
                      (-.191,.725,.232,.048,.0,-.024,.0),
                      (-.208,.807,.229,.047,.004,-.023,.0),
                      (-.212,.840,.208,.044,.01,-.022,-.002),
                      (-.212,.852,.173,.031,.013,-.021,-.004)],
                   ply,VENEER,'aa8257',compact=True)
        else:
            with m.frame(y=.036):_moulded(m,tone,True)
        for side in (-1,1):
            x=side*.168
            _runner(m,x,-.068,.059,.316,.039,steel)
            m.pipe((x,-.063,.030),(x,-.030,.445),.028,steel,COATED,6,.023,caps=(False,False))
            m.b(x,-.015,.452,.042,.306,.056,steel,COATED)
            if wood:
                m.pipe((x,-.132,.433),(x,-.201,.749),.017,steel,COATED,6,caps=(False,True))
                m.pipe((x,-.03,.435),(x+side*.046,-.03,.435),.039,steel,COATED,7,caps=(False,True))


def _runner(m,x,d,w,l,h,tone):
    """Pressed steel foot. Round the plan ends and taper the upper lip."""
    with m.frame(x,d):
        base=_rim(w,l,w*.47,0.,1)
        lip=_rim(w*.79,l-.038,w*.37,h,1)
        for i in range(len(base)):
            m.quad(base[i-1],base[i],lip[i],lip[i-1],tone,COATED)
            m.tri((0,0,h),lip[i-1],lip[i],tone,COATED)
        m.foot(0,0,w,l)


def _worktop(m,w,d,h,col,kind,frame):
    # Keep the reference upper face. A shadow line separates the thin
    # edge band from the supporting frame under the board.
    m.shading[m.key0]=_smooth
    _slab(m,w,d,h,.039,col,kind,.049,.009)
    m.b(0,0,h-.062,w-.106,d-.128,.046,frame,COATED)


def table(m,w,d,col,metal=INK,h=.765):
    light=col in ('d5d9d6','e2e6e5')
    if d<.46 and m.key in ('m','n'):metal='c6cdca'
    _worktop(m,w,d,h,col,LAMINATE if light else VENEER,metal)
    if d<.46:
        # A small rake brings the top of the two uprights under the panel.
        for side in (-1,1):
            x=side*(w*.5-.162)
            _runner(m,x,0,.077,d-.028,.042,metal)
            m.pipe((x,-.012,.029),(x,.056,h-.054),.038,metal,COATED,7,.031,caps=(False,False))
        # Shallow rounded corners and a slim reveal on the modesty panel.
        panel='d7bc91' if m.key in ('m','n') else col
        with m.frame(0,.084,h-.202):
            _modesty_panel(m,w-.207,.236,.021,panel,VENEER if panel!=col or not light else LAMINATE)
    else:
        for side in (-1,1):
            for end in (-1,1):
                x=side*(w*.5-.081);z=end*(d*.5-.087)
                m.pipe((x,z,.019),(x-side*.027,z-end*.033,h-.06),.021,metal,COATED,7,.028,caps=(False,False))
                m.cyl(x,z,.017,.023,.034,DARK,RUBBER,8)
                m.foot(x,z,.049,.051)


def _modesty_panel(m,w,h,t,col,kind):
    # Keep this panel flat. Only the corner radius and the thin edge turn.
    face=[(x,t*.5,y) for x,y,_ in _rim(w,h,.033,0.)]
    back=[(x,-t*.5,y) for x,_,y in face]
    for i in range(len(face)):
        m.tri((0,t*.5,0),face[i],face[i-1],col,kind)
        m.tri((0,-t*.5,0),back[i-1],back[i],col,kind)
        m.quad(face[i-1],face[i],back[i],back[i-1],col,kind)


def dining_set(m,tone,wood=False):
    """Four chairs at the existing tray anchors on either side of a table."""
    _worktop(m,1.52,.83,.790,'d6b482' if wood else 'edeae1',VENEER if wood else LAMINATE,INK)
    for s in (-1,1):
        if wood:
            for t in (-1,1):_leg(m,s*.663,t*.346,.724,s*.616,t*.301,True)
        else:
            # Black Y braces rise from the transverse seat stretcher.
            m.pipe((s*.396,0,.024),(s*.396,0,.726),.037,INK,COATED,7,.033,caps=(False,False))
            _runner(m,s*.396,0,.087,.741,.043,INK)
        for x in (-.386,.386):
            with m.frame(x,s*.719,0,pi if s>0 else 0):
                if wood:_loose(m,tone)
                else:
                    with m.frame(y=.01):_moulded(m,tone)
                    m.pipe((0,0,.028),(0,0,.41),.026,INK,COATED,7,caps=(False,False))
                    m.cyl(0,0,.0215,.036,.043,DARK,RUBBER,8)
                    m.foot(0,0,.066,.069)
                    m.b(0,0,.417,.259,.238,.048,INK,COATED)
                    m.pipe((0,-.01,.371),(0,.724,.371),.027,INK,COATED,7,caps=(False,False))
                    m.pipe((0,.231,.369),(0,.554,.714),.029,INK,COATED,5)
    # A satin dispenser, a thin slot and a folded paper silhouette.
    with m.frame(0,.03):
        _slab(m,.147,.125,.918,.128,'afaa9e',COATED,.019,.006)
        m.b(0,0,.919,.101,.021,.003,'68645a',RUBBER)
        m.quad((-.041,0,.921),(.043,.003,.921),(.046,-.008,.962),(-.032,-.013,.954),'fffdf2',LAMINATE)
        m.quad((-.032,-.013,.954),(.046,-.008,.962),(.031,.011,.978),(-.046,.021,.971),'f5f4eb',LAMINATE)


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
