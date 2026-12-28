"""No. 13/14 dormitories. Variant panels follow the two permit elevations
and dorm14.png. Door offsets follow the entrance arrows in the general plans.
The inaccessible sides, solar covers and pane colours are game-scale estimates.
"""
from math import sin,cos,tau,pi,hypot,ceil,atan2
from random import Random
import numpy as np
from shapely.geometry import Point,LineString,Polygon
from shapely.ops import unary_union
from buildkit import node,ground,solid,box,beam,quad,tri,triangle,sign,cyl
from facades import Wall
import ridge_plan as rp

FILLET='eff0e9'
IVORY='dadad4'
WARM='9c8e79'
DARK='505664'
FRAME='919797'
DULL='6e7982'
GLASS=['25414c','1d3243','243b46','233d50','123140','284353','34495a']

def pane(f,u,y,w,h,z,glass,room=True):
    p=f.pt
    l,r=u-w*.5,u+w*.5
    a,b=y-h*.5,y+h*.5
    # Local +u runs left as seen from outside. Use the same outward
    # normal and UV convention as the other detailed campus glazing.
    material=16 if room else 41 if w>=1.75 else 19
    triangle(p(r,a,z),p(l,a,z),p(l,b,z),glass,material,(0,0),(1,0),(1,1))
    triangle(p(r,a,z),p(l,b,z),p(r,b,z),glass,material,(0,0),(1,1),(0,1))
def band(f,u,y,w,h,out,shade,front=FILLET):
    # A U-profile with a lit front arris and darker internal cheeks.
    l,r=u-w/2,u+w/2
    a,b=y-h/2,y+h/2
    f.face(u,y,w,h,front,out,17)
    p=f.pt
    for k in (l,r):
        quad(p(k,a,.014),p(k,a,out),p(k,b,out),p(k,b,.014),shade,17)
    quad(p(l,b,.012),p(r,b,.012),p(r,b,out),p(l,b,out),front)
    quad(p(l,a,.012),p(l,a,out),p(r,a,out),p(r,a,.012),shade)
def bay(f,u,y,w,h,tone,dark=False,spacer=0.,near=True):
    frame='3e525f' if dark else '879395'
    f.face(u,y,w,h,'263338',.047+spacer)
    pane(f,u,y,w-.127,h-.131,.069+spacer,tone,near)
    f.face(u,y+h*.191,w,.067,frame,.118+spacer)
    f.face(u,y,.054,h,frame,.117+spacer)
    if w>1.60:f.face(u-.018,y,.015,h,IVORY,.124+spacer)
    f.slab(u,y-h*.5-.059,w+.154,.113,.274,DULL if dark else TRIM,.164+spacer)
TRIM='abaeaf'
def front14(i,w,j,H,rng):
    n=(12 if i==1403 else 13)
    L=w.length
    step=L/n
    dy=H/13.
    for k in range(n):
        u=(k+.5)*step
        along=L-u if j==2 else u
        dark=(j==2 and along<step*4.01)
        door=(j==2 and abs(along-(1-rp.ENTRIES[i][1])*L)<4.08)
        # Set-back apartment windows, blue-grey infill and continuous piers.
        for level in range(13):
            y=(level+.5)*dy
            if not (door and level==0):
                if dark and level<3:
                    band(w,u,y,step-.04,dy+.045,.286,'414852',DARK)
                    w.face(u,y-dy*.37,step-.02,.051,"313942",.307)
                    bay(w,u,y+.105,step*.623,dy*.547,rng.choice(GLASS),True,.284,False)
                else:
                    g=dy*.584
                    f0=.615 if k in (0,1,n-1) else .59
                    bay(w,u,y+.103,f0*step,g,rng.choice(GLASS),near=False)
                    # Lower and upper spandrels. Their reveals are recessed
                    # behind the continuous white fins, not a painted grid.
                    for h,ht in [(y+dy*.421,.146*dy),(y-dy*.384,.224*dy)]:
                        w.face(u,h,step-.123,ht,('5d6871' if (k+level)%4 else '6b757c'),.084,17)
                    for side in (-1,1):w.face(u+side*step*.394,y,step*.18,dy+.025,'727782',.156,17)
        if k and not door:
            band(w,k*step,H*.5,.351,H,.292,'8c908f',TRIM)
    for k in range(n+1):
        x=min(L-.192,max(.192,k*step))
        along=L-x if j==2 else x
        bottom=(3*dy if j==2 and along<step*4.01 else -.965)
        top=rp.DATUM[i][2]-.12
        band(w,x,(top+bottom)/2,.812 if k in (0,n) else .649,top-bottom,.932,'aaafb5',FILLET)
        w.face(x-.264,(top+bottom)/2,.044,top-bottom,'f7f9f6',.941)
    for level in [3,6,9,12]:
        w.slab(L*.5,level*dy,L+.28,.418 if level<13 else .54,.972,FILLET,.325)
        w.face(L*.5,level*dy-.255,L,.058,'767f88',.787)
    # Dense guard rails below the crown. Leave sky visible between beams.
    roof=rp.DATUM[i][2]
    w.slab(L*.5,roof-.256,L+.6,.519,.946,FILLET,.314)
    w.slab(L*.5,H+.518,L+.161,.968,.36,IVORY,.073)
    w.slab(L*.5,H+1.078,L+.178,.126,.455,TRIM,.111)
    for end in (.34,L-.34):
        lo=3*dy if j==2 and end>L*.5 else 0.
        w.slab(end,(roof+lo)*.5,.853,roof-lo,.899,FILLET,.135)
        if lo>0:
            w.slab(end,lo*.5,1.281,lo,.715,DARK,.05,17)
            for row in range(3):
                mid=(row+.52)*dy
                w.face(end,mid,1.187,2.114,'1c3445',.417,19)
                w.face(end-.429,mid,.071,2.146,'3c4c54',.43)
    # Painted panel joints below the corner window strip.
    if j==2:
        for k in range(9):
            w.face(L-2*step,(k+.46)*dy/3.,3.98*step,.042,'30353f',.314)
        for k in range(1,9):
            w.face(L-.5*k*step,dy*1.5,.041,3.*dy,'30353f',.313)

