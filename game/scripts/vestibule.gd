extends RefCounted
## A door pair belongs to its parent building. Distances are local metres.
## The slide, sensor and delay are gameplay choices, not site measurements.
const SENSOR_Z:=4.35
const SENSOR_X:=1.68
const HOLD:=.57
var pairs:Array[Dictionary]=[]
var materials:Dictionary={}

func _part(body:StaticBody3D,size:Vector3,p:Vector3,color:Color):
	var item:=MeshInstance3D.new()
	var mesh:=BoxMesh.new()
	mesh.size=size
	if not materials.has(color):
		var mat:=StandardMaterial3D.new()
		mat.albedo_color=color
		mat.roughness=.31
		if color.a<1.:
			mat.transparency=BaseMaterial3D.TRANSPARENCY_ALPHA
			mat.metallic=.06
			mat.roughness=.135
		else:mat.metallic=.43
		materials[color]=mat
	mesh.material=materials[color]
	item.mesh=mesh
	item.position=p
	item.visibility_range_end=108.
	item.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	body.add_child(item)

func _leaf(frame:Node3D,side:float,width:float,h:float)->StaticBody3D:
	# Move the glass, frame, handle and physical barrier together.
	var body:=StaticBody3D.new()
	body.collision_mask=0
	frame.add_child(body)
	var collision:=CollisionShape3D.new()
	var shape:=BoxShape3D.new()
	shape.size=Vector3(width,h,.09)
	collision.shape=shape
	collision.position.y=h*.5
	body.add_child(collision)
	var metal:=Color("44535a")
	var trim:=Color("bdc6c7")
	_part(body,Vector3(width-.076,h-.164,.023),Vector3(0,h*.5+.032,0),Color(.31,.51,.57,.32))
	for edge in [-1.,1.]:
		_part(body,Vector3(.047,h,.074),Vector3(edge*(width-.047)*.5,h*.5,0),metal)
		_part(body,Vector3(.032,.615,.035),Vector3(-side*(width*.5-.13),1.142,edge*.068),trim)
	_part(body,Vector3(width,.117,.079),Vector3(0,.0585,0),metal)
	_part(body,Vector3(width,.066,.079),Vector3(0,h-.033,0),metal)
	_part(body,Vector3(width-.092,.066,.027),Vector3(0,1.132,0),Color("d4dacb"))
	return body

func setup(world):
	for record in world.data.nodes:
		if not record.has("vestibule"):continue
		var spec:Dictionary=record.vestibule
		var parent:Node3D=world.registry[record.id]
		var width:float=spec.opening*.5
		for origin in spec.doors:
			var frame:=Node3D.new()
			frame.name="LobbyDoor_"+str(pairs.size())
			frame.set_meta("id",record.id)
			frame.set_meta("display_name",record.name)
			parent.add_child(frame)
			frame.position=Vector3(origin[0],origin[1],origin[2])
			frame.rotation.y=-spec.yaw
			var entry:={"id":"door.d6.through."+str(pairs.size()),"override":-1,"frame":frame,"owner":record.id,"width":width,"amount":0.,"hold":0.,
				"left":_leaf(frame,-1.,width,spec.height),"right":_leaf(frame,1.,width,spec.height)}
			pairs.append(entry)
			_slide(entry,0.)
	world.building_changed.connect(_changed)

func _changed(id:String,state:Dictionary):
	for pair in pairs:
		if pair.owner!=id:continue
		pair.left.collision_layer=1 if state.visible else 0
		pair.right.collision_layer=1 if state.visible else 0
		pair.override=-1
		pair.hold=0.
		_slide(pair,0.)

func _slide(pair:Dictionary,t:float):
	pair.amount=t
	var x:float=pair.width*.5+(pair.width+.012)*smoothstep(0.,1.,t)
	pair.left.position.x=-x
	pair.right.position.x=x
	# Keep a sweep performed in this same fixed step in sync with the leaves.
	pair.left.force_update_transform()
	pair.right.force_update_transform()

func observe(feet:Vector3):
	# Passing residents can call the doors without advancing the clock
	# multiple times or interfering with the player on the opposite side.
	for pair in pairs:
		var frame:Node3D=pair.frame
		if not frame.is_visible_in_tree() or frame.global_position.distance_squared_to(feet)>30.:continue
		var p:=frame.to_local(feet)
		if absf(p.y)<1.2 and absf(p.x)<SENSOR_X and absf(p.z)<SENSOR_Z:
			pair.hold=HOLD

# A manual request lasts while the player is at this specific threshold.
# The sensor resumes on leaving, and always wins when the opening is occupied.
func manual(pair:Dictionary,feet:Vector3)->bool:
	var p:Vector3=pair.frame.to_local(feet)
	if not pair.frame.is_visible_in_tree() or absf(p.y)>.67 or absf(p.z)<.642 or p.length()>2.92:return false
	pair.override=0 if pair.hold>0. else 1
	pair.hold=HOLD if pair.override==1 else .0
	return true

func tick(feet:Vector3,dt:float,warp:=false,air:=false):
	for pair in pairs:
		var frame:Node3D=pair.frame
		if not frame.is_visible_in_tree():continue
		if warp or frame.global_position.distance_squared_to(feet)>24.:pair.override=-1
		if pair.amount==0. and pair.hold==0. and frame.global_position.distance_squared_to(feet)>35.:continue
		var p:=frame.to_local(feet)
		var level:=p.y> -1.78 and p.y<2.42
		var near:=level and absf(p.x)<SENSOR_X and absf(p.z)<SENSOR_Z and not air
		# Hold the opening, including on a pause or a U-turn at the rail.
		var within:=level and absf(p.x)<1.49 and absf(p.z)<.62
		if within and pair.override==0 and pair.amount>.7:pair.override=-1
		if pair.override==0:pair.hold=.0
		elif pair.override==1 or near or within:pair.hold=HOLD
		else:pair.hold=0. if warp else maxf(0.,pair.hold-dt)
		var target:=1. if pair.hold>0. else 0.
		if pair.amount==target:continue
		var speed:=4.1 if target>0. else 1.82
		_slide(pair,target if warp else move_toward(pair.amount,target,dt*speed))
