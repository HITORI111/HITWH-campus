"""B59–62 & B64. Long gable/courtyard faces have separate profiles.
For #7–10 fitted opening axes are reused behind the original open balconies.
#11 keeps the red ends and recessed, braced, lower loggia in aerial 31.
"""
from architecture import *
from residential import SEVEN,EIGHT,NINE,TEN,ELEVEN,TINT,upper
from quarters_detail import pipe,condenser
from shapely.geometry.polygon import orient

def roof(o,i,p):
    # A narrow inner parapet and drainage step are visible on the two
    # consecutive long arms in 24, and dark rectangular strips on the lift
    # photograph at Seven. Do not span the open centre with these details.
    x,y,z=o['pos']
    H=o['roofline']
    for m,q in enumerate(upper(i,p)):
        outline=np.array(q.minimum_rotated_rectangle.exterior.coords)
        sizes=np.linalg.norm(np.diff(outline,axis=0),axis=1)
        k=int(np.argmax(sizes))
        a,b=outline[k],outline[k+1]
        along=(b-a)/sizes[k]
        r=np.array([-along[1],along[0]])
        mid=np.mean(outline[:4],axis=0)
        angle=atan2(along[1],along[0])
        alternate=1 if m%2 else -1
        def at(u,v,h):
            a,b=mid+along*u+r*v
            return a-x,h,b-z
        L=max(8.,sizes[k]-7.42)
        width=sizes.min()
        corners=q.buffer(-1.12,join_style=2)
        if not corners.is_empty and corners.geom_type=='Polygon':
            v=list(corners.exterior.coords)
            for a,b in zip(v,v[1:]):
                if hypot(a[0]-b[0],a[1]-b[1])<2.413:continue
                beam((a[0]-x,H+.082,a[1]-z),(b[0]-x,H+.082,b[1]-z),.091,'726e65',5)
        for s in (-1,1):
            d=s*min(4.229,width*.302)
            for u in np.linspace(-L*.5+2.,L*.5-2.,max(2,int(L/2.28))):
                if not corners.contains(Point(*(mid+along*u+r*d))):continue
                if i==SEVEN:
                    box(*at(u,d,H+.298),1.94,.171,2.421,'536473',12,angle)
                    for sd in (-.945,.945):
                        box(*at(u+sd,d,H+.241),.066,.451,2.426,'aeafa7',12,angle)
                elif s==alternate:
                    box(*at(u,d,H+.058),2.421,.119,.326,'88847b',12,angle)
        for u in [-L*.338,.204*L,.431*L]:
            if not corners.contains(Point(*(mid+along*u)).buffer(1.394)):continue
            box(*at(u,.02,H+.278),1.53,.622,1.147,'b4b4ab',12,angle)
            box(*at(u,.02,H+.58),1.74,.11,1.26,'808381',12,angle)
    _court(o,i,p)
    o.update(enclosed_balcony_source=('not applied: separate red facade' if i==ELEVEN else
              'bay spacing only, pre-works railings and open returns'),roof_source='24, 31 and repair photos, seams inferred')
def _north_face(o,f,i):
    # White exterior at the hall facing the garden. A narrow intermediate
    # slot divides the bed bays, with individual condenser shelves.
    L=f.length
    n=14
    pitch=o['roofline']/6.
    for a in (.329,L-.331):
        f.slab(a,o['roofline']*.5,.595,o['roofline']+.131,.453,'f3f0dc',.617,17)
    for j in range(n):
        step=(L-.912)/n
        centre=.456+(j+.5)*step
        for k in range(6):
            y=(k+.542)*pitch
            q=.846
            w=step*(.518 if j in (1,12) else .622)
            f.panel(centre,y,step+.016,pitch+.013,'e8d9b9' if i==EIGHT else 'efe6cf',.558,17)
            f.window(centre,y,w,1.893,q,k,j,2,16,.197)
            if k>0 and j not in (1,12) and (i!=EIGHT or (j+k*2)%3!=0):
                # Set below alternating jambs, leaving enough room for all
                # glazing, like the pre-retrofit photos. Counts estimated.
                condenser(f,centre+(1 if j%2==0 else -1)*.849,y-1.161,.829)
            if j%4==3:
                f.slab(centre+step*.5,y,.174,pitch+.06,.447,TRIM,.636,17)
    for x in (2.241,L-.711):pipe(f,x,.07,o['roofline'],.931)
