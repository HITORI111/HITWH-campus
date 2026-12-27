"""Clipped hedgerows and garden trees from the two near-vertical views.
The hand-drawn centrelines are in the pixel coordinates of 23 and 26. Lengths
and sections are then in metres. Rebuild only after the path raster is final
so that a road or a bridge always takes precedence over a hedge.
"""
from math import cos,sin,pi,tau,hypot,atan2,ceil,floor
import numpy as np
from shapely.geometry import LineString,Point
from shapely.ops import unary_union
from shapely.prepared import prep
from scipy.ndimage import distance_transform_edt,map_coordinates
from hydro import p23,p26,LAKES,BRIDGES
from geo import roads
from buildkit import node,quad,tri,ground

def _arc(x,y,r,a,b):
    n=max(3,int(abs(b-a)*r/6.43))
    return [(x+r*cos(t),y+r*sin(t)) for t in np.linspace(a,b,n+1)]

def drawing23(draw):
    def trace(coords,w=1.225,h=.858):
        draw(LineString([p23(u,v)for u,v in coords]),w,h)
    # Interrupted roundels at the four junctions. The outer lines follow
    # the stepped landings. Red-white stair nosings are part of the path.
    for u,v,r,theta in [(208,295,44,.004),(834,277,44,.0),(322,184,34,pi/4),(704,164,34,pi/4)]:
        clear=21.3/r if r>36 else 13./r
        for j in range(4):
            t=j*pi/2+theta
            trace(_arc(u,v,r,t+clear,t+pi/2-clear),1.294 if r>36 else 1.114,.802)
    for line in [
          [(224,251),(299,191)],[(164,271),(180,258),(211,252),(230,254),(255,238),(295,189)],
          [(247,289),(250,312),(280,343),(397,343)],
          [(218,340),(242,366),(260,385),(283,388),(400,389)],
          [(346,292),(354,266),(363,240),(399,223)],
          [(373,179),(348,182),(354,156),(451,56),(494,14)],
          [(470,0),(447,27),(337,151),(303,152)],
          [(436,82),(483,128),(483,251)],[(542,244),(537,131),(579,85)],
          [(534,0),(614,76),(682,130),(706,131)],[(731,167),(759,188),(806,230)],
          [(618,339),(746,338),(788,293),(793,269)],
          [(618,383),(757,378),(817,320),(840,318),(864,308)],
          [(828,231),(856,238),(876,256)]]:
        trace(line,1.286,.88)
    # Paired scrolls around the 8 radial clearways. They are not a
    # continuous ring. The north pair is slightly displaced in the photo.
    for j in range(8):
        a=pi*j/4-.034
        trace(_arc(509,364,115.6,a+.18,a+.626),1.36,.891)
        trace(_arc(509,364,145.,a+.241,a+.542),1.422,.875)
        for b in (a+.187,a+.63):
            trace([(509+r*cos(b),364+r*sin(b)) for r in (112.,138.)],1.13,.873)
        if j in (0,1,6,7):
            b=a+.419
            trace([(509+r*cos(b),364+r*sin(b)) for r in (120.,140.)],.996,.77)
    # The western axial walk and banded cross paths in aerial 22.
    for i in (657768301,657768302):
        for side in (-1,1):
            draw(roads[i].offset_curve(2.166*side),1.16,.85)
    for z in (-478.29,-483.924):
        draw(LineString([(-207.0,z),(-160.754,z)]),1.415,.942)

