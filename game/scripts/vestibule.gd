extends RefCounted
## A door pair belongs to its parent building. Distances are local metres.
## Only a committed F action changes the requested position.
const CLEARANCE:=.56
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
			var entry:={"id":"door.d6.through."+str(pairs.size()),"open":false,"frame":frame,"owner":record.id,"width":width,"amount":0.,
				"left":_leaf(frame,-1.,width,spec.height),"right":_leaf(frame,1.,width,spec.height)}
			pairs.append(entry)
			_slide(entry,0.)
	world.building_changed.connect(_changed)

func _changed(id:String,state:Dictionary):
	for pair in pairs:
		if pair.owner!=id:continue
		pair.left.collision_layer=1 if state.visible else 0
		pair.right.collision_layer=1 if state.visible else 0
		pair.open=false
		_slide(pair,0.)

func _slide(pair:Dictionary,t:float):
	pair.amount=t
	var x:float=pair.width*.5+(pair.width+.012)*smoothstep(0.,1.,t)
	pair.left.position.x=-x
	pair.right.position.x=x
	# Keep a sweep performed in this same fixed step in sync with the leaves.
	pair.left.force_update_transform()
	pair.right.force_update_transform()

func _occupied(pair:Dictionary,p:Vector3)->bool:
	return p.y> -1.78 and p.y<2.42 and absf(p.x)<pair.width+.31 and absf(p.z)<CLEARANCE

func manual(pair:Dictionary,feet:Vector3)->bool:
	var p:Vector3=pair.frame.to_local(feet)
	if not pair.frame.is_visible_in_tree() or absf(p.y)>.53 or absf(p.x)>1.59 or Vector2(p.x,p.z).length()>2.68:return false
	# A visitor pressed against the closed glass must still be able to open it.
	if pair.open and _occupied(pair,p):return false
	pair.open=not pair.open
	return true

func tick(feet:Vector3,dt:float):
	for pair in pairs:
		var target:=1. if pair.open else 0.
		if pair.amount==target:continue
		# Pause a requested close on obstruction. Never turn an approach
		# into an open command, even while the opposite door is moving.
		if not pair.open and _occupied(pair,pair.frame.to_local(feet)):continue
		_slide(pair,move_toward(pair.amount,target,dt*2.65))
