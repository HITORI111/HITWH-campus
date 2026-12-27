"""Small, photo-free in-game atlas. An address may have no admissible
flight. Keep it selectable on the map, but never push the player outside.
"""
import json,sys
from shapely.geometry import Point,Polygon
import numpy as np
from inspection import generate
from field_guide import read_table,DATA
from buildkit import ground

def make():
    cards={q['id']:q for q in read_table()}
    layout=json.loads((DATA/'world.json').read_text())
    m=layout['map']
    views=generate()
    area=Polygon(m['walkable']).buffer(-1.16)
    records={q['id']:q for q in layout['nodes']}
    nofly=[]
    out=[]
    for uid,verts in zip(m['ids'],m['buildings']):
        card=cards[uid]; number='B'+card['num']
        poly=Polygon(verts)
        c=poly.centroid
        if not poly.contains(c):c=poly.representative_point()
        value={k:card[k]for k in ('id','num','area','label','grade','coverage','why','need')}
        value['dot']=np.round(c.coords[0],3).tolist()
        view=views[number]['camera'][1:]
        x,z,_,_,y,angle=view
        ok=card['grade'] and area.covers(Point(x,z)) and y>ground(x,z)+.3
        if ok:
            for k,p in zip(m['ids'],m['buildings']):
                rec=records[k]
                cap=rec.get('roofline',rec.get('cap_y',rec.get('height_m',18)))
                if y<rec['pos'][1]+cap+3.8 and Polygon(p).distance(Point(x,z))<2.1:
                    ok=False
                    break
        if ok:value['view']=view
        elif card['grade']:nofly.append(number)
        out.append(value)
    assert len(out)==len(cards)==len(views)
    print('Fieldwork',len(out),'map points /',sum('view'in q for q in out),'air views. No landing:',nofly)
    return out,views

def save(check=False):
    q,views=make()
    file=DATA/'field-notes.json'
    table=DATA.parents[1]/'docs/v6/buildings.json'
    table.parent.mkdir(exist_ok=True,parents=True)
    if check:
        assert q==json.loads(file.read_text()) and views==json.loads(table.read_text())
    else:
        file.write_text(json.dumps(q,ensure_ascii=False,separators=(',',':'))+'\n')
        table.write_text(json.dumps(views,ensure_ascii=False,indent=1)+'\n')
if __name__=='__main__':save('--check' in sys.argv)