def side14(i,w,j,H,rng):
    # The end walls are mostly blank. A narrow recess with warm-metal
    # vertical inserts is on the side nearest the glazed approach.
    L=w.length
    pair=1 if j==1 else -1
    def U(t):return t if pair<0 else L-t
    dy=H/13.
    dark=j==3
    base=3*dy if dark else -.617
    far=rp.DATUM[i][2]
    if dark:
        pitch=L/7
        for k in range(7):
            u=(k+.5)*pitch
            band(w,u,dy*1.5,pitch-.019,dy*3,.263,'3b4453',DARK)
            for q in (0,1,2):
                if k:
                    bay(w,u,(q+.56)*dy,pitch*.588,dy*.528,rng.choice(GLASS),True,.264,False)
                else:
                    # The end lights fold round the dark corner.
                    pane(w,.946,(q+.54)*dy,2.017,dy*.532,.393,'253e50',False)
                    w.face(.834,(q+.54)*dy,.069,dy*.539,'37454e',.411)
                    w.face(.949,(q+.71)*dy,2.116,.065,'424f58',.417)
            w.face(u,dy*1.5,.046,dy*3,'383f4a',.279)
        for k in range(9):
            w.face(L*.5,(k+.42)*dy/3,L,.043,'383f4a',.279)
        w.slab(L*.5,base-.1,L+.796,.367,1.252,IVORY,.306)
    mid=(base+far)/2
    band(w,U(L*.75),mid,L*.5,far-base,.314,'aaafac','e7e6e1')
    # Three paired narrow metal inserts and one stair-light stack. Both
    # the SW photograph and the snow frame show a single glazed slit.
    for k in range(3):
        start=.829+k*2.576
        band(w,U(start+.671),mid,1.365,far-base,.327,'919da0','57616e')
        band(w,U(start+1.693),mid,.726,far-base,.359,'9a927f','b19b7b')
        w.slab(U(start+2.305),mid,.511,far-base,.539,FILLET,.491)
    u=U(9.465)
    band(w,u,mid,1.874,far-base,.202,'919da0','49525d')
    for level in range(3 if dark else 0,13):
        bay(w,u,(level+.52)*dy,1.478,2.454,rng.choice(GLASS),False,.231)
    w.slab(U(10.62),mid,.481,far-base,.539,FILLET,.491)
    for k in (3,6,9,12):
        w.slab(L*.5,k*dy,L+.392,.338,.412,FILLET,.467)
        w.face(U(.179*L),k*dy-.24,L*.358,.09,FRAME,.634)
    w.slab(L/2,far-.214,L+.654,.493,.699,FILLET,.433)
    for end in (.384,L-.384):w.slab(end,(base+far)/2,.787,far-base,.945,FILLET,.386)

