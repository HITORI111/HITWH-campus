extends Node3D
## All callbacks and coordinates use ground-relative object pivots in metres.
signal building_changed(id: String, state: Dictionary)
signal event_changed(id: String)
signal climate_changed(season_index: int, night: bool)
signal quality_changed(high:bool)
const EVENTS := ["","concert","market","sports"]
const WIDTH := 581
const ROWS := 631
var data: Dictionary
var registry := {}
var original := {}
var status := {}
var proxies := {}
var dark := false
var season := 1
var active_event := ""
var granite:=ShaderMaterial.new()
var outer_material:=ShaderMaterial.new()
var skyline:=Node3D.new()
var skin := ShaderMaterial.new()
var hall:=ShaderMaterial.new()
var research:=ShaderMaterial.new()
var portal_stone:=ShaderMaterial.new()
var woven:=ShaderMaterial.new()
var lakes:=preload("res://scripts/lakes.gd").new()
var flora:=preload("res://scripts/flora.gd").new()
var trial_on:=true
const LOW_SCALE:=.8125
var basic_layers:Array[Node3D]=[]
var trial_layers:Array[Node3D]=[]
var trial_details:=[]
var parked_layers:Array[MultiMeshInstance3D]=[]

var soil := ShaderMaterial.new()
var heights: PackedFloat32Array
var detail: PackedFloat32Array
var voids := {}
var surfaces: PackedByteArray
var font := preload("res://scripts/campus_font.gd").get_face(400)
var outlines := {}
var sky := ShaderMaterial.new()
var env := Environment.new()
var sun := DirectionalLight3D.new()
var high_view:=false
var lamp_positions: Array[Vector3] = []
var lights: Array[OmniLight3D] = []
var decks:=preload("res://scripts/walk_surfaces.gd").new()
var doors:=preload("res://scripts/vestibule.gd").new()
var event_deck:=StaticBody3D.new()
var deck:={}
var rooms:=preload("res://scripts/visibility.gd").new()
var audience:=preload("res://scripts/audience.gd").new()

# The array type prefix comes from the current engine, not the on-disk input.
func _array(stream: FileAccess, count: int, stride: int, empty):
	var packed := var_to_bytes(empty)
	packed.encode_u32(4, count)
	packed.append_array(stream.get_buffer(count * stride))
	return bytes_to_var(packed)

func terrain_y(x:float,z:float) -> float:
	if active_event=="concert" and not deck.is_empty() and deck.area.has_point(Vector2(x,z)):
		var p:Vector2=Vector2(x,z)-deck.center
		var a:float=(p/deck.inner).length()
		if a<=1.:return deck.level
		var b:float=(p/deck.outer).length()
		if b<1.:
			var t:=clampf((a-1.)/(a-b),0.,1.)
			return deck.level-t*deck.height
	return decks.height(x,z,land_height(x,z))

func land_height(x:float,z:float)->float:
	if x>=-800 and x<400 and z>=-1100 and z<500:
		var u:=x+800.
		var r:=z+1100.
		var o:=floori(r)*1201+floori(u)
		var a:=u-floorf(u)
		var b:=r-floorf(r)
		if a+b<=1.:
			return detail[o]*(1.-a-b)+detail[o+1]*a+detail[o+1201]*b
		return detail[o+1202]*(a+b-1.)+detail[o+1201]*(1.-a)+detail[o+1]*(1.-b)
	var xf := clampf((x+1550.0)/10.0,0,(WIDTH-1)*.5-.001)
	var zf := clampf((z+1850.0)/10.0,0,(ROWS-1)*.5-.001)
	var i := int(zf)*WIDTH*2+2*int(xf)
	var k := xf-floorf(xf)
	var v := zf-floorf(zf)
	if k+v<=1.0:
		return heights[i]*(1.-k-v)+heights[i+2]*k+heights[i+2*WIDTH]*v
	return heights[i+2*WIDTH+2]*(k+v-1.)+heights[i+2*WIDTH]*(1.-k)+heights[i+2]*(1.-v)

func water(x:float,z:float) -> bool:
	var u := floori((x+800)*4)
	var v := floori((z+1100)*4)
	return u>=0 and u<4800 and v>=0 and v<6400 and surfaces[v*4800+u]==4

