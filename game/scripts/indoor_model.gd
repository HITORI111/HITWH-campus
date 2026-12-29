extends RefCounted
## The active building owns its meshes, labels, collision and moving leaves.
## The two extra physics layers never replace the campus static bodies.
const WALL:=8
const STEP:=16
const ROOM:=1<<10
const TRANSOM:=1<<11
const PLAYER:=1<<12
const OUTSIDE:=3
const PAINT:=preload("res://scripts/indoor.gdshader")
const GLASS:=preload("res://scripts/indoor_glass.gdshader")
var root:Node3D
var rooms:Dictionary={}
var doors:Dictionary={}
var templates:Dictionary={}
var screens:Dictionary={}
var material:=ShaderMaterial.new()
var glass:=ShaderMaterial.new()
var dark:=-1
var season:=-1
var detail:=-1
var source
var study
var lift_rig:Dictionary={}
var record:Dictionary
var layout:Dictionary
var shapes:Dictionary={}
var floor_ray:=PhysicsRayQueryParameters3D.new()
var floor_space:PhysicsDirectSpaceState3D
var placards:Dictionary={}
var facing:Transform3D
var moving:Array[Dictionary]=[]
var blackout:StandardMaterial3D
var front:Dictionary
var loading:FileAccess
var ready:=false
var cursor:=0
var stage:=0
var solid_body:StaticBody3D
var blocks:=0
var aperture:=.0

static func pos(p:Array)->Vector3:
	return Vector3(p[0],p[2],-float(p[1]))

func _chunk(stream:FileAccess,info:Array,offset:int)->PackedByteArray:
	var start:=int(info[offset])
	var size:=int(info[offset+1])
	var total:=int(info[offset+2])
	if start<0 or start+size>stream.get_length() or total<=0 or total>64000000:return PackedByteArray()
	stream.seek(start)
	return stream.get_buffer(size).decompress(total,FileAccess.COMPRESSION_DEFLATE)

func mesh_for(stream:FileAccess,part:Dictionary)->ArrayMesh:
	var n:=int(part.buffer[0])
	var data:=_chunk(stream,part.buffer,1)
	if data.size()!=n*40 or n<3:return null
	var arrays:=[]
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX]=source._field(data,0,n,12,PackedVector3Array())
	arrays[Mesh.ARRAY_NORMAL]=source._field(data,12*n,n,12,PackedVector3Array())
	arrays[Mesh.ARRAY_COLOR]=source._field(data,24*n,n,16,PackedColorArray())
	var mesh:=ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
	return mesh

func _piece(stream:FileAccess,part:Dictionary)->bool:
	var mesh:=mesh_for(stream,part)
	if mesh==null:return false
	mesh.surface_set_material(0,glass if part.glass else material)
	var id:String=part.name
	if id.begins_with("leaf."):
		if not templates.has(id):templates[id]=[]
		templates[id].append(mesh)
	elif part.sections.is_empty():
		_draw(_group(id),mesh)
	else:
		for section in part.sections:
			var multi:=MultiMesh.new()
			multi.mesh=mesh
			multi.transform_format=MultiMesh.TRANSFORM_3D
			var points:Array=part.sections[section]
			multi.instance_count=points.size()
			for j in points.size():
				var point:Array=points[j]
				multi.set_instance_transform(j,Transform3D(Basis(Vector3.UP,point[3]),pos(point)))
			var batch:=MultiMeshInstance3D.new()
			batch.multimesh=multi
			_finish(_group(section),batch,ROOM)
	return true

func _group(id:String)->Node3D:
	if id=="structure":return root
	if not rooms.has(id):
		var g:=Node3D.new()
		g.set_meta("group_id",id)
		root.add_child(g)
		rooms[id]=g
	return rooms[id]

func _finish(parent:Node3D,instance:GeometryInstance3D,layer:int):
	instance.layers=layer
	instance.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	parent.add_child(instance)

func _draw(parent:Node3D,mesh:Mesh,layer:=ROOM)->MeshInstance3D:
	var v:=MeshInstance3D.new()
	v.mesh=mesh
	_finish(parent,v,layer)
	return v

func _body(parent:Node3D,layer:int)->StaticBody3D:
	var body:=StaticBody3D.new()
	body.collision_mask=0
	body.collision_layer=layer
	parent.add_child(body)
	return body

