extends RefCounted
## Off-axis view through the actual aperture. The far camera has the
## player's eye as origin, and the doorway as its asymmetric near plane.
## Its mask cannot include the door or the portal, so there is no recursion.
const MODEL:=preload("res://scripts/indoor_model.gd")
var view:SubViewport
var lens:Camera3D
var surface:MeshInstance3D
var picture:StandardMaterial3D
var width:float
var height:float
var was_active:=false
var last_size:=0

func create(model):
	if DisplayServer.get_name()=="headless":return
	width=model.layout.entry[0]
	height=model.layout.entry[1]
	view=SubViewport.new()
	view.disable_3d=false
	view.handle_input_locally=false
	view.gui_disable_input=true
	view.render_target_update_mode=SubViewport.UPDATE_DISABLED
	view.size=Vector2i(288,288)
	model.root.add_child(view)
	lens=Camera3D.new()
	lens.keep_aspect=Camera3D.KEEP_HEIGHT
	lens.current=true
	view.add_child(lens)
	picture=StandardMaterial3D.new()
	picture.shading_mode=BaseMaterial3D.SHADING_MODE_UNSHADED
	picture.disable_fog=true
	picture.albedo_texture=view.get_texture()
	var quad:=QuadMesh.new()
	quad.size=Vector2(width+.018,height+.017)
	quad.material=picture
	surface=model._draw(model.root,quad,MODEL.TRANSOM)
	surface.position.y=height*.5
	surface.visible=false

func update(cam:Camera3D,model,inside:bool):
	if view==null:return
	var entry:Transform3D=model.root.global_transform
	if inside:entry.basis=entry.basis.rotated(Vector3.UP,PI)
	var eye:Vector3=entry.affine_inverse()*cam.global_position
	var depth:=maxf(.025,eye.z)
	var to_center:Vector3=cam.global_position-surface.global_position
	var active:=eye.z>-.015 and depth<(18. if inside else 11.) and to_center.dot(cam.global_basis.z)>-1.72
	if not active:
		if was_active:
			surface.visible=false
			view.render_target_update_mode=SubViewport.UPDATE_DISABLED
		was_active=false
		return
	var limit:=720 if model.source.trial_on else 432
	var height_px:=clampi(ceili(limit*3./maxf(1.,to_center.length())/72.)*72,144,limit)
	if height_px!=last_size:
		view.size=Vector2i(roundi(height_px*width/height),height_px)
		last_size=height_px
	surface.visible=true
	surface.rotation.y=PI if inside else .0
	lens.cull_mask=MODEL.OUTSIDE if inside else MODEL.ROOM
	lens.global_transform=Transform3D(entry.basis,cam.global_position)
	lens.set_frustum(height,Vector2(-eye.x,height*.5-eye.y),depth,1500. if inside else 100.)
	view.render_target_update_mode=SubViewport.UPDATE_ALWAYS
	was_active=true

func dispose():
	if picture!=null:picture.albedo_texture=null
	if is_instance_valid(view):view.free()
	view=null
	surface=null
	picture=null
	lens=null

static func lobby_frame(host:Node3D,pose:Transform3D,title:String,font:Font)->Node3D:
	# An idle side door must read as a door, even before the wing loads.
	# Original wall and manual through doors retain their own collisions.
	var base:=Node3D.new()
	host.add_child(base)
	base.global_transform=pose
	var data:=[]
	for s in [-1.,1.]:
		data.append([s*1.025,1.25,.058,.126,2.49,.128,"4f636d"])
		data.append([s*.481,1.213,.022,.956,2.436,.037,"365665"])
		data.append([s*.483,.292,.054,.931,.558,.049,"28444f"])
		data.append([s*.483,1.087,.064,.93,.066,.046,"c6d5ce"])
		data.append([s*.483,.124,.062,.937,.158,.066,"73878e"])
		data.append([s*.029,1.229,.058,.051,2.431,.075,"718187"])
		data.append([s*.123,1.188,.111,.035,.534,.047,"dde1dc"])
	data.append([0.,2.473,.077,2.143,.128,.162,"52656a"])
	data.append([0.,2.813,.056,1.631,.402,.159,"254559"])
	for spec in data:
		var item:=MeshInstance3D.new()
		var mesh:=BoxMesh.new()
		mesh.size=Vector3(spec[3],spec[4],spec[5])
		var paint:=StandardMaterial3D.new()
		paint.albedo_color=Color(spec[6])
		mesh.material=paint
		item.mesh=mesh
		item.position=Vector3(spec[0],spec[1],spec[2])
		item.visibility_range_end=23.
		item.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		base.add_child(item)
	var plaque:=Label3D.new()
	plaque.font=font
	plaque.font_size=84
	plaque.pixel_size=.00224
	plaque.outline_size=0
	plaque.position=Vector3(0,2.808,.148)
	plaque.text=title
	plaque.visibility_range_end=22.
	base.add_child(plaque)
	return base