func _land(stream:FileAccess,sections:Array):
	heights=FileAccess.get_file_as_bytes("res://data/height.bin").to_float32_array()
	detail=FileAccess.get_file_as_bytes("res://data/detail.bin").decompress(1201*1601*4,FileAccess.COMPRESSION_DEFLATE).to_float32_array()
	surfaces=FileAccess.get_file_as_bytes("res://data/land.bin").decompress(4800*6400,FileAccess.COMPRESSION_DEFLATE)
	var tex := ImageTexture.create_from_image(Image.create_from_data(4800,6400,false,Image.FORMAT_R8,surfaces))
	soil.shader=preload("res://scripts/ground.gdshader")
	var cover:=FileAccess.get_file_as_bytes("res://data/vista.bin").decompress(2048*2048*4,FileAccess.COMPRESSION_DEFLATE)
	var context:=Image.create_from_data(2048,2048,false,Image.FORMAT_RGBA8,cover)
	context.generate_mipmaps()
	soil.set_shader_parameter("exterior",ImageTexture.create_from_image(context))
	outer_material.shader=preload("res://scripts/city_range.gdshader")
	skyline.name="OutsideCampus"
	add_child(skyline)
	soil.set_shader_parameter("land",tex)
	var samples:=FileAccess.get_file_as_bytes("res://data/edge.bin").decompress(4800*6400*2,FileAccess.COMPRESSION_DEFLATE)
	soil.set_shader_parameter("edge_map",ImageTexture.create_from_image(Image.create_from_data(4800,6400,false,Image.FORMAT_RG8,samples)))
	samples.clear()
	var tiledata:=FileAccess.get_file_as_bytes("res://data/pavement.bin").decompress(2400*3200*4,FileAccess.COMPRESSION_DEFLATE)
	var paving:=Image.create_from_data(2400,3200,false,Image.FORMAT_RGBA8,tiledata)
	soil.set_shader_parameter("pavement_map",ImageTexture.create_from_image(paving))
	var map_pixels:=FileAccess.get_file_as_bytes("res://data/meadow.bin").decompress(1200*1600*3,FileAccess.COMPRESSION_DEFLATE)
	soil.set_shader_parameter("meadow_map",ImageTexture.create_from_image(Image.create_from_data(1200,1600,false,Image.FORMAT_RGB8,map_pixels)))
	var mask:=FileAccess.get_file_as_bytes("res://data/contact.bin").decompress(2400*3200,FileAccess.COMPRESSION_DEFLATE)
	var shade:=Image.create_from_data(2400,3200,false,Image.FORMAT_R8,mask)
	shade.generate_mipmaps()
	soil.set_shader_parameter("shade_map",ImageTexture.create_from_image(shade))
	var landscape:=Node3D.new()
	landscape.name="Terrain"
	add_child(landscape)
	for section in sections:
		var raw:=_packet(stream,section)
		var arrays:=[]
		arrays.resize(Mesh.ARRAY_MAX)
		var n:int=section.n
		arrays[Mesh.ARRAY_VERTEX]=_field(raw,0,n,12,PackedVector3Array())
		arrays[Mesh.ARRAY_NORMAL]=_field(raw,n*12,n,12,PackedVector3Array())
		arrays[Mesh.ARRAY_INDEX]=raw.slice(n*24).to_int32_array()
		var mesh:=ArrayMesh.new()
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
		var land:=MeshInstance3D.new()
		land.layers=2
		land.name="Tile_%d"%section.key
		land.mesh=mesh
		land.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		land.material_override=soil
		landscape.add_child(land)
	# HeightMapShape3D uses the same triangle diagonal as terrain_y. Reuse the
	# fine samples for the campus and surround them with four 10 m grids.
	# Keep the strips disjoint so a coarse plane never covers a lake bed.
	var body := StaticBody3D.new()
	body.name="SiteLevels"
	body.collision_layer=2
	add_child(body)
	_heightfield(body,Vector2i(-800,-1100),1201,1601,1,detail)
	_heightfield(body,Vector2i(-1550,-1850),291,76,10)
	_heightfield(body,Vector2i(-1550,500),291,81,10)
	_heightfield(body,Vector2i(-1550,-1100),76,161,10)
	_heightfield(body,Vector2i(400,-1100),96,161,10)

func _heightfield(body:StaticBody3D,corner:Vector2i,w:int,h:int,step:int,levels:=PackedFloat32Array()):
	if levels.is_empty():
		levels.resize(w*h)
		var j:=0
		for y in h:
			var index:=roundi((corner.y+1850+y*step)*.2)*WIDTH+roundi((corner.x+1550)*.2)
			for x in w:
				levels[j]=heights[index+2*x]/step
				j+=1
	var field:=HeightMapShape3D.new()
	field.map_width=w
	field.map_depth=h
	field.map_data=levels
	var collision:=CollisionShape3D.new()
	collision.shape=field
	collision.scale=Vector3.ONE*step
	collision.position=Vector3(corner.x+(w-1)*step*.5,0,corner.y+(h-1)*step*.5)
	body.add_child(collision)

