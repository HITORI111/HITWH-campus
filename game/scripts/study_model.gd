extends RefCounted
## Adapted room geometry, instantiated only while visiting its host.
## Data packets are indexed meshes and transforms. No HTML or code is loaded.
const PAINT:=preload("res://scripts/study.gdshader")
const CLEAR:=preload("res://scripts/study_glass.gdshader")
var solid:=ShaderMaterial.new()
var glass:=ShaderMaterial.new()
var photos:Array[Image]=[]
var structure:Dictionary={}
var floor_index:=-100
var radius:=1
var rig:Dictionary={}
var faces:=PackedVector3Array()
var walls:=PackedVector3Array()
var progress:=0
var cursor:=0

func _texture(file:FileAccess,info:Array)->bool:
	file.seek(int(info[0]))
	var buf:=file.get_buffer(int(info[1]))
	if buf.size()<4:return false
	if info.size()!=3 or int(info[2])!=1398100:return false
	var raw:=buf.decompress(int(info[2]),FileAccess.COMPRESSION_ZSTD)
	if raw.size()!=int(info[2]):return false
	var img:=Image.create_from_data(512,512,true,Image.FORMAT_RGBA8,raw)
	photos.append(img)
	return true

func _mesh(model,block:Dictionary)->ArrayMesh:
	var v:Array=block.buf
	var n:=int(v[0])
	var count:=int(v[1])
	var raw:PackedByteArray=model._chunk(model.loading,v,2)
	if raw.size()!=n*56+count*4:return null
	var arrays:=[]
	arrays.resize(Mesh.ARRAY_MAX)
	var site=model.source
	arrays[Mesh.ARRAY_VERTEX]=site._field(raw,0,n,12,PackedVector3Array())
	arrays[Mesh.ARRAY_NORMAL]=site._field(raw,12*n,n,12,PackedVector3Array())
	arrays[Mesh.ARRAY_COLOR]=site._field(raw,24*n,n,16,PackedColorArray())
	arrays[Mesh.ARRAY_TEX_UV]=site._field(raw,40*n,n,8,PackedVector2Array())
	arrays[Mesh.ARRAY_TEX_UV2]=site._field(raw,48*n,n,8,PackedVector2Array())
	arrays[Mesh.ARRAY_INDEX]=raw.slice(n*56).to_int32_array()
	var mesh:=ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
	mesh.surface_set_material(0,glass if block.alpha else solid)
	return mesh

func _transform(t:Array)->Transform3D:
	return Transform3D(Basis(Vector3.UP,t[3])*Basis.from_scale(Vector3(t[4],t[5],t[6])),Vector3(t[0],t[1],t[2]))

func _place(model,block:Dictionary)->bool:
	var mesh:=_mesh(model,block)
	if mesh==null:return false
	for level in block.groups:
		var group:Array=block.groups[level]
		var ix:=int(level)
		var base:Node3D=model.root
		if ix>=0:
			if not structure.has(ix):
				var node:=Node3D.new()
				model.root.add_child(node)
				structure[ix]=node
			base=structure[ix]
		if group.size()==1 or block.has("lift"):
			for t in group:
				var node:MeshInstance3D=model._draw(base,mesh)
				node.transform=_transform(t)
				if block.has("lift"):
					var tag:Array=block.lift
					if not rig.has(tag[0]):rig[tag[0]]=[]
					rig[tag[0]].append([node,tag[1],int(tag[2]),int(tag[3]),node.position])
		else:
			var multi:=MultiMesh.new()
			multi.mesh=mesh
			multi.transform_format=MultiMesh.TRANSFORM_3D
			multi.instance_count=group.size()
			for j in group.size():multi.set_instance_transform(j,_transform(group[j]))
			var batch:=MultiMeshInstance3D.new()
			batch.multimesh=multi
			model._finish(base,batch,model.ROOM)
	return true

func show_floor(ix:int):
	if floor_index==ix:return
	floor_index=ix
	for j in structure:structure[j].visible=absi(j-ix)<=radius

func prepare(model,until:int)->bool:
	var plan:Dictionary=model.layout
	while progress<4:
		if progress==0:
			var bytes:PackedByteArray=model._chunk(model.loading,plan.chunk,0)
			if bytes.is_empty():return false
			var body=JSON.parse_string(bytes.get_string_from_utf8())
			if not body is Dictionary:return false
			body["images"]=plan.images
			radius=1 if body.floors.size()>7 else 3
			model.layout=body
			plan=body
			progress=1
		elif progress==1:
			if cursor<plan.textures.size():
				if DisplayServer.get_name()!="headless" and not _texture(model.loading,plan.images[str(int(plan.textures[cursor]))]):return false
				cursor+=1
			else:
				if photos.is_empty():photos.append(Image.create_empty(1,1,false,Image.FORMAT_RGBA8))
				var atlas:=Texture2DArray.new()
				if atlas.create_from_images(photos)!=OK:return false
				photos.clear()
				solid.shader=PAINT
				glass.shader=CLEAR
				for mat in [solid,glass]:mat.set_shader_parameter("maps",atlas)
				solid.set_shader_parameter("origin",model.facing.origin)
				if plan.floors.size()>1:solid.set_shader_parameter("pitch",float(plan.floors[-1][1]-plan.floors[-2][1]))
				progress=2
				cursor=0
		elif progress==2:
			if cursor<plan.studies.size():
				if not _place(model,plan.studies[cursor]):return false
				cursor+=1
			else:progress=3
		else:
			var buf:PackedByteArray=model._chunk(model.loading,plan.surface,0)
			if buf.is_empty() or buf.size()%36:return false
			faces=model.source._field(buf,0,int(buf.size()/12),12,PackedVector3Array())
			if plan.has("sight"):
				var solid_faces:PackedByteArray=model._chunk(model.loading,plan.sight,0)
				if solid_faces.is_empty() or solid_faces.size()%36:return false
				walls=model.source._field(solid_faces,0,int(solid_faces.size()/12),12,PackedVector3Array())
			preload("res://scripts/study_view.gd").attach(model)
			show_floor(int(plan.entry_level))
			progress=4
		if Time.get_ticks_usec()>until:break
	return true
