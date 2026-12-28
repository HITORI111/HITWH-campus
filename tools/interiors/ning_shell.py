"""Extract only the supplied architecture used by the B19 exterior.
Coordinates are relative to the second-floor east entrance, in Godot axes.
"""
import numpy as np
from math import cos,sin

def prepare(src,site,out):
    records=[];glass=[]
    plans={}
    for j,l in enumerate(site['levels']):
        for k,ring in enumerate(l['shape'][0]):
            plans[f'floor{j}_{k}']=np.asarray(ring,'<f8')
    for i,m in enumerate(src.meshes):
        extra=m.get('extras',{})
        outside=m['name']=='实景 / 宁学楼 · N 楼'
        if not outside and extra.get('site')!='n':continue
        if extra.get('lift',['',''])[1] not in ('','landing'):continue
        if extra.get('door') and not extra.get('portal'):continue
        # Desks, books, fans, and other high-count props only load indoors.
        window='黑钢侧窗' in m['name']
        if m['name'].startswith('陈设') and not window and '庭院' not in m['name'] and '等候长凳' not in m['name']:continue
        planting='庭院' in m['name'] and '陈设' in m['name']
        for n in src.nodes[i]:
            off=src.transform(site,n)
            a=off[3]+site['angle']
            # Convert local (u,h,-d) to (-d,h,-u) in the east-facing map.
            rot=np.array([[cos(a),0,-sin(a)],[0,1,0],[sin(a),0,cos(a)]])
            center=np.array([off[2],off[1],-off[0]])
            for p in m['primitives']:
                kind=src.materials[p['material']]['name']
                if kind in ['shadow','leafshadow','calc','acoustic','sign_宁学楼'] or kind.startswith('campusType'):continue
                if outside and kind=='granite':continue
                attr=p['attributes'];pos=src.read(attr['POSITION'])
                points=np.einsum('ij,jk->ik',pos*off[4:],rot)+center
                idx=src.read(p['indices']).reshape(-1,3)[:,::-1]
                t=points[idx]
                v=t.mean(1)
                if kind=='smoke' and np.any(v[:,0]>-.08):
                    front=(v[:,0]>-.08)&(abs(v[:,2])<11.2)
                    glass.extend(t[front])
                    idx=idx[~front];v=v[~front]
                if planting:
                    if kind!='matte' and kind!='lawn':continue
                    # Keep the silhouette on the two courts in aerial views.
                    # Small twigs and furniture stay in the walkable layer.
                    size=np.ptp(points[idx],axis=1).max(1)
                    idx=idx[size>.345]
                elif window and kind not in ('clear','daylight'):
                    # At outdoor LOD the whole sash is represented by its
                    # glass and a few wide rails, not hundreds of catches.
                    size=np.ptp(points[idx],axis=1).max(1)
                    keep=(size>.59)&(np.ptp(points[idx],axis=1).sum(1)-size>.042)
                    idx=idx[keep]
                elif not outside and extra.get('level',-1)>=0:
                    # Retain tall members, front hall, reveals, and glazing.
                    span=np.ptp(points[idx],axis=1)
                    keep=((span.max(1)>1.87)|(v[:,0]>-15.1)|(abs(v[:,2])>32.8)|
                          ((abs(v[:,2])<11.1)&(v[:,0]<-19.1)&(v[:,0]>-85.)))
                    idx=idx[keep]
                if not len(idx):continue
                ix=idx.ravel()
                color=src.read(attr['COLOR_0'])[ix].astype(float)/255.
                tag=12
                if kind in ['strip','clear','daylight','smoke','hall','frost']:
                    tag=37 if kind in ('strip','hall') else 19
                    color[:,:3]=(.033,.091,.135) if tag==19 else (.057,.131,.174)
                if kind in ['light','creamlight']:tag=2
                if kind=='lime':tag=17
                if kind=='ceiling':color[:,:3]*=.73
                color[:,3]=tag/255.
                vertices=points[ix]
                normal=np.einsum('ij,jk->ik',src.read(attr['NORMAL'])[ix],rot)
                length=np.linalg.norm(normal,axis=1)
                normal/=np.maximum(length[:,None],1e-6)
                if len(normal) and length.min()<.5:normal[length<.5]=(0.,1.,0.)
                records.append(np.column_stack([vertices,normal,color,np.zeros((len(ix),2))]))
    exterior=np.concatenate(records).astype('<f4')
    assert np.isfinite(exterior).all() and len(glass)>=8
    np.savez_compressed(out,exterior=exterior,glass=np.asarray(glass,'<f4'),**plans)
    print('Ningxue fitted structure',len(exterior)//3,'faces',exterior[:,:3].min(0),exterior[:,:3].max(0))