def drawing26(draw):
    def trace(coords,w=1.08,h=.824):
        draw(LineString([p26(u,v)for u,v in coords]),w,h)
    for u,v,r in [(276,89,55),(710,91,53),(279,544,56),(743,521,52.5)]:
        for j in range(4):
            a=j*pi*.5+pi/4.
            trace(_arc(u,v,r,a+.218,a+1.35),1.333,.771)
    for ends in [[(285,133),(319,115),(426,224)],[(310,101),(321,102),(445,216)],
                 [(555,213),(657,112),(683,121)],[(580,226),(670,129)],
                 [(430,373),(314,504),(330,529)],[(452,382),(337,502)],
                 [(563,390),(683,501)],[(580,368),(706,482),(734,469)]]:
        trace(ends,1.127,.82)
    for j in range(4):
        a=j*pi/2-.048
        trace(_arc(500,293,72.,a+.192,a+1.384),1.245,.87)
        trace(_arc(500,293,91.,a+.315,a+1.257),1.113,.756)
    # Distinct irregular lobes, including the short pair beside the lean-to.
    for seg in [[(417,280),(430,253),(442,229),(464,219),(481,206),(478,186),(450,188),(450,217)],
                [(478,240),(438,243),(435,271),(382,282),(383,257),(404,257)],
                [(452,388),(449,418),(477,416),(475,383),(478,362)],
                [(519,183),(536,191),(532,211),(521,230),(546,237)],
                [(588,269),(606,253),(624,268),(616,280),(589,282)],
                [(593,320),(616,316),(627,337),(611,340),(589,331)],
                [(519,370),(522,418),(550,411),(540,390),(528,393)],
                [(371,347),(382,319),(437,316),(434,354),(416,350),(413,329)]]:
        trace(seg,1.139,.833)

def axial(draw):
    # The broadleaf avenue, narrow outer conifers and rectangular privet
    # clearings in 358853967, 02:18. Leave the crossings and inlets free.
    for side in [-1.,1.]:
        line=lambda pts,w,h:draw(LineString([(3.+side*x,z) for x,z in pts]),w,h)
        for z in (178.2,189.9,201.6,213.3):
            line([(8.11,z),(15.71,z),(15.71,z+8.11),(8.166,z+8.11)],.862,.71)
            line([(8.14,z+.42),(8.14,z+2.22)],.859,.66)
            line([(8.14,z+5.712),(8.14,z+7.771)],.859,.66)
        line([(6.95,225.8),(16.38,225.8),(24.66,218.2)],1.052,.745)
        line([(6.71,219.98),(6.71,226.11)],.992,.705)

def _surfaces(line,w,h,origin,clear,variant):
    # Shared vertices at the crown, shoulders and sheared lower branches.
    # Sample the completed walking mask once and taper where paths meet it.
    samples=[]
    for a,b in zip(line.coords,list(line.coords)[1:]):
        length=hypot(b[0]-a[0],b[1]-a[1])
        if length<.015:continue
        for p in np.linspace(a,b,ceil(length/.626),endpoint=False):
            if not samples or np.linalg.norm(p-samples[-1])>.072:samples.append(p)
    if not samples:return 0
    if np.linalg.norm(samples[-1]-line.coords[-1])>.041:samples.append(line.coords[-1])
    if len(samples)<2:return 0
    pts=np.asarray(samples)
    margin=clear(pts)
    directions=np.diff(pts,axis=0)
    dirs=directions/np.linalg.norm(directions,axis=1)[:,None]
    av=np.vstack([dirs[0],dirs])+np.vstack([dirs,dirs[-1]])
    perp=av[:,::-1]*[-1.,1.]/np.maximum(np.linalg.norm(av,axis=1)[:,None],.001)
    scale=np.minimum(margin-.044,w*.5*(1.+.037*np.cos(.45*pts[:,0]+pts[:,1]*.36)))
    keep=scale>max(.161,w*.176)
    groups=np.split(np.nonzero(keep)[0],np.where(np.diff(np.nonzero(keep)[0])>1)[0]+1)
    total=0.
    for part in groups:
        if len(part)<2:continue
        s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pts[part],axis=0),axis=1))]
        if s[-1]<.324:continue
        total+=s[-1]
        for j,k in enumerate(part):
            x,z=pts[k]
            # Main height is a coherent sheared surface, not independent cubes.
            height=h+.042*sin(x*.834+z*.528)+.027*sin(z*2.351+x*1.823)
            height*=.959 if j in (0,len(part)-1) else 1.
            spread=scale[k]*(.922 if j in (0,len(part)-1)else 1.)
            angle=perp[k]
            def vertex(d,amount):
                u,v=pts[k]+angle*spread*d
                q=ground(u,v) if amount<0 else ground(x,z)*.71+ground(u,v)*.29
                return (u-origin[0],q-origin[1]+amount*height,v-origin[2])
            ring=[vertex(d,r)for d,r in [(-.78,-.281),(-1.,.586),(-.96,.852),(-.769,.981),
                                          (.0,1.017),(.775,.975),(.96,.858),(1.,.562),(.784,-.264)]]
            top=['56762f','617c32','4f732a','547932'][variant%4]
            tones=['28421d','355c24','476c2b',top,top,'496c2c','34511f','2e481b']
            if j:
                for i,tone in enumerate(tones):
                    quad(prev[i],prev[i+1],ring[i+1],ring[i],tone,4)
            if not j or j==len(part)-1:
                for i in range(1,len(ring)-1):
                    face=(ring[0],ring[i],ring[i+1])
                    tri(*(face[::-1] if j else face),'395e23',4)
            prev=ring
    return total

