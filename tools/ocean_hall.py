"""B77 探海楼. Two different elevations have been visible since the 2021
drone footage: the 4+8 lights and slit face Xuezi; tall piers face the car park.
The light court over the centre of the roof is independent of both entrances.
"""
from architecture import *
ID=17344858
H=19.736
# Photo 33: the near end of the low return lies roughly 28–31 px
# beyond the 195 px-high-wall span. Allow for parallax and roof height.
APRONS=(7.766,6.887)
RIDGE=(-370.318,-347.142,-813.285)
SPAN=9.017
RISE=2.566
EAST=[.163,.223,.286,.347,.471,.533,.596,.658,.719,.782,.84,.902]
# Read the actual 4 + 8 spacing, using image left = local south on this side.
def _east(o,f,fine):
    L=f.length
    for j in range(4):
        y=[2.485,6.584,10.958,15.41][j]
        for k,s in enumerate(EAST):
            if j==2 and k>3:continue
            if j==0 and k in (1,2):continue
            u=L*(1.-s)
            height=[2.79,2.55,3.06,3.106][j]
            if fine:
                f.recess(u,y,1.653,height,.098,.399,SHADE)
                for h in [-1.,1.]:f.slab(u,y+h*(height*.5+.046),1.787,.096,.361,'b4b6b4',.273,12)
                f.slab(u,y+.407,1.569,.056,.096,METAL,.176,12)
            else:
                f.pane(u,y,1.653,height,.114,GLASS[(k*7+j)%5],16)
                f.panel(u,y+.42,1.64,.069,IRON,.147,12)
    if fine:
        for j in range(1,19):
            f.slab(j*L/19,H*.499,.027,H-.31,.022,'cbccc5',.036,12)
        for r in (4.664,8.684,13.171,17.828):
            f.slab(f.c,r,L,.031,.021,'c1c4c1',.036,12)
        for i in range(1,19):f.slab(.59*L*i/19,11.146,.068,1.799,.122,IRON,.292,12)
        return
    panes(f,.0,.59*L,10.241,12.064,19,1,.231)
    for y in (10.124,12.181):f.slab(L*.295,y,L*.59,.217,.46,TRIM,.205,12)
    u=.744*L
    f.slab(u,1.814,6.008,4.321,.424,'a0a19c',.101,17)
    doors(f,u,.133,5.647,3.719,4,.351)
    f.slab(u,3.998,6.621,.211,1.349,WHITE,.701,12)
    # The blank return at image left is the side of the low south
    # block. It is built with that block to avoid a second projection.
    f.slab(.941*L,4.363,L*.119,9.811,.179,WHITE,.139,17)
    f.slab(.944*L,9.278,L*.122,.218,.453,TRIM,.114,12)

