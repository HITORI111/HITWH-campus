"""Validate the baked indoor files, including all shared tower instances.
Run as python -B tools/interiors/audit.py. No source photographs required.
"""
import json
import math
import zlib
from pathlib import Path
from shapely.geometry import Polygon, box
from shapely.ops import unary_union
import numpy as np

DATA = Path(__file__).resolve().parents[2] / 'game/data'
FLOORS = dict(m=4, g=2, n=3, food=1, lib=2, d6e=6, d6w=6, d12=6, d13=1, d14=1)

def _surface(world,entry,layout,node):
    x,_,z=np.add(entry['local'],node['pos'])
    a=entry['yaw']
    c,s=math.cos(a),math.sin(a)
    ix=world['map']['ids'].index(entry['host'])
    assert entry['code']=='B%02d'%(ix+1)
    outer=Polygon([((u-x)*c-(v-z)*s,-(u-x)*s-(v-z)*c) for u,v in world['map']['buildings'][ix]])
    footprint=unary_union([Polygon(r[1]) for r in layout['plan'] if r[0]==0 and len(r)==2])
    # The outdoor base omits the glass returns in the N underpass and
    # the door piers at other entries. Compare rooms excluding that bay.
    key=entry['key']
    if key=='n':
        assert node['glazed_return']['opening']>5.
        outer=outer.union(box(-2.35,0.,5.11,4.91))
    elif key=='m':
        outer=outer.union(box(-4.56,0.,4.56,4.87))
    elif key=='g':
        outer=outer.union(box(-8.,0.,8.,1.55))
    elif key.startswith('d6'):
        outer=outer.buffer(.318)
    else:
        outer=outer.union(box(-13.,-.023,14.,1.946))
    spill=footprint.difference(outer).area
    assert spill<.01,(key,'beyond host and entry',spill)
    return round(spill,4)

def _plan(key,p):
    assert len(p['floors'])==FLOORS[key]
    heights=[float(f[1]) for f in p['floors']]
    assert heights[0]==0 and all(b-a>2.6 for a,b in zip(heights,heights[1:]))
    assert len(p['faces'])%3==0 and p['plan'] and p['routes']
    assert np.isfinite(np.array(p['walls'])).all()
    assert np.asarray(p['walls'])[:,3:6].min()>0
    assert np.asarray(p['support'])[:,3:5].min()>0
    identifiers={item['id'] for item in p['doors']+p['items']}
    assert len(identifiers)==len(p['doors'])+len(p['items'])
    names={item['name']for item in p['parts']}
    for item in p['doors']:
        assert item['mesh']+'.r' in names
        assert item['width']>=.90 and item['height']>=2.
        assert item['level']<len(heights)
    assert all(p['frame']+side in names for side in ('.l','.r'))
    sections={s['id'] for s in p['areas']}
    assert len(sections)==len(p['areas'])
    visited=set()
    tested=set()
    for op in p['routes']:
        if op[0]=='zone':
            assert op[1] in sections
            visited.add(op[1])
        elif op[0] in ('use','door','locked'):
            assert op[1] in identifiers
            tested.add(op[1])
    rooms=[o for o in p['areas']if o['kind']=='room' and o['title']!='上层暂未开放']
    # A repeated room needs the same relative geometry and unique state on
    # every floor. Walk every base room, all flights, and a top-floor room.
    assert all(r['id'] in visited for r in rooms if r['level']==0 or 'repeat' not in p)
    assert all(d['id'] in tested for d in p['doors'] if '.stall.' not in d['id']
               and (d['level']==0 or 'repeat' not in p))
    if 'repeat' in p:
        assert set(range(len(heights))) == {op[1] for op in p['routes'] if op[0]=='floor'} | {0}
        assert any(r['level']==len(heights)-1 and r['id'] in visited for r in rooms)
        for kind in ('items','doors','areas'):
            by_id={a['id']:a for a in p[kind]}
            originals=[a for a in p[kind] if not a['level']]
            assert len(by_id)==len(originals)*len(heights)
            for level,y in enumerate(heights[1:],1):
                for original in originals:
                    copy=by_id[f"f{level+1}."+original['id']]
                    assert copy['level']==level
                    if kind=='areas':assert copy['poly']==original['poly']
                    else:assert np.allclose(np.subtract(copy['p'],original['p']),[0,0,y],atol=1e-5)
    if key in {'m','g','n'}:
        assert len(rooms)=={'m':20,'g':6,'n':4}[key]
        assert all(a['id']+'.screen' in tested for a in rooms)
    if key.startswith('d6'):
        seats=next(part['sections'] for part in p['parts'] if part['name']=='six.stool')
        desks=next(part['sections'] for part in p['parts'] if part['name']=='six.worktop')
        for room in (a for a in p['areas'] if a['title']=='寝室' and a['level']==0):
            group='class.'+room['id']
            assert len(seats[group])==room['stools']==room['occupants']==6
            assert len(desks[group])==1 and room['upper']==4 and room['lower']==2
        assert sum(a['title']=='洗漱间' for a in p['areas'] if a['level']==0)==(2 if key=='d6w' else 1)
        assert sum(a['kind']=='study' for a in p['areas'] if a['level']==0)==1
    if key.startswith('d'):
        assert any(a['id']=='lifts' for a in p['items'])==(key in ('d13','d14'))
        assert all(a['id']+'.light' in tested for a in p['areas'] if a['title']=='寝室' and a['level']==0)
    if key=='lib':
        assert [t[0] for t in p['floors']]==['2F','3F']
        assert [a['seats'] for a in p['areas'] if 'seats'in a]==[168]
    if key=='food':
        assert all('fx.'+item['id'] in names for item in p['items'] if item['kind']=='dine')
    return len(rooms)

