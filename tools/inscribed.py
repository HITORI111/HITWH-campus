"""Motto boulder. Fit a closed profile to the front elevation, not a billboard.
HIT News 2013/04/19: 12 x 2.2 x ~1 m, Wulian Red granite.
Cross sections normal to the camera and the back are an unmeasured reconstruction.
"""
from math import pi
import numpy as np
from scipy.interpolate import CubicSpline
from scipy.ndimage import distance_transform_edt, gaussian_filter
from geo import ROOT,n
from PIL import Image

# Snow 39, original 1080 x 720. Upper crest, shoulder, two toes and underside.
TRACE=np.array([(270,408),(276,401),(295,390),(325,382),(371,373),(416,367),
 (477,361),(555,359),(622,359),(681,359),(716,362),(756,367),(791,369),
 (842,370),(866,373),(887,382),(900,395),(917,414),(926,431),(929,448),
 (928,461),(918,473),(899,475),(728,478),(577,479),(416,479),(331,478),
 (309,476),(297,464),(282,446),(273,432),(270,420),(270,408)],float)

def inscription(out):
    if not (ROOT/'references/catalog.json').exists():
        (out/'inscription.bin').write_bytes((ROOT/'sources/motto-sdf.bin').read_bytes())
        return [[109, 156], [166, 209], [222, 268], [278, 325], [362, 403], [418, 462], [478, 516], [532, 578]]
    # Extract the contours of the actual eight characters from the supplied winter
    # photograph. Only a signed distance field is saved, no background or photo.
    src=np.asarray(Image.open(ROOT/'references/campus-fieldwork/snow/39.webp').convert('RGB'),dtype='f4')
    assert src.shape==(720,1080,3)
    r,g,b=src[359:479,270:930].transpose(2,0,1)
    y,x=np.ogrid[:120,:660]
    roi=(y>30)&(y<89)&(x>=103)&(x<588)
    # Chroma in a compressed photo spills into open counters. Use the
    # luminance of the paint as well and ignore the iron stain at the gap.
    roi=roi&((x<330)|(x>355))
    mask=roi&(r-g>65)&(g<73)&(r>107)&(b<88)
    hit=np.where(mask.any(axis=0))[0]
    spans=[(int(k[0]),int(k[-1])) for k in np.split(hit,np.where(np.diff(hit)>3)[0]+1)]
    assert len(spans)==8,spans
    sdf=distance_transform_edt(mask)-distance_transform_edt(~mask)
    edge=gaussian_filter(sdf,.44)*.64+np.where(roi,np.clip((73-g)/61,-1,1),-1)*.36
    (out/'inscription.bin').write_bytes(np.uint8(np.clip(128.+edge*23.,0.,255.)).tobytes())
    return spans

def build():
    from buildkit import node,solid,OUT
    x,z=n[11377223587]
    rec=node('motto','校训石',x,z,'landmark')
    rec.update(source='HIT News 2013-04-19; snow 39; aerial 10',extent=[12,2.2,1],
               text='规格严格  功夫到家',glyph_spans=inscription(OUT))
    knots=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(TRACE,axis=0),axis=1))]
    # Dense rim, slightly flatter centre. Build radial shells in counter-clockwise
    # order from the front through the edge onto the back. Normals shared with
    # the neighbouring rings preserve tool marks without hard polygon corners.
    N=240
    spline=CubicSpline(knots,TRACE,bc_type='periodic')
    contour=spline(np.linspace(0,knots[-1],N,endpoint=False))
    contour=(contour-contour.min(0))/np.ptp(contour,axis=0)
    contour=(contour-[.5,.5])*[12.,-2.2]
    radii=np.r_[np.linspace(.054,.81,15),.873,.913,.944,.963,.979,.992,.998,1.]
    shape=np.r_[radii,radii[-2::-1]]
    q=contour[None,:,:]*shape[:,None,None]
    depth=.501*np.maximum(0,1-shape**9)**.41
    depth[len(radii):]*=-1.
    X,Y=q[:,:,0],q[:,:,1]
    Z=depth[:,None]+(.021*np.sin(2.63*X+.43*Y)+.011*np.sin(6.75*Y+.42*X)
                    +.007*np.sin(8.17*X+5.5*Y)+.004*np.sin(10.*X-21.5*Y))
    Z+=.016*X/6.*np.cos(Y*2.4)+.028*Y
    X+=.012*shape[:,None]**3*np.sin(10*X+5.72*Y)
    Y+=.008*shape[:,None]**3*np.cos(8.7*X+3.*Y)
    P=np.stack([X,Y,Z],axis=-1).reshape(-1,3)
    P=(P-P.min(0))/np.ptp(P,axis=0)*[12.,2.2,1.]-[6.,.067,.5]
    P=np.vstack([P,[0,1.033,.475],[0,1.033,-.473]])
    faces=[]
    for j in range(len(shape)-1):
        for i in range(N):
            a=j*N+i
            b=j*N+(i+1)%N
            faces.extend([(a,b,b+N),(a,b+N,a+N)])
    for i in range(N):
        j=(i+1)%N
        last=N*(len(shape)-1)
        faces.extend([(len(P)-2,j,i),(len(P)-1,last+i,last+j)])
    F=np.asarray(faces)
    norm=np.zeros_like(P)
    T=P[F]
    normal=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0])
    for j in range(3):np.add.at(norm,F[:,j],normal)
    norm/=np.maximum(1e-9,np.linalg.norm(norm,axis=1,keepdims=True))
    assert norm[0,2]>.7 and norm[-1,2]<-.7
    uv=np.column_stack((P[:,0]/12+.5,1.-(P[:,1]+.067)/2.2))
    colors=np.tile([.63,.36,.19,13./255],(len(P),1))
    vertices=np.column_stack((P,norm,colors,uv))
    rec['verts']=list(map(tuple,vertices[F[:,::-1].flatten()]))
    solid(0,1.02,0,11.51,2.10,.96)
    print('Stone:',len(F),'triangles; front glyph spans',rec['glyph_spans'])