def _west_face(o,f):
    # Eleven has a red return at BOTH ends, visible from the enterprise lot.
    # White sill courses return over darker red end panels at each level.
    cap=o['roofline']
    p=cap/6.;L=f.length
    for s in (-1.,1.):
        edge=f.c+s*(f.c-3.583)
        f.slab(edge,cap*.515,7.21,cap*1.065,.934,'ba4646',.527,17)
        for x in (edge-1.633,edge+1.636):
            for k in range(6):
                y=(k+.5)*p
                f.window(x,y,2.221,1.834,1.334,k,round(x),2,16,.26)
        for k in range(1,7):f.slab(edge,k*p,7.52,.189,1.154,WHITE,.716,17)
        f.slab(edge,cap+.766,7.335,.186,1.229,'dbcebc',.711,12)
    a,b=7.172,L-7.172
    n=10
    w=(b-a)/n
    for row in range(6):
        if not row:
            f.panel(f.c,p*.471,b-a,p+.071,'6f574d',.686,17)
        else:
            f.panel(f.c,p*(row+.5),b-a,p+.017,'ece9df',.651,17)
        for k in range(n):
            x=a+(k+.5)*w
            h=2.489 if row==0 else 2.016
            span=w-.201
            f.window(x,(row+.524)*p,span,h,.979,row,k,3,16,.221,False)
            if row==0:
                f.slab(x-w/2,p*.413,.424,p*1.246,1.13,'a54145',.994,17)
                f.slab(x-w/2,.108,.687,.502,1.412,'aea79d',1.041,12)
        if row==0:
            f.slab(f.c,p+.078,b-a,.559,1.127,'b14a48',.872,17)
        else:f.slab(f.c,p*(row+1)-.043,b-a,.304,.447,WHITE,.841,17)
    f.slab(f.c,cap+.386,b-a,.857,.368,WHITE,.516,17)
    for x in (a,b):pipe(f,x,p,cap,1.27)

def returns(o,f,i):
    """Extra window and roof-edge articulation, switchable with the host."""
    j=f.j
    if i!=SEVEN and j in (1,3,7,9):
        # End geometry is part of the parent, including its contacts.
        return True
    if i in (NINE,EIGHT) and j==2:
        _north_face(o,f,i)
        return True
    if i==ELEVEN and j in (2,8):
        _west_face(o,f)
        return True
    if i==TEN and j==8:
        # The north elevation seen above the front two gables in 24.
        L=f.length
        for s in (-1.,1.):
            u=f.c+s*(f.c-2.441)
            f.slab(u,9.732,4.991,20.233,.74,TINT[i],.759,17)
            for r in range(6):
                f.window(u,(r+.526)*3.18,2.453,1.829,1.414,r,1,3,16,.227)
                f.slab(u,(r+1)*3.18,5.118,.178,.531,WHITE,1.051,17)
    if i==SEVEN and j in (0,8):
        # The alcoves either side of the short passage are not a blank
        # continuation of the open south front. Individual brackets and
        # condensing units are visible on the north wall on the lift sheet.
        n=round(f.length/3.4)
        if j==0:n=10
        for k in range(n):
            x=f.length*(k+.5)/n
            for row in range(1,6):
                y=(row+.524)*o['roofline']/6.
                if (k+row)%4==0:continue
                condenser(f,x-.824,y-1.111,.553)
        for x in (.511,f.length-.472):pipe(f,x,.21,o['roofline'],.604)
    if i==TEN and j==2:
        _balcony(f,15,.727)
    if i in (NINE,EIGHT) and j==8 or i==SEVEN and j in (23,26):
        # Deeper sills and metal channel joints on the long balcony front.
        n=15 if j==8 else (9 if j==23 else 12)
        q=.897 if j==8 else .696
        _balcony(f,n,q-.094)
        low=o['roofline']/6
        for x in (.512,f.length-.508):
            pipe(f,x,.208,o['roofline'],q+.085,'9e9384')
        for k in range(n):
            for row in range(1,6):
                u=(k+.5)*f.length/n
                v=low*(row+.245)
                f.slab(u,v-.041,f.length/n-.218,.084,.227,'d2c9ba',q-.129,12)
                if (k+row*3)%8==0:
                    f.panel(u,v-.262,.694,.179,'a2957f',q-.095,12)
    return False

def upper_link(o):
    # Over the central passage at 7 a two-storey glazed link joins the
    # two stair returns. Provisional top course directly from the photo.
    import seven
    v=[seven.local(512.,345.),seven.local(543.,345.)]
    f=Skin(o,0,v)
    top=10.223
    for h in (4.321,7.381):
        panes(f,.051,f.length-.051,h,h+2.013,3,1,.971,16)
        f.slab(f.c,h-.142,f.length,.253,.663,WHITE,.691,12)
    f.slab(f.c,9.776,f.length+.245,.763,7.666,WHITE,-2.771,17)
    f.slab(f.c,top,f.length+.384,.127,7.791,STONE,-2.771,12)
    solid(*f.pt(f.c,9.863,-2.778),f.length,.72,7.634,f.angle)
    f.slab(f.c,8.769,f.length+.014,1.977,.17,'d8cab0',.263,17)