func _box(body:StaticBody3D,p:Vector3,b:Basis,size:Vector3):
	var shape:BoxShape3D=shapes.get(size)
	if shape==null:
		shape=BoxShape3D.new()
		shape.size=size
		shapes[size]=shape
	# Register ownership directly. A building can have over a thousand
	# fixed boxes. They need independent transforms but no per-box nodes.
	var slot:=body.create_shape_owner(body)
	body.shape_owner_set_transform(slot,Transform3D(b,p))
	body.shape_owner_add_shape(slot,shape)
	blocks+=1

func _collisions():
	var floor_body:=_body(root,STEP)
	for row in layout.support:
		var a:float=row[5]
		var b:=Basis(Vector3.UP,row[6])*Basis(Vector3.RIGHT,atan(a))
		_box(floor_body,pos(row)-b.y*.025,b,Vector3(row[3],.05,row[4]*sqrt(1.+a*a)))
	if study!=null or not layout.faces.is_empty():
		var tris:PackedVector3Array=study.faces if study!=null else PackedVector3Array()
		for v in layout.faces:tris.append(pos(v))
		var shape:=ConcavePolygonShape3D.new()
		shape.backface_collision=true
		shape.set_faces(tris)
		var obj:=CollisionShape3D.new()
		obj.shape=shape
		floor_body.add_child(obj)
	if study!=null and not study.walls.is_empty():
		# Camera and line-of-sight probes include STEP. The capsule itself
		# only uses WALL, with its floor support limited to navigable cells.
		var shell:=ConcavePolygonShape3D.new()
		shell.backface_collision=true
		shell.set_faces(study.walls)
		var boundary:=CollisionShape3D.new()
		boundary.shape=shell
		floor_body.add_child(boundary)
	floor_ray.collision_mask=STEP
	floor_ray.hit_back_faces=true

func _label(item:Array):
	var label:=Label3D.new()
	label.position=pos(item)
	label.rotation.y=item[3]
	label.text=item[4]
	label.font=source.font
	label.font_size=86
	label.pixel_size=item[5]/86.
	label.modulate=Color(item[6])
	label.outline_size=0
	label.double_sided=false
	label.visibility_range_end=item[7]
	label.visibility_range_end_margin=1.
	label.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	var parent:=_group(item[8])
	if layout.has("repeat"):
		var ix:=clampi(floori(item[2]/layout.repeat),0,layout.floors.size()-1)
		if not placards.has(ix):
			var bundle:=Node3D.new()
			bundle.visible=ix==0
			parent.add_child(bundle)
			placards[ix]=bundle
		parent=placards[ix]
	_finish(parent,label,ROOM)

func _door(rec:Dictionary,is_front:bool):
	var node:=Node3D.new()
	node.position=pos(rec.p)
	node.rotation.y=rec.angle
	node.set_meta("door_id",record.key+"."+rec.id)
	root.add_child(node)
	var single:bool=rec.get("single",false)
	var w:float=rec.width if single else rec.width*.5
	var h:float=rec.height
	var door:={"spec":rec,"frame":node,"progress":0.,"open":false,"bodies":[],"entry":is_front}
	for side in ([1] if single else [-1,1]):
		var body:=_body(node,WALL)
		body.set_meta("leaf_id",rec.id)
		_box(body,Vector3(0,h*.5,0),Basis.IDENTITY,Vector3(w,h,.077))
		for mesh in templates[rec.mesh+(".l" if side<0 else ".r")]:
			_draw(body,mesh,TRANSOM if is_front else ROOM)
		door.bodies.append(body)
	doors[rec.id]=door
	if layout.has("repeat"):node.visible=int(rec.level)==0
	if is_front:front=door
	_slide(door,0.)

func _slide(d:Dictionary,value:float):
	d.progress=value
	var unit:float=d.spec.width*.5
	var gap:=smoothstep(.0,1.,value)
	var x:=unit*.5+(unit+.014)*gap
	if d.entry:aperture=gap*unit
	for index in d.bodies.size():
		var body:StaticBody3D=d.bodies[index]
		body.position.x=(unit*2.+.018)*gap if d.bodies.size()==1 else x*(-1. if index==0 else 1.)
		body.visible=value<1.
		body.collision_layer=WALL if value<1. else 0
		if body.is_inside_tree():body.force_update_transform()