def _south(o,f,fine):
    L=f.length
    # Aerial 04 and the less foreshortened 236.9 s. The high strip has
    # isolated, vertical lights above a multi-storey curtain wall.
    for k in range(16):
        u=(k+1.21)*L/17.474
        if fine:f.recess(u,15.409,1.603,3.113,.139,.416,SHADE)
        else:f.pane(u,15.409,1.603,3.113,.141,GLASS[(k*3)%7],16)
    lo,hi=L*.352,L*.746
    if fine:
        for i in range(1,6):
            f.slab((lo+hi)*.5,.037+i*1.996,hi-lo,.099,.09,IRON,.441,12)
        for k in range(19):
            f.slab(lo+k*(hi-lo)/18.,6.016,.069,11.933,.098,METAL,.376,12)
        for k in range(14):
            f.slab(.92+k*L/14,15.198,.014,6.351,.023,STONE,.043,12)
        return
    f.slab(f.c,18.858,L+.094,.063,.154,STONE,.079,12)
    f.slab(f.c,12.621,L+.15,1.208,.524,WHITE,.242,17)
    panes(f,lo,hi,.037,12.013,18,6,.282)
    center=(lo+hi)*.5
    step_front=8.014
    x,_,z=f.pt(center,0.,step_front)
    X,Z=x+o['pos'][0],z+o['pos'][2]
    landing=ground(X,Z)-o['pos'][1]+.027
    stair(o,X,Z,15.821,1.218,.396,3,f.angle,'b9b8ae',5.993,landing)
    doors(f,center,landing+.397,6.103,3.39,6,.849)
    for i in range(7):
        u=center+(i-3)*1.017
        f.slab(u,2.046,.064,3.386,.133,'899497',1.078,12)
    o['south_approach']=[X,Z,step_front,landing+.396]
    for j in range(4):
        k=lo+(hi-lo)*j/3.
        jamb(o,f,k,6.057,1.101,12.579,2.697,1.358,STONE)
        f.slab(k,.31,1.183,.747,2.862,'858982',1.389,12)
        f.slab(k,12.148,1.307,.396,2.941,WHITE,1.43,12)
        for r in (1.097,4.132,8.169,11.985):
            f.slab(k,r,1.127,.036,2.743,'adaea9',1.366,12)
    # Both low side projections have their own recessed upper ledge.
    for start,end in [(.037,.342),(.758,.998)]:
        panes(f,start*L,end*L,9.608,11.958,8 if start<.5 else 6,1,.173)
    for s,(start,end,cnt) in enumerate([(.012,.317,8),(.778,.998,3)]):
        mid=(start+end)*L*.5
        width=(end-start)*L
        depth=APRONS[s]
        ledge=10.237 if not s else 9.981
        jamb(o,f,mid,(ledge-1.369)*.5,width,ledge+1.369,depth+.124,(depth-.124)*.5,WHITE)
        # Recessed roof around each extension and coping stones along
        # both returns. Keep the parapet visible in the east view.
        f.slab(mid,ledge+.029,width-.34,.106,depth-.42,'c0b9ad',depth*.5,12)
        f.slab(mid,ledge+.302,width+.061,.609,.279,TRIM,depth-.1,17)
        f.slab(mid,ledge+.687,width+.157,.169,.378,WHITE,depth-.086,12)
        for k in (-1,1):
            u=mid+k*(width*.5-.115)
            f.slab(u,ledge+.304,.261,.633,depth-.077,TRIM,depth*.5,17)
            f.slab(u,ledge+.684,.346,.161,depth+.019,WHITE,depth*.5,12)
            for a in range(4):
                f.slab(u+k*.124,1.864+a*2.081,.044,.029,depth,'b6bdba',depth*.5,12)
        for k in range(cnt):
            t=start*L+1.32+(width-2.64)*(k+.5)/cnt
            sash(f,t,6.578,.896 if not s else 1.726,2.932,depth+.298,1)
        panes(f,mid-width*.401,mid+width*.401,.79,3.64,cnt+2,1,depth+.071)
        f.slab(mid,.373,width,.797,.253,'898986',depth+.014,17)
        f.slab(mid,3.839,width*.821,.304,.493,'b3b8b5',depth+.176,12)
        f.slab(mid,4.021,width*.839,.053,.589,STONE,depth+.173,12)
        for k in range(cnt+1):
            u=mid+width*.803*(k/(cnt+1)-.5)
            f.slab(u,2.117,.047,2.994,.116,METAL,depth+.169,12)
    # A red band at upper right in 236.9 s. Its wording cannot be read.
    f.slab(.211*L,11.639,9.447,.891,.121,'8c302e',.634,12)
    f.slab(center,3.94,8.491,.188,2.134,'6d7979',1.267,12)
    # A projecting strip also visible on the northwest oblique.
    f.slab(center,12.979,9.553,1.106,.339,WHITE,.567,17)
    sign('探 海 楼',*f.pt(center,12.986,.801),.671,'534b40',f.angle+pi)