def skin13(i,w,j,H,rng):
    """The two long façades do not wrap the narrow stair cores.

    See aerials 16/21 and the two west ends in snow-mov/09. The gold
    recess and the solid grey screens are visible on the original images.
    Infill hidden behind the wall returns follows the 2023 elevations.
    """
    length=w.length
    dy=H/13.
    roof=rp.DATUM[i][2]
    head=2*dy
    if j in (0,4):
        # Six bays either side of a narrow ochre vertical strip.
        count=13
        step=(length-.62)/count
        axis=rp.ENTRIES[i][1]*length
        for k in range(count):
            u=.31+(k+.5)*step
            warm=k==6
            blind=j==0 and k in (0,12)
            is_door=j==4 and abs(u-axis)<3.41
            base=head if is_door else -.31
            if warm:
                band(w,u,(base+H)*.5,step,H-base,.197,'947b62','ae8e70')
            else:
                w.face(u,(base+H)*.5,step,H-base,'d8d5cc',.051,17)
            for row in range(2 if is_door else 0,13):
                h=(row+.5)*dy
                if blind:
                    w.face(u,h+1.163,step,.062,'949a99',.11)
                    w.face(u,h-.975,step,.043,'b1b1a9',.11)
                    continue
                narrow=j==0 and k in (1,2,10,11)
                width=step*(.489 if narrow else .748 if warm else .68)
                bay(w,u,h+.077,width,dy*(.56 if row<2 else .499),
                    rng.choice(GLASS),warm,.193 if warm else .059)
                if not warm:
                    w.face(u,h-1.314,step,.049,'acaca8',.082)
                    w.face(u,h+1.308,step,.034,'b7b7af',.081)
            if not k:continue
            post=.31+k*step
            lower=head if j==4 and abs(post-axis)<3.537 else -.31
            width=.475 if k in (6,7) else .377
            band(w,post,(roof+lower)/2,width,roof-lower,.582,'b2b0a7',FILLET)
            # Slatted screens on alternate column edges, below the cap.
            if k%3==2:
                w.face(post+.076,head+.5*(H-head),.118,H-head,'bbbbb2',.596,17)
    else:
        # Width fraction, infill, colour. j=5..7 is the three-part west
        # end, viewed from the snow camera. j=1..3 faces the ring lane.
        layouts={
            7:[(.35,True,'606978'),(.65,False,'727a86')],
            6:[(1.,True,'a78062')],
            5:[(.341,False,'707886'),(.319,False,'727b88'),(.34,False,'6e7884')],
            1:[(.476,True,'636d78'),(.524,False,'a78b70')],
            2:[(1.,True,'a78062')],
            3:[(.149,False,'707987'),(.182,True,'596376'),(.178,False,'727b88'),
               (.181,False,'6e7884'),(.31,False,'707886')]}
        # The narrow returns sit *behind* the wider end piers.
        line=.38 if j not in (2,6) else .03
        for k,(frac,window,tone) in enumerate(layouts[j]):
            width=(length-2*(.38 if j not in (2,6) else .03))*frac
            u=line+width/2
            inset=j in (2,6)
            face=.052 if inset else .122
            w.face(u,H*.5,width,H,tone,face,17)
            for row in range(13):
                if window and row<12:
                    bay(w,u,(row+.48)*dy,min(1.65,width*.69),dy*(.41 if inset else .49),
                        rng.choice(GLASS),True,face+.002)
                w.face(u,(row+.92)*dy,width,.051,'909495',face+.022)
            if k:band(w,line,roof*.5,.392,roof,.588,'aaa99e',FILLET)
            line+=width
    for x in (.155,length-.155):
        band(w,x,roof*.5,.521,roof,.661,'c4c1b7',FILLET)
    w.slab(length*.5,head,length+.161,.585,.79,'f0efe9',.267)
    w.slab(length*.5,(H+roof)*.5,length+.282,roof-H+.121,.755,IVORY,.178)
    w.slab(length*.5,roof-.051,length+.372,.128,.814,'babdb9',.178)

def _roof_rooms(i,x,z,h):
    """Use the staggered service outlines, not a repeated pair of boxes.
    Heights and roof finishes are estimated below the top of the screen.
    The two rectangles making up each L share a flush internal edge.
    """
    a=rp.basis(i)[1]
    dim=(rp.DATUM[i][2]-h)
    def at(u,v,y):
        X,Z=rp.frame(i,u,v)
        return X-x,h+y,Z-z
    if i<1400:
        # Thirteenth: three masses on the *north* half, screened rows
        # on the other, visible looking back into the campus in aerial 21.
        parts=[(-16.25,-4.17,7.52,8.255,2.99),
               (9.08,-4.39,5.78,8.11,3.174),(17.135,-4.48,4.325,7.68,2.73)]
        for k in range(12):
            # Paired rails around each tilted panel row. The individual
            # collector count cannot be read from the aerial.
            u=-19.98+3.535*k
            for v in (1.65,4.19,6.73):
                for q in (-1.,1.):
                    box(*at(u+q*1.353,v,.529),.093,1.058,.38,'858c91',12,a)
                for y,color in [(1.046,'8e959b'),(1.16,'596b78')]:
                    vv=v-1.036
                    ww=v+1.036
                    t=1.736 if y<1.1 else 1.641
                    quad(at(u-t,vv,y+.297),at(u-t,ww,y-.297),
                         at(u+t,ww,y-.297),at(u+t,vv,y+.297),color,12)
        for v in (1.65,4.19,6.73):
            solid(*at(-.537,v,.622),42.427,1.424,2.138,a)
    else:
        # The review drawing marks two slender west projections and one
        # L-shaped return on the east on each of A/B/C, all marked 砼14.
        half=.5*hypot(*np.subtract(*rp.FOOT[i].exterior.coords[:2]))
        lo=-half+.58
        hi=half-.58
        parts=[(lo+5.213,-5.221,2.833,8.937,dim-.822),
               (lo+11.06,-5.105,3.851,9.128,dim-.744),
               (hi-2.61,-4.901,5.22,9.631,dim-.696),
               (hi-6.24,-7.194,2.04,5.045,dim-.696)]
    for j,(u,v,w,d,height) in enumerate(parts):
        tone='d6d5cf' if i>=1400 else ('b79576' if j==1 else 'bdbdb9')
        box(*at(u,v,height*.5),w,height,d,tone,17,a)
        lip=.147 if i<1400 or j<2 else .001
        box(*at(u,v,height+.077),w+lip,.163,d+.19,'efeee9',12,a)
        solid(*at(u,v,height*.5),w,height+.213,d,a)
        if i>=1400 and j==3:continue
        for k in range(4):
            box(*at(u,v+d*.5+.034,height*.57+k*.134),w*.758,.064,.132,'778186',12,a)
    return parts

