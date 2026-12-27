extends Node
## Gameplay zones are independent of the render meshes. Local volumes follow moved objects.
signal entered(id:String)
signal exited(id:String)
signal action_requested(action:String,target_id:String,payload:Dictionary)
var definitions:Dictionary={}
var active:Dictionary={}
var world
var last_position:=Vector3.INF
var indoor_region:=""

func set_indoor(region_id:String):
	if indoor_region==region_id:return
	indoor_region=region_id
	for id in active.keys():
		active.erase(id)
		exited.emit(id)
	last_position=Vector3.INF

func setup(scene):
	world=scene
	var entries=JSON.parse_string(FileAccess.get_file_as_string("res://data/zones.json"))
	for entry in entries:register_zone(entry)
	world.event_changed.connect(func(_id): last_position=Vector3.INF)
	world.building_changed.connect(func(_id,_state): last_position=Vector3.INF)

func register_zone(entry:Dictionary):
	assert(entry.has("id") and float(entry.radius)>0)
	assert(entry.has("xz") or world.registry.has(entry.get("anchor","")))
	var config:Dictionary=entry.duplicate(true)
	if config.has("entrance"):
		# Rebuild the local trigger from the same doorway as the visible sign.
		for rec in world.data.nodes:
			if rec.id!=config.anchor:continue
			var door:Dictionary=rec.entrances[int(config.entrance)]
			config.offset=[door.pos[0]-rec.pos[0]+door.normal[0]*3.85,0,door.pos[1]-rec.pos[2]+door.normal[1]*3.85]
			break
		assert(config.has("offset"))
	definitions[entry.id]=config
	last_position=Vector3.INF

func tick(p:Vector3):
	if not indoor_region.is_empty():return
	if last_position.distance_squared_to(p)<.04:return
	last_position=p
	for id in definitions.keys():
		var d:Dictionary=definitions[id]
		var v:Vector3
		var enabled:=true
		if d.has("anchor"):
			var parent:Node3D=world.registry[d.anchor]
			enabled=parent.is_visible_in_tree()
			var a:Array=d.get("offset",[0,0,0])
			v=parent.to_global(Vector3(a[0],a[1],a[2]))
		else:
			v=Vector3(d.xz[0],0,d.xz[1])
			v.y=world.terrain_y(v.x,v.z)
		var inside:bool=enabled and absf(v.y-p.y)<=d.get("vertical",6.0) and Vector2(p.x-v.x,p.z-v.z).length()<=float(d.radius)
		if inside and not active.has(id):
			active[id]=true
			entered.emit(id)
		elif not inside and active.erase(id):
			exited.emit(id)

func dispatch(zone_id:String,action:String,payload:Dictionary={}) -> bool:
	if not active.has(zone_id):return false
	var d:Dictionary=definitions[zone_id]
	if action not in d.get("actions",[]):return false
	action_requested.emit(action,d.get("anchor",zone_id),payload)
	return true
