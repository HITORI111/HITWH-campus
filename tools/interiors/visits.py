"""Additional portals for the optional, locally converted teaching rooms.
The stable host identifiers come from the baked campus, not the names of
the supplied scenes. A visit remains in its own coordinate frame.
"""
from math import atan2, sin, cos, hypot, pi
import json,zlib
import numpy as np
from shapely.geometry import Polygon
from shapely.geometry.polygon import orient

HALLS={'a':174337032,'b':174337191,'c':252143266,'d':287735548,'e':252143256,
       'f':252143267,'tanxue':287735950,'h':'main','yan':174335473,'t':17344858}
DORMS={1:155225091,2:174336463,3:174336460,4:174336461,5:155225090,
       7:636443696,8:425467441,9:425467442,10:424022301,11:425467438}

def entrances(world,out,available):
    objects={r['id']:r for r in world['nodes']}
    terrain=np.frombuffer(zlib.decompress((out/'detail.bin').read_bytes()),'<f4').reshape(1601,1201)
    def floor(x,z):
        a,b=x+800,z+1100
        i,j=int(a),int(b)
        u,v=a-i,b-j
        p,q=terrain[j:j+2,i:i+2]
        return p[0]*(1-u-v)+p[1]*u+q[0]*v if u+v<=1 else q[1]*(u+v-1)+q[0]*(1-u)+p[1]*(1-v)
    result=[]
    for key,host in [*HALLS.items(),*(('apt'+str(i),v)for i,v in DORMS.items())]:
        if key not in available:continue
        host=str(host);r=objects[host]
        index=world['map']['ids'].index(host)
        if 'entrances' in r:
            e=r['entrances'][0]
            u,v=e['normal'];x,z=e['pos']
            level=min((d for d in r['walk_surfaces'] if not d.get('slope')),
                key=lambda d:hypot(x-d['center'][0],z-d['center'][1]))['y']
            extra=1.442 if key.startswith('apt') else 1.177
            x+=extra*u;z+=extra*v
        elif key=='h':
            x,z,u,v,level=9.,22.577,0.,1.,10.24
        elif key=='yan':
            x,z=r['entry_zones'][0]['pos'];u,v=-1.,.0
            x-=1.116;level=floor(x,z)
        elif key=='t':
            x,z,reach,rise=r['south_approach']
            v=cos(.0218);u=-sin(.0218)
            x-=u*(reach-1.186);z-=v*(reach-1.186);level=r['pos'][1]+rise
        else:
            ring=orient(Polygon(world['map']['buildings'][index]),1.)
            p,q=ring.exterior.coords[:2]
            dx,dz=q[0]-p[0],q[1]-p[1];l=hypot(dx,dz)
            u,v=dz/l,-dx/l
            along=.306+1.5*(l-.618)/4 if key=='f' else 14.08
            dist=.518 if key=='f' else .768
            x,z=p[0]+dx*along/l+u*dist,p[1]+dz*along/l+v*dist
            level=floor(x,z)
        title={'t':'探海楼 · T 楼','yan':'研学楼 · 科研展厅'}.get(key,available[key]['name'])
        if key=='d':title='D 楼 · 旧课堂场景'
        result.append(dict(key=key,host=host,layout=key,code='B%02d'%(index+1),
            local=[float(x-r['pos'][0]),float(level-r['pos'][1]),float(z-r['pos'][2])],
            yaw=atan2(u,v),extent=2.408,title=title,entrance='door.'+key,region='interior.'+key))
    return result