func _occupied(d:Dictionary,feet:Vector3)->bool:
	var p:Vector3=d.frame.to_local(feet)
	return p.y> -1.72 and p.y<d.spec.height and absf(p.z)<.55 and absf(p.x)<d.spec.width*.5+.31

func toggle(d:Dictionary,feet:Vector3)->bool:
	if d.spec.locked or (d.open and _occupied(d,feet)):return false
	d.open=not d.open
	if not moving.has(d):moving.append(d)
	return true

func advance(feet:Vector3,dt:float):
	for i in range(moving.size()-1,-1,-1):
		var door:Dictionary=moving[i]
		if not door.open and _occupied(door,feet):continue
		var end:=1. if door.open else 0.
		_slide(door,move_toward(door.progress,end,dt*(2.41 if door.entry else 3.1)))
		if door.progress==end:moving.remove_at(i)

func _screen(item:Dictionary):
	if blackout==null:
		blackout=StandardMaterial3D.new()
		blackout.shading_mode=BaseMaterial3D.SHADING_MODE_UNSHADED
		blackout.albedo_color=Color("333e42")
	var mesh:=QuadMesh.new()
	mesh.size=Vector2(item.data.width,item.data.height)
	mesh.material=blackout
	var inst:=_draw(root,mesh)
	inst.position=pos(item.data.screen)
	inst.rotation.y=item.angle
	if item.data.get("projection",false):
		var slide:=ShaderMaterial.new()
		slide.shader=preload("res://scripts/lecture.gdshader")
		slide.set_shader_parameter("aspect",mesh.size.x/mesh.size.y)
		mesh.material=slide
		for line in [
			["大 学 物 理     /     运动学",.054,.93,.063,"fff7e7"],
			[item.id.get_slice(".",0),.864,.93,.061,"fff7e7"],
			["匀速圆周运动",.082,.623,.112,"123f46"],
			["x = r cos(ωt)",.086,.399,.083,"21505a"],
			["y = r sin(ωt)",.086,.249,.083,"21505a"],
			["x",.925,.412,.055,"284446"],["y",.775,.802,.055,"284446"]]:
			var label:=Label3D.new()
			label.font=source.font
			label.horizontal_alignment=HORIZONTAL_ALIGNMENT_LEFT
			label.outline_size=0
			label.modulate=Color(line[4])
			label.font_size=96
			label.pixel_size=mesh.size.y*line[3]/96.
			label.position=Vector3((line[1]-.5)*mesh.size.x,(line[2]-.5)*mesh.size.y,.009)
			label.double_sided=false
			label.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
			_finish(inst,label,ROOM)
			label.text=line[0]
	inst.visible=false
	screens[item.id]=inst

func begin(site,entry:Dictionary,plan:Dictionary)->bool:
	record=entry
	source=site
	layout=plan
	if plan.has("chunk"):study=preload("res://scripts/study_model.gd").new()
	loading=FileAccess.open("res://data/studies.bin" if study!=null else "res://data/interiors.bin",FileAccess.READ)
	if loading==null:return false
	root=Node3D.new()
	root.name="Interior"
	root.set_meta("region_id",entry.region)
	root.position=Vector3(entry.local[0],entry.local[1],entry.local[2])
	root.rotation.y=entry.yaw
	facing=site.registry[entry.host].global_transform*root.transform
	material.shader=PAINT
	material.set_shader_parameter("aged",entry.key.begins_with("d6"))
	material.set_shader_parameter("dining",entry.key=="food")
	material.set_shader_parameter("repeat_height",float(plan.get("repeat",0.)))
	glass.shader=GLASS
	weather()
	return true