def tower(o,i,p,x,z,H):
    # Continuous sealed shell and cap have already been built by blocks.py.
    # Upper façade components are visual only; the prism is the primary solid.
    o.update(ridge=rp.DATUM[i],evidence='Weihai public plans + user photo / relative placement fitted',
             height_source='plan',fidelity='surveyed outline registration + elevation cues')
    rng=Random(13*i)
    v=list(p.exterior.coords)
    for j,(a,b) in enumerate(zip(v,v[1:])):
        w=Wall(a,b,x,z)
        if i<1400:skin13(i,w,j,H,rng)
        elif j in [0,2]:front14(i,w,j,H,rng)
        else:side14(i,w,j,H,rng)
        # Concrete footing beneath downhill façades.
        w.slab(w.length*.5,-2.037,w.length+.057,4.273,.468,'858985',.031)
        # Gate the exposed roof edge even when above the decorative grid.
        solid(*w.pt(w.length*.5,H+.456,.0),w.length+.085,1.039,.43,w.angle)
    o['roof_rooms']=_roof_rooms(i,x,z,H)
    o['principal_bays']=13 if i!=1403 else 12
    o['decor_end']=len(o['verts'])
    import entries
    entries.decorate(o,i,p,x,z,H,13)

def door(i,f,width):
    """The glass lobby is on the long arrival frontage, not the blank end."""
    from entries import _doors,top_planes
    import buildkit
    first=len(buildkit.current['verts'])
    tone='405360' if i>=1400 else '767d80'
    # Only the stair and threshold at the building. No duplicate end vestibule.
    # Meet the local sidewalk before the shared drive. The exposed
    # landing at 13B is lower than the one on the A side.
    count=4 if i==1302 else 3 if i==1301 else 2
    run=.323 if i==1302 else .365
    drop=f.Y+f.y+.125-ground(*f.plan(0.,1.329+count*run)) if i<1400 else .127
    for j in range(count):
        f.slab(0,-.139-drop*j/count,1.324+(j+.5)*run,width+.161,.52,run+.012,'b6afa2',12)
        f.slab(0,.124-drop*j/count,1.294+(j+1)*run,width+.229,.022,.059,'ebe4db',12)
    f.slab(0,.007,.745,width+.13,.22,1.52,'c4baab',12)
    top_planes(f,width+.03,first,.125,1.329,1.329+count*run,drop)
    f.slab(0,1.79,.201,width+1.06,3.91,.647,'404951',0,True)
    _doors(f,width-.817,tone,.129,6)
    for side in [-1,1]:
        u=(width*.5+.025)*side
        f.slab(u,1.767,.789,.586,4.01,1.997,IVORY,0,True)
        f.slab(u,.377,.815,.673,.865,2.06,'898c88')
        for j in range(6):f.slab(u,.904+j*.42,1.792,.592,.042,.023,'aaafb0')
        beam(f.p(u*.82,4.741,.841),f.p(u*.82,3.586,2.758),.034,FRAME,6)
    f.slab(0,3.455,1.759,width+1.026,.183,2.936,'304752',1)
    f.slab(0,3.606,1.782,width+1.077,.131,3.079,FRAME)
    for j in range(9):f.slab((j-4)*width/8,3.518,1.773,.051,.098,2.996,'909c9f')
    if i<1400:
        # Two-storey stone portal on 13. The upper glazing remains behind
        # the frame, distinct from the six lower panes and their canopy.
        head=rp.DATUM[i][1]*2./13.
        f.slab(0,(head+3.57)*.5,.104,width+.978,head-3.41,.317,IVORY,17)
        for k in (-1.,1.):
            dx=k*(width*.5+.294)
            f.slab(dx,head*.5,.617,.643,head+.217,1.429,FILLET,17,True)
            f.slab(dx,head*.5,1.34,.368,head-.281,.136,IVORY,17)
            f.slab(dx,head*.5,1.431,.062,head-.333,.067,TRIM,12)
            f.slab(dx,.113,.66,.798,.687,1.56,'85847f',12)
        f.slab(0,head,.75,width+1.244,.668,1.615,FILLET,17)
        f.slab(0,head-.343,.742,width-.021,.128,1.586,TRIM,17)
        for k in range(4):
            f.slab((k-1.5)*1.34,5.57,.277,1.282,2.575,.106,GLASS[k],16)
            f.slab((k-1.5)*1.34,6.151,.362,1.329,.062,.084,DULL,12)
    else:
        # The canopy in dorm14.png continues round the SW corner. Its
        # length on the unseen side is fitted, as are B and C.
        pts=rp.FOOT[i].exterior.coords
        corner=hypot(f.X-pts[3][0],f.Z-pts[3][1])
        stop=-(width+1.077)*.5
        start=-corner-2.175
        center=.5*(start+stop)
        for y,h,tone0 in [(3.448,.169,'304752'),(3.592,.136,FRAME)]:
            f.slab(center,y,1.785,stop-start+.071,h,3.062,tone0)
            f.slab(-corner-.984,y,-1.734,2.374,h,4.006,tone0)
        for u in np.arange(start+.153,stop-.051,.863):
            f.slab(u,3.337,1.741,.071,.136,2.952,'3b484f')
        for v in np.arange(-3.54,.19,.852):
            f.slab(-corner-.958,3.337,v,2.379,.136,.074,'3b484f')
    # Keep the number on the fascia of the rain canopy. With the plaque
    # against the wall, the canopy hid it at all five arrival viewpoints.
    f.slab(0,3.623,3.348,4.57,.743,.148,tone)
    f.slab(0,3.989,3.335,4.665,.061,.201,TRIM)
    f.slab(0,3.262,3.331,4.665,.058,.205,TRIM)
    title=('十四公寓' if i>=1400 else '十三公寓')
    f.label(' '.join(title),0,3.621,3.454,.464,'f5f6f0')

