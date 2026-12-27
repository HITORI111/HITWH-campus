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
    triangle(p(l,a,z),p(r,a,z),p(r,b,z),glass,16 if room else 19,(0,0),(1,0),(1,1))
    triangle(p(l,a,z),p(r,b,z),p(l,b,z),glass,16 if room else 19,(0,0),(1,1),(0,1))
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
        for k in range(6):
            u=(k+.5)*L/6
            band(w,u,dy*1.5,L/6-.019,dy*3,.263,'3b4453',DARK)
            for q in (0,1,2):bay(w,u,(q+.56)*dy,L/6*.617,dy*.538,rng.choice(GLASS),True,.264,False)
        w.slab(L*.5,base-.10,L+.586,.32,1.0,IVORY,.20)
    band(w,U(L*.744),(base+far)/2,L*.512,far-base,.314,'aaafac','e7e6e1')
    for k in range(5):
        u=U(1.585+1.919*k)
        band(w,u,(base+far)/2,1.947,far-base,.32,'919da0',WARM if k in (1,3) else '4c5765')
        if k==4 or k==0:
            for level in range(3 if dark else 0,13):
                bay(w,u,(level+.5)*dy,1.366,2.658,rng.choice(GLASS),False,.317)
        w.slab(U(.661+k*1.919),(base+far)/2,.445,far-base,.515,FILLET,.509)
    for k in (3,6,9,12):
        w.slab(L*.5,k*dy,L+.392,.338,.412,FILLET,.467)
        w.face(U(.179*L),k*dy-.24,L*.358,.09,FRAME,.634)
    w.slab(L/2,far-.214,L+.654,.493,.699,FILLET,.433)
    for end in (.384,L-.384):w.slab(end,(base+far)/2,.787,far-base,.945,FILLET,.386)

def skin13(i,w,j,H,rng):
    # 2023 permit view: a lighter full-height body, small horizontal
    # windows punctuating the pilasters; narrow faces have tall slit glazing.
    length=w.length
    dy=H/13.
    roof=rp.DATUM[i][2]
    if j in (0,4):
        count=15
        step=length/count
        for k in range(count):
            u=(k+.5)*step
            is_door=j==4 and abs((k+.5)/count-rp.ENTRIES[i][1])*length<3.52
            for row in range(13):
                height=(row+.5)*dy
                if is_door and row==0:continue
                bay(w,u,height+.175,step*.697,dy*.577,rng.choice(GLASS))
                band(w,u,height-1.335,step,.91,.29,'b7b8b6','d5d3c8')
            if k:
                band(w,k*step,H*.5,.312,H,.592,'b6b3a9',FILLET)
        for level in (2,6,10,13):
            w.slab(length*.5,level*dy,length+.12,.228,.864,FILLET,.267)
    elif length>3.49:
        # Narrow and recessed end walls have a different vertical rhythm.
        n=max(2,round(length/2.08))
        for k in range(n):
            u=(k+.5)*length/n
            w.face(u,H*.5,length/n,H,'737e86',.107)
            if k%3==1 or j in (1,3,5,7):
                for row in range(13):bay(w,u,(row+.5)*dy,length/n*.558,dy*.717,rng.choice(GLASS),False,.11)
            band(w,u-length/n/2,roof*.5,.412,roof,.62,'a89f90',IVORY)
    for x in (.127,length-.127):band(w,x,roof*.5,.481,roof,.746,'c4c1b7',FILLET)
    w.slab(length*.5,2*dy,length+.16,.594,.79,LIME,.267)
    w.slab(length*.5,roof-.56,length+.272,1.227,.653,IVORY,.160)
LIME='f0efe9'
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
    theta=rp.basis(i)[1]
    for k in (-1,1):
        cx,cz=rp.frame(i,k*(16.64 if i>1400 else 18.1),-6.5)
        h0=3.43 if i>1400 else 1.584
        box(cx-x,H+h0*.5,cz-z,4.877,h0,5.03,'dbd9d3',rot=theta)
        box(cx-x,H+h0,cz-z,5.08,.216,5.196,'f5f5ef',rot=theta)
        for j in range(5):
            box(cx-x,H+h0*.63+.124*(j-2),cz-z,4.98,.061,5.095,'8f9390',rot=theta)
        solid(cx-x,H+h0/2,cz-z,5.,h0,5.09,theta)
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
    drop=(.589 if i==1302 else .364 if i==1301 else .127)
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
    f.slab(0,3.998,1.027,4.53,.778,.152,tone)
    title=('十四公寓' if i>=1400 else '十三公寓')
    f.label(' '.join(title),0,4.0,1.132,.477,'f5f6f0')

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
            if b-a>.9 or j==flight.count-1:rail.append(edge(y1+.945,b))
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
    # 13B utility buildings on the overlap of the two public plans.
    for j,(pt,wid,dep,ht) in enumerate([((952,126),17.26,5.,3.08),((1099,263),17.28,6.21,4.27)]):
        a,b=rp.xy13(pt)
        angle=rp.basis(1302)[1]
        rec=node('service13-'+str(j),'十三公寓 · 配套用房',a,b,'landmark')
        box(0,ht/2-.375,0,wid,ht+.75,dep,'d6d6cf',17,angle)
        box(0,ht+.11,0,wid+.21,.265,dep+.25,'828a83',12,angle)
        solid(0,ht*.5-.11,0,wid,ht+.7,dep,angle)
        for k in range(-2,3):
            u=k*3.26;v=dep*.5
            box(u*cos(angle)-v*sin(angle),ht*.52,v*cos(angle)+u*sin(angle),1.75,1.783,.221,'426274',1,angle)