func _packet(stream:FileAccess,info:Dictionary)->PackedByteArray:
	stream.seek(int(info.at))
	var raw:=stream.get_buffer(int(info.size)).decompress(int(info.unpacked),FileAccess.COMPRESSION_DEFLATE)
	assert(raw.size()==int(info.unpacked))
	return raw

func _field(raw:PackedByteArray,start:int,n:int,bytes:int,empty):
	var arr:=var_to_bytes(empty)
	arr.encode_u32(4,n)
	arr.append_array(raw.slice(start,start+n*bytes))
	return bytes_to_var(arr)

func _draw(stream:FileAccess,rec:Dictionary,info:Dictionary):
	var n:int=info.n
	var count:int=info.count
	assert(count==int(rec.count) and n>0 and n<=count)
	var raw:=_packet(stream,info)
	var a:=[]
	a.resize(Mesh.ARRAY_MAX)
	a[Mesh.ARRAY_VERTEX]=_field(raw,0,n,12,PackedVector3Array())
	a[Mesh.ARRAY_NORMAL]=_field(raw,12*n,n,12,PackedVector3Array())
	a[Mesh.ARRAY_COLOR]=_field(raw,24*n,n,16,PackedColorArray())
	var start:=n*40
	if info.uv:
		a[Mesh.ARRAY_TEX_UV]=_field(raw,start,n,8,PackedVector2Array())
		start+=n*8
	a[Mesh.ARRAY_INDEX]=raw.slice(start+4*int(rec.get("render_start",0)),start+count*4).to_int32_array()
	var mesh:=ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,a)
	if rec.kind in ["landscape","backdrop"]:
		var part:=MeshInstance3D.new()
		part.mesh=mesh
		part.name=rec.id
		part.position=Vector3(rec.pos[0],rec.pos[1],rec.pos[2])
		part.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		if rec.kind=="landscape":
			mesh.surface_set_material(0,soil)
			add_child(part)
		else:
			mesh.surface_set_material(0,outer_material)
			part.visibility_range_end=2080.
			part.visibility_range_end_margin=49.
			skyline.add_child(part)
		return
	var finish:=skin
	match rec.get("parent_id",rec.id):
		"motto":finish=granite
		"main":finish=hall
		"gate":finish=portal_stone
		"174335473","dome":finish=research
	mesh.surface_set_material(0,finish)
	if rec.kind=="prototype":
		var k:String=rec.id.trim_suffix("_far")
		_batch(mesh,data.instances.get(k,[]),rec.id,0)
		return
	var collision:=PackedVector3Array()
	if info.contact>0:
		collision=_field(raw,start+count*4,int(info.contact),12,PackedVector3Array())
	_make(rec,mesh,collision)
	if rec.kind=="detail":trial_details.append(rec)

func parked_pose(p:Array)->Transform3D:
	# Least-squares supporting plane through the four actual tyre contacts.
	var center:=Vector3(p[0],p[1],p[2])
	var basis:=Basis(Vector3.UP,-p[4])
	var h:=.0
	var forward:=.0
	var across:=.0
	for side in [-1.,1.]:
		for axle in [-1.382,1.364]:
			var hub:Vector3=center+basis*Vector3(axle,0.,side*.843)*float(p[3])
			var y:=terrain_y(hub.x,hub.z)
			h+=y*.25
			forward+=y*signf(axle)/(2.*2.746*p[3])
			across+=y*side/(4.*.843*p[3])
	center.y=h+.009*forward-.004
	var dx:Vector3=(basis.x+Vector3.UP*forward).normalized()
	var dz:Vector3=(basis.z+Vector3.UP*across).normalized()
	var up:=dz.cross(dx).normalized()
	return Transform3D(Basis(dx,up,dx.cross(up)).scaled(Vector3.ONE*p[3]),center)