def _balcony(f,n,q,inner=False):
    """A run of open loggias. The fitted glass remains at the rear.

    A continuous edge and guard run past the narrow room partitions. Unit
    counts are illustrative. The return faces and rails follow the open
    balconies in the original left-column photographs, not the proposal.
    """
    pitch,L=f.pitch,f.length
    step=L/n
    nose=q+(.594 if inner else .862)
    for level in range(1,6):
        h=level*pitch
        f.slab(f.c,h+.251,L+.081,.664,nose-q+.253,WHITE,(q+nose)*.5-.096,17)
        f.slab(f.c,h+.581,L+.102,.074,.172,TRIM,nose-.038,12)
        f.slab(f.c,h+.964,L-.173,.054,.073,'828783',nose-.071,12)
        f.panel(f.c,h+.772,L-.242,.039,'929691',nose-.057,12)
        for j in range(1,n,2):
            # Keep the lower part of the bay open. Compact louvered
            # condenser cabinets sit against the dividing wall.
            u=j*step-.539
            if inner and (j+level)%3==1:continue
            f.slab(u,h+.956,.711,.569,.367,'d1d0c5',nose-.149,17)
            for k in (-1,0,1):
                f.panel(u-.045,h+.953+k*.11,.473,.061,'80878a',nose+.041,12)
    for k in range(n+1):
        x=max(.125,min(L-.125,k*step))
        width=.292 if k%3 or k in (0,n) else .188
        f.slab(x,3.5*pitch,width,pitch*5+.083,nose-q+.214,TRIM,(nose+q)*.5-.07,17)
        if k in (0,n) or k%3==0:
            f.slab(x,3.5*pitch,.048,5*pitch,.065,'93918a',nose+.027,12)
    f.slab(f.c,f.h+.061,L+.214,.39,nose-q+.37,WHITE,(nose+q)*.5-.088,17)

def _court(o,i,p):
    """Complete the short cheek walls above the 2F link and its returns.

    The room rows in the photographs turn the corner inside each wing.
    Most lower courtyard glass is obscured, its subdivisions are inferred.
    """
    v=list(p.exterior.coords)
    if i==SEVEN:
        h=list(p.interiors[0].coords)
        cheeks=[(h[0],v[38]),(v[14],h[7]),(h[6],v[20]),(v[32],h[1])]
        rear=[(h[0],h[1]),(h[6],h[7])]
    else:
        cheeks=[(v[4],v[0]),(v[11],v[7])]
        rear=[(v[11],v[0])]
    for a,b in cheeks:
        f=Skin(o,0,[a,b])
        n=max(2,round(f.length/3.37))
        step=f.length/n
        for j in range(4):
            rise=(o['roofline']-o['cap_y'])/4.
            y=o['cap_y']+rise*(j+.531)
            f.panel(f.c,y,f.length+.019,rise+.019,TINT[i],.186,17)
            for k in range(n):
                u=(k+.5)*step
                f.window(u,y,min(2.024,step*.612),rise*.627,.397,j,k,2,16,.158)
        f.slab(f.c,o['roofline']+.116,f.length+.08,.389,.457,WHITE,.253,17)
    if i!=SEVEN:
        # Narrow open guard on the inside of the low link.
        a,b=rear[0]
        f=Skin(o,0,[a,b])
        for j in range(8):
            u=f.length*j/7
            f.slab(u,o['cap_y']+.428,.101,.882,.113,'9d9d93',.079,12)
        f.slab(f.c,o['cap_y']+.844,f.length+.131,.102,.128,'9d9d93',.079,12)
    for a,b in rear:
        f=Skin(o,0,[a,b])
        n=max(4,round(f.length/3.39))
        for j in range(2):
            y=o['cap_y']*.5*(j+.475)
            for k in range(n):
                u=(k+.5)*f.length/n
                f.window(u,y,min(2.134,.686*f.length/n),1.823,.277,j,k,3,16,.164)
            f.slab(f.c,y-.986,f.length+.047,.116,.266,WHITE,.224,17)
        f.slab(f.c,o['cap_y']-.156,f.length+.17,.343,.427,WHITE,.167,17)
    if i in (EIGHT,NINE,TEN):
        f=Skin(o,10 if i==TEN else 0,v)
        _balcony(f,round(f.length/3.4),.562 if i==TEN else .822,True)

