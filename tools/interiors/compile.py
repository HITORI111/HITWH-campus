"""Build door registry, static panels, floor and interaction data, separate from the outdoor bake."""
from .model import *
from . import teaching,leaves,acceptance,library,canteen,dorm,bays,stack,visits,campus_rooms

def portals(world):
    nodes={o['id']:o for o in world['nodes']}
    result=[]
    def put(room,host,name,point,normal,y,code,dist=2.52):
        r=nodes[str(host)]
        x,z=point
        angle=atan2(normal[0],normal[1])
        result.append(dict(key=room,host=str(host),code=code,local=[x-r['pos'][0],y-r['pos'][1],z-r['pos'][2]],
            yaw=angle,extent=dist,title=name,entrance='door.'+room,region='interior.'+room))
    for key,host,code,name in [('m',174336170,'B10','M 楼 · 明学楼'),('g',174332835,'B04','G 楼 · 功学楼'),
      ('d12',657768306,'B69','十二公寓'),('d13a',1301,'B80','十三公寓 A'),('d13b',1302,'B81','十三公寓 B'),
      ('d14a',1401,'B82','十四公寓 A'),('d14b',1402,'B83','十四公寓 B'),('d14c',1403,'B84','十四公寓 C')]:
        r=nodes[str(host)]
        e=r['entrances'][0];norm=np.array(e['normal'])
        level=next(p['y']for p in r['walk_surfaces'] if not p.get('slope'))
        depth=1.182 if key in ('m','g') else 1.441
        put(key,host,name,np.array(e['pos'])+norm*depth,norm,level,code,2.34 if key!='m' else 3.)
    x,y,z=nodes['174337608'].get('entrance_xyz',[-349.284,23.636,-600.045])
    put('n',174337608,'N 楼 · 宁学楼',(x+.062,z),(1.,0.),y,'B19')
    put('lib','library','图书馆',(-258.522,-714.),(-1.,0.),31.576,'B65')
    food=nodes['174334433']
    normal=(-sin(1.5826),cos(1.5826))
    put('food',174334433,'学子餐厅',np.array(food['front_start'])+np.array(normal)*1.859,normal,16.81,'B05')
    six=nodes['174336462']
    mid=np.mean(six['vestibule']['doors'],axis=0)+six['pos']
    angle=six['vestibule']['yaw']
    for side,key,name in [(1,'d6e','六公寓 · 中厅东侧'),(-1,'d6w','六公寓 · 中厅西侧')]:
        inward=np.array([cos(angle)*side,sin(angle)*side])
        put(key,174336462,name,mid[[0,2]]+inward*2.706,-inward,mid[1],'B13',2.59)
    return result

def save(folder=None):
    out=Path(folder or Path(__file__).resolve().parents[2]/'game/data')
    # The simulation code uses these stable host-local records, never human
    # labels, for movement, focus, guide destinations and zone availability.
    world=json.loads((out/'world.json').read_text())
    builds={'g':teaching.gong,'m':teaching.ming,'n':lambda:campus_rooms.school('n'),'lib':library.library,'food':canteen.canteen,
            'd6e':dorm.six,'d6w':lambda:dorm.six(True),
            'd12':dorm.twelve,'d13':lambda:campus_rooms.highrise(13),'d14':lambda:campus_rooms.highrise(14)}
    aliases={k+suffix:k for k,parts in [('d13','ab'),('d14','abc')] for suffix in parts}
    entries=portals(world)
    for key in visits.HALLS:builds[key]=lambda k=key:campus_rooms.school(k)
    for number in visits.DORMS:builds['apt'+str(number)]=lambda n=number:campus_rooms.residence(n)
    layouts={};temp=out/'interiors.tmp'
    with temp.open('wb')as stream:
        for key,make in builds.items():
            model=make()
            assert model.key==key
            leaves.make(model)
            r=model.write(stream)
            r['frame']=model.entrance_template
            if hasattr(model,'titles'):r['titles']=model.titles
            r['entry_level']=getattr(model,'entry_level',0)
            r['routes']=acceptance.Route(model).trace()
            stack.expand(model,r)
            layouts[key]=r
            print(key,len(r['doors']),'doors',len(r['areas']),'areas',len(r['items']),'targets',
                  sum(p['buffer'][0]for p in r['parts'])//3,'base faces')
        scenery=bays.compile_sets(out,stream)
    entries.extend(visits.entrances(world,out,layouts))
    for entry in entries:entry['layout']=aliases.get(entry['key'],entry['key'])
    entries=[e for e in entries if e['layout'] in builds]
    manifest=dict(version=1,layouts=layouts,entries=entries,windows=scenery)
    assert len({r['key']for r in entries})==len(entries)
    dst=out/'interiors.json'
    def compact(v):
        if isinstance(v,(float,np.floating)):return round(float(v),5)
        if isinstance(v,np.integer):return int(v)
        if isinstance(v,(list,tuple,np.ndarray)):return [compact(t)for t in v]
        if isinstance(v,dict):return {k:compact(t)for k,t in v.items()}
        return v
    data=json.dumps(compact(manifest),ensure_ascii=False,allow_nan=False,separators=(',',':'))
    tmp=out/'indoor-manifest.tmp';tmp.write_text(data+'\n')
    temp.replace(out/'interiors.bin');tmp.replace(dst)
    print('Entries',len(entries),'models',len(layouts),'bytes',len(data)+(out/'interiors.bin').stat().st_size)
if __name__=='__main__':save()