func _batch(mesh:ArrayMesh,placements:Array,key:String,mode:int):
	var cells:={}
	var vehicles:=key.begins_with("northcar_")
	var cell_size:=37. if vehicles else 34. if mode!=0 else 95.
	for p in placements:
		var cell:=Vector2i(floori(p[0]/cell_size),floori(p[2]/cell_size))
		if not cells.has(cell):cells[cell]=[]
		cells[cell].append(p)
	for group in cells.values():
		var mm:=MultiMesh.new()
		mm.transform_format=MultiMesh.TRANSFORM_3D
		mm.mesh=mesh
		mm.instance_count=group.size()
		for j in range(group.size()):
			var p:Array=group[j]
			var pose:=Basis(Vector3.UP,-p[4]).scaled(Vector3.ONE*p[3])
			mm.set_instance_transform(j,parked_pose(p) if vehicles else Transform3D(pose,Vector3(p[0],p[1],p[2])))
		var layer:=MultiMeshInstance3D.new()
		layer.multimesh=mm
		if key.ends_with("_far"):
			layer.visibility_range_begin=204. if mode==2 else 92.
			layer.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		layer.visibility_range_end=245. if key in ["lamp","avenue_light","plaza_light","bush","bench","curb_seat","goldleaf","gardenlamp","muhly_far"] else 790.
		if key.begins_with("lotus_"):
			layer.layers=2
			layer.visibility_range_end=128.
			layer.visibility_range_end_margin=8.
			layer.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		if key.begins_with("north"):layer.visibility_range_end=372
		if vehicles:
			layer.set_meta("far",key.ends_with("_far"))
			parked_layers.append(layer)
		if key.begins_with("northbike") or key=="northcycle":layer.visibility_range_end=257
		if key in ["tree","blossom","pine","muhly","willow"]:layer.visibility_range_end=92
		if mode==1:layer.visibility_range_end=204.
		if mode<0:basic_layers.append(layer)
		if mode>0:trial_layers.append(layer)
		add_child(layer)

func _canopy():
	flora.name="Flora"
	add_child(flora)
	flora.setup(self)
	flora.old_pine(self)
	for rec in trial_details:
		var item:Node3D=registry[rec.id]
		item.reparent(registry[rec.parent_id],true)
		trial_layers.append(item)
	set_trial(true)
	print("Facade groups ",trial_details.size())

func set_trial(enabled:bool):
	trial_on=enabled
	flora.quality(enabled)
	lakes.quality(enabled)
	if is_inside_tree() and DisplayServer.get_name()!="headless":
		var root:=get_viewport()
		var scale:=1. if enabled else LOW_SCALE
		root.scaling_3d_mode=Viewport.SCALING_3D_MODE_BILINEAR
		root.scaling_3d_scale=scale
		root.msaa_3d=Viewport.MSAA_2X if enabled else Viewport.MSAA_DISABLED
		if RenderingServer.get_current_rendering_method()!="gl_compatibility":
			root.screen_space_aa=Viewport.SCREEN_SPACE_AA_DISABLED if enabled else Viewport.SCREEN_SPACE_AA_FXAA
		RenderingServer.directional_shadow_atlas_set_size(4096 if enabled else 2048,false)
	_update_shadows()
	for layer in parked_layers:
		var split:=97. if enabled else 51.
		if layer.get_meta("far"):
			layer.visibility_range_begin=split
			layer.visibility_range_end=344. if enabled else 225.
		else:layer.visibility_range_end=split
	for node in basic_layers:node.visible=not enabled
	for node in trial_layers:
		if node.is_in_group("detail"):
			node.visible=node.get_parent().get_node_or_null("Override")==null
			# Keep the evidence-specific details at walking distance in
			# both presets; a mode switch must never delete an entrance.
			var detail:MeshInstance3D=node.get_child(0)
			var span:=detail.get_aabb().size.length()
			detail.visibility_range_end=maxf(160.,span*.59+104.) if enabled else maxf(88.,span*.63+52.)
			detail.visibility_range_end_margin=4.
		else:node.visible=enabled
	skin.set_shader_parameter("realism",enabled)
	hall.set_shader_parameter("realism",enabled)
	research.set_shader_parameter("realism",enabled)
	portal_stone.set_shader_parameter("realism",enabled)
	soil.set_shader_parameter("realism",enabled)
	quality_changed.emit(enabled)

# Use the same triangulation as the envelope. A convex prism per triangle
# leaves courtyards open, unlike one convex hull around the whole building.
func _enclosure(rec:Dictionary,body:StaticBody3D,faces:PackedVector3Array):
	if rec.has("roof_triangles"):
		_prisms(rec,body)
		for section in rec.get("upper_tiers",[]):
			_prisms(section,body)
		for piece in rec.get("ground_sections",[]):
			_prisms({"roof_triangles":piece,"base_y":rec.ground_base,"cap_y":rec.base_y},body)
	if not faces.is_empty():
		var surface:=ConcavePolygonShape3D.new()
		surface.backface_collision=true
		surface.set_faces(faces)
		var collider:=CollisionShape3D.new()
		collider.shape=surface
		body.add_child(collider)

