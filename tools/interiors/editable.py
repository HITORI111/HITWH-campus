"""Translate the Godot stream to linked Blender parts. No Godot or GIS needed."""
import json
import zlib
from collections import defaultdict
import bpy
import numpy as np

def build(data,objects,collection,paint):
    catalog=json.loads((data/'interiors.json').read_text())
    packed=(data/'interiors.bin').read_bytes()
    shared={}
    grand=collection('室内 · 按楼展开')
    grand.hide_viewport=True
    grand.hide_render=True
    glass=bpy.data.materials.new('室内 · 玻璃')
    glass.use_nodes=True
    glass.diffuse_color=(.34,.63,.72,.26)
    node=glass.node_tree.nodes.get('Principled BSDF')
    node.inputs['Base Color'].default_value=(.32,.61,.69,1.)
    node.inputs['Roughness'].default_value=.12
    node.inputs['Alpha'].default_value=.26
    node.inputs['Transmission Weight'].default_value=.51
    def sub(parent,name):
        group=bpy.data.collections.new(name)
        parent.children.link(group)
        return group
    def geometry(alias,part):
        n,off,length,raw=part['buffer']
        if off in shared:return shared[off]
        buf=zlib.decompress(packed[off:off+length])
        assert len(buf)==raw==n*40
        coords=np.frombuffer(buf,dtype='<f4',count=n*3).reshape(-1,3)[:,[0,2,1]].copy()
        coords[:,1]*=-1
        color=np.frombuffer(buf,dtype='<f4',offset=n*24).reshape(-1,4).copy()
        mask=np.rint(color[:,3]*255).astype(np.int32)
        color[:,:3]**=2.2
        color[:,3]=1.
        vertices,reverse=np.unique(coords,axis=0,return_inverse=True)
        mesh=bpy.data.meshes.new(alias+' · '+part['name'])
        mesh.from_pydata(vertices.tolist(),[],reverse.reshape(-1,3).tolist())
        mesh.materials.append(glass if part['glass'] else paint)
        facecol=mesh.color_attributes.new(name='Color',type='FLOAT_COLOR',domain='CORNER')
        facecol.data.foreach_set('color',color.ravel())
        ids=mesh.attributes.new(name='surface_id',type='INT',domain='FACE')
        ids.data.foreach_set('value',mask[::3].copy())
        mesh.update()
        shared[off]=mesh
        return mesh

    # The preview shader compresses depth on a viewing ray. Keep the full
    # set in Blender for editing, with a separate collection for soloing it.
    if catalog.get('windows'):
        preview=collection('窗景 · 按外墙展开')
        preview.hide_viewport=True
        preview.hide_render=True
        stock={p['name']:geometry('窗景',p) for p in catalog['windows']['parts']}
        for host,slots in catalog['windows']['sites'].items():
            facade=sub(preview,host+' · 窗后陈设')
            for style,items in slots.items():
                for x,y,z,a,w,h,seed in items:
                    cut=bpy.data.objects.new(host+' · '+style,stock[style])
                    facade.objects.link(cut)
                    cut.parent=objects[host]
                    cut.location=(x,-z,y)
                    cut.rotation_euler.z=a
                    cut.scale=(w,1,h)
                    cut['window_seed']=seed

    count=doors=instances=0
    for rec in catalog['entries']:
        plan=catalog['layouts'][rec['layout']]
        key=rec['key']
        group=sub(grand,rec['code']+' · '+rec['title'])
        structure=sub(group,key+' · 楼层与围护')
        furnishing=sub(group,key+' · 家具和装置')
        movable=sub(group,key+' · 门扇')
        cues=sub(group,key+' · 交互点')
        cues.hide_render=True
        def add(item,ui,mesh,parent,loc=(0,0,0),rot=0.,id=None):
            nonlocal count
            tag=id or 'part.'+str(count)
            uid=rec['region']+'.'+tag
            assert uid not in objects,uid
            ob=bpy.data.objects.new(item,mesh)
            ui.objects.link(ob)
            ob.parent=parent
            ob.location=loc
            ob.rotation_euler.z=rot
            ob['campus_id']=uid
            ob['region_id']=rec['region']
            if mesh is None:ob.empty_display_size=.236
            objects[uid]=ob
            count+=1
            return ob
        x,y,z=rec['local']
        anchor=add(rec['title']+' · 入口原点',group,None,objects[rec['host']],(x,-z,y),rec['yaw'],'pivot')
        anchor['indoor_layout']=rec['layout']
        anchor['room_areas_json']=json.dumps(plan['areas'],ensure_ascii=False)
        anchor['floor_labels_json']=json.dumps(plan['labels'],ensure_ascii=False)
        anchor['portal_id']=rec['entrance']
        anchors={}
        templates=defaultdict(list)
        def section(name):
            if name=='structure':return anchor
            if name not in anchors:
                origin=add(key+' · '+name,furnishing,None,anchor,id='section.'+name)
                anchors[name]=origin
            return anchors[name]
        for part in plan['parts']:
            name=part['name']
            mesh=geometry(rec['layout'],part)
            if name.startswith('leaf.'):
                templates[name].append(mesh)
            elif not part['sections']:
                ob=add(key+' · '+name,structure,mesh,section(name))
                if name.startswith('fx.'):ob.hide_viewport=True
            else:
                for location,points in part['sections'].items():
                    parent=section(location)
                    for x,d,h,a in points:
                        add(key+' · '+name,furnishing,mesh,parent,(x,d,h),a)
                        instances+=1
        front=dict(id='exit',p=[0,0,0],angle=0.,width=plan['entry'][0],title='入口',mesh=plan['frame'],locked=False)
        for door in [front,*plan['doors']]:
            d=add(key+' / '+door['title']+' / '+door['id'],movable,None,anchor,door['p'],door['angle'],'door.'+door['id'])
            d['target_id']=rec['entrance'] if door['id']=='exit' else key+'.door.'+door['id']
            d['locked']=door['locked']
            single=door.get('single',False)
            w=door['width'] if single else door['width']*.5
            for s in ([1] if single else [-1,1]):
                pivot=add(key+' · '+door['id']+(' 右' if s>0 else ' 左'),movable,None,d,(0 if single else s*w*.5,0,0))
                pivot['slide_m']=s*(w+(.018 if single else .014))
                for mesh in templates[door['mesh']+('.r' if s>0 else '.l')]:
                    add(key+' · '+door['title']+'  门扇',movable,mesh,pivot)
            doors+=1
        for item in plan['items']:
            node=add(key+' · '+item['title'],cues,None,anchor,item['p'],item['angle'],'target.'+item['id'])
            node['target_id']=key+'.item.'+item['id']
            node['action_kind']=item['kind']
            node['reach_m']=item['reach']
    return len(catalog['entries']),count,doors,instances

def check(data,dimensions):
    content=json.loads((data/'interiors.json').read_text())
    grand=bpy.data.collections['室内 · 按楼展开']
    sites,count,doors,instances=dimensions
    all_parts=list(grand.all_objects)
    assert len(grand.children)==sites==13
    assert len(all_parts)==count
    assert sum('slide_m'in o for o in all_parts)>=doors
    assert sum('portal_id'in o for o in all_parts)==sites
    for e in content['entries']:
        anchor=next(o for o in all_parts if o.get('portal_id')==e['entrance'])
        assert anchor.parent['campus_id']==e['host']
        x,y,z=e['local']
        assert np.allclose(anchor.location,(x,-z,y),atol=.0001)
        assert abs(anchor.rotation_euler.z-e['yaw'])<.0001
    print('Checked indoor anchors, objects, doors and instances:',*dimensions)
