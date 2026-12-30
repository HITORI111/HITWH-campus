extends Node3D
## Spatial batches for real branches and for the view atlas. They share a
## ground pivot, scale, species, seasonal palette and stable per-plant seed.
const TYPES:={"tree":0, "blossom":3, "pine":4, "willow":5, "bush":6, "goldleaf":7}
var list:Array
var meshes:Array[ArrayMesh]=[]
var bark:=ShaderMaterial.new()
var leaves:=ShaderMaterial.new()
var sprays:=ShaderMaterial.new()
var far:=ShaderMaterial.new()
var counts:Array[int]=[]
var near_batches:Array[MultiMeshInstance3D]=[]
var far_batches:Array[MultiMeshInstance3D]=[]
var detailed:=true
# With custom data on the Compatibility path, the empty instance tint
# can zero the leaf mesh's per-vertex colour. Only near meshes use it.
var needs_tint:=RenderingServer.get_current_rendering_method()=="gl_compatibility"
var active_instances:=0
var close_instances:=0
var solid_count:=0
var trunks:={}
var cylinders:={}

func _trunk(p:Array,id:int):
	var cell:=Vector2i(floori(p[0]/112.),floori(p[2]/112.))
	if not trunks.has(cell):
		var obj:=StaticBody3D.new()
		obj.name="Timber_%d_%d"%[cell.x,cell.y]
		obj.collision_mask=0
		obj.position=Vector3(cell.x*112.,0.,cell.y*112.)
		add_child(obj)
		trunks[cell]=obj
	var body:StaticBody3D=trunks[cell]
	var radius:float=[.152,.154,.155,.132,.18,.239,.0,.0,.085][id]*float(p[3])
	var r:int=maxi(4,roundi(radius*100.))
	var h:int=clampi(roundi(31.*p[3]),17,41)
	var shape_key:=Vector2i(r,h)
	if not cylinders.has(shape_key):
		var c:=CylinderShape3D.new()
		c.radius=r*.01
		c.height=float(h)*.1+.25
		cylinders[shape_key]=c
	var owner_id:=body.create_shape_owner(body)
	var center:=Vector3(p[0],p[1]+float(h)*.05-.095,p[2])-body.position
	body.shape_owner_set_transform(owner_id,Transform3D(Basis.IDENTITY,center))
	body.shape_owner_add_shape(owner_id,cylinders[shape_key])
	solid_count+=1

func _texture(path:String,width:int)->Texture2D:
	var size:=width*width*4
	var raw:=FileAccess.get_file_as_bytes("res://data/"+path+".bin").decompress(size,FileAccess.COMPRESSION_DEFLATE)
	assert(raw.size()==size)
	var frame:=Image.create_from_data(width,width,false,Image.FORMAT_RGBA8,raw)
	frame.generate_mipmaps()
	return ImageTexture.create_from_image(frame)

func _prototype(world,stream:FileAccess,desc:Dictionary)->ArrayMesh:
	var model:=ArrayMesh.new()
	for surface in 2:
		var count:int=int(desc.wood if surface==0 else desc.leaves)
		var n:int=int(desc.wood_points if surface==0 else desc.leaf_points)
		var arrays:=[]
		arrays.resize(Mesh.ARRAY_MAX)
		arrays[Mesh.ARRAY_VERTEX]=world._array(stream,n,12,PackedVector3Array())
		arrays[Mesh.ARRAY_NORMAL]=world._array(stream,n,12,PackedVector3Array())
		arrays[Mesh.ARRAY_COLOR]=world._array(stream,n,16,PackedColorArray())
		arrays[Mesh.ARRAY_TEX_UV]=world._array(stream,n,8,PackedVector2Array())
		arrays[Mesh.ARRAY_INDEX]=stream.get_buffer(count*4).to_int32_array()
		model.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
		model.surface_set_material(surface,bark if surface==0 else leaves if desc.family==0 else sprays)
	return model

func _make(mesh:Mesh,rows:Array,kind:int,cell:Vector2i,step:float)->MultiMeshInstance3D:
	var multi:=MultiMesh.new()
	multi.transform_format=MultiMesh.TRANSFORM_3D
	multi.use_custom_data=true
	multi.use_colors=needs_tint and kind>=0
	multi.mesh=mesh
	multi.instance_count=rows.size()
	var layer:=MultiMeshInstance3D.new()
	# The origins of the meshes stay close to their cell. Culling and shader
	# wind work in metres even on the far side of the campus.
	var origin:=Vector3((cell.x+.5)*step,0.,(cell.y+.5)*step)
	layer.position=origin
	for j in rows.size():
		var row:Array=rows[j]
		var p:Array=row[0]
		var id:int=row[1]
		var record:Dictionary=list[id]
		var t:=Transform3D(Basis(Vector3.UP,-p[4]).scaled(Vector3.ONE*p[3]),Vector3(p[0],p[1],p[2])-origin)
		multi.set_instance_transform(j,t)
		if multi.use_colors:multi.set_instance_color(j,Color.WHITE)
		multi.set_instance_custom_data(j,Color(id,record.family+row[2],record.center,record.span))
	layer.multimesh=multi
	layer.extra_cull_margin=.3 if kind>=0 else 13.
	if kind>=0:
		# Discard a batch as soon as its farthest pivot has finished
		# fading, rather than assuming every batch fills a complete cell.
		var box:=multi.get_aabb()
		var pad:=.0
		for i in multi.instance_count:
			var t:=multi.get_instance_transform(i)
			var center:=t.origin+t.basis.y*float(list[kind].center)
			pad=maxf(pad,center.distance_to(box.get_center()))
		layer.set_meta("pad",pad+1.16)
	add_child(layer)
	return layer