func _prisms(rec:Dictionary,body:StaticBody3D):
	for t in rec.roof_triangles:
		var v:=PackedVector3Array()
		for p in t:
			v.append(Vector3(p[0],rec.base_y,p[1]))
			v.append(Vector3(p[0],rec.cap_y,p[1]))
		var collision:=CollisionShape3D.new()
		var hull:=ConvexPolygonShape3D.new()
		hull.margin=.006
		hull.points=v
		collision.shape=hull
		body.add_child(collision)

func _make(rec:Dictionary,mesh:ArrayMesh,faces:PackedVector3Array):
	var base := Node3D.new()
	base.name="Object_"+str(rec.id)
	base.set_meta("id",rec.id)
	base.set_meta("display_name",rec.name)
	for key in ["passage","court"]:
		if rec.kind!="building" or not rec.has(key):continue
		var opening:=PackedVector2Array()
		for p in rec[key]:opening.append(Vector2(p[0],p[1]))
		if not voids.has(rec.id):voids[rec.id]=[]
		voids[rec.id].append([opening,rec.base_y if key=="passage" else INF])
	if rec.has("cafe_front"):
		base.set_meta("cafe",Vector3(rec.cafe_front[0]-rec.pos[0],0,rec.cafe_front[1]-rec.pos[2]))
	for portal in rec.get("thresholds",[]):
		var apron:=PackedVector2Array()
		for p in portal.outline:apron.append(Vector2(p[0],p[1]))
		if not voids.has(rec.id):voids[rec.id]=[]
		voids[rec.id].append([apron,float(portal.ceiling)])
	base.add_to_group(rec.kind)
	add_child(base)
	base.position=Vector3(rec.pos[0],rec.pos[1],rec.pos[2])
	var geo := MeshInstance3D.new()
	geo.mesh=mesh
	base.add_child(geo)
	if rec.has("lobby_glass"):
		var glass:=StandardMaterial3D.new()
		glass.transparency=BaseMaterial3D.TRANSPARENCY_ALPHA
		glass.cull_mode=BaseMaterial3D.CULL_DISABLED
		glass.albedo_color=Color(.34,.548,.646,.239)
		glass.roughness=.185
		var glazing:=ImmediateMesh.new()
		glazing.surface_begin(Mesh.PRIMITIVE_TRIANGLES,glass)
		glazing.surface_set_normal(Vector3.RIGHT)
		for v in rec.lobby_glass:glazing.surface_add_vertex(Vector3(v[0],v[1],v[2]))
		glazing.surface_end()
		var panes:=MeshInstance3D.new()
		panes.mesh=glazing
		panes.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		geo.add_child(panes)
	if rec.kind=="liquid":lakes.add_sheet(self,rec,mesh,geo)
	if rec.id.begins_with("lake_") and rec.id!="lake_walk":geo.layers=2
	if rec.kind=="detail":geo.visibility_range_end=264.
	if rec.get("category","")=="woven":
		geo.material_override=woven
		geo.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		geo.visibility_range_end=257.
		geo.visibility_range_end_margin=24.
	if rec.id in ["motto-bed","south-urns","south-display"]:
		geo.visibility_range_end=147.
		geo.visibility_range_end_margin=9.
	if rec.id.begins_with("kerb-"):
		geo.visibility_range_end=184
		geo.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var body := StaticBody3D.new()
	base.add_child(body)
	body.name="Collider"
	body.collision_mask=0
	_enclosure(rec,body,faces)
	var parked:Dictionary=rec.get("parked_boxes",{})
	for index in rec.solids.size():
		var b:Array=rec.solids[index]
		var shape := BoxShape3D.new()
		shape.size=Vector3(b[3],b[4],b[5])
		var coll := CollisionShape3D.new()
		coll.shape=shape
		coll.position=Vector3(b[0],b[1],b[2])
		coll.rotation.y=-b[6]
		if not parked.is_empty() and parked.has(str(index)):
			var scale_factor:float=parked[str(index)]
			var origin:=base.position+coll.position
			var pose:=parked_pose([origin.x,origin.y,origin.z,scale_factor,b[6]])
			coll.basis=pose.basis.orthonormalized()
			coll.position=pose*Vector3(0.,.729,0.)-base.position
			coll.set_meta("parked",true)
		body.add_child(coll)
	for b in rec.signs:
		var label := Label3D.new()
		label.font=font
		label.font_size=144
		label.pixel_size=b[4]/144.
		label.text=b[0]
		label.outline_size=1
		label.modulate=Color.from_string(b[5],Color.WHITE)
		label.outline_modulate=label.modulate.darkened(.23)
		label.position=Vector3(b[1],b[2],b[3])
		label.rotation.y=-b[6]
		if b.size()>7:label.rotation.z=b[7]
		label.visibility_range_end=165
		base.add_child(label)
	registry[rec.id]=base
	if rec.has("stage"):_concert_plate(base,rec.stage)
	original[rec.id]=base.transform
	status[rec.id]=100.0

