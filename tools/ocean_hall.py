"""B77 探海楼. Two different elevations have been visible since the 2021
drone footage: the 4+8 lights and slit face Xuezi; tall piers face the car park.
The light court over the centre of the roof is independent of both entrances.
"""
from architecture import *
ID=17344858
H=19.736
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
    # Shallow service return at left of this view (aerial 33).
    jamb(o,f,.913*L,3.34,L*.159,8.138,2.48,.529,WHITE)
    f.slab(.913*L,7.55,L*.164,.129,2.525,TRIM,.527,12)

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
        for y in [3.16,6.011,8.127,10.071]:
            f.slab((lo+hi)*.5,y,hi-lo,.112,.09,IRON,.51,12)
        for k in range(19):
            f.slab(lo+k*(hi-lo)/18.,6.63,.062,12.319,.108,METAL,.492,12)
        for k in range(14):
            f.slab(.92+k*L/14,15.198,.014,6.351,.023,STONE,.043,12)
        return
    f.slab(f.c,18.858,L+.094,.063,.154,STONE,.079,12)
    f.slab(f.c,12.621,L+.15,1.208,.524,WHITE,.242,17)
    panes(f,lo-.52,hi+.52,.01,12.538,18,6,.282)
    center=(lo+hi)*.5
    doors(f,center,.373,7.382,3.39,6,.718)
    for j in range(4):
        k=lo+(hi-lo)*j/3.
        jamb(o,f,k,6.05,1.066,12.566,2.039,1.014,STONE)
        f.slab(k,.31,1.183,.747,2.179,'858982',1.09,12)
        f.slab(k,12.148,1.307,.396,2.164,WHITE,1.1,12)
    # Both low side projections have their own recessed upper ledge.
    for start,end in [(.037,.342),(.758,.998)]:
        panes(f,start*L,end*L,9.608,11.958,8 if start<.5 else 6,1,.173)
    for s,(start,end,cnt) in enumerate([(.026,.331,8),(.781,.99,3)]):
        mid=(start+end)*L*.5
        width=(end-start)*L
        jamb(o,f,mid,3.886,width,9.6,2.415,1.164,WHITE)
        f.slab(mid,8.731,width+.259,.218,2.578,TRIM,1.237,12)
        for k in range(cnt):
            t=start*L+1.32+(width-2.64)*(k+.5)/cnt
            sash(f,t,6.149,.896 if not s else 1.726,2.932,2.646,1)
        panes(f,mid-width*.401,mid+width*.401,.79,3.64,cnt+2,1,2.484)
        f.slab(mid,.373,width,.797,.253,'898986',2.434,17)
    # Frontage shown in the completion photograph, printed wording unconfirmed.
    f.slab(.158*L,10.812,11.921,1.552,.117,'8c302e',.554,12)
    f.slab(center,3.94,8.491,.188,2.134,'6d7979',1.267,12)
    for i in range(3):
        f.slab(center,.051+.124*i,12.76,.104+.247*i,1.31-.363*i,'b9b8ae',1.014-.185*i,36)
    # A projecting strip also visible on the northwest oblique.
    f.slab(.48*L,13.184,9.553,1.162,.109,WHITE,.379,17)
    sign('探 海 楼',*f.pt(.48*L,13.186,.455),.661,'534b40',f.angle+pi)

def _roof(o):
    x,y,z=o['pos']
    def at(u,v,w):return u-x,v,w-z
    # Roof facing the sea. In the east view its ridge runs into the photo.
    mid=-812.74
    h=H+.683
    u0,u1=-377.56,-346.72
    for side in (-1.,1.):
        outside=mid+side*8.649
        q=(at(u0,h,outside),at(u1,h,outside),at(u1,h+3.12,mid),at(u0,h+3.12,mid))
        quad(*(q if side==1 else q[::-1]),'2d96a2',28)
        quad(at(u0,H,outside),at(u1,H,outside),at(u1,h,outside),at(u0,h,outside),'79939a',12)
        for u in np.linspace(u0,u1,25):beam(at(u,h+.012,outside),at(u,h+3.14,mid),.037,'68b6b6',4)
        for u in (u0,u1):
            tri(at(u,H,mid),at(u,h+3.13,mid),at(u,h,outside),'355f69',12)
            tri(at(u,H,mid),at(u,H,outside),at(u,h,outside),'487a83',12)
    for i in range(14):
        v=mid+(i-6.5)*1.077
        box(*at(u1+.044,h+.016,v),.082,.597,.944,'234854',37)
    beam(at(u0,h+3.155,mid),at(u1,h+3.155,mid),.102,'b6dddb',6)
    for x0,z0,w,d,ht in [(-339.45,-806.51,11.39,4.42,2.289),(-382.527,-815.47,6.112,3.248,1.849)]:
        box(*at(x0,H+ht*.5,z0),w,ht,d,'bcc1bd',17)
        box(*at(x0,H+ht,z0),w+.224,.137,d+.232,'d0d4cd',12)
    for v in (-825.82,-801.643):
        box(*at(-361.9,H+.316,v),36.1,.535,1.12,'848988',12)
    for j in range(4):
        u=-380.5+.37*(j%2);v=-817.117-j*1.847
        box(*at(u,H+.604,v),2.884,1.16,1.43,'c8c8bd',17)
        cyl(*at(u,H+1.219,v),.573,.121,'626f72',8)

def build():
    o=body(ID,H,4,'Aerial 04,33,35 / 358853967 at 236.9 s')
    o.update(east_groups=[4,8],east_ribbon=2,south_piers=4,ridge=[-377.56,-346.72,-812.74])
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
