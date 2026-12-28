"""Lossless runtime layout for campus geometry. The editable streams stay in
the source project for Blender, inspections and rebuilding. Render buffers
retain source triangle order and exact float32 positions on every shared edge.
"""
from pathlib import Path
import numpy as np
import json,zlib,struct

DATA=Path(__file__).resolve().parents[1]/'game/data'
OMIT={'tree','blossom','pine','willow','bush','goldleaf'}
def source(path,rec):
    c=rec['count'];a=rec['offset']//4
    stream=path[a:a+12*c]
    return np.column_stack([stream[c*i:c*j].reshape(c,j-i)for i,j in ((0,3),(3,6),(6,10),(10,12))])

def store(file,raw):
    zipbytes=zlib.compress(raw,1)
    start=file.tell();file.write(zipbytes)
    return {'at':start,'size':len(zipbytes),'unpacked':len(raw)}

def contacts(rec,mesh):
    start=rec.get('decor_end',rec.get('shell_count',0))
    stop=rec.get('contact_end',len(mesh))
    tri=mesh[start:stop,:3].reshape(-1,3,3)
    active=tri[:,:,1].max(axis=1)>=.25
    # Remove only the ornamental sawtooth on a ramp with a registered
    # walking support. Frames, door recesses and balusters remain solid.
    for a,b in rec.get('tread_faces',[]):
        assert rec.get('walk_surfaces') and 0<=a<b<=len(mesh) and a%3==b%3==0
        lo=max(a,start);hi=min(b,stop)
        if hi>lo:active[(lo-start)//3:(hi-start)//3]=False
    return tri[active]

def chunk(file,rec,mesh):
    # Deduplicate only complete attributes. Two vertices at the same position
    # on opposite sides of a glazing reveal can carry different normals.
    raw=mesh.view('V48').reshape(-1)
    _,take,indices=np.unique(raw,return_index=True,return_inverse=True)
    indices=indices.astype('<i4').reshape(-1)
    assert np.array_equal(raw[take][indices],raw)
    rows=mesh[take]
    n=len(rows)
    use_uv=np.any(rows[:,10:]!=0)
    buf=bytearray()
    for a,b in ((0,3),(3,6),(6,10),(10,12)):
        if a==10 and not use_uv:continue
        buf.extend(rows[:,a:b].tobytes())
    buf.extend(indices.tobytes())
    count=0
    if rec['kind']=='building':
        # Keep upper return panels, crowns and roofs. Avoid generating a
        # persistent triangle mesh for mesh.get_faces() on every startup.
        contact=contacts(rec,mesh)
        count=len(contact)*3
        buf.extend(contact.tobytes())
    return dict(store(file,buf),n=n,count=len(indices),uv=int(use_uv),contact=count)

def terrain(file,directory):
    # Partition only on 10 m grid lines. Triangles are gathered by tile ID,
    # never resampled: neighbouring patches have bit-identical border points.
    with (directory/'terrain.bin').open('rb') as f:
        nv,ni=struct.unpack('<II',f.read(8))
        pos=np.fromfile(f,'<f4',nv*3).reshape(nv,3)
        normals=np.fromfile(f,'<f4',nv*3).reshape(nv,3)
        triangles=np.fromfile(f,'<i4',ni).reshape(-1,3)
    xmin=pos[:,0][triangles].min(axis=1);zmin=pos[:,2][triangles].min(axis=1)
    # Smaller batches in the centre, much larger ones outside the campus.
    core=(xmin>=-800)&(xmin<400)&(zmin>=-1100)&(zmin<500)
    key=np.where(core,(xmin+800)//200+6*((zmin+1100)//200),
                 100+(xmin+1550)//580+5*((zmin+1850)//630)).astype(int)
    permutation=np.argsort(key,kind='stable')
    spans=np.split(permutation,np.flatnonzero(np.diff(key[permutation]))+1)
    parts=[]
    for seg in spans:
        rows=triangles[seg]
        vertices,idx=np.unique(rows.ravel(),return_inverse=True)
        idx=idx.astype('<i4').ravel()
        assert np.array_equal(vertices[idx],rows.ravel())
        buf=pos[vertices].tobytes()+normals[vertices].tobytes()+idx.tobytes()
        parts.append(dict(store(file,buf),key=int(key[seg[0]]),n=len(vertices),count=len(idx)))
    assert sum(k['count'] for k in parts)==ni
    return parts

def write(directory=DATA):
    d=json.loads((directory/'world.json').read_text())
    stream=np.memmap(directory/'geometry.bin','<f4','r')
    draws={}
    destination=directory/'render.bin'
    with destination.with_suffix('.tmp').open('wb') as file:
        ground=terrain(file,directory)
        for rec in d['nodes']:
            i=rec['id']
            if rec['kind']=='prototype' and i.removesuffix('_far') in OMIT:continue
            draws[i]=chunk(file,rec,source(stream,rec))
    destination.with_suffix('.tmp').replace(destination)
    info=dict(schema=1,draws=draws,ground=ground)
    (directory/'render.json').write_text(json.dumps(info,separators=(',',':')))
    before=sum(c['count']for c in draws.values())
    after=sum(c['n']for c in draws.values())
    coll=sum(c['contact']for c in draws.values())
    print('Scene packets',len(draws),'draws',len(ground),'land tiles',before,'vertex references',after,'unique vertices,',coll//3,'extra collision triangles',destination.stat().st_size,'runtime bytes')

def unpack(data,b):
    """Recreate the original triangle stream, including its pane UVs."""
    n=b['n'];c=b['count'];m=10+2*b['uv']
    fields=[np.frombuffer(data,'<f4',n*(j-i),offset=n*i*4).reshape(n,j-i)
             for i,j in ((0,3),(3,6),(6,10),(10,12))if i<m]
    if not b['uv']:fields.append(np.zeros((n,2),'<f4'))
    indices=np.frombuffer(data,'<i4',c,offset=n*m*4)
    return np.column_stack(fields)[indices]

def check(directory=DATA):
    info=json.loads((directory/'render.json').read_text())
    d=json.loads((directory/'world.json').read_text())
    records={q['id']:q for q in d['nodes']}
    stream=np.memmap(directory/'geometry.bin','<f4','r')
    with (directory/'render.bin').open('rb') as f:
        def read(block):
            raw=zlib.decompress(f.read(block['size']))
            assert len(raw)==block['unpacked']
            return raw
        end=0
        for b in info['ground']:
            assert f.tell()==b['at']
            data=read(b)
            assert len(data)==b['n']*24+b['count']*4
            assert np.frombuffer(data,'<i4',offset=b['n']*24).max()<b['n']
        for k,b in info['draws'].items():
            rec=records[k]
            assert f.tell()==b['at'] and b['count']==rec['count']
            data=read(b)
            n=b['n'];c=b['count'];m=10+2*b['uv']
            source_rows=source(stream,rec)
            assert np.array_equal(unpack(data,b),source_rows),k
            assert len(data)==4*(n*m+c+3*b['contact'])
            if rec['kind']=='building':
                expected=contacts(rec,source_rows)
                assert data[4*(n*m+c):]==expected.tobytes()
            end+=c
        assert f.read(1)==b''
    print('Runtime meshes match',end//3,'triangles with all normals, UVs, colours and collision surfaces.')
if __name__=='__main__':
    import sys
    if '--check' not in sys.argv:write()
    check()
