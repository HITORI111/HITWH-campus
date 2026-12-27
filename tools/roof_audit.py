"""Check the meshes (not just their input polygons) without changing the bake.

python tools/roof_audit.py           validates newly generated source meshes
python tools/roof_audit.py --baked   validates the actual saved float32 vertices
"""
from collections import Counter
from math import cos,sin,pi
import argparse,json
import numpy as np
from shapely.geometry import box, Polygon, Point
from shapely.affinity import translate
from shapely.ops import unary_union,triangulate
import blocks,landmarks,roofs,services
from buildkit import OUT,nodes


def _shapes(q):
    out=[]
    for t in q:
        a=Polygon(t[:,[0,2]])
        if a.area>1.e-9:out.append(a)
    return out


def _disk(x,z,r,d,n):
    return Polygon([(x+cos(2*pi*i/n)*r,z+sin(2*pi*i/n)*d) for i in range(n)])


def _curve(x,z,r1,r2,t1,t2,n):
    return Polygon([(x+r*sin(t1+(t2-t1)*i/n),z+r*cos(t1+(t2-t1)*i/n))
                    for r,seq in [(r1,range(n+1)),(r2,range(n,-1,-1))] for i in seq])


def check_special(name,vertices):
    # Horizontal projections of the actual built envelope, in local metres.
    # Preserve the intentional air gaps below porticos and around the cloister.
    import bookhall as lib
    # Two open roof courts in aerials 29 and 30. Check the full terrace,
    # the high roof with its real cutouts and BOTH recessed floors.
    wells=[Point(.0,sgn*26.1).buffer(6.55,quad_segs=15) for sgn in (-1.,1.)]
    refs={
        'main': [(box(-58,2,58,20),31.5),(box(-80,-41,-58,37),22),
                 (box(58,3,80,40),22),(box(-11,-47,12,2),22),
                 (box(-14.78,21.6,14.78,30.92),8.37),
                 (box(-9.53,3.55,9.53,19.4),51.26),
                 (box(-5.,6.56,5.,16.388),64.1)],
        'library':[(_disk(0,0,36.436,49.20,98),lib.TERRACE-.031),
                   (_disk(0,0,28.41,34.97,116).difference(unary_union(wells)),lib.CROWN-.048),
                   *[(q,lib.WELL_BOTTOM-.026)for q in wells]],
        'museum':[(box(.73,-21.16,12.39,21.04),9.6), (box(.735,21.04,12.436,26.239),5.05),
                  (_curve(-9.413,-.209,6.159,10.522,pi,pi*2,72),9.27),
                  (box(-5.537,-21.16,.735,-10.27),9.601), (box(-4.72,-6.131,.725,-.419),9.601),
                  (box(-9.506,-10.699,.652,-6.379),9.161),(box(-9.506,5.946,.652,10.327),9.166),
                  (box(-3.053,7.29,5.122,15.453),16.063), (box(12.411,-5.55,16.683,4.712),8.391)],
        'gate':[(box(-13.67,-5.31,13.67,5.31),10.801),
                 (box(-13.91,-5.55,13.91,-5.191),13.18),(box(-13.91,5.191,13.91,5.55),13.18),
                 (box(-13.975,-5.49,-13.692,5.49),13.18),(box(13.692,-5.49,13.975,5.49),13.18),
                (box(-21.57,-4.59,-13.97,4.59),7.68), (box(13.97,-4.59,21.57,4.59),7.68)],
        'pump_house':[(box(-2.881,-4.34,2.881,4.22),5.64),
                      (box(-4.314,1.024,-.758,4.58),8.52),
                      (box(-3.965,-2.87,-2.872,1.184),3.04)],
        'arc':[(_curve(0,0,27.73,32.99,-1.021,1.021,64),10.2)],
        'dome':[(_disk(0,0,13.8,13.8,32),44.7)]}
    if name in (str(services.STATION),services.CAINIAO):
        p=blocks.B[services.STATION if name==str(services.STATION) else services.CAINIAO]
        refs[name]=[(translate(p,-p.centroid.x,-p.centroid.y),3.18)]
    if name not in refs:return 0
    tris=vertices.reshape(-1,3,3)
    # Buildkit reverses the vertex winding on disk for Godot.
    up=np.cross(tris[:,2]-tris[:,0],tris[:,1]-tris[:,0])[:,1]>1e-7
    gaps=0.
    for ref,low in refs[name]:
        seen=tris[up & (tris[:,:,1].min(axis=1)>=low)]
        coverage=unary_union(_shapes(seen))
        gaps+=ref.difference(coverage.buffer(2e-5)).area
    print('Special roof',name,'sections',len(refs[name]),'uncovered m²',round(gaps,6))
    assert gaps<.001,(name,gaps)
    return len(refs[name])