def stair_model(flight,order):
    # The floor heights in the plan do not specify individual risers.
    q=node('ridge-flight-'+str(order),'公寓平台 · 室外阶梯',*flight.origin,'landmark')
    cx,y0,cz=q['pos']
    def p(u,h,d):
        x,z=flight.xy(u,d)
        return (x-cx,h-y0,z-cz)
    rails=[]
    width=flight.width*.5
    for j,(a,b,y,y1) in enumerate(flight.steps):
        # Stair nosings have a continuous return into the side cheek.
        left=-width
        n=ceil(width*2/1.39)
        for k in range(n):
            right=(k+1)/n*2*width-width
            color=['bdb8b3','c7c4bf','bfbab3','b8b9b3'][(2*j+k)%4]
            quad(p(left,y+.058,a),p(left,y+.058,b),p(right,y+.058,b),p(right,y+.058,a),color,12)
            quad(p(left,y+.06,b-.062),p(left,y+.06,b),p(right,y+.06,b),p(right,y+.06,b-.062),'e2ded4',12)
            quad(p(left,y+.061,b),p(left,y1-.12,b),p(right,y1-.12,b),p(right,y+.061,b),'898989',12)
            left=right
    for side in (-1.,1.):
        def edge(y,d,shift=0):return p((width+.024+shift)*side,y,d)
        rail=[]
        for j,(a,b,y,y1) in enumerate(flight.steps):
            # Solid pale parapet with a narrow cap, following both landings.
            for v in (-.117,.151):
                drop=4.88 if order==3 else 2.98
                quad(edge(y-drop,a,v),edge(y+.34,a,v),edge(y1+.34,b,v),edge(y1-drop,b,v),'d7d5cf',12)
            quad(edge(y+.34,a,-.117),edge(y1+.34,b,-.117),edge(y1+.34,b,.151),edge(y+.34,a,.151),'efece1',12)
            if j%3==0 or b-a>.9:rail.append(edge(y+.945,a))
            # count excludes landings. The old test ended a full tread
            # early on every flight, and up to three on the south run.
            if b-a>.9 or j==len(flight.steps)-1:rail.append(edge(y1+.945,b))
        points=[]
        for pt in rail:
            if not points or hypot(*np.subtract(points[-1],pt))>.1:points.append(pt)
        for a,b in zip(points,points[1:]):
            beam(a,b,.041,'515d66',6)
            v=np.subtract(b,a);mid=np.add(a,b)*.5
            height=5.714 if order==3 else 3.881
            solid(mid[0],mid[1]+.267-.5*height,mid[2],hypot(v[0],v[2])+.051,height,.242,atan2(v[2],v[0]))
        for x,y,z in points:beam((x,y-.66,z),(x,y,z),.037,'516575',6)
        for d,h in [(0.,flight.top),(flight.run,flight.bottom)]:
            quad(edge(h+.34,d,-.117),edge(h+.34,d,.151),
                 edge(h-.94,d,.151),edge(h-.94,d,-.117),'d7d5cf',12)
        rails.append(points)
    # Preserve the resting landings. Each flight widens or narrows
    # independently of the tilt, following its two side lines on the plan.
    q['walk_surfaces']=[]
    angle=atan2(flight.tangent[1],flight.tangent[0])
    for a,b,h,h1 in flight.steps:
        q['walk_surfaces'].append(dict(center=flight.xy(0,(a+b)*.5),span=[2*flight.half((a+b)*.5)+.18,b-a+.001],
            yaw=angle,y=(h+h1)*.5,slope=(h1-h)/(b-a)))
    if order!=3:
        # A one-metre elevation grid cannot break at a diagonal edge.
        # Seat the last tread on a full-width landing, flush with both
        # the walk support and the high side of the retaining wall.
        depth=1.34
        mid=-depth*.5
        box(*p(0,flight.top-.164,mid),flight.width+.054,.353,depth+.018,'c3bdb4',12,angle)
        q['walk_surfaces'].append(dict(center=flight.xy(0,mid),
          span=[flight.width+.078,depth+.001],yaw=angle,y=flight.top))
    if order==3:
        centre=p(0,flight.top-.562,-1.59)
        box(*centre,flight.width+1.03,1.124,3.21,'c6c1ba',12,angle)
        q['walk_surfaces'].append(dict(center=flight.xy(-.46,-1.589),span=[flight.width+1.036,3.208],
           yaw=angle,y=flight.top))
        for u0,u1,z0,z1 in [(width,width,-3.18,0),(-width,width,-3.18,-3.18)]:
            a=p(u0,flight.top,z0)
            b=p(u1,flight.top,z1)
            length=hypot(b[0]-a[0],b[2]-a[2])
            yaw=atan2(b[2]-a[2],b[0]-a[0])
            center=(np.add(a,b)*.5)
            center[1]-=2.031
            box(*center,length+.167,4.74,.274,'d7d5cf',12,yaw)
            solid(*center,length+.15,6.,.267,yaw)
            for h in [.61,1.06]:
                beam(p(u0,flight.top+h,z0),p(u1,flight.top+h,z1),.029,'454f58')
            count=max(1,round(length/.173))
            for k in range(count+1):
                x0=u0+(u1-u0)*k/count
                d0=z0+(z1-z0)*k/count
                beam(p(x0,flight.top+.28,d0),p(x0,flight.top+1.06,d0),.016,'576069',5)
    q.update(rise=flight.top-flight.bottom,steps=flight.count,rail_runs=rails,width=flight.width,
             entry=list(flight.end),exit=list(flight.origin),outline=list(flight.polygon().exterior.coords),
             landings=flight.landings,end_width=flight.end_width,
             nosings=[[flight.xy(-width,b),flight.xy(width,b)] for a,b,y,y1 in flight.steps if y>y1])