def plant_lines(mat):
    import xuezi_garden
    for ident,label,center,draw,bounds,source in [
        ('xuezi-formal','学子园 · 八区低篱',(-477,-311),xuezi_garden.hedges,(-554,-354,-405,-268),'repair / layout 26'),
        ('lilac-formal','丁香园 · 对称绿篱',p23(509,364),drawing23,(-295,-552,-77,-417),'22 23'),
        ('crabapple-formal','海棠园 · 曲线绿篱',p26(500,286),drawing26,(-412,-545,-286,-416),'24 26'),
        ('lake-formal','日月湖 · 侧边绿篱',(3.,190.),axial,(-44,133,47,246),'358853967 / 138')]:
        x0,z0,x1,z1=bounds
        subset=mat[4*(1100+z0):4*(1100+z1),4*(800+x0):4*(800+x1)]
        field=distance_transform_edt(subset==0)*.25-.127
        def margin(pts):
            x,z=(pts-[x0,z0]).T
            return map_coordinates(field,[z*4.-.5,x*4.-.5],order=1,cval=-1.)
        rec=node(ident,label,*center,'landmark')
        rec.update(source=source,lines=0,hedge_length=0.,category='hedgerow')
        def trace(line,w,h):
            length=_surfaces(line,w,h,rec['pos'],margin,rec['lines'])
            if length>0:
                rec['lines']+=1
                rec['hedge_length']+=length
        draw(trace)
        rec['hedge_length']=round(rec['hedge_length'],3)
        print('Parterre',ident,rec['lines'],rec['hedge_length'],'m',len(rec['verts'])//3,'faces')
    return rec

if __name__=='__main__':
    from buildkit import OUT
    import zlib
    plant_lines(np.frombuffer(zlib.decompress((OUT/'land.bin').read_bytes()),'u1').reshape(6400,4800))

def place_gardens(mat,instances,put):
    """Crowns and rows visible as groups. Instances are evidence-informed
    samples, not an assertion that every present-day trunk was identified."""
    from random import Random
    from geo import B
    from planting import WOODY
    rng=Random(6777)
    blocked=prep(unary_union([p.buffer(.88) for p in LAKES.values()]+
                             [p.buffer(2.) for p in B.values()]+
                             [LineString(ends).buffer(w*.5+.966)for _,_,ends,w,_ in BRIDGES]))
    # The pavilions and the main path to the sea stay open in 22 and 24.
    avoid=prep(unary_union([Point(p23(509,364)).buffer(6.),Point(p26(500,286)).buffer(6.7),
                            Point(p26(721,334)).buffer(6.7)]))
    taken=[(x,z,s)for kind in WOODY for x,y,z,s,a in instances[kind]
           if -451<x<136 and -645<z<458]
    extra=0
    def plant(kind,x,z,s,variation=.556):
        nonlocal extra
        for j in range(6):
            u,v=x,z
            if j:u+=rng.uniform(-variation,variation);v+=rng.uniform(-variation,variation)
            q=Point(u,v)
            if mat[int(4*(v+1100)),int(4*(u+800))]!=0:continue
            if blocked.contains(q) or avoid.contains(q):continue
            if any((a-u)**2+(b-v)**2<max(1.64,(s+size)*1.42)**2 for a,b,size in taken):continue
            if kind in WOODY:taken.append((u,v,s))
            put(kind,u,v,s,rng.random()*tau)
            extra+=1
            break
    # Photo 26: upper-left rows and lower-left darker thicket, open meadow
    # beside the smaller, northern pavilion. Place taller rows on the edges.
    for i,(u,v) in enumerate([(252,166),(294,158),(284,214),(324,209),(307,241),(350,249),(254,261),(387,189),
                            (364,145),(396,106),(430,93),(434,170),(551,118),(591,76),(605,151),
                            (233,376),(302,354),(334,387),(262,409),(351,432),(272,457),(241,477),
                            (350,530),(397,466),(403,522),(438,473),(512,546),(540,492),(592,449),
                            (603,532),(647,490),(667,563),(764,439),(829,376),(822,144)]):
        plant('blossom' if i%5 else 'tree',*p26(u,v),rng.uniform(.423,.722),1.17)
    for j in range(13):
        plant('tree' if j%3 else 'willow',*p26(873+25*sin(j),73+43*j),rng.uniform(.81,1.22),1.51)
    for j in range(14):
        plant('tree' if j%4 else 'pine',*p26(15.+13*cos(j),-19+44*j),rng.uniform(.72,1.182),1.12)
    for j in range(10):
        plant('tree',*p26(161+72*j,593+17*cos(j)),rng.uniform(.738,1.147),2.55)
    # The denser grove on the hill is on the EAST side of the rotunda.
    for u,v in [(185,446),(198,530),(243,457),(301,544),(341,591),(372,544),(444,523),(421,577),
                (476,568),(553,529),(596,567),(669,478),(758,447),(753,510),(738,602),(920,567),
                (881,488),(912,344),(1004,366),(1010,445),(975,529),(871,585),(852,139),(946,185)]:
        c='willow' if u<290 or v<210 else rng.choice(['tree','pine','blossom'])
        plant(c,*p23(u,v),rng.uniform(.69,1.023),2.026)
    for i in range(36):
        u=rng.uniform(199.,1070.)
        v=rng.uniform(509.,788.)
        plant(rng.choice(['tree','pine','blossom']),*p23(u,v),rng.uniform(.674,1.077),1.55)
    for u,v in [(281,23),(331,61),(259,96),(234,34),(283,76),(364,21),(239,182),(621,55),(738,17),
                (648,4),(667,60),(739,51),(782,6),(864,135),(713,222),(685,255),(331,247)]:
        plant('blossom',*p23(u,v),rng.uniform(.32,.561))
    # Western cross visible along the long garden axis in 22.
    for s in (-1,1):
        for j in range(6):
            x=-239+11*j
            z=-481+s*(13+4*sin(j+2*s))
            plant('willow' if j%3==1 else 'pine',x,z,rng.uniform(.63,1.079),2.86)
        for j in range(10):
            x=-205+4.71*j
            z=-481+s*(24.67+7.8*sin(j*.27))
            plant('bush',x,z,rng.uniform(.991,2.119),1.36)
    # Snow 02:18 shows one narrow line of pines outside the inner walk on
    # each side, then clusters of trimmed spherical shrubs. Summer 11 also
    # shows clearings near the two bays, leaving the pavilion in view.
    for side in (-1,1):
        for j in range(8):
            z=180.8+j*5.977
            plant('pine',3.+17.8*side,z,rng.uniform(.621,.855),1.12)
        for j in range(5):
            for k in range(4):
                x=3.+side*(26.952+3.42*k+.961*sin(j*1.7))
                z=189.43+j*3.33+k*.383+rng.uniform(-.7,.7)
                plant('bush',x,z,rng.uniform(.973,1.847),.35)
    # Shore-edge conifers are distinct in both summer and winter.
    for x,z,s in [(-49.77,169.68,.904),(79.21,169.22,1.032),(-14.15,143.41,.724),
                  (20.23,144.43,.793),(-18.27,86.2,.797),(51.26,87.21,.89)]:
        plant('pine',x,z,s,.94)
    print('Garden-specific trees and shrubs',extra)