def _roof(o):
    x,y,z=o['pos']
    def at(u,v,w):return u-x,v,w-z
    # Roof facing the sea. In the east view its ridge runs into the photo.
    u0,u1,mid=RIDGE
    h=H+.683
    for side in (-1.,1.):
        outside=mid+side*SPAN
        q=(at(u0,h,outside),at(u1,h,outside),at(u1,h+RISE,mid),at(u0,h+RISE,mid))
        quad(*(q if side==1 else q[::-1]),'2d96a2',28)
        quad(at(u0,H,outside),at(u1,H,outside),at(u1,h,outside),at(u0,h,outside),'79939a',12)
        for u in np.linspace(u0,u1,25):beam(at(u,h+.012,outside),at(u,h+RISE+.02,mid),.037,'68b6b6',4)
        for u in (u0,u1):
            tri(at(u,H,mid),at(u,h+RISE+.01,mid),at(u,h,outside),'355f69',12)
            tri(at(u,H,mid),at(u,H,outside),at(u,h,outside),'487a83',12)
    for i in range(14):
        v=mid+(i-6.5)*1.077
        box(*at(u1+.044,h+.016,v),.082,.597,.944,'234854',37)
    beam(at(u0,h+RISE+.035,mid),at(u1,h+RISE+.035,mid),.102,'b6dddb',6)
    for x0,z0,w,d,ht in [(-339.45,-806.51,11.39,4.42,2.289),(-382.527,-815.47,6.112,3.248,1.849)]:
        box(*at(x0,H+ht*.5,z0),w,ht,d,'bcc1bd',17)
        box(*at(x0,H+ht,z0),w+.224,.137,d+.232,'d0d4cd',12)
    # The cyan light sits within a dark, offset rectangular roof well.
    # Flat white strips stop at a transverse maintenance block. The
    # north and east edges in photo 33 are visibly thicker than a sill.
    for v,w,q in [(-826.403,1.064,.752),(-802.196,.485,.579)]:
        box(*at(-361.024,H+q*.5,v),35.93,q,w,'636e73',12)
        box(*at(-361.024,H+q+.021,v),36.04,.097,w+.128,'939a98',12)
    for u in (-378.747,-343.317):
        box(*at(u,H+.418,-814.311),.941,.786,24.818,'627074',12)
        box(*at(u,H+.844,-814.311),1.042,.112,24.987,'959a97',12)
    # Raised south-side plant and grilles just behind the right corner.
    box(*at(-340.914,H+1.681,-798.17),4.129,3.458,3.024,WHITE,17)
    box(*at(-340.914,H+3.492,-798.17),4.386,.198,3.406,TRIM,12)
    for k in range(4):
        u=-345.861+1.033*k
        box(*at(u,H+.633,-794.906),.963,1.244,1.423,'9a9b96',12)
        box(*at(u,H+.719,-794.163),.936,.771,.098,'394751',12)
        for j in range(4):
            box(*at(u,H+.461+j*.171,-794.094),.914,.039,.05,'979e9e',12)
    for u in np.arange(-384.,-334.,5.147):
        for a,b in ((-834.,-827.023),(-801.156,-791.426)):
            box(*at(u,H+.011,(a+b)*.5),.036,.026,b-a,'8a877f',12)
    for j in range(4):
        u=-380.5+.37*(j%2);v=-817.117-j*1.847
        box(*at(u,H+.604,v),2.884,1.16,1.43,'c8c8bd',17)
        cyl(*at(u,H+1.219,v),.573,.121,'626f72',8)

def build():
    o=body(ID,H,4,'Aerial 04,33,35 / 358853967 at 236.9 s')
    o.update(east_groups=[4,8],east_ribbon=2,south_piers=4,ridge=RIDGE,south_returns=APRONS)
    fs=sides(o)
    for f in fs:parapet(f,H,WHITE,.0,.518)
    _south(o,fs[0],False)
    _east(o,fs[3],False)
    # The two return elevations are partly hidden. Continue the observed
    # material, leaving unobserved service doors unasserted.
    for f in fs[1:3]:
        for j in range(4):
            panes(f,2.884,f.length-2.884,1.193+j*4.469,3.244+j*4.469,17,1,.042,16)
            for i in range(1,4):
                f.slab(i*f.length*.25,j*4.469+2.271,.997,4.474,.35,WHITE,.096,17)
    _roof(o)
    return o

def detail(o):
    fs=sides(o)
    rec=layer(o,'探海楼 · 东面 4+8 分窗和南面通高柱廊')
    rec.update(walls=[0,3],bays=[16,12])
    _south(o,fs[0],True)
    _east(o,fs[3],True)
    return rec