def apertures(k,p,solid):
    # Physics alone cannot detect a decorative panel across an otherwise
    # open door. Probe the opaque triangles themselves in door coordinates.
    floor=np.concatenate(solid,axis=0).astype('d')
    lo,hi=floor.min(axis=1),floor.max(axis=1)
    failed=[]
    for spec in [r for r in p['doors'] if not p.get('repeat') or r['level']==0]+[{'id':'exit','width':p['entry'][0],'angle':0.,'p':[0,0,0]}]:
        x,d,h=spec['p']
        origin=np.asarray([x,h+1.23,-d])
        nearby=np.all((lo<origin+.831)&(hi>origin-.831),axis=1)
        a=spec['angle'];c=math.cos(a);s=math.sin(a)
        tris=(floor[nearby]-origin)@np.array([[c,0,s],[0,1,0],[-s,0,c]])
        if not len(tris):continue
        v=tris[:,0];b=tris[:,1]-v;r=tris[:,2]-v
        det=b[:,0]*r[:,1]-b[:,1]*r[:,0]
        det[np.abs(det)<1.e-10]=np.nan
        blocked=0
        for y in (-.672,-.215,.433):
            for u in (-.279,.0,.279):
                dx=u*spec['width']-v[:,0];dy=y-v[:,1]
                l=(dx*r[:,1]-dy*r[:,0])/det
                t=(b[:,0]*dy-b[:,1]*dx)/det
                z=v[:,2]+l*b[:,2]+t*r[:,2]
                blocked+=int(np.any((l>=0)&(t>=0)&(t+l<=1.00001)&(np.abs(z)<.422)))
        if blocked:failed.append((spec['id'],blocked))
    assert not failed,(k,'opaque obstruction across open door',failed)

def audit():
    world=json.loads((DATA/'world.json').read_text())
    data=json.loads((DATA/'interiors.json').read_text())
    raw=(DATA/'interiors.bin').read_bytes()
    cursor=0
    def read(packet):
        nonlocal cursor
        start,length,amount=packet
        assert start==cursor
        cursor+=length
        v=zlib.decompress(raw[start:cursor])
        assert len(v)==amount
        return v
    assert data['version']==1 and set(data['layouts'])==set(FLOORS)
    assert len(data['entries'])==13
    assert len({e['host']for e in data['entries']})==12
    for prop in ['key','entrance','region']:assert len({e[prop]for e in data['entries']})==13
    for k,p in data['layouts'].items():
        _plan(k,p)
        static=[]
        for part in p['parts']:
            n,*packet=part['buffer']
            v=read(packet)
            assert n>0 and n%3==0 and n*40==len(v)
            assert np.isfinite(np.frombuffer(v,'<f4')).all()
            # Check the canonical meshes at level zero. Other floors reuse
            # these same surfaces and doorways with the shifts checked above.
            static_mesh=not part['sections'] or (p.get('repeat') and part['name'].startswith(('structure','class.','flight.')))
            if not part['glass'] and static_mesh and not part['name'].startswith(('leaf.','fx.')):
                static.append(np.frombuffer(v,'<f4',count=n*3).reshape(-1,3,3))
            for rows in part['sections'].values():
                assert np.asarray(rows).shape[1]==4
                assert np.isfinite(np.asarray(rows)).all()
        apertures(k,p,static)
        assert len(read(p['occlusion']))==512*512*p.get('lit_floors',len(p['floors']))*3
    sets=data['windows']
    templates={part['name'] for part in sets['parts']}
    assert len(templates)==6
    for part in sets['parts']:
        n,*packet=part['buffer']
        buf=read(packet)
        assert len(buf)==n*40 and np.isfinite(np.frombuffer(buf,'<f4')).all()
        assert np.frombuffer(buf,'<f4',count=n*3).reshape(-1,3)[:,2].max()<=0
    total=0
    for host,groups in sets['sites'].items():
        used=set()
        assert set(groups)<=templates
        for placements in groups.values():
            for x,y,z,r,w,h,seed in placements:
                assert (x,y,z) not in used and y>3.75 and w>0 and h>0 and 0<=seed<=1
                used.add((x,y,z))
        total+=len(used)
    assert total>0 and set(sets['sites'])<={n['id'] for n in world['nodes']}
    print('Exterior-only dormitory sets:',len(sets['sites']),total,'panes')
    assert len(raw)==cursor
    nodes={r['id']:r for r in world['nodes']}
    sites={}
    for e in data['entries']:
        p=data['layouts'][e['layout']]
        sites[e['key']]=_surface(world,e,p,nodes[e['host']])
    print('All layout records, packet sizes, route ids and tower anchors verified')
    print('First-floor area beyond the map envelope & entrance allowance, m²',sites)

if __name__=='__main__':audit()