func _concert_plate(root:Node3D,levels:Array):
	root.add_child(event_deck)
	event_deck.name="Deck"
	event_deck.collision_layer=0
	event_deck.collision_mask=0
	var center:=Vector2(root.position.x,root.position.z)
	var half:=Vector2(levels[3],levels[4])
	deck={"inner":Vector2(levels[0],levels[1]),"outer":half,"area":Rect2(center-half,half*2.),
		  "level":root.position.y+levels[2],"height":levels[2],"center":center}
	var v:=PackedVector3Array()
	for k in 96:
		var n:=Vector2.from_angle(TAU*k/96.)
		for ring in [0,1]:
			var p:Vector2=n*(half if ring==0 else deck.inner)
			v.append(Vector3(p.x,.0 if ring==0 else levels[2],p.y))
	var shape:=ConvexPolygonShape3D.new()
	shape.points=v
	shape.margin=.001
	var node:=CollisionShape3D.new()
	node.shape=shape
	event_deck.add_child(node)

func _show(id:String,enabled:bool):
	var base:Node3D=registry[id]
	base.visible=enabled
	base.get_node("Collider").collision_layer=1 if enabled else 0
	if id=="174335473":registry.dome.get_node("Collider").collision_layer=1 if enabled else 0

func set_event(id:String):
	if not id in EVENTS: return
	for key in EVENTS:
		if key!="":_show(key,key==id)
	active_event=id
	if event_deck.is_inside_tree():event_deck.collision_layer=2 if id=="concert" else 0
	event_changed.emit(id)

func set_building_pose(id:String,at:Vector2,yaw_radians:float) -> bool:
	if not registry.has(id) or not registry[id].is_in_group("building"):return false
	var b:Node3D=registry[id]
	b.position=Vector3(at.x,land_height(at.x,at.y),at.y)
	b.rotation.y=yaw_radians
	_emit_change(id)
	return true

func damage(id:String,amount:float) -> bool:
	if not registry.has(id) or not registry[id].is_in_group("building"):return false
	status[id]=clampf(status[id]-maxf(amount,0),0,100)
	_show(id,status[id]>0)
	_emit_change(id)
	return true

func reset_building(id:String):
	if not registry.has(id) or not registry[id].is_in_group("building"):return
	registry[id].transform=original[id]
	status[id]=100.0
	_show(id,true)
	_emit_change(id)

func inside_building(pos:Vector3)->bool:
	for id in outlines:
		if id=="gate" or not registry[id].visible:continue
		var pivot:Vector3=original[id].origin
		var pt:Vector3=registry[id].transform.affine_inverse()*pos+pivot
		var plan:=Vector2(pt.x,pt.z)
		if not Geometry2D.is_point_in_polygon(plan,outlines[id]):continue
		var free:=false
		for opening in voids.get(id,[]):
			if pt.y-pivot.y<opening[1] and Geometry2D.is_point_in_polygon(plan,opening[0]):
				free=true
				break
		if free:continue
		return true
	return false

func _chart_openings(id:String):
	var outlines2:=[]
	var base:Node3D=registry[id]
	if base.visible:
		var transform0:Transform3D=base.transform*original[id].affine_inverse()
		for opening in voids.get(id,[]):
			var poly:=[]
			for pt in opening[0]:
				var v:=transform0*Vector3(pt.x,0,pt.y)
				poly.append([v.x,v.z])
			outlines2.append(poly)
	data.map.voids[id]=outlines2

func _emit_change(id:String):
	var base:Node3D=registry[id]
	if outlines.has(id):
		var result:=[]
		if base.visible:
			for p in outlines[id]:
				var v:Vector3=base.transform*original[id].affine_inverse()*Vector3(p.x,0,p.y)
				result.append([v.x,v.z])
		data.map.buildings[data.map.ids.find(id)]=result
		if voids.has(id):_chart_openings(id)
	building_changed.emit(id,{"hp":status[id],"transform":base.transform,"visible":base.visible})

func set_surroundings(enabled:bool):
	skyline.visible=enabled
	soil.set_shader_parameter("town",enabled)

