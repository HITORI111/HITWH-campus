extends Node3D
## Per-basin floor, reflective surface and ripples. The height texture is
## for rendering only; the player samples the actual triangle height.
const DRY:=-1000.
var frozen_pair:=-1000.
const WATER_SHADER=preload("res://scripts/pond.gdshader")
const RINGS:=8
var world
var basins:Array[Dictionary]=[]
var mirror:SubViewport
var lens:Camera3D
var reflected:=DRY
var turn:=0
var clock_time:=0.
var next_update:=-1.
var last_pose:=Transform3D.IDENTITY
var last_eye:=Vector3.ZERO
var ripple:=PackedVector4Array()
var react:=PackedVector4Array()
var updates:=0
var pointer:=0
var avatar_last:=Vector3.INF
const MOTION:=preload("res://scripts/water_motion.gd")
var surface_kind:=""
var mirrored_enabled:=true
var scenery
var sight_check:=-1.
var sight_point:=Vector3.INF
var sight_heading:=Vector3.ZERO
var closest_level:=DRY

func add_sheet(w,rec:Dictionary,mesh:ArrayMesh,instance:MeshInstance3D):
	world=w
	var material:=ShaderMaterial.new()
	material.shader=WATER_SHADER
	var dims:=Vector2i(int(rec["size"][0]),int(rec["size"][1]))
	var stream:=FileAccess.open("res://data/basins.bin",FileAccess.READ)
	stream.seek(int(rec.texture_offset))
	var data:=stream.get_buffer(int(rec.texture_length)).decompress(dims.x*dims.y*3,FileAccess.COMPRESSION_DEFLATE)
	var texture:=ImageTexture.create_from_image(Image.create_from_data(dims.x,dims.y,false,Image.FORMAT_RGB8,data))
	var b:Array=rec.bounds
	var area:=Rect2(b[0],b[1],b[2],b[3])
	var lotus:bool=rec.water_id in ["107492615","142930345"]
	var swan:bool=rec.water_id=="1262432761"
	if lotus:frozen_pair=rec.level
	material.set_shader_parameter("area",Vector4(b[0],b[1],b[2],b[3]))
	material.set_shader_parameter("levels",texture)
	material.set_shader_parameter("traits",Vector3(1. if lotus else 0.,1. if swan else 0.,rec.level))
	instance.layers=2
	instance.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mesh.surface_set_material(0,material)
	basins.append({"rect":area,"id":rec.water_id,"level":rec.level,"material":material,
		"mesh":instance,"max_depth":rec.maximum,"deep":Vector2(rec.deep_point[0],rec.deep_point[1])})

func start():
	ripple.resize(RINGS)
	ripple.fill(Vector4(0.,0.,-100.,.0))
	react.resize(4)
	react.fill(Vector4(.0,.0,.0,.0))
	if DisplayServer.get_name()=="headless":return
	mirror=SubViewport.new()
	mirror.name="PlanarReflection"
	mirror.size=Vector2i(512,320)
	mirror.own_world_3d=true
	mirror.disable_3d=false
	mirror.render_target_update_mode=SubViewport.UPDATE_DISABLED
	mirror.msaa_3d=Viewport.MSAA_DISABLED
	mirror.screen_space_aa=Viewport.SCREEN_SPACE_AA_DISABLED
	mirror.mesh_lod_threshold=3.2
	mirror.gui_disable_input=true
	mirror.positional_shadow_atlas_size=0
	add_child(mirror)
	scenery=preload("res://scripts/reflection_set.gd").new()
	mirror.add_child(scenery)
	scenery.setup(world)
	lens=Camera3D.new()
	lens.name="MirrorCamera"
	lens.near=.084
	lens.far=334.
	mirror.add_child(lens)
	lens.current=true
	for zone in basins:zone.material.set_shader_parameter("scenery",mirror.get_texture())

func _exit_tree():
	for zone in basins:zone.material.set_shader_parameter("scenery",null)