func _lightmap()->bool:
	var ao:=_chunk(loading,layout.occlusion,0)
	var count:int=layout.get("lit_floors",layout.floors.size())
	if ao.size()!=512*512*count*3:return false
	var img:=Image.create_from_data(512,512*count,false,Image.FORMAT_RGB8,ao)
	var bounds:Array=layout.bounds
	var breaks:=Vector4(1000,1000,1000,1000)
	for i in mini(count,4):breaks[i]=layout.floors[i][1]
	if count>4:material.set_shader_parameter("story_pitch",float(layout.floors[2][1]-layout.floors[1][1]))
	material.set_shader_parameter("baked",ImageTexture.create_from_image(img))
	material.set_shader_parameter("limits",Vector4(bounds[0],bounds[1],bounds[2],bounds[3]))
	material.set_shader_parameter("elevation",breaks)
	material.set_shader_parameter("decks",float(count))
	material.set_shader_parameter("to_room",facing.affine_inverse())
	return true

# Prepare off-tree. Until attach(), this never enters the server's physics
# world. At most one building is alive. Input can cancel a pending request.
func prepare(budget_us:int)->bool:
	var deadline:=Time.get_ticks_usec()+budget_us
	while not ready:
		if stage==0:
			if study!=null:
				if not study.prepare(self,deadline):return false
				if study.progress<4:return true
				material.set_shader_parameter("limits",Vector4(-100,-100,200,200))
				material.set_shader_parameter("decks",1.)
				material.set_shader_parameter("to_room",facing.affine_inverse())
				material.set_shader_parameter("baked",ImageTexture.create_from_image(Image.create_empty(1,1,false,Image.FORMAT_RGB8)))
				if layout.has("occlusion") and not _lightmap():return false
				dark=-1
				weather()
			elif not _lightmap():return false
			stage=1
		elif stage==1 and cursor<layout.parts.size():
			if not _piece(loading,layout.parts[cursor]):return false
			cursor+=1
		elif stage==1:
			loading.close()
			loading=null
			stage=2
			cursor=0
			solid_body=_body(root,WALL)
		elif stage==2 and cursor<layout.walls.size():
			var row:Array=layout.walls[cursor]
			_box(solid_body,pos(row),Basis(Vector3.UP,row[6]),Vector3(row[3],row[5],row[4]))
			cursor+=1
		elif stage==2:
			_collisions()
			stage=3
			cursor=0
		elif stage==3 and cursor<layout.labels.size():
			_label(layout.labels[cursor])
			cursor+=1
		elif stage==3:
			stage=4
			cursor=0
		elif cursor<layout.doors.size():
			_door(layout.doors[cursor],false)
			cursor+=1
		else:
			_door({"id":"exit","title":record.title,"mesh":layout.frame,"p":[0,0,0],"angle":.0,
				"width":layout.entry[0],"height":layout.entry[1],"level":layout.get("entry_level",0),"locked":false},true)
			for it in layout.items:
				if it.kind=="lecture":_screen(it)
			for lift in layout.get("lifts",[]):
				if not lift.has("groups"):continue
				lift_rig[lift.id]=[]
				for row in lift.groups:
					var group:Node3D=rooms[row[0]]
					lift_rig[lift.id].append([group,row[1],int(row[2]),int(row[3]),group.position])
			ready=true
		if Time.get_ticks_usec()>deadline:break
	return true

func attach():
	assert(ready)
	source.registry[record.host].add_child(root)
	floor_space=root.get_world_3d().direct_space_state
	weather()

func weather():
	if int(source.dark)==dark and season==source.season and detail==int(source.trial_on):return
	dark=int(source.dark)
	season=source.season
	detail=int(source.trial_on)
	if study!=null and study.progress>=4:
		study.glass.set_shader_parameter("dark",float(dark))
		study.solid.set_shader_parameter("dark",float(dark))
		study.solid.set_shader_parameter("season",float(season))
	glass.set_shader_parameter("dark",float(dark))
	material.set_shader_parameter("dark",float(dark))
	material.set_shader_parameter("season",float(season))
	material.set_shader_parameter("full",detail==1)

func supported(goal:Vector3)->float:
	floor_ray.from=goal+Vector3.UP*.293
	floor_ray.to=goal-Vector3.UP*.341
	var hit:=floor_space.intersect_ray(floor_ray)
	if hit.is_empty():return -INF
	return hit.position.y

func dispose():
	if loading!=null:loading.close()
	loading=null
	if is_instance_valid(root):root.free()
	templates.clear()
	doors.clear()
	rooms.clear()
	lift_rig.clear()
	moving.clear()
	screens.clear()
	shapes.clear()
	placards.clear()
	floor_space=null
	study=null
	source=null