static func warmup(site:Node):
	# Compile the two indoor pipelines and the door's viewport material on
	# a tiny offscreen surface while the initial campus frame is drawn.
	# No room, collision or game camera is needed to prime the pipelines.
	if DisplayServer.get_name()=="headless":return
	var tile:=SubViewport.new()
	tile.size=Vector2i(24,24)
	tile.own_world_3d=true
	tile.render_target_update_mode=SubViewport.UPDATE_ONCE
	site.add_child(tile)
	var cam:=Camera3D.new()
	cam.position.z=2.8
	tile.add_child(cam)
	var texture:=ImageTexture.create_from_image(Image.create_empty(1,1,false,Image.FORMAT_RGB8))
	var arrays:=[]
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX]=PackedVector3Array([Vector3(-.32,-.44,0),Vector3(0,.44,0),Vector3(.32,-.44,0)])
	arrays[Mesh.ARRAY_NORMAL]=PackedVector3Array([Vector3.BACK,Vector3.BACK,Vector3.BACK])
	arrays[Mesh.ARRAY_COLOR]=PackedColorArray([Color(1,1,1,0),Color(1,1,1,0),Color(1,1,1,0)])
	for i in 3:
		var mesh:=ArrayMesh.new()
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
		if i<2:
			var shade:=ShaderMaterial.new()
			shade.shader=MODEL.PAINT if i==0 else MODEL.GLASS
			if i==0:
				shade.set_shader_parameter("limits",Vector4(0,0,1,1))
				shade.set_shader_parameter("decks",1.)
				shade.set_shader_parameter("to_room",Transform3D.IDENTITY)
				shade.set_shader_parameter("baked",texture)
			mesh.surface_set_material(0,shade)
		else:
			var flat:=StandardMaterial3D.new()
			flat.shading_mode=BaseMaterial3D.SHADING_MODE_UNSHADED
			flat.disable_fog=true
			flat.albedo_texture=texture
			mesh.surface_set_material(0,flat)
		var node:=MeshInstance3D.new()
		node.mesh=mesh
		node.position.x=i-1
		tile.add_child(node)
		if i==0:
			var multi:=MultiMesh.new()
			multi.transform_format=MultiMesh.TRANSFORM_3D
			multi.mesh=mesh
			multi.instance_count=1
			multi.set_instance_transform(0,Transform3D(Basis.IDENTITY,Vector3(0,.93,0)))
			var batch:=MultiMeshInstance3D.new()
			batch.multimesh=multi
			tile.add_child(batch)
	RenderingServer.frame_post_draw.connect(tile.queue_free,CONNECT_ONE_SHOT)

static func idle_portal(host:Node3D,pose:Transform3D,w:float,h:float,caption:String,font:Font)->Node3D:
	# A glass threshold must already be visible before the interactive room
	# is streamed. The static surround remains after its leaves are replaced.
	var surround:=Node3D.new()
	host.add_child(surround)
	surround.global_transform=pose
	var pair:=Node3D.new()
	surround.add_child(pair)
	var clear:=caption.is_empty()
	var parts:=[]
	var grey:=Color("35444a")
	var trim:=Color("a8b3b1")
	for side in [-1.,1.]:
		parts.append([surround,Vector3(side*(w*.5+.052),h*.5,-.042),Vector3(.103,h,.173),grey])
		parts.append([pair,Vector3(side*w*.25,h*.5,0),Vector3(w*.5-.053,h-.093,.017),
			Color(.286,.424,.475,.245) if clear else Color("385560")])
		parts.append([pair,Vector3(side*.028,h*.5,.016),Vector3(.056,h,.046),grey])
		parts.append([pair,Vector3(side*.119,1.19,.064),Vector3(.036,.636,.04),trim])
		for y in [.879,1.493]:parts.append([pair,Vector3(side*.119,y,.034),Vector3(.047,.043,.074),grey])
	for y in [.056,h-.047]:
		parts.append([pair,Vector3(0,y,.016),Vector3(w,.092,.051),grey])
	parts.append([pair,Vector3(0,1.083,.024),Vector3(w,.054,.019),Color("306577")])
	parts.append([surround,Vector3(0,h+.061,-.047),Vector3(w+.214,.122,.204),grey])
	if not clear:
		for s in [-1.,1.]:
			parts.append([surround,Vector3(s*(w*.5+.152),h*.5,-.112),Vector3(.157,h,.46),trim])
		parts.append([surround,Vector3(0,h+.327,-.107),Vector3(w+.463,.442,.396),Color("244e56")])
		parts.append([surround,Vector3(0,h+.604,.192),Vector3(w+.872,.113,1.003),trim])
		var signboard:=Label3D.new()
		signboard.font=font
		signboard.text=caption
		signboard.pixel_size=.232/92.
		signboard.font_size=92
		signboard.position=Vector3(0,h+.33,.107)
		signboard.outline_size=0
		surround.add_child(signboard)
	var paints:={}
	for part in parts:
		var color:Color=part[3]
		if not paints.has(color):
			var paint:=StandardMaterial3D.new()
			paint.albedo_color=color
			if color.a<1.:paint.transparency=BaseMaterial3D.TRANSPARENCY_ALPHA
			paint.roughness=.235
			paints[color]=paint
		var item:=MeshInstance3D.new()
		var mesh:=BoxMesh.new()
		mesh.size=part[2]
		mesh.material=paints[color]
		item.mesh=mesh
		item.position=part[1]
		item.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		part[0].add_child(item)
	return pair