def walls(i,poly):
    from shapely.ops import substring
    top=rp.DATUM[i][0]-.05
    obj=node('podium-'+str(i),'十四公寓 · 临坡裙房与连廊',*poly.centroid.coords[0],'landmark')
    x0,y0,z0=obj['pos']
    def loc(pos,y):return (pos[0]-x0,y-y0,pos[1]-z0)
    allrails=[]
    through=unary_union([a.polygon(.134) for a in rp.FLIGHTS]+[rp.APRON_RETURN.buffer(.56)])
    body=rp.FOOT[i].buffer(.14)
    # Open connections at the adjoining flats and rear approaches.
    bridge=LineString([rp.frame(1403,-18.0,42.7),rp.frame(1402,-22.1,-10.6)]).buffer(4.7)
    bay13=LineString([rp.frame(1401,-18.,-31.5),rp.frame(1401,-18.,-8.)]).buffer(6.8)
    portal=through.union(bridge).union(body).union(bay13)
    if i==1401:
        # The lower gallery wraps behind the A tower at the same level.
        portal=portal.union(LineString([rp.frame(i,-10.,-27.),rp.frame(i,-10.,-9.5)]).buffer(4.16))
    for a,b in zip(poly.exterior.coords,list(poly.exterior.coords)[1:]):
        clipped=LineString([a,b]).difference(portal)
        for curve in getattr(clipped,'geoms',[clipped]):
            if curve.is_empty or curve.length<.18:continue
            length=curve.length
            count=ceil(length/1.46)
            angle=atan2(b[1]-a[1],b[0]-a[0])
            # Right-side normal for a CCW map polygon.
            nx,nz=sin(angle),-cos(angle)
            start=None
            for j in range(count):
                left=curve.interpolate(length*j/count).coords[0]
                right=curve.interpolate(length*(j+1)/count).coords[0]
                X,Z=np.add(left,right)*.5
                run=length/count
                foot=ground(X+nx*2.9,Z+nz*2.9)
                if foot>top-.37 and X>rp.FOOT[i].centroid.x-13. and i!=1401:continue
                # Deep foundation, then a pale slab and dark metal rail.
                bottom=min(top-1.18,foot-2.116,ground(X,Z)-.76)
                q=lambda d,y:loc((X+nx*d,Z+nz*d),y)
                box(*q(.128,(top+bottom)*.5),run+.035,top-bottom,.344,'e3e0d9',12,angle)
                box(*q(.143,top+.093),run+.097,.214,.45,FILLET,12,angle)
                if i==1401 and foot<top-1.2 and nz<.86 and nx>-.8:
                    hh=min(top-foot-.27,2.177)
                    box(*q(.317,top-.42-.5*hh),run-.054,hh,.068,'304750',1,angle)
                    box(*q(.355,top-.952),run,.061,.032,'6e7b7f',0,angle)
                solid(*q(.143,(top+bottom)*.5+.472),run+.04,top-bottom+1.066,.35,angle)
                l=loc(left,top+1.048);r=loc(right,top+1.048)
                for h in [.64,1.048]:beam(loc(left,top+h),loc(right,top+h),.029,'4c5556',6)
                for k in range(6):
                    at=curve.interpolate((j+k/6)*length/count).coords[0]
                    beam(loc(at,top+.17),loc(at,top+1.048),.025 if k==0 else .014,'465356',5)
                beam(loc(right,top+.17),r,.025,'465356',5)
                allrails.append([l,r])
    obj.update(rail_runs=allrails)
    if i==1401:glazed_corner(obj)
    if i==1403:
        # Continue the upper walk over the heightfield cut into the
        # inside of the west retaining wall. The stair and the cap lie
        # at separate heights, meeting only at the stair head.
        l,r,a,b=-26.14,-22.916,10.42,25.619
        y=rp.DATUM[i][0]-.072
        mid=rp.frame(i,(l+r)*.5,(a+b)*.5)
        yaw=rp.basis(i)[1]
        obj['walk_surfaces']=[dict(center=mid,y=y,yaw=yaw,span=[r-l,b-a])]
        box(*loc(mid,y-.208),r-l,.436,b-a,'bebbb5',12,yaw)

