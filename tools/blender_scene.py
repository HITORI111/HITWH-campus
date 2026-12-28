"""Create a non-destructive Blender geometry handoff from the same vertex stream as the game.
Usage: python tools/blender_scene.py [output.blend]  (requires bpy 4.5.x).
"""
from pathlib import Path
import json,sys,bpy,numpy as np
root=Path(__file__).resolve().parents[1]
target=Path(sys.argv[1]).resolve() if len(sys.argv)==2 else root/'editable'/'HITWH.blend'
if target.exists():raise FileExistsError('Choose a fresh output path to preserve edits: '+str(target))
bpy.ops.wm.read_factory_settings(use_empty=True)
data=root/'game'/'data'
info=json.loads((data/'world.json').read_text())
raw=np.memmap(data/'geometry.bin',dtype='<f4',mode='r')
scene=bpy.context.scene
scene.unit_settings.system='METRIC'
collections={}
def coll(name):
    if name not in collections:
        co=bpy.data.collections.new(name)
        scene.collection.children.link(co)
        collections[name]=co
    return collections[name]
mat=bpy.data.materials.new("校园 · 顶点色")
mat.use_nodes=True
tree=mat.node_tree
color=tree.nodes.new("ShaderNodeVertexColor")
color.layer_name='Color'
tree.links.new(color.outputs['Color'],tree.nodes.get("Principled BSDF").inputs['Base Color'])
objects={}
keys={id:'B%02d'%(j+1) for j,id in enumerate(info['map']['ids'])}
for o in info['nodes']:
    shared=o['kind']=='prototype'
    if shared and (o['id'] not in info['instances'] or not (o['id'] in info['fixtures'] or o['id']=='bench' or o['id'].startswith('north'))):continue
    tag=keys.get(o['id'],keys.get(o.get('parent_id')))
    name=((tag+'  ') if tag else '')+o['name']+'  ·  '+o['id']
    n=o['count']
    at=o['offset']//4
    loc=raw[at:at+n*3].reshape(n,3)[:,[0,2,1]].copy()
    loc[:,1]*=-1
    col=raw[at+n*6:at+n*10].reshape(n,4).copy()
    col[:,3]=1.
    start=o.get('render_start',0)
    vertices,idx=np.unique(loc[start:],axis=0,return_inverse=True)
    faces=idx.reshape(-1,3)[:,::-1]
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata(vertices.tolist(),[],faces.tolist())
    mesh.materials.append(mat)
    colors=mesh.color_attributes.new(name='Color',type='FLOAT_COLOR',domain='CORNER')
    colors.data.foreach_set("color",col[start:].reshape(-1,3,4)[:,::-1,:].copy().ravel())
    mesh.update()
    if shared:
        label='路灯' if o['id'] in info['fixtures'] else '座椅和停放车辆'
        for j,(x,y,z,scale,theta) in enumerate(info['instances'][o['id']]):
            key=o['id']+'.'+str(j)
            obj=bpy.data.objects.new(name+' '+str(j+1),mesh)
            obj['campus_id']=key
            obj.location=(x,-z,y)
            obj.rotation_euler.z=-theta
            obj.scale=(scale,)*3
            objects[key]=obj
            coll(label).objects.link(obj)
        continue
    obj=bpy.data.objects.new(name,mesh)
    obj['campus_id']=o['id']
    if tag:obj["survey_code"]=tag
    for attr in ('levels','fidelity','height_source'):
        if attr in o:obj[attr]=o[attr]
    for attr in ('entrances','vestibule','unit_faces'):
        if attr in o:obj['campus_'+attr]=json.dumps(o[attr],ensure_ascii=False)
    if o["signs"]:obj["campus_signs_json"]=json.dumps(o["signs"],ensure_ascii=False)
    x,y,z=o['pos']
    obj.location=(x,-z,y)
    objects[o['id']]=obj
    coll({'building':'建筑','landmark':'场地与设施','detail':'临街细部','event':'活动 · '+o['name'],'liquid':'水面','backdrop':'校外轮廓','landscape':'校外轮廓'}[o['kind']]).objects.link(obj)
    if o['kind']=='event':obj.hide_viewport=True
