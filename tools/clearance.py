"""Street versus the actual ground-floor meshes, not just the original
GIS footprints. Detect awnings, stairs, end walls, collisions and lift shafts.
Report model conflicts, never convert a successful check to a surveying claim.
"""
from pathlib import Path
from shapely.geometry import Polygon,LineString,Point,box
from shapely.affinity import rotate
from shapely.ops import unary_union
from shapely import STRtree, contains_xy,prepare
import numpy as np, json, sys
from buildkit import ground,fine,OUT,ROOT

def terrain(a):
    x=np.clip(a[...,0]+800,0.,1199.999)
    z=np.clip(a[...,2]+1100,0.,1599.999)
    i=x.astype(int);j=z.astype(int)
    s=x-i;t=z-j
    p=fine[j,i+1];q=fine[j+1,i]
    return np.where(s+t<=1,(1.-s-t)*fine[j,i]+s*p+t*q,(s+t-1.)*fine[j+1,i+1]+(1.-s)*q+(1.-t)*p)
def region(b,o):
    x,y,z,width,h,depth,angle=b
    x+=o[0];z+=o[2];y+=o[1]
    p=rotate(box(x-width/2,z-depth/2,x+width/2,z+depth/2),angle,use_radians=True)
    return p,y-h/2,y+h/2
def check(save=False):
    world=json.loads((OUT/'world.json').read_text())
    mapdata=world['map']
    data={o['id']:o for o in world['nodes']}
    file=np.memmap(OUT/'geometry.bin','<f4','r')
    streets=[(float(w),LineString(path)) for w,path in mapdata['roads'] if w>=6 and len(path)>1]
    strips=[path.buffer(w*.5,quad_segs=18)for w,path in streets]
    other=STRtree(strips)
    tar=unary_union(strips)
    prepare(tar)
    rows={}
    for no,(uid,p) in enumerate(zip(mapdata['ids'],mapdata['buildings']),1):
        tag='B%02d'%no
        o=data[uid]
        shell=Polygon(p)
        margins=[shell.distance(g)-w*.5 for w,g in streets]
        if uid=='gate':continue
        assert min(margins)>-.005,(tag,min(margins))
        # Always examine attached decoration in addition to the structural
        # level and all boxes, even if the outline clears by several metres.
        row=rows[tag]=dict(id=uid,name=o['name'],outline=round(min(margins),3),
            solids=len(o.get('solids',[])),crossings=[],mesh_hits=[],triangle_count=0)
        for index,b in enumerate(o.get('solids',[])):
            p0,base,top=region(b,o['pos'])
            for j in other.query(p0,predicate='intersects'):
                poly=p0.intersection(strips[j])
                if poly.area<.0001:continue
                y=ground(*poly.representative_point().coords[0])
                if not (base<y+2.102 and top>y+.148):continue
                row['crossings'].append((index,int(j),round(poly.area,4),*map(lambda n:round(n,2),poly.centroid.coords[0])))
        for rec in [o]+[node for node in world['nodes'] if node.get('parent_id')==uid]:
            n=rec['offset']//4
            xyz=file[n:n+3*rec['count']].reshape(-1,3)+np.array(rec['pos'])
            assert np.isfinite(xyz).all()
            row['triangle_count']+=len(xyz)//3
            a,b=xyz.min(axis=0),xyz.max(axis=0)
            ids=other.query(box(a[0],a[2],b[0],b[2]),predicate='intersects')
            if not len(ids):continue
            # Check the triangles against a narrow internal tolerance.
            heights=(xyz[:,1]-terrain(xyz)).reshape(-1,3)
            tri=xyz.reshape(-1,3,3)
            mid=((heights.min(axis=1)<2.102)&(heights.max(axis=1)>.148))
            tri=tri[mid]
            if not len(tri):continue
            for j in ids:
                footprint=strips[j].buffer(-.017)
                # All y-extents are compared to the local heightfield before
                # rejection, then sample any actual overlap at the vertices,
                # edge intersections and the area centre.
                a,b,c,d=footprint.bounds
                mask=(tri[:,:,0].max(1)>=a)&(tri[:,:,0].min(1)<=c)&(tri[:,:,2].max(1)>=b)&(tri[:,:,2].min(1)<=d)
                candidates=tri[mask]
                if not len(candidates):continue
                import shapely
                faces=shapely.polygons(candidates[:,:,[0,2]])
                shapes=shapely.convex_hull(faces)
                hits=np.flatnonzero(shapely.intersects(shapes,footprint))
                if not len(hits):continue
                inside=[]
                for f in hits:
                    face=candidates[f]
                    region0=shapes[f].intersection(footprint)
                    if region0.is_empty:continue
                    for pt in [region0.centroid,*[Point(v)for v in shapely.get_coordinates(region0)]]:
                        x,z=pt.coords[0]
                        # Recover possible Y range at that X,Z. Vertical
                        # walls project to a segment or a single point.
                        A=(face[1:,[0,2]]-face[0,[0,2]]).T
                        if abs(np.linalg.det(A))>1.e-8:
                            uv=np.linalg.solve(A,[x-face[0,0],z-face[0,2]])
                            lo=hi=face[0,1]+np.sum(uv*(face[1:,1]-face[0,1]))
                        else:
                            yy=[]
                            for ix in range(3):
                                p0=face[ix];v=face[ix-1]-p0
                                along=v[[0,2]]
                                arc=(along**2).sum()
                                if arc<1e-11:continue
                                t=np.sum((np.array([x,z])-p0[[0,2]])*along)/arc
                                if -.0001<t<1.0001:yy.append(p0[1]+t*v[1])
                            lo=min(yy) if yy else face[:,1].min()
                            hi=max(yy) if yy else face[:,1].max()
                        level=ground(x,z)
                        if lo<level+2.102 and hi>level+.148:
                            inside.append([x,z]);break
                if inside:
                    row['mesh_hits'].append(dict(node=rec['id'],strip=int(j),count=len(inside),
                         start=np.min(inside,axis=0).round(2).tolist(),end=np.max(inside,axis=0).round(2).tolist()))
        if row['crossings'] or row['mesh_hits']:
            print(tag,row['name'],'boxes',row['crossings'][:3],row['mesh_hits'][:3])
    print('Street study:',len(streets),'strips /',len(rows),'sites /',sum(v['solids']for v in rows.values()),'boxes /',sum(v['triangle_count']for v in rows.values()),'triangles')
    if save:
        file=ROOT/'docs/v6/clearance.json'
        file.write_text(json.dumps(rows,ensure_ascii=False,indent=1)+'\n')
    return rows
if __name__=='__main__':
    r=check('--save' in sys.argv)
    if any(t['crossings'] or t['mesh_hits']for t in r.values()):sys.exit(1)

