"""Build compact opaque proxies from the actual sealed building sections.
No exterior envelope is extruded across a ground-floor passage. Bounds are
eroded in all directions and attached to the same movable node in Godot.
"""
import json,math,sys
from pathlib import Path
from shapely.geometry import Point,box,Polygon
from shapely.geometry.polygon import orient
from shapely.ops import unary_union,triangulate
from shapely.affinity import rotate,scale

DATA=Path(__file__).resolve().parents[1]/'game/data'
def body(p,low,high):
    if high-low<1.28:return
    if p.is_empty:return
    if not p.is_valid:raise ValueError('Invalid shape in silhouette')
    reduced=p.buffer(-.182,join_style=2).simplify(.013,preserve_topology=True)
    for ring in getattr(reduced,'geoms',[reduced]):
        if ring.area<2.:continue
        assert p.contains(ring) and p.boundary.distance(ring)>.139
        # Leave slightly more material near the sill and outside cornice.
        yield orient(ring,1.),float(low)+.192,float(high)-.253
def layers(rec):
    if 'roof_triangles' in rec:
        parts=[rec,*rec.get('upper_tiers',[])]
        for sections in rec.get('ground_sections',[]):
            parts.append(dict(roof_triangles=sections,base_y=rec['ground_base'],cap_y=rec['base_y']))
        for segment in parts:
            poly=unary_union([Polygon(t)for t in segment['roof_triangles']])
            yield from body(poly,segment['base_y'],segment['cap_y'])
    elif rec['id'] in ('main','pump_house','gate'):
        # Closed rooms, not the individual freestanding columns.
        for x,y,z,w,h,d,q in rec['solids']:
            if min(w,d)<2.4 or h<3.2:continue
            p=rotate(box(x-w*.5,z-d*.5,x+w*.5,z+d*.5),q,origin=(x,z),use_radians=True)
            yield from body(p,y-h*.5+min(h*.02,.5),y+h*.5)
    elif rec['id']=='library':
        # Inside the curved shell. Leave the exterior steps outside the proxy.
        yield from body(scale(Point(0.,0.).buffer(27.44,quad_segs=8),yfact=1.373),.55,18.84)
def build():
    data=json.loads((DATA/'world.json').read_text())
    shapes={}
    samples=faces=0
    for rec in data['nodes']:
        if rec['kind']!='building':continue
        index={}
        triangles=[]
        def point(pt,y):
            key=(round(pt[0],4),round(y,4),round(pt[1],4))
            if key not in index:index[key]=len(index)
            return index[key]
        for p,lo,hi in layers(rec):
            samples+=1
            for ring in [p.exterior,*p.interiors]:
                for a,b in zip(ring.coords,list(ring.coords)[1:]):
                    i,j,k,l=point(a,lo),point(b,lo),point(b,hi),point(a,hi)
                    triangles.extend([i,j,k,i,k,l])
            # Never bridge a concavity. A missed interior occlusion is safe.
            for f in triangulate(p):
                if f.area<1.e-6 or not p.covers(f):continue
                a,b,c=list(orient(f,1.).exterior.coords)[:3]
                triangles.extend([point(a,hi),point(b,hi),point(c,hi),
                                  point(c,lo),point(b,lo),point(a,lo)])
        if triangles:
            assert min(triangles)>=0 and max(triangles)<len(index)
            shapes[rec['id']]=[[v for p in index for v in p],triangles]
            faces+=len(triangles)//3
    print('Occlusion',len(shapes),'objects',samples,'volumes',faces,'triangles')
    for k in ['174336462','636443696','6302554','174334433','657768297','main','library','gate','pump_house']:assert k in shapes
    return shapes
def save():
    (DATA/'visibility.json').write_text(json.dumps(build(),separators=(',',':'))+'\n')
if __name__=='__main__':
    if '--check'in sys.argv:
        assert build()==json.loads((DATA/'visibility.json').read_text())
    else:save()

