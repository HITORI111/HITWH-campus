extends Node3D
## Public roster for non-story actors. Author a stable id and a route in
## residents.json and listen for a single signal from an external quest.
signal student_met(id:String,role:String,line:String)
signal roster_changed(active:bool)
signal sprint_crossed(id:String,lane:int,seconds:float)
const ROUTE=preload("res://scripts/walking_route.gd")
const PERSON=preload("res://scripts/pedestrian.gd")
var people:Dictionary={}
var routes:Dictionary={}
var store
var world
var far_book:=preload("res://scripts/figure_library.gd").new()
var near:Array=[]
var live:=true
var camera:=Vector3.ZERO
var seconds:=0.
var sprint_start:=-10000.
var count_lod:=[0,0,0]
var picked:=""
var last_line:=""
var probe:=PhysicsShapeQueryParameters3D.new()
var frozen:=false
var traffic:=true

func setup(campus,closet):
	world=campus
	store=closet
	var src:Dictionary=JSON.parse_string(FileAccess.get_file_as_string("res://data/residents.json"))
	far_book.open("population")
	for id in src.paths:routes[id]=ROUTE.new().setup(id,src.paths[id])
	for j in src.people.size():
		var rec:Dictionary=src.people[j]
		var person=PERSON.new()
		person.setup(self,rec,j)
		people[rec.id]=person
	world.climate_changed.connect(_season)
	world.event_changed.connect(_event)
	probe.collision_mask=1
	probe.shape=CapsuleShape3D.new()
	probe.shape.height=1.812
	probe.shape.radius=.379

func _season(_idx:int,_dark:bool):
	for npc in people.values():npc.season(self)
	refresh()

func _event(id:String):
	sprint_start=seconds+1.6 if id=="sports" else -10000.
	for npc in people.values():
		if npc.data.has("lane"):
			npc.season(self)
			npc.start_race(self,id=="sports")
	refresh()

func refresh():
	near.clear()
	for npc in people.values():
		var d:Dictionary=npc.data
		var event_visible:bool=not d.has("event") or d.event==world.active_event
		npc.enabled=live and event_visible and (not world.dark or d.night or d.has("event"))
		if npc.enabled and d.has("event"):
			npc.position.y=world.terrain_y(npc.position.x,npc.position.z)
		if not npc.enabled:
			npc.hide()
			npc.talking=.0

func set_enabled(flag:bool):
	live=flag
	world.audience.show_people(live)
	refresh()
	roster_changed.emit(flag)

func visible_line(origin:Vector3,to:Vector3)->bool:
	var ray:=PhysicsRayQueryParameters3D.create(origin,to,3)
	return get_world_3d().direct_space_state.intersect_ray(ray).is_empty()

func clear_step(p:Vector2,h:float)->bool:
	if world.water(p.x,p.y):return false
	probe.transform=Transform3D(Basis.IDENTITY,Vector3(p.x,h+.966,p.y))
	return get_world_3d().direct_space_state.intersect_shape(probe,1).is_empty()

func choose(pos:Vector3,yaw:float):
	if not live:return null
	var front:=Vector2(-sin(yaw),-cos(yaw))
	var best:=4.21
	var ideal=null
	for npc in near:
		var offset:Vector3=npc.position-pos
		if not npc.enabled or absf(offset.y)>1.06:continue
		var v:=Vector2(offset.x,offset.z)
		var dist:=v.length()
		if dist>3.19:continue
		var dot:=v.normalized().dot(front)
		if dot<.105 and dist>1.16:continue
		var score:=dist+.774*(1.-dot)
		if score>=best:continue
		if not visible_line(pos+Vector3.UP*1.46,npc.position+Vector3.UP*1.389):continue
		ideal=npc
		best=score
	return ideal

func talk(npc,player:Vector3)->String:
	if npc==null or not npc.enabled:return ""
	var line:String=npc.answer(world,player)
	picked=npc.data.id
	last_line=line
	student_met.emit(picked,npc.data.role,line)
	return line

func style(npc)->Dictionary:
	return npc.look.duplicate() if npc!=null else {}

# Move along the tangent when passing a student. The same walkable envelope
# and the same building sweep still apply to the corrected translation.
func steer(p:Vector3,goal:Vector3)->Vector3:
	if not live or not traffic:return goal
	var start:=Vector2(p.x,p.z)
	var end:=Vector2(goal.x,goal.z)
	for npc in near:
		if not npc.enabled or absf(p.y-npc.position.y)>1.56:continue
		var axis:=Vector2(npc.position.x,npc.position.z)
		var normal:=start-axis
		var delta:=end-start
		if normal.length_squared()>2.25 or normal.dot(delta)>=0.:continue
		var gap:=end-axis
		var radius:=.637 if npc.data.get("action","")!="dance" else .793
		if gap.length_squared()<radius*radius:
			if gap.length_squared()<.001:gap=normal
			end=axis+gap.normalized()*minf(normal.length(),radius)
	return Vector3(end.x,goal.y,end.y)

func tick(eye:Vector3,player:Vector3,delta:float):
	if not live or frozen:return
	var dt:=minf(.1,delta)
	seconds+=dt
	camera=eye
	count_lod.fill(0)
	var zone:=147. if world.trial_on else 97.
	var nearby:Array=[]
	var around:Array=[]
	for npc in people.values():
		if not npc.enabled:continue
		var d2:float=npc.position.distance_squared_to(eye)
		if d2>zone*zone:
			npc.distant(self,dt)
			continue
		if d2<12.*12.:nearby.append(npc)
		around.append(npc)
		npc.watched=d2<42.*42.
	# Distant actors only update station and terrain once per interval. Pose
	# budgets are separate so a character never freezes in mid-step nearby.
	for npc in around:
		world.doors.observe(npc.position)
		npc.advance(self,dt,player,around)
		npc.appear(self,dt)
		if npc.level>=0:count_lod[npc.level]+=1
	near=nearby
