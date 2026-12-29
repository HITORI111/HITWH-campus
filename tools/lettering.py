"""Raised name letters, traced from the supplied snow video (05.jpg).
Only the estimated stroke boundaries are used. No photo-textured rectangle.
The gate uses the same seven shapes at a smaller size in a darker finish.
"""
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter,label
from functools import lru_cache
from shapely.geometry import shape
from shapely.geometry.polygon import orient
from rasterio.features import shapes
from rasterio.transform import Affine
from geo import ROOT
import roofs

SOURCE='references/campus-fieldwork/snow-mov/05.jpg'
# Upper left, upper right, lower right, lower left on a 1301 px inspection.
FRAME=np.asarray([(122,228),(1106,390),(1127,557),(119,439)],float)*(2770/1301)
LABEL='哈尔滨工业大学'

def rectify(pixel):
    # Plane-to-plane homography of the two sloping stone courses.
    a=[];b=[]
    for (u,v),(x,y) in zip(FRAME,[(0.,0.),(1.,0.),(1.,1.),(0.,1.)]):
        a.extend([[u,v,1.,0.,0.,0.,-x*u,-x*v],[0.,0.,0.,u,v,1.,-y*u,-y*v]])
        b.extend([x,y])
    H=np.r_[np.linalg.solve(a,b),1.].reshape(3,3)
    homogeneous=np.einsum('ij,kj->ik',np.column_stack((pixel,np.ones(len(pixel)))),H)
    assert np.isfinite(homogeneous).all() and np.min(abs(homogeneous[:,2]))>.0001
    return homogeneous[:,:2]/homogeneous[:,2:]

@lru_cache(None)
def strokes():
    if not (ROOT/'references/catalog.json').exists():
        import json
        sets=json.loads((ROOT/'sources/name-outlines.json').read_text())
        return [[([np.asarray(p)for p in rings],np.asarray(faces)) for rings,faces in group]for group in sets]
    src=np.array(Image.open(ROOT/SOURCE).convert('RGB'))
    assert src.shape==(1238,2770,3)
    r,g,b=src[570:1112,522:2227].astype('f4').transpose(2,0,1)
    # The letters are gold. Ignore snow, cast shadow, eaves, trees and
    # the cream highlights in the background by using signed chroma.
    raw=(r-b>25.5)&(r>174)&(g-b>7.8)
    lo,hi=np.ogrid[570:1112,522:2227]
    raw&=(lo>537+.122*hi)&(lo<870+.109*hi)
    raw=gaussian_filter(raw.astype('f'),.89)>.474
    regions,count=label(raw)
    sizes=np.bincount(regions.ravel())
    sizes[0]=0
    raw=sizes[regions]>16
    vals=np.where(raw.any(axis=0))[0]
    groups=[u for u in np.split(vals,np.nonzero(np.diff(vals)>14)[0]+1) if len(u)>=20]
    assert len(groups)==len(LABEL)
    glyphs=[]
    for j,roi in enumerate(groups):
        src=raw[:,roi[0]:roi[-1]+1].astype('u1')
        origin=Affine(1.,0,522.+roi[0],0.,1.,570.)
        polygons=[]
        for outline,value in shapes(src,mask=src>0,transform=origin):
            if not value:continue
            g=shape(outline).buffer(0).simplify(1.38,preserve_topology=True)
            for p in getattr(g,'geoms',[g]):
                if p.area<12:continue
                p=orient(p,1)
                rings=[rectify(np.asarray(r.coords)) for r in [p.exterior,*p.interiors]]
                # Triangulate in the unscaled pixel basis so even the thinnest
                # open counters retain a nonzero area in the saved mesh.
                faces=roofs.faces(p)
                cap=rectify(np.asarray(faces).reshape(-1,2)).reshape(-1,3,2)
                polygons.append((rings,cap))
        assert polygons
        glyphs.append(polygons)
    return glyphs

def build(x,y,z,width,height,thickness,metal='c18a33',side='77491d'):
    import buildkit as bk
    return extrude(strokes(),LABEL,SOURCE,x,y,z,width,height,thickness,metal,side)

def extrude(chars,label_text,source,x,y,z,width,height,thickness,metal,side,frame=None):
    import buildkit as bk
    # Preserve the spacing and the transparent interiors of each character.
    all_points=np.vstack([p[0][0] for group in chars for p in group])
    mn=all_points.min(0)
    mx=all_points.max(0)
    center=(mn+mx)*.5
    def at(p,depth):
        u,v=(p-center)/(mx-mn)
        if frame is not None:
            return frame.p(x+width*u,y-height*v,z+depth)
        return (x+width*u,y-height*v,z+depth)
    first=len(bk.current['verts'])
    tags=[]
    for j,group in enumerate(chars):
        start=len(bk.current['verts'])
        for rings,cap in group:
            for triangle in cap:
                bk.tri(*[at(p,thickness)for p in triangle[::-1]],metal,34)
                bk.tri(*[at(p,0)for p in triangle],side,0)
            for line in rings:
                for a,b in zip(line,line[1:]):
                    bk.quad(at(b,0),at(a,0),at(a,thickness),at(b,thickness),side,0)
        tags.append([label_text[j],start,len(bk.current['verts'])-start])
    bk.current.update(raised_text=label_text,letter_source=source,letter_geometry=tags,
                      plaque=[*(frame.p(x,y,z) if frame else (x,y,z)),width,height,thickness])
    print('Raised inscription',bk.current['id'],len(chars),'glyphs',(len(bk.current['verts'])-first)//3,'faces')
if __name__=='__main__':
    print([(LABEL[i],len(g),sum(len(p[1])for p in g))for i,g in enumerate(strokes())])
