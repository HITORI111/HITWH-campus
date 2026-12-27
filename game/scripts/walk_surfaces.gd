extends RefCounted
## Top planes and step ramps live in the same metre basis as the building.
## The 2D index is rebuilt only when a host is moved, hidden or restored.
const CELL:=24.
var sources:={}
var patches:={}
var extra:={}
var elevated:={}
var count:=0

func setup(world):
	for rec in world.data.nodes:
		if not rec.has("walk_surfaces"):continue
		var key:String=rec.id
		var host:Node3D=world.registry[key]
		var body:=StaticBody3D.new()
		body.name="WalkingSurface"
		# A separate layer keeps the actual road surface available below a bridge.
		body.collision_layer=4 if rec.get("overpass",false) else 2
		body.collision_mask=0
		host.add_child(body)
		var high_body:StaticBody3D
		var tiles:Array=[]
		for plane in rec.walk_surfaces:
			var center:=Vector3(plane.center[0],plane.y,plane.center[1])-host.position
			var slope:float=plane.get("slope",0.)
			var shape:=BoxShape3D.new()
			shape.size=Vector3(plane.span[0],.052,plane.span[1]*sqrt(1.+slope*slope))
			var support:=CollisionShape3D.new()
			support.shape=shape
			support.rotation=Vector3(-atan(slope),-plane.yaw,0.)
			support.position=center-support.basis.y*.026
			var overhead:bool=plane.get("elevated",rec.get("overpass",false))
			if overhead and body.collision_layer==2:
				if high_body==null:
					high_body=StaticBody3D.new()
					high_body.name="UpperWalkingSurface"
					high_body.collision_layer=4
					high_body.collision_mask=0
					host.add_child(high_body)
				high_body.add_child(support)
			else:body.add_child(support)
			tiles.append({"elevated":overhead,"local":center,"yaw":plane.yaw,"half":Vector2(plane.span[0],plane.span[1])*.5+Vector2.ONE*.002,"slope":slope})
			count+=1
		sources[key]={"site":host,"body":body,"upper":high_body,"marks":tiles,"attached":rec.kind=="building","elevated":bool(rec.get("overpass",false))}
	reindex()
	world.building_changed.connect(_moved)

func _moved(key:String,_state:Dictionary):
	if sources.has(key):reindex()

func reindex():
	patches.clear()
	extra.clear()
	elevated.clear()
	for obj in sources.values():
		var host:Node3D=obj.site
		obj.body.collision_layer=(4 if obj.elevated else 2) if host.visible else 0
		if obj.upper!=null:obj.upper.collision_layer=4 if host.visible else 0
		if not host.visible:continue
		for record in obj.marks:
			var p:Vector3=host.transform*record.local
			var center:=Vector2(p.x,p.z)
			var angle:float=record.yaw-host.rotation.y
			var dx:=Vector2(cos(angle),sin(angle))
			var dz:=Vector2(-dx.y,dx.x)
			var radius:Vector2=dx.abs()*record.half.x+dz.abs()*record.half.y
			var lower:=Vector2i(((center-radius)/CELL).floor())
			var upper:=Vector2i(((center+radius)/CELL).floor())
			var data:={"x":dx,"z":dz,"origin":center,"h":p.y,"slope":record.slope,"half":record.half,"host":host.name}
			var destination:Dictionary=elevated if record.elevated else extra if obj.attached else patches
			for i in range(lower.x,upper.x+1):
				for j in range(lower.y,upper.y+1):
					var cell:=Vector2i(i,j)
					if not destination.has(cell):destination[cell]=[]
					destination[cell].append(data)

func height(x:float,z:float,land:float)->float:
	var cell:=Vector2i(floori(x/CELL),floori(z/CELL))
	var p:=Vector2(x,z)
	if patches.has(cell):
		for rec in patches[cell]:
			var delta:Vector2=p-rec.origin
			var v:=delta.dot(rec.z)
			if absf(v)<=rec.half.y and absf(delta.dot(rec.x))<=rec.half.x:
				land=rec.h+v*rec.slope
				break
	if extra.has(cell):
		for rec in extra[cell]:
			var delta:Vector2=p-rec.origin
			var v:=delta.dot(rec.z)
			if absf(v)<=rec.half.y and absf(delta.dot(rec.x))<=rec.half.x:
				land=maxf(land,rec.h+v*rec.slope)
	return land

## Get a nearby support below the mover. A ground visitor must not be
## teleported to a deck several metres above them just for entering its XZ.
func accessible(x:float,z:float,land:float,foot:float)->float:
	if foot<land-.25:return land
	var key:=Vector2i(floori(x/CELL),floori(z/CELL))
	if not elevated.has(key):return land
	var point:=Vector2(x,z)
	for rec in elevated[key]:
		var d:Vector2=point-rec.origin
		var v:=d.dot(rec.z)
		if absf(v)>rec.half.y or absf(d.dot(rec.x))>rec.half.x:continue
		var y:float=rec.h+v*rec.slope
		if y<=foot+.37 and y>land:land=y
	return land