func climate(index:int,is_night:bool):
	for zone in basins:
		zone.material.set_shader_parameter("season",float(index))
		zone.material.set_shader_parameter("night",float(is_night))
	next_update=-1.
	sight_check=-1.

func quality(high:bool):
	mirrored_enabled=high
	if not high:cancel_mirror()
	next_update=-1.
	sight_check=-1.

func cancel_mirror():
	if reflected==DRY:return
	reflected=DRY
	if mirror:mirror.render_target_update_mode=SubViewport.UPDATE_DISABLED
	for item in basins:item.material.set_shader_parameter("use_mirror",false)

func level_at(x:float,z:float)->float:
	if not world.water(x,z):return DRY
	var p:=Vector2(x,z)
	for item in basins:
		if item.rect.has_point(p):return item.level
	return DRY

func basin_at(p:Vector2)->String:
	if not world.water(p.x,p.y):return ""
	for item in basins:
		if item.rect.has_point(p):return item.id
	return ""

func floor_level(x:float,z:float)->float:
	var land:float=world.terrain_y(x,z)
	if world.season!=3:return land
	var level:=level_at(x,z)
	if level==DRY:return land
	# Shallow mixed ice along the margin, a deeper open lead in the
	# interior. It follows the same smooth band as the winter shader.
	var depth:=maxf(0.,level-land)
	# The winter aerial shows continuous snow over the two main basins.
	# The separate swan pond retains a lead, visible in snow 43 and 49.
	if absf(level-frozen_pair)<.002 and depth>.006:return level+.016
	var crust:=1.-smoothstep(.82,1.515,depth)
	return lerpf(land,level+.016,crust) if depth>.006 else land

func depth_at(x:float,z:float)->float:
	var level:=level_at(x,z)
	if level==DRY:return 0.
	return maxf(.0,level-floor_level(x,z))

func wet_floor(x:float,z:float)->float:
	var land:=floor_level(x,z)
	var surface:=level_at(x,z)
	if surface==DRY:return land
	return maxf(land,surface-MOTION.DRAFT)

func add_ring(spot:Vector3,strength:float):
	ripple[pointer]=Vector4(spot.x,spot.z,clock_time,strength)
	pointer=(pointer+1)%RINGS

func trail(idx:int,point:Vector3,speed:Vector2):
	if idx<react.size():react[idx]=Vector4(point.x,point.z,speed.x,speed.y)

func avatar(p:Vector3,waterline:float,boost:bool):
	if waterline<.023:
		avatar_last=Vector3.INF
		return
	if not avatar_last.is_finite() or p.distance_squared_to(avatar_last)>.52:
		add_ring(p,.98 if boost else .716)
		avatar_last=p

func _visible(sheet:Dictionary,eye:Vector3,forward:Vector3,dist:float,camera:Camera3D)->bool:
	# A lake below a raised terrace is often in front of the lens but
	# entirely hidden by the pavement. Test the actual view, not the presence
	# of water in a broad box. Never perform this for a swimmer.
	if dist<3.3 and world.water(eye.x,eye.z):return true
	var space:=get_world_3d().direct_space_state
	# Estimate actual *screen area* geometrically. A distant sliver of
	# water at a corner should not incur another scene render. An 11 x 9
	# grid is spread over the frustum and clipped to this basin's plane.
	var area:Rect2=sheet.rect
	var tau_y:=tan(.5*deg_to_rad(camera.fov))
	var extent:Vector2=camera.get_viewport().get_visible_rect().size
	var tau_x:=tau_y*extent.x/extent.y
	var right:=camera.global_basis.x*tau_x
	var up:=camera.global_basis.y*tau_y
	var hits:=0
	var required:=2 if dist<=4. else 4
	var altitude:float=eye.y-sheet.level
	for j in [0.,-.17,-.36,-.54,-.73,-.93,.21,.52,.83]:
		var ray:Vector3=forward+up*j
		for k in [0.,.169,-.169,.352,-.352,.543,-.543,.719,-.719,.901,-.901]:
			var d:Vector3=ray+right*k
			if d.y>=-.02:continue
			var run:float=-altitude/d.y
			if run>130.:continue
			var point:=eye+d*run
			if not area.has_point(Vector2(point.x,point.z)) or not world.water(point.x,point.z):continue
			var query:=PhysicsRayQueryParameters3D.create(eye,point+Vector3.UP*.069,3)
			if not space.intersect_ray(query).is_empty():continue
			hits+=1
			if hits>=required:return true
	return false