func setup(world):
	bark.shader=preload("res://scripts/bark.gdshader")
	leaves.shader=preload("res://scripts/leaves.gdshader")
	sprays.shader=leaves.shader
	leaves.set_shader_parameter("spray",_texture("spray",1024))
	sprays.set_shader_parameter("spray",_texture("botany",1024))
	far.shader=preload("res://scripts/forest_view.gdshader")
	far.set_shader_parameter("atlas",_texture("canopy",2048))
	var card:=QuadMesh.new()
	card.size=Vector2(2.,2.)
	card.material=far
	list=JSON.parse_string(FileAccess.get_file_as_string("res://data/grove.json"))
	var stream:=FileAccess.open("res://data/woodland.bin",FileAccess.READ)
	for desc in list:
		meshes.append(_prototype(world,stream,desc))
		counts.append(0)
	assert(stream.get_position()==stream.get_length())
	var detailed_cells:={}
	var distant_cells:={}
	for k in TYPES:
		var tags:Array=world.data.vegetation[k]
		for j in world.data.instances[k].size():
			var p:Array=world.data.instances[k][j]
			var flags:int=int(tags[j])
			var idx:int=TYPES[k]
			if k=="tree":
				idx=8 if p[3]<.595 else posmod(int(p[0]*11.+p[2]*7.1351),3)
			var key:=Vector3i(floori(p[0]/39.),floori(p[2]/39.),idx)
			var tile:=Vector3i(floori(p[0]/128.),floori(p[2]/128.),1 if idx in [6,7] else 0)
			if not distant_cells.has(tile):distant_cells[tile]=[]
			var row:=[p,idx,0 if flags&4 else 10]
			if flags&2:
				if not detailed_cells.has(key):detailed_cells[key]=[]
				detailed_cells[key].append(row)
				close_instances+=1
			if (flags&1) and idx not in [6,7]:_trunk(p,idx)
			distant_cells[tile].append(row)
			counts[idx]+=1
			active_instances+=1
	for key in detailed_cells:
		var id:int=key.z
		var layer:=_make(meshes[id],detailed_cells[key],id,Vector2i(key.x,key.y),39.)
		var r:=38. if id in [6,7] else 83. if id==5 else 59. if id==8 else 98.
		layer.set_meta("range",r)
		near_batches.append(layer)
	for tile in distant_cells:
		var layer:=_make(card,distant_cells[tile],-1,Vector2i(tile.x,tile.y),128.)
		layer.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		layer.set_meta("range",297. if tile.z==1 else 1540.)
		far_batches.append(layer)
	quality(true)
	print("Canopy population ",active_instances," trunks ",solid_count," close ",close_instances," by model ",counts," batches ",near_batches.size(),"/",far_batches.size())

func quality(enabled:bool):
	detailed=enabled
	var factor:=.814 if enabled else .464
	for m in [bark,leaves,sprays,far]:m.set_shader_parameter("distance_factor",factor)
	for layer in near_batches:
		layer.visibility_range_end=layer.get_meta("range")*1.184*factor+layer.get_meta("pad")
		layer.visibility_range_end_margin=2.
	for layer in far_batches:
		layer.visibility_range_end=layer.get_meta("range")*maxf(.769,factor)+112.

func climate(season:int,night:bool):
	for m in [bark,leaves,sprays,far]:
		m.set_shader_parameter("season",float(season))
		m.set_shader_parameter("dark",float(night))

func old_pine(world):
	# The low, wind-shaped specimen at the H flag island. The branch
	# endpoints are local to this tree. Its clumps share the leaf library.
	for rec in world.data.nodes:
		if not rec.has("boughs"):continue
		var rows:Array=rec.boughs
		var mass:=MultiMesh.new()
		mass.transform_format=MultiMesh.TRANSFORM_3D
		mass.use_custom_data=true
		mass.use_colors=needs_tint
		mass.mesh=meshes[6]
		mass.instance_count=rows.size()
		for k in rows.size():
			var c:Array=rows[k]
			var size:float=c[3]
			var tr:=Basis(Vector3.UP,c[4]).scaled(Vector3(size*1.177,size*.826,size*1.012))
			mass.set_instance_transform(k,Transform3D(tr,Vector3(c[0],c[1]-.063,c[2])))
			if needs_tint:mass.set_instance_color(k,Color.WHITE)
			mass.set_instance_custom_data(k,Color(6,12,.0,1.))
		var obj:=MultiMeshInstance3D.new()
		obj.multimesh=mass
		world.registry[rec.id].add_child(obj)