coll('校外轮廓').hide_viewport=True
def lobby_doors():
    # The moving pieces live in the runtime, outside geometry.bin.
    # Give each an independent transform and store its usable travel.
    from math import sin,cos
    metal=bpy.data.materials.new('门框 · 深灰铝材')
    metal.diffuse_color=(.057,.086,.109,1)
    glass=bpy.data.materials.new('中厅 · 浅蓝玻璃')
    glass.use_nodes=True
    glass.diffuse_color=(.154,.284,.338,.35)
    bs=glass.node_tree.nodes.get("Principled BSDF")
    bs.inputs['Base Color'].default_value=(.23,.455,.537,1.)
    bs.inputs['Roughness'].default_value=.16
    bs.inputs['Alpha'].default_value=.34
    bs.inputs['Transmission Weight'].default_value=.31
    count=0
    for r in info['nodes']:
        if 'vestibule' not in r:continue
        spec=r['vestibule']
        theta=spec['yaw'];h=spec['height'];w=spec['opening']*.5
        for j,(x,y,z) in enumerate(spec['doors']):
            for index,side in enumerate([-1,1]):
                verts=[];faces=[]
                def cube(px,py,pz,b,d,g):
                    a=len(verts)
                    for corner in range(8):
                        verts.append((px+(b*.5 if corner&1 else -b*.5),
                                      py+(d*.5 if corner&2 else -d*.5),
                                      pz+(g*.5 if corner&4 else -g*.5)))
                    for seq in ((0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)):
                        faces.append(tuple(a+k for k in seq))
                cube(0,0,h*.5+.032,w-.076,.023,h-.164)
                cube(0,0,.0585,w,.079,.117)
                cube(0,0,h-.033,w,.079,.066)
                cube(0,0,1.132,w-.092,.027,.066)
                for k in (-1.,1.):
                    cube(k*(w-.047)*.5,0,h*.5,.047,.074,h)
                    cube(-side*(w*.5-.13),k*.068,1.142,.032,.035,.615)
                name=('六公寓 · '+('路侧' if not j else '内院侧')+('左扇' if side<0 else '右扇'))
                mesh=bpy.data.meshes.new(name)
                mesh.from_pydata(verts,[],faces)
                mesh.materials.append(glass);mesh.materials.append(metal)
                for poly in mesh.polygons:poly.material_index=int(poly.index>=6)
                mesh.update()
                obj=bpy.data.objects.new(name,mesh)
                coll('建筑 · 独立门扇').objects.link(obj)
                obj.parent=objects[r['id']]
                obj.rotation_euler.z=-theta
                off=side*w*.5
                obj.location=(x+off*cos(theta),-z-off*sin(theta),y)
                key=r['id']+'.door.%s.%s'%(j,index)
                obj['campus_id']=key
                obj['slide_m']=side*(w+.012)
                obj['source_note']='玻璃门与中厅有现场说明，门扇和开启方式暂拟。'
                objects[key]=obj
                count+=1
    return count

num_glass=lobby_doors()

def graphic(name,rgba):
    tex=bpy.data.images.new(name,rgba.shape[1],rgba.shape[0],alpha=True)
    tex.pixels.foreach_set(np.ascontiguousarray(rgba,dtype='f').ravel())
    tex.pack()
    material=bpy.data.materials.new(name)
    material.use_nodes=True
    tree=material.node_tree
    node=tree.nodes.new('ShaderNodeTexImage')
    node.image=tex
    bsdf=tree.nodes.get('Principled BSDF')
    tree.links.new(node.outputs['Color'],bsdf.inputs['Base Color'])
    tree.links.new(node.outputs['Alpha'],bsdf.inputs['Alpha'])
    bsdf.inputs['Roughness'].default_value=.87
    return material

