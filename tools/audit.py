"""Verify baked coordinates. No geoposition inference from screen-space alone."""
from blocks import *
import collections,zlib,streets
from shapely.strtree import STRtree
from shapely import points
data=json.loads((OUT/'world.json').read_text())
mp=data['map']
idx=STRtree(list(B.values()))
nodes0={q['id']:q for q in data['nodes']}
hits=[]
for width,coords in mp['roads']:
    if width<6:continue
    ln=LineString(coords)
    for j in idx.query(ln):
        key=list(B)[j]
        length=B[key].intersection(ln).length
        if key!=174335548 and length>.25:hits.append((key,names[key],width,round(length,1),pr(coords[0])))
print('Centreline crossings excluding gate:',hits)
for k,values in data['instances'].items():
    a=np.array(values)
    crossings=idx.query(points(a[:,0],a[:,2]),predicate='within')
    assert not crossings.size,(k,crossings)
market=nodes0['market']
file=np.memmap(OUT/'geometry.bin',dtype='<f4',mode='r')
start=market['offset']//4
verts=file[start:start+market['count']*3].reshape(-1,3)+np.array(market['pos'])
dist=np.array([x-streets.at(streets.WALK,z) for x,_,z in verts])
road_d=np.array([x-streets.at(streets.DRIVE,z) for x,_,z in verts])
print('Event projection wrt walkway center:',dist.min(),dist.max(),'road edge gap:',road_d.min()-streets.MOTOR/2)
assert abs(dist).max()<streets.PROMENADE/2 and road_d.min()>streets.MOTOR/2
print('Buildings per detail class',collections.Counter(mp['survey']))
print('Layers',collections.Counter(o['kind'] for o in data['nodes']))
assert len(nodes0)==len(data['nodes'])
assert all(v in nodes0 for v in mp['ids'])
assert np.isfinite(file).all()
assert not hits

from addresses import DINING,DORM9,STATION,CAINIAO
def sign_pos(id,label):
    o=nodes0[str(id)]
    b=next(a for a in o['signs'] if a[0].replace(' ','')==label)
    return np.array([o['pos'][0]+b[1],o['pos'][2]+b[3]]),np.array([-sin(b[-1]),cos(b[-1])])
a0,d0=sign_pos(DINING,'学子餐厅')
a1,d1=sign_pos(DORM9,'九公寓')
axis=(a1-a0)/np.linalg.norm(a1-a0)
lateral=abs((a1-a0)@np.array([d0[1],-d0[0]]))
assert d0@axis>.99999 and d1@axis<-.99999 and lateral<.01
assert LineString([a0,a1]).crosses(roads[110496025])
print('Facing check, two doorway sign centres across Xuezi Rd, lateral error in model (m):',lateral)
assert len(nodes0[str(STATION)]['tenants'])==4 and len(nodes0[CAINIAO]['signs'])>=1
for id in [STATION, CAINIAO]:
    assert nodes0[str(id)]['levels']==1
    assert B[id].distance(roads[116521891])>4
print('Service yard: 2 low sheds / 5 addresses. Gap (estimate):', B[STATION].distance(B[CAINIAO]))
print('Perimeter modelled (m):',sum(LineString(row).length for row in mp['perimeter']))
print('Campus gates:',[g[0] for g in mp['gates']])
mask=np.frombuffer(zlib.decompress((OUT/'land.bin').read_bytes()),dtype='uint8').reshape(6400,4800)
def cover(x,z):return mask[int((z+1100)*4),int((x+800)*4)]
assert cover(-261,95)==cover(-261,221)==8 and cover(-261,161)==7
assert cover(-249,228)==cover(-273,228)==7
print('Both D zones red, paired green sectors and centre turf verified.')