def load(baked):
    if baked:
        data=json.loads((OUT/'world.json').read_text())
        src=np.memmap(OUT/'geometry.bin',mode='r',dtype='<f4')
        for rec in data['nodes']:
            start=rec['offset']//4
            yield rec,src[start:start+rec['count']*3].reshape(-1,3).astype('d')
    else:
        blocks.build()
        landmarks.build()
        services.station()
        for rec in nodes:
            yield rec,np.asarray(rec['verts'],dtype='<f4')[:,:3].astype('d')


def check(baked=False):
    # Regression fixtures: notch, two separate courtyards, winding reversal.
    for shape in [Polygon([(0,0),(4,0),(4,6),(3,6),(3,.6),(1,.6),(1,6),(0,6)]),
                  Polygon([(0,0),(0,10),(10,10),(10,0)],
                          [[(1,1),(1,4),(4,4),(4,1)],[(6,6),(8,6),(8,8),(6,8)]])]:
        assert abs(sum(Polygon(t).area for t in roofs.faces(shape))-shape.area)<1e-6
    count=0;area=missing=excess=legacy=0.;hits=set();special=0;triangles=directed=0
    expected=set(blocks.B)-blocks.hero
    for rec,v in load(baked):
        id=rec['id']
        if not id.isdecimal() or int(id) not in expected:
            special+=check_special(id,v)
            continue
        i=int(id);hits.add(i)
        poly=blocks.B[i]
        p=translate(poly.simplify(.35),-poly.centroid.x,-poly.centroid.y)
        if i==174337608:
            p=translate(poly,-rec['pos'][0],-rec['pos'][2])
        if i==1226934978 and 'pavilions' in rec:
            # This mapped shelter extent contains separate open pavilions.
            # Validate each closed ring against its own plan, requiring all
            # three inside the original outline with no cross-passage slab.
            groups=[]
            for j,r in enumerate(rec['pavilions']):
                x,z=r['center'];e=r['side']*.5
                target=box(x-e,z-e,x+e,z+e)
                assert poly.covers(target)
                target=translate(target,-rec['pos'][0],-rec['pos'][2])
                section=rec if j==0 else rec['upper_tiers'][j*4-1]
                off=0 if not j else section['start']
                nv=rec['shell_count'] if not j else section['count']
                t=v[off:off+nv].reshape(-1,3,3)
                n=len(section['roof_triangles'])
                assert n==2 and np.allclose(t[:n,:,1],section['cap_y'],rtol=0,atol=.000051)
                assert np.all(np.cross(t[:n,2]-t[:n,0],t[:n,1]-t[:n,0])[:,1]>0)
                edges=Counter((tuple(f[k-1]),tuple(f[k])) for f in t for k in range(3))
                assert all(num==1 and edges[b,a]==1 for (a,b),num in edges.items())
                cover=unary_union(_shapes(t[:n]))
                assert cover.symmetric_difference(target).area<.002
                assert all(cover.disjoint(prev) for prev in groups)
                groups.append(cover)
                area+=target.area;directed+=len(edges);triangles+=n
            assert len(groups)==3 and len(rec['upper_tiers'])==11
            count+=1
            continue
        num=len(rec['roof_triangles'])
        q=v[:rec['shell_count']].reshape(-1,3,3)
        assert np.isfinite(v).all() and np.allclose(q[:num,:,1],rec['cap_y'])
        assert np.all(np.cross(q[:num,2]-q[:num,0],q[:num,1]-q[:num,0])[:,1]>0)
        projected=_shapes(q[:num])
        cover=unary_union(projected)
        assert abs(cover.area-sum(t.area for t in projected))<1.e-5
        # Check all directed edges, top, bottom, wall interiors, courtyard edges.
        e=Counter((tuple(t[k-1]),tuple(t[k])) for t in q for k in range(3))
        assert all(n==1 and e[b,a]==1 for (a,b),n in e.items()),id
        directed+=len(e)
        # Runtime uses 32-bit positions. Compare against the wall silhouette
        # represented in the same precision as well as its full precision GIS input.
        rounded=Polygon(np.asarray(p.exterior.coords,dtype='f4'),
                        [np.asarray(r.coords,dtype='f4') for r in p.interiors])
        assert rounded.symmetric_difference(cover).area<1.e-7,id
        absent=p.difference(cover).area
        spill=cover.difference(p).area
        assert max(absent,spill)<.002,(id,absent,spill)
        old=unary_union([f for f in triangulate(p) if f.intersection(p).area>=f.area*.98])
        loss=p.difference(old).area
        if loss>.001: print(id,rec['name'],'legacy gap m²',round(loss,3),'now',round(absent,6))
        count+=1;area+=p.area;missing+=absent;excess+=spill;legacy+=loss;triangles+=num
    assert hits==expected,expected-hits
    assert special==34,special
    print('envelopes',count,'special sections',special,'cap triangles',triangles,'directed edges',directed)
    print('m² total',round(area,3),'legacy gap',round(legacy,3),'gap',round(missing,6),'overshoot',round(excess,6))


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--baked',action='store_true')
    check(ap.parse_args().baked)