func set_climate(index:int,is_night:bool):
	season=posmod(index,4)
	dark=is_night
	flora.climate(season,dark)
	lakes.climate(season,dark)
	for material in [soil,skin,sky,granite,hall,research,portal_stone,outer_material]:
		material.set_shader_parameter("season",float(season))
		material.set_shader_parameter("dark",float(dark))
	var snow := season==3
	sun.light_energy=.32 if dark else .859 if snow else 1.45
	sun.shadow_opacity=.431 if snow else .947 if dark else .897
	env.ambient_light_energy=.48 if dark else .817 if snow else .435
	# Match shadowed sunlight in Compatibility's additional light pass.
	# Snow reflects enough light that it needs less sun and sky fill.
	if RenderingServer.get_current_rendering_method()=="gl_compatibility" and sun.shadow_enabled:
		sun.light_energy=.056 if dark else .08 if snow else .23
		sun.shadow_opacity=.57 if snow else .91 if dark else .883
		if snow and not dark:env.ambient_light_energy=.737
	sun.light_color=Color("9eaeec") if dark else Color("e6edf5" if snow else "ffefd8")
	sun.rotation_degrees=Vector3(-36 if not snow else -29,32,0)
	env.ambient_light_color=Color("526285") if dark else Color("d5dce5" if snow else "bcd4ee")
	env.fog_light_color=Color("394766") if dark else Color("e3edf4" if snow else "87b8dc")
	env.fog_density=.000222 if snow else .000105
	env.fog_sky_affect=.39 if snow else .147
	sky.set_shader_parameter("sun_axis",sun.global_basis.z)
	for l in lights:l.visible=dark
	climate_changed.emit(season,dark)

func _update_shadows():
	var cutoff:=364. if high_view else 115.
	sun.directional_shadow_max_distance=cutoff if trial_on else (262. if high_view else 82.)
	sun.shadow_normal_bias=.62 if high_view else 1.25
	sun.directional_shadow_mode=DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS
	sun.directional_shadow_split_1=.346 if high_view else .217

func update_view(camera_pos: Vector3):
	audience.update_view(camera_pos)
	var agl:=camera_pos.y-terrain_y(camera_pos.x,camera_pos.z)
	var far_view:=agl>(32.0 if high_view else 45.0)
	if high_view!=far_view:
		high_view=far_view
		_update_shadows()

func nearby_lamps(camera_pos:Vector3):
	if not dark:return
	var near: Array[Vector3]=[]
	for v in lamp_positions:
		if v.distance_squared_to(camera_pos)<2600:near.append(v)
	near.sort_custom(func(a,b):return a.distance_squared_to(camera_pos)<b.distance_squared_to(camera_pos))
	for k in range(lights.size()):
		lights[k].visible=k<near.size() and (trial_on or k<3)
		if k<near.size():lights[k].position=near[k]

# Physical backstop for bodies moving faster than a walking step. No
# MeshInstance3D or interaction target: the map boundary is not a fence.
func _playable_limits(points:Array):
	var limit:=StaticBody3D.new()
	limit.name="CampusLimit"
	limit.collision_mask=0
	add_child(limit)
	for j in range(1,points.size()):
		var a:=Vector2(points[j-1][0],points[j-1][1])
		var b:=Vector2(points[j][0],points[j][1])
		var span:=a.distance_to(b)
		if span<.001:continue
		var mid:=(a+b)*.5
		# Preserve the elevated photo positions beyond the south gate.
		# Campus._inside_boundary still limits flight to that small pocket.
		var top:=380.
		if mid.y>=430. and absf(mid.x)<15.01:
			top=land_height(mid.x,mid.y)+4.5
		var lower:=-32.
		var panel:=CollisionShape3D.new()
		var shape:=BoxShape3D.new()
		shape.size=Vector3(span+.12,top-lower,.12)
		panel.shape=shape
		panel.rotation.y=-(b-a).angle()
		panel.position=Vector3(mid.x,(top+lower)*.5,mid.y)
		limit.add_child(panel)