def glazed_corner(obj):
    """Opaque returns, shaded curtain wall and the walkable roof of the low wing."""
    x0,y0,z0=obj['pos']
    left,right,back,front=rp.APRON
    y=rp.DATUM[1401][0]-.072
    base=44.343
    q=rp.cover()
    mid=q.centroid.coords[0]
    angle=rp.basis(1401)[1]
    def at(u,z,h):
        x,v=rp.frame(1401,u,z)
        return (x-x0,h-y0,v-z0)
    def panel(l,r,b,f,bottom,cap,tone,k=0,barrier=False):
        a=at((l+r)/2,(b+f)/2,(bottom+cap)/2)
        box(*a,r-l,cap-bottom,f-b,tone,k,angle)
        if barrier:solid(*a,r-l,cap-bottom,f-b,angle)
    # Dense slab with an exact top plane, level with both flights. The
    # hidden end walls continue into the excavated slope with no light leak.
    obj['walk_surfaces']=[]
    for a,b,c,d in [(left,right,back,front),(left,-23.91,-31.19,back)]:
        obj['walk_surfaces'].append(dict(center=rp.frame(1401,(a+b)*.5,(c+d)*.5),
             yaw=angle,span=[b-a,d-c],y=y))
    panel(left,-23.91,-31.19,back,y-1.07,y,'c8c6bf',12)
    panel(left-.028,left+.338,-31.13,-16.12,43.8,y-.143,'e2e4df',17,True)
    panel(left,right,back,front,y-1.18,y,'bebbb5',12)
    panel(left-.02,right+.04,back+.16,front+.18,base-.83,y-.85,'e3e1db',17)
    panel(left-.047,left+.25,back,front,base-.36,y-.05,'e0dfdc',0,True)
    panel(right-.305,right+.016,back,front,base-.36,y-.07,'eae6db',0,True)
    panel(left-.02,right+.07,front+.19,front+.269,base-.88,y-.02,'e8e8e2',17,True)
    panel(left-.15,right+.07,front+.27,front+.308,base-.58,base+.18,'898b87',12)
    # The glass turns the corner below the white coping. Avoid the guessed
    # shopfronts and logos one cannot identify in the image.
    for j in range(9):
        u=left+j*1.123
        panel(u,u+1.114,front+.289,front+.325,base+.19,base+3.21,'243c4a',1)
        panel(u-.038,u+.043,front+.32,front+.429,base+.12,base+3.265,'3b484e')
    a=left+10.109
    for v,h in ((base+.174,.11),(base+2.44,.097),(base+3.192,.171)):
        panel(left-.09,a+.017,front+.31,front+.435,v-h*.5,v+h*.5,'424e56')
    panel(a-.048,a+.034,front+.32,front+.467,base+.12,base+3.271,'435055')
    for u in [a+.94,right-1.371]:
        panel(u-.531,u+.531,front+.294,front+.389,base+.86,base+2.725,'405863',1)
        panel(u-.588,u+.593,front+.286,front+.462,base+.814,base+.92,'bcbdb6')
    panel(left-.41,a+.42,front+.232,front+2.26,base+3.31,base+3.436,'40505a')
    panel(left-.416,a+.435,front+.245,front+2.296,base+3.43,base+3.488,'aeb0ad')
    for u in np.linspace(left+.068,a-.026,9):
        beam(at(u,front+.372,base+3.959),at(u,front+1.896,base+3.482),.033,'727d81',6)
    # Short windows, masonry piers and the wider, sheltered west opening.
    # dorm14.png shows several narrow gaps, not a continuous shop window.
    for k,v in enumerate((-13.56,-10.23,-6.75,-3.16,.32,3.74,6.93,10.32,13.41,15.48)):
        w=1.048 if k not in (3,6) else 2.54
        floor=ground(*rp.frame(1401,left-.59,v))
        bottom=min(y-2.76,floor+.286)
        cap=y-.718
        panel(left-.393,left-.276,v-w*.5-.09,v+w*.5+.09,bottom-.1,cap+.08,'414f58')
        panel(left-.44,left-.387,v-w*.5,v+w*.5,bottom,cap,'223844',19)
        panel(left-.52,left-.25,v-w*.5-.116,v+w*.5+.146,bottom-.067,bottom+.052,'989d9d')
        panel(left-.478,left-.417,v-w*.5,v+w*.5,cap-.576,cap-.509,'455865')
        if k in (3,6):
            panel(left-.448,left-.427,v-.067,v+.067,bottom,cap,'324049')
            panel(left-1.843,left-.188,v-w*.5-.289,v+w*.5+.295,cap+.093,cap+.208,'364750')
            for side in (-1,1):
                beam(at(left-.31,v+side*w*.433,cap+.589),at(left-1.67,v+side*w*.433,cap+.198),.032,'536270',6)
    panel(left-.43,left-.255,-16.36,front-.4,base-.59,base+.093,'8a8883',12)
    # Masonry returns, including the south stair and side mullions.
    panel(left-.42,left+.12,front-1.674,front+.39,base-.62,y-.187,'e7e6de')
    panel(left-.49,left-.412,front-1.55,front+.398,base+.201,base+3.21,'293e4e',1)
    for v in [front-1.59,front-.59,front+.37]:
        panel(left-.54,left-.413,v,v+.075,base+.137,base+3.307,'374549')
    st=rp.FLIGHTS[-1]
    # Far side of the southern stair, facing the parking drive.
    panel(3.669,8.669,back,front,y-1.06,y,'c6c4bc',12)
    obj['walk_surfaces'].append(dict(center=rp.frame(1401,6.17,(back+front)*.5),
             yaw=angle,span=[5.003,front-back],y=y))
    # The stair head rests on the same beam. A walking surface over the
    # excavated area keeps the climb independent of the terrain grid.
    panel(right,3.7,back,front,y-1.066,y,'c5c2bf',12)
    obj['walk_surfaces'].append(dict(center=rp.frame(1401,(right+3.7)*.5,(back+front)*.5),
             yaw=angle,span=[3.7-right,front-back],y=y))
    for u in [-.5*st.width-.055,.5*st.width+.055]:
        for low,high,h,h1 in st.steps:
            x,z=st.xy(u,low);r,s=st.xy(u,high)
            quad((x-x0,h+.03-y0,z-z0),(r-x0,h1+.03-y0,s-z0),
                 (r-x0,base-.81-y0,s-z0),(x-x0,base-.81-y0,z-z0),'dfdfd6',17)

