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
FLOORS = dict(m=4, g=2, n=5, food=4, lib=2, d6e=6, d6w=6, d12=6, d13=13, d14=13,
              a=4,b=4,c=4,d=4,e=4,f=2,tanxue=5,h=6,yan=5,t=4,
              apt1=4,apt2=5,apt3=6,apt4=6,apt5=6,apt7=6,apt8=6,apt9=6,apt10=6,apt11=6)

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
    assert len(p['floors'])==FLOORS[key],key
    heights=[float(f[1]) for f in p['floors']]
    assert heights[p.get("entry_level",0)]==0 and all(b-a>2.6 for a,b in zip(heights,heights[1:]))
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
    tower=key in ('d13','d14')
    assert all(r['id'] in visited for r in rooms if r['level']==0 or ('repeat' not in p and not tower))
    if tower:
        assert len(p['lifts'])==(2 if key=='d13' else 3)
        for j in range(1,13):
            assert sum(r['level']==j and r['title']=='寝室' for r in rooms)>=7
            assert 'f%d.w0'%(j+1) in identifiers
    for lift in p.get('lifts',[]):
        assert all(row[0] in names for row in lift['groups'])
        for i in lift['levels']:
            assert {row[3] for row in lift['groups'] if row[1]=='landing' and row[2]==i}=={-1,1}
    if key not in ('d6e','d6w','d12','food','lib') and not tower:
        assert all(v['id']+'.screen' in tested for v in rooms if 'aisle' in v)
    if p.get('seats'):
        assert len(p['seats'])==len(heights) and all(0<len(seats) for seats in p['seats'])
    assert all(d['id'] in tested for d in p['doors'] if '.stall.' not in d['id']
               and (d['level']==0 or ('repeat' not in p and not tower)))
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
        assert len(rooms)=={'m':20,'g':6,'n':41}[key]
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
        assert not any(a['id']=='lifts' for a in p['items'])
        assert all(a['id']+'.light' in tested for a in p['areas'] if a['title']=='寝室' and a['level']==0)
    if key=='lib':
        assert [t[0] for t in p['floors']]==['2F','3F']
        assert [a['seats'] for a in p['areas'] if 'seats'in a]==[168]
    if key=='food':
        assert 'fx.tray' in names and len(p['titles'])==4
        assert len(p['escalators'])==4
        assert {t['level'] for t in p['escalators']}=={0,1}
        assert all(t['id'] in names and .3<t['step']<.5 for t in p['escalators'])
        assert all(g[0] in names for g in p['lifts'][0]['groups'])
        assert p['lifts'][0]['levels']==list(range(4))
        assert {int(v[1]) for v in p['routes'] if v[0]=='floor'}==set(range(4))
        for level,seats in enumerate(p['seats']):
            assert len(seats)>200 and all(abs(a[2]-heights[level])<.01 for a in seats)
            assert {'meal','return_tray'}<={it['kind'] for it in p['items'] if it['level']==level}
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

def studies(nodes,world,base):
    index=json.loads((DATA/'studies.json').read_text())
    entries=base['entries']
    assert {e['key'] for e in index['entries']}<={e['key'] for e in entries}
    for prop in ['key','entrance','region']:
        assert len({r[prop] for r in entries})==len(entries)
    assert all(e['host'] in nodes and e['entrance']=='door.'+e['key'] and
               e['region']=='interior.'+e['key'] for e in entries)
    seen=0
    with (DATA/'studies.bin').open('rb') as f:
        def unpack(v):
            off,n,total=map(int,v)
            f.seek(off)
            raw=zlib.decompress(f.read(n))
            assert len(raw)==total
            return raw
        for key,head in index['sites'].items():
            plan=json.loads(unpack(head['chunk']))
            heights=[l[1] for l in plan['floors']]
            assert heights[plan['entry_level']]==0
            assert all(b>a for a,b in zip(heights,heights[1:]))
            active={h[1] for h in plan['routes'] if h[0]=='floor'}
            for lift in plan['lifts']:
                active.update(lift['levels'])
                assert len({k for k in lift['levels']})>1
                assert {int(b['lift'][2]) for b in plan['studies'] if 'lift'in b and
                        b['lift'][:2]==[lift['id'],'landing']}==set(lift['levels'])
            assert active==set(range(len(heights))),(key,active)
            assert all(str(t) in index['textures'] for t in plan['textures'])
            ids=[v['id']for v in plan['doors']+plan['items']]
            assert len(set(ids))==len(ids)
            tested={v[1] for v in plan['routes'] if v[0] in ('door','use','locked')}
            assert all(v['id'] in tested for v in plan['panels'])
            for b in plan['studies']:
                n,c,*packet=b['buf']
                raw=unpack(packet)
                assert len(raw)==n*56+c*4 and np.isfinite(np.frombuffer(raw,'<f4',n*14)).all()
                assert np.frombuffer(raw,'<u4',c,offset=n*56).max()<n
                for copies in b['groups'].values():assert np.isfinite(copies).all()
            assert len(unpack(plan['surface']))%36==0
            if key=='n':
                assert len(heights)==5 and plan['entry_level']==1
                assert {'N114','N116','N335','N337'}<={r['room']for r in plan['panels']}
                assert any('N229' in r['title']for r in plan['areas'])
                host=nodes['174337608']
                if 'entrance_xyz' in host:
                    x,y,z=host['entrance_xyz']
                    shell=Polygon([(z-v,x-u)for u,v in world['map']['buildings'][18]])
                    floor=unary_union([Polygon(row[1]) for row in plan['plan'] if row[0]==1 and len(row)==2])
                    assert floor.difference(shell.buffer(.002).union(box(-1.42,-.71,1.42,0))).area<.002
            seen+=len(heights)
    print('Adapted sites',len(index['sites']),'unique layout levels',seen,'entrances',len(entries))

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
    assert len(data['entries'])==33
    assert len({e['host']for e in data['entries']})==32
    for prop in ['key','entrance','region']:assert len({e[prop]for e in data['entries']})==33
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
        if e['key'] not in {'m','g','n','lib','food','d6e','d6w','d12','d13a','d13b','d14a','d14b','d14c'}:
            # The shared room modules are not surveyed envelopes. Validate
            # their outdoor anchors and all actual floor transitions instead.
            assert e['host'] in nodes and e['code']=='B%02d'%(world['map']['ids'].index(e['host'])+1)
            assert set(range(len(p['floors'])))=={v[1] for v in p['routes'] if v[0]=='floor'}
            assert p['entry_level'] in (0,1)
            continue
        if e['key']=='n' and nodes[e['host']].get('entrance_xyz'):
            assert len(nodes[e['host']]['courts'])==2
            assert {'N114','N116','N229','N335','N337'}<={q['id']for q in p['areas']}
            assert abs(nodes[e['host']]['entrance_xyz'][1]-e['local'][1]-nodes[e['host']]['pos'][1])<.001
            continue
        sites[e['key']]=_surface(world,e,p,nodes[e['host']])
    if (DATA/'studies.json').exists():studies(nodes,world,data)
    print('All layout records, packet sizes, route ids and tower anchors verified')
    print('First-floor area beyond the map envelope & entrance allowance, m²',sites)

if __name__=='__main__':audit()