def lettered():
    obj=objects['motto']
    o=next(o for o in info['nodes'] if o['id']=='motto')
    n=o['count']
    a=o['offset']//4
    tex=np.fromfile(data/'inscription.bin','u1').reshape(120,660)
    rgba=np.empty((120,660,4),'f')
    rgba[:]=[.827,.659,.442,1.]
    rgba[tex>127]=[.72,.079,.08,1.]
    uv=raw[a+n*10:a+n*12].reshape(-1,3,2)[:,::-1,:].copy()
    uv[raw[a+3*n:a+6*n].reshape(-1,3,3)[:,::-1,2]<.5]=[.035,.045]
    obj.data.uv_layers.new(name='题字').data.foreach_set('uv',uv.ravel())
    obj.data.materials[0]=graphic('校训石 · 正面题字',rgba)
    obj['inscription']=o['text']
    for face in obj.data.polygons:face.use_smooth=True

def canopy():
    # Share the six prototype meshes across the same trees as the game.
    # Collection off at first to keep Blender's workbench usable on an Air.
    import zlib
    tex=np.frombuffer(zlib.decompress((data/'spray.bin').read_bytes()),'u1').reshape(1024,1024,4).astype('f')/255.
    tone=tex[:,:,0]*.72+tex[:,:,1]*.23
    tex[:,:,:3]=np.array([.14,.245,.108])+tone[:,:,None]*np.array([.335,.52,.084])
    leaf=graphic('夏季枝叶',tex)
    wood=bpy.data.materials.new('树皮')
    wood.diffuse_color=(.21,.158,.099,1)
    trees=coll('写实行道树 · 材质预览')
    trees.hide_viewport=True
    species=[]
    with (data/'trees.bin').open('rb') as inp:
        for i in range(3):
            pair=[]
            for surface in (wood,leaf):
                n=int(np.fromfile(inp,'<u4',1)[0])
                xyz=np.fromfile(inp,'<f4',3*n).reshape(n,3)[:,[0,2,1]].copy()
                xyz[:,1]*=-1
                inp.seek(n*28,1)
                uv=np.fromfile(inp,'<f4',2*n).reshape(-1,3,2)[:,::-1,:].copy()
                verts,inv=np.unique(xyz,axis=0,return_inverse=True)
                geo=bpy.data.meshes.new(surface.name+str(i))
                geo.from_pydata(verts.tolist(),[],inv.reshape(-1,3)[:,::-1].tolist())
                geo.materials.append(surface)
                geo.uv_layers.new(name='UV').data.foreach_set('uv',uv.ravel())
                for face in geo.polygons:face.use_smooth=True
                geo.update()
                pair.append(geo)
            species.append(pair)
    count=0
    for x,y,z,scale,theta in info['instances']['tree']:
        if not ((-390<x<-274 and -602<z<55) or (-301<x<-127 and -2<z<67) or (abs(x)<39 and 196<z<405)):continue
        count+=1
        stem=None
        for part,geo in enumerate(species[int(x*11+z*7.1351)%3]):
            key='avenue.%d.%d'%(count,part)
            obj=bpy.data.objects.new(('树冠 ' if part else '树干 ')+str(count),geo)
            if stem is None:
                stem=obj
                obj.location=(x,-z,y)
                obj.rotation_euler.z=-theta
                obj.scale=(scale,)*3
            else:obj.parent=stem
            obj['campus_id']=key
            trees.objects.link(obj)
            objects[key]=obj
    print('Trees',count)
    return count

lettered()
n_trees=canopy()