def site(place,paint,path):
    # Separate road, podium and stair layers. A general planter cannot
    # occupy the route between a double flight and its landing.
    asphalt=unary_union([r.buffer(width/2) for r,width in rp.ROAD_LINKS.values()])
    for key in ('centre13','approach13b'):
        line,w=rp.ROAD_LINKS[key]
        paint(line.buffer(w*.5),2)
    for i,p in rp.FOOT.items():
        area=p.buffer(4.5,join_style=2).difference(asphalt)
        paint(area,17 if i<1400 else 15)
        a,n=rp.entry(i)
        if i<1400:
            d=5.49 if i==1302 else 9.45
            paint(LineString([a,np.array(a)+n*d]).buffer(2.41,cap_style=2).difference(asphalt),11)
    for i,p in rp.DECKS.items():
        paint(p.buffer(.35),9)
        paint(p,15)
        walls(i,p)
    raised=LineString([rp.frame(1403,-18.,42.7),rp.frame(1402,-22.1,-10.6)])
    paint(raised.buffer(4.33),15)
    paint(Polygon([(165,-479),(205,-485),(215,-469),(202,-457),(176,-458)]).difference(asphalt),11)
    paint(Polygon([rp.frame(1401,x,z)for x,z in
          [(-33.,-17.4),(-27.77,-17.4),(-27.77,18.22),(-9.94,18.22),(-9.94,30.74),
           (-31.,24.42),(-33.,20.17)]]).difference(asphalt),15)
    for j,st in enumerate(rp.FLIGHTS):
        stair_model(st,j)
        paint(st.polygon(.166),15)
        target=rp.EXTRA['west14'][0] if j in (0,2) else None
        if target is not None:
            near=target.interpolate(target.project(Point(st.end))).coords[0]
            end=LineString([st.xy(0,st.run-.2),near]).buffer(st.width*.5,cap_style=2)
            bridge=LineString([st.end,st.xy(0,st.run+3.21),near]).buffer(2.95,join_style=1)
            paint(unary_union([end,bridge]).difference(asphalt),15)
        if j==1:
            path([st.end,rp.frame(1401,-17.,-11.7)],6.45,11)
        if j==3:
            paint(rp.APRON_RETURN,15)
            path([st.end,(186,-471.)],8.91,15)
    # Resting apron from the public driveway to the southwest flight.
    for centre in [(157.28,-494.76),(151.0,-529.2),(142.07,-563.05),(149.49,-475.13)]:
        if rp.WORKS.distance(Point(centre))>1.76 and asphalt.distance(Point(centre))>1.38:place('avenue_light',*centre,1.04,2.93)
    # 13B: preserve the measured equipment rooms, not a matching row of
    # residential windows. Widths/heights are labelled on the as-built
    # drawing. The louvres and maintenance door are only provisional.
    for j,(pt,wid,dep,ht) in enumerate(rp.SERVICES13):
        a,b=rp.xy13(pt)
        shade='84939d' if not j else '85909b'
        title='十三公寓 · '+('热水机房' if j==0 else '给水机房')
        rec=node('service13-'+str(j),title,a,b,'landmark')
        rec.update(outline=list(rp.UTILITY13[j].exterior.coords),height=ht)
        def at(u,y,v):
            return (u*cos(angle)-v*sin(angle),y,u*sin(angle)+v*cos(angle))
        angle=rp.basis(1302)[1]
        pad=rp.UTILITY13[j].buffer(1.325,join_style=2).difference(asphalt)
        paint(pad,17)
        box(0,ht/2-.47,0,wid,ht+.94,dep,'d6d6cf',17,angle)
        box(0,ht-.067,0,wid+.262,.199,dep+.24,shade,12,angle)
        box(0,ht-.288,0,wid+.14,.111,dep+.131,'b9bcc0',12,angle)
        box(0,-.069,0,wid+.138,.724,dep+.157,'918f8c',12,angle)
        solid(0,ht*.5-.394,0,wid+.089,ht+.854,dep+.089,angle)
        v=dep*.5
        for k in range(-2,3):
            u=k*3.263
            if k==(-1 if j else 1):
                box(*at(u,1.227,v+.104),2.342,2.551,.211,'405361',12,angle)
                for t in (-1,1):
                    box(*at(u+t*.548,1.198,v+.221),1.049,2.383,.048,shade,12,angle)
                    box(*at(u+t*.11,1.083,v+.292),.053,.468,.114,'4a5559',12,angle)
                box(*at(u,2.58,v+.214),2.748,.118,.554,TRIM,12,angle)
            else:
                top=ht-.751
                box(*at(u,top-.582,v+.056),1.871,1.188,.112,'43515d',12,angle)
                for t in range(7):
                    box(*at(u,top-.099-t*.154,v+.146),1.773,.061,.115,FRAME,12,angle)
                box(*at(u,top-1.241,v+.143),2.056,.137,.312,'b3b3aa',12,angle)

    # Central plot between the two 4 m lanes. The surface remains level
    # with its thin edge and there is no unobserved crossing path.
    paint(rp.GREEN13.buffer(.763),17)
    paint(rp.GREEN13.buffer(.228),9)
    paint(rp.GREEN13,0)