func _ready():
	woven.shader=preload("res://scripts/woven.gdshader")
	skin.shader=preload("res://scripts/surface.gdshader")
	portal_stone.shader=skin.shader
	portal_stone.set_shader_parameter("gate_lighting",true)
	hall.shader=skin.shader
	research.shader=skin.shader
	research.set_shader_parameter("research_lighting",true)
	hall.set_shader_parameter("facade_wash",true)
	data=JSON.parse_string(FileAccess.get_file_as_string("res://data/world.json"))
	var render:Dictionary=JSON.parse_string(FileAccess.get_file_as_string("res://data/render.json"))
	assert(render.schema==1)
	var stream:=FileAccess.open("res://data/render.bin",FileAccess.READ)
	_land(stream,render.ground)
	_playable_limits(data.map.walkable)
	lakes.name="Water"
	add_child(lakes)
	granite.shader=preload("res://scripts/inscribed.gdshader")
	var ink:=FileAccess.get_file_as_bytes("res://data/inscription.bin")
	var field:=Image.create_from_data(660,120,false,Image.FORMAT_R8,ink)
	field.generate_mipmaps()
	granite.set_shader_parameter("inscription",ImageTexture.create_from_image(field))
	for rec in data.nodes:
		if rec.kind=="prototype" and flora.TYPES.has(rec.id.trim_suffix("_far")):continue
		_draw(stream,rec,render.draws[rec.id])
	stream.close()
	decks.setup(self)
	doors.setup(self)
	_canopy()
	# Parent the architectural crown so pose / visibility follow its ground building.
	registry.dome.reparent(registry["174335473"],true)
	registry.dome.remove_from_group("building")
	rooms.setup(self)
	for j in data.map.ids.size():
		var pts:=PackedVector2Array()
		for p in data.map.buildings[j]:pts.append(Vector2(p[0],p[1]))
		outlines[data.map.ids[j]]=pts
	data.map.voids={}
	for id in voids:_chart_openings(id)
	set_event("")
	var weather:=WorldEnvironment.new()
	env.background_mode=Environment.BG_SKY
	sky.shader=preload("res://scripts/skydome.gdshader")
	env.sky=Sky.new()
	env.sky.radiance_size=Sky.RADIANCE_SIZE_64
	env.sky.sky_material=sky
	env.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR
	env.reflected_light_source=Environment.REFLECTION_SOURCE_SKY
	env.fog_enabled=true
	env.tonemap_mode=Environment.TONE_MAPPER_FILMIC
	env.tonemap_white=2.1
	weather.environment=env
	add_child(weather)
	add_child(sun)
	sun.shadow_enabled=true
	_update_shadows()
	sun.shadow_bias=.045
	sun.shadow_normal_bias=1.25
	var posts:=StaticBody3D.new()
	posts.name="LampPosts"
	posts.collision_mask=0
	add_child(posts)
	for kind in data.fixtures:
		var offset:Array=data.fixtures[kind]
		for p in data.instances.get(kind,[]):
			var pos:=Vector3(p[0],p[1],p[2])
			var foot:=CollisionShape3D.new()
			var stem:=CylinderShape3D.new()
			stem.radius=.117*p[3]
			stem.height=offset[1]*p[3]
			foot.shape=stem
			foot.position=pos+Vector3.UP*stem.height*.5
			posts.add_child(foot)
			lamp_positions.append(pos+Vector3(offset[0],offset[1],0).rotated(Vector3.UP,-p[4])*p[3])
	for j in range(6):
		var lamp:=OmniLight3D.new()
		lamp.omni_range=15.5
		lamp.light_color=Color("ffd290")
		lamp.light_energy=7.3
		add_child(lamp)
		lights.append(lamp)
	lakes.start()
	add_child(audience)
	audience.setup(self)
	set_climate(1,false)

## Replace visual assets or register handlers by stable ID without changing the serialized layout.
## Inputs are trusted project-local scenes. Keep the existing colliders until a replacement is supplied.
func replace_visual(id:String,scene:PackedScene) -> bool:
	if not registry.has(id) or scene==null:return false
	var item:=scene.instantiate()
	if not item is Node3D:
		item.free()
		return false
	var root:Node3D=registry[id]
	var prior:=root.get_node_or_null("Override")
	if prior!=null:
		root.remove_child(prior)
		prior.queue_free()
	for part in root.get_children():
		if part is MeshInstance3D or part is Label3D or part is OccluderInstance3D or part.is_in_group("detail"):part.hide()
	item.name="Override"
	root.add_child(item)
	return true

func inspect_at(cam:Camera3D,reach:=85.0) -> Dictionary:
	var ray:=PhysicsRayQueryParameters3D.create(cam.global_position,cam.global_position-cam.global_basis.z*reach,1)
	var found=get_world_3d().direct_space_state.intersect_ray(ray)
	if found.is_empty():return {}
	var obj=found.collider.get_parent()
	if not obj.has_meta("id"):return {}
	var id:String=obj.get_meta("id")
	var title:String=obj.get_meta("display_name")
	if obj.has_meta("cafe"):
		var local:Vector3=obj.to_local(found.position)-obj.get_meta("cafe")
		if local.y>=-.3 and local.y<6.74 and abs(local.z)<13 and abs(local.x)<12:
			title="窝窝咖啡"
	return {"id":id,"name":title,"position":found.position,"hp":status[id]}