def make_terrain():
    import zlib
    # Identical triangles to the Godot collider, including the transition
    # fans at every change of resolution. Blender is Z up, Y north.
    with (data/'terrain.bin').open('rb') as src:
        nv,ni=map(int,np.fromfile(src,'<u4',2))
        v=np.fromfile(src,'<f4',nv*3).reshape(-1,3)
        src.seek(nv*12,1)
        ix=np.fromfile(src,'<i4',ni).reshape(-1,3)[:,::-1].copy().ravel()
    v=v[:,[0,2,1]].copy()
    v[:,1]*=-1
    mesh=bpy.data.meshes.new('高程 · 地表')
    mesh.vertices.add(nv)
    mesh.vertices.foreach_set('co',v.ravel())
    mesh.loops.add(ni)
    mesh.loops.foreach_set('vertex_index',ix)
    mesh.polygons.add(ni//3)
    mesh.polygons.foreach_set('loop_start',np.arange(0,ni,3,dtype='i4'))
    mesh.update(calc_edges=True)
    raw=np.frombuffer(zlib.decompress((data/'land.bin').read_bytes()),'u1').reshape(6400,4800)
    palette=np.array([[int(s[i:i+2],16)/255 for i in (0,2,4)]+[1.] for s in
        ['84a65a','84a65a','73787a','b7afa5','538b98','f1ca58','f1efe1','5b9258','bd604c',
         '90857a','4f86a4','adaca9','b9624a','665141','a79890','bcb9b1','a9745f','b7afa2']],dtype='f4')
    # A material preview with a packed plan, plus a lighter flat-colour
    # layer for solid view. The game shader still adds joints, grass and snow.
    uv=np.stack(((v[:,0]+800)/1200,(1100-v[:,1])/1600),axis=1).astype('f')
    mesh.uv_layers.new(name='Campus').data.foreach_set('uv',uv[ix].ravel())
    surf=mesh.color_attributes.new(name='Color',type='BYTE_COLOR',domain='CORNER')
    mid=uv[ix].reshape(-1,3,2).mean(1)
    i,j=(mid*np.array([4800,6400])).astype(int).T
    inside=(i>=0)&(j>=0)&(i<4800)&(j<6400)
    cell=np.zeros(len(i),'u1')
    cell[inside]=raw[j[inside],i[inside]]
    surf.data.foreach_set('color_srgb',np.repeat(palette[cell],3,axis=0).ravel())
    tex=bpy.data.images.new('校园铺装分区',2400,3200,alpha=False)
    tex.pixels.foreach_set(palette[raw[1::2,1::2]].ravel())
    tex.pack()
    finish=bpy.data.materials.new('校园 · 平面分区')
    finish.use_nodes=True
    nt=finish.node_tree
    img=nt.nodes.new('ShaderNodeTexImage')
    img.image=tex
    img.extension='EXTEND'
    nt.links.new(img.outputs['Color'],nt.nodes.get('Principled BSDF').inputs['Base Color'])
    mesh.materials.append(finish)
    ground=bpy.data.objects.new('地形 · 可编辑',mesh)
    ground['campus_id']='terrain'
    objects['terrain']=ground
    coll('高程与地面').objects.link(ground)
    return ni//3

terrain_faces=make_terrain()
for part in info['nodes']:
    if part['kind']=='detail':
        model=objects[part['id']]
        model.parent=objects[part['parent_id']]
        model.location-=model.parent.location
dome=objects['dome']
dome.parent=objects['174335473']
dome.location-=dome.parent.location
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            a=area.spaces.active
            a.clip_end=6000
            a.region_3d.view_distance=460
            a.shading.color_type='VERTEX'
from interiors import editable
dimensions=editable.build(data,objects,coll,mat)
bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True)
bpy.ops.wm.open_mainfile(filepath=str(target))
print("checked:",len(bpy.context.scene.objects),"objects")
editable.check(data,dimensions)
assert len(bpy.context.scene.objects)==len(objects)
assert len(bpy.data.objects["地形 · 可编辑"].data.polygons)==terrain_faces
assert bpy.data.images["校园铺装分区"].packed_file
print("Ground triangles",terrain_faces,"fixtures",len(bpy.data.collections["路灯"].objects))
assert bpy.data.images["校训石 · 正面题字"].packed_file
assert bpy.data.images["夏季枝叶"].packed_file
assert len(bpy.data.collections["写实行道树 · 材质预览"].objects)==2*n_trees
details=bpy.data.collections["临街细部"].objects
assert len(details)==sum(1 for o in info['nodes'] if o['kind']=='detail')
assert all(o.parent is not None for o in details)
assert len(bpy.data.collections['建筑 · 独立门扇'].objects)==num_glass==4
assert len({o.get('survey_code') for o in bpy.data.collections['建筑'].objects if o.get('survey_code')})==len(keys)==85
print("Verified",len(keys),"addresses and",len(details),"detail groups,",num_glass,"sliding leaves")
