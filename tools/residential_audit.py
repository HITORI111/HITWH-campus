"""Check baked wall, lobby, upper-wing, original gables and approach geometry."""
from collections import Counter
from pathlib import Path
import json,numpy as np
from math import sin,cos
from shapely.geometry import Point,Polygon
import blocks,entries,residential as res
from buildkit import OUT

def sign_visibility(nodes,mesh):
    """Cast a fan of short sight lines to each plaque, using render meshes.
    A physics ray alone does not catch a thin awning in a detail layer.
    Only check obstruction by the sign's own host and attached trim.
    """
    checked=0
    def triangles(rec):
        start=rec['offset']//4
        xyz=mesh[start:start+rec['count']*3].reshape(-1,3,3)
        return xyz+np.array(rec['pos'])
    for code in (*res.LINKED,174334433,6302554,1226893270,'cainiao'):
        host=nodes[str(code)]
        faces=np.concatenate([triangles(host)]+[
            triangles(rec) for rec in nodes.values() if rec.get('parent_id')==host['id']])
        for label in host['signs']:
            text,x,y,z,size,_,yaw=label
            anchor=np.array([x,y,z])+host['pos']
            normal=np.array([-sin(yaw),0.,cos(yaw)])
            across=np.array([cos(yaw),0.,sin(yaw)])
            span=size*(len(text.replace(' ',''))+.3*text.count(' '))
            eyes=[anchor+normal*4.4+across*lateral+[0,high,0]
                  for high in (-2.1,-1.02,3.71) for lateral in (-1.,0.,1.)]
            marks=[anchor+across*span*f+[0,h*size,0]
                   for f in (-.44,0.,.44) for h in (-.419,0.,.419)]
            box=np.vstack((eyes,marks))
            use=np.all((faces.max(axis=1)>=box.min(axis=0))&
                       (faces.min(axis=1)<=box.max(axis=0)),axis=1)
            a,b,c=faces[use].transpose(1,0,2)
            ab=b-a
            ac=c-a
            for eye in eyes:
                offset=eye-a
                cross=np.cross(offset,ab)
                for mark in marks:
                    delta=mark-eye
                    p=np.cross(delta,ac)
                    det=(p*ab).sum(axis=1)
                    scale=np.where(abs(det)>1e-8,det,1.)
                    u=(offset*p).sum(axis=1)/scale
                    v=cross.dot(delta)/scale
                    t=(ac*cross).sum(axis=1)/scale
                    blocked=(abs(det)>1e-8)&(u>=0)&(v>=0)&(u+v<=1)&(t>0)&(t<1)
                    assert not blocked.any(),(code,text,eye,mark)
            checked+=1
    assert checked==13
    print('Visible signs',checked,'sight lines',checked*81)

def audit():
    data=json.loads((OUT/'world.json').read_text())
    nodes={o['id']:o for o in data['nodes']}
    mesh=np.memmap(OUT/'geometry.bin',dtype='<f4',mode='r')
    assert len(set(res.ORIGINAL_HALLS))==12
    for i in res.ORIGINAL_HALLS:
        q=nodes[str(i)]
        assert 'lifts' not in q and 'lift_source' not in q,i
        assert len(q['entrances'])==1 and q['roof_triangles'],i
        x,y,z=q['pos']
        if i not in res.LINKED:continue
        assert len(q['signs'])==1 and len(q['entrances'])==1
        assert 6.7<q['cap_y']<9.4 and 18.6<q['roofline']<20.1
        assert len(q['upper_tiers'])==(3 if i==res.SEVEN else 2)
        entry=q['entrances'][0]
        a=np.asarray(entry['pos'])
        point=np.array(q['signs'][0][1:4:2])+np.array([x,z])
        # Main plaque flush with the portico fascia. Both centreline and
        # clearance are checked, independently of the removed canopy.
        d=np.asarray(entry['normal'])
        assert .017<np.dot(point-a,d)-q['entry_fascia']['depth']<.048,i
        assert abs(np.dot(point-a,[-d[1],d[0]]))<.001,i
        assert q['entry_fascia']['span']>q['signs'][0][4]*len(q['name']),i
        # This cone must be open to the sky *above* the low link.
        location=Point(*(a-3.31*d))
        for section in q['upper_tiers']:
            start=q['offset']//4+section['start']*3
            raw=mesh[start:start+section['count']*3].reshape(-1,3,3)
            seams=Counter((tuple(f[j-1]),tuple(f[j]))for f in raw for j in range(3))
            assert all(n==1 and seams[second,first]==1 for (first,second),n in seams.items()),i
            assert abs(raw[:,:,1].max()-q['roofline'])<.0001
            for triangle in section['roof_triangles']:
                assert not Polygon(np.array(triangle)+[x,z]).contains(location)
    print('12 original residences, no proposed additions; 5 low links below closed upper wings')
    assert sum(len(row)for row in entries.SPECS.values())==17
    assert nodes[str(res.SIX)]['entrances'][0]['through']
    sign_visibility(nodes,mesh)
    print('Single documented approach for all 17 dormitory addresses. OK')
if __name__=='__main__':audit()