func _choose_level(eye:Vector3,forward:Vector3,camera:Camera3D)->float:
	if clock_time<sight_check and sight_point.distance_squared_to(eye)<1.9 and forward.dot(sight_heading)>.983:return closest_level
	sight_point=eye
	sight_heading=forward
	sight_check=clock_time+.252
	var p:=Vector2(eye.x,eye.z)
	var active:=DRY
	var closest:=92.
	for item in basins:
		var r:Rect2=item.rect
		if world.season==3 and absf(item.level-frozen_pair)<.002:continue
		if eye.y<item.level+.024 or eye.y>item.level+49.:continue
		var distance_xy:=p.distance_to(p.clamp(r.position,r.end))
		if distance_xy>68.:continue
		var c:=r.get_center()
		var offset:=Vector3(c.x,item.level,c.y)-eye
		if forward.dot(offset)<-r.size.length()*.54:continue
		var weight:=distance_xy+.114*offset.length()-.181*forward.dot(offset)
		if weight<closest and _visible(item,eye,forward,distance_xy,camera):
			active=item.level
			closest=weight
	closest_level=active
	return active

func update_reflection(camera:Camera3D,step:float):
	clock_time+=step
	if not mirror or not lens:return
	var eye:=camera.global_position
	var pose:=camera.global_transform
	turn+=1
	var level:=_choose_level(eye,-pose.basis.z,camera) if mirrored_enabled else DRY
	for item in basins:
		var r:Rect2=item.rect
		if not r.grow(340.).has_point(Vector2(eye.x,eye.z)):continue
		item.material.set_shader_parameter("seconds",clock_time)
		item.material.set_shader_parameter("rings",ripple)
		if item.id=="1262432761":item.material.set_shader_parameter("tracks",react)
	if level==DRY:
		cancel_mirror()
		return
	var fast:=eye.distance_squared_to(last_eye)>.14 or last_pose.basis.z.dot(pose.basis.z)<.996
	if level==reflected and clock_time<next_update and (not fast or clock_time<next_update-.049):return
	var d:=eye.y-level
	var flip:=Basis(Vector3.RIGHT,Vector3.DOWN,Vector3.BACK)
	var reflected_pose:=Transform3D(flip*pose.basis*flip,eye-Vector3.UP*(2.*d))
	var shape:=camera.get_viewport().get_visible_rect().size
	var aspect:float=shape.x/maxf(1.,shape.y)
	var desired:=Vector2i(clampi(roundi(330.*aspect),360,712),330)
	if mirror.size!=desired:mirror.size=desired
	lens.global_transform=reflected_pose
	lens.fov=camera.fov
	var cone:=tan(deg_to_rad(lens.fov)*.5)
	for item in basins:
		var show:bool=absf(item.level-level)<.001
		var mat:ShaderMaterial=item.material
		mat.set_shader_parameter("use_mirror",show)
		if not show:continue
		mat.set_shader_parameter("mirror_position",reflected_pose.origin)
		mat.set_shader_parameter("mirror_right",reflected_pose.basis.x)
		mat.set_shader_parameter("mirror_up",reflected_pose.basis.y)
		mat.set_shader_parameter("mirror_forward",-reflected_pose.basis.z)
		mat.set_shader_parameter("projection_scale",Vector2(.5/(cone*aspect),-.5/cone))
	mirror.render_target_update_mode=SubViewport.UPDATE_ONCE
	scenery.update(level)
	last_pose=pose
	last_eye=eye
	reflected=level
	updates+=1
	next_update=clock_time+(.046 if fast else .093)
