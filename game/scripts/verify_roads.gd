extends RefCounted
## Static envelope study, in game metres. The road polylines describe map
## geometry, not permitted traffic, lane directions or navigable connections.
const LENGTH := 4.50
const WIDTH := 1.90
const HEIGHT := 1.80
const CLEAR := .16
const AXLE := 1.373
const TRACK := .843
const SPACING := .8
var space:PhysicsDirectSpaceState3D
var world
var probe := PhysicsShapeQueryParameters3D.new()
var rays := 0
var missed := 0
var edge_retries := 0
var deviation := 0.
var samples := 0
var contacts := 0
var output:FileAccess
var rim:=PackedVector2Array()
var unexpected:=0
var limit_only:=0
var narrow_only:=0
var at_both:=0
var high_spots:=0
# These approaches extend to or past the edge of the playable area.
# A new collision cutting an internal street must fail, even at the rim.
const BORDER_ROADS:=["110496025","112089091","116523979","174449193","287735331",
	"392585444","657768284","1226893274","south_470"]
const SMALL_PORTALS:={"392585444":"west_gate","1226893274":"foot_gate"}

func ground(p:Vector2)->float:
	return world.terrain_y(p.x,p.y)

func surface(p:Vector2)->float:
	# Only layer 2. Under a bridge, layer 4 is the deck, not the road.
	var y := ground(p)
	var at := Vector3(p.x,y,p.y)
	var hit := space.intersect_ray(PhysicsRayQueryParameters3D.create(at+Vector3.UP*1.2,at-Vector3.UP*1.2,2))
	rays+=1
	if hit.is_empty():
		# Godot may miss exactly on a shared heightfield edge. Require
		# hits on *both* sides within 3 mm, never silently fill a gap.
		edge_retries+=1
		var sides:=0.
		for sign_x in [-1.,1.]:
			var off:=Vector3(.003,0.,.002)*float(sign_x)
			var near:=space.intersect_ray(PhysicsRayQueryParameters3D.create(
				at+off+Vector3.UP*1.2,at+off-Vector3.UP*1.2,2))
			if near.is_empty():
				missed+=1
				print("Unsupported wheel at ",p)
				return y
			sides+=near.position.y
		deviation=maxf(deviation,absf(sides*.5-y))
		return sides*.5
	var actual:float=hit.position.y
	deviation=maxf(deviation,absf(actual-y))
	return actual

func collider_name(body:Node)->String:
	var owner_node:=body.get_parent()
	if owner_node.has_meta("id"):
		return str(owner_node.get_meta("id"))
	return str(body.name)

func sample(road:String,dist:float,offset:float,p:Vector2,d:Vector2)->Dictionary:
	# Fit the plane through the two axle midpoints and the mean crossfall.
	var side:=Vector2(-d.y,d.x)
	var a:=surface(p+d*AXLE+side*TRACK)
	var b:=surface(p+d*AXLE-side*TRACK)
	var c:=surface(p-d*AXLE+side*TRACK)
	var e:=surface(p-d*AXLE-side*TRACK)
	var grade:=(a+b-c-e)/(4.*AXLE)
	var bank:=(a+c-b-e)/(4.*TRACK)
	var y:=(a+b+c+e)*.25
	var x_axis:=Vector3(d.x,grade,d.y).normalized()
	var up:=Vector3(side.x,bank,side.y).cross(x_axis).normalized()
	var basis:=Basis(x_axis,up,x_axis.cross(up))
	probe.transform=Transform3D(basis,Vector3(p.x,y,p.y)+up*((HEIGHT+CLEAR)*.5))
	var hits:=PackedStringArray()
	for result in space.intersect_shape(probe,24):
		var id:=collider_name(result.collider)
		if not hits.has(id):hits.append(id)
	var rise:=ground(p)-y
	for u in [-1.,1.]:
		for v in [-1.,0.,1.]:
			var q:=Vector2(u*LENGTH*.5,v*WIDTH*.5)
			rise=maxf(rise,ground(p+d*q.x+side*q.y)-y-grade*q.x-bank*q.y)
	samples+=1
	if not hits.is_empty():contacts+=1
	if hits.has("CampusLimit"):
		if hits.size()==1:limit_only+=1
		elif hits.has(SMALL_PORTALS.get(road,"")):at_both+=1
	elif hits.has(SMALL_PORTALS.get(road,"")):narrow_only+=1
	for id in hits:
		if not _expected(id,road,p,offset):
			if unexpected<10:print("Unexpected road contact ",road," at ",p," with ",id)
			unexpected+=1
	if rise>=CLEAR:high_spots+=1
	if output:
		output.store_csv_line(PackedStringArray([road,"%.2f"%dist,"%.2f"%offset,
			"%.3f"%p.x,"%.3f"%p.y,"%.3f"%y,"%.5f"%grade,"%.5f"%bank,"%.4f"%rise,
			"|".join(hits)]))
	return {"blocked":not hits.is_empty(),"grade":absf(grade),"bank":absf(bank),"rise":rise}

func _prepare(main):
	world=main.world
	space=main.get_world_3d().direct_space_state
	var box:=BoxShape3D.new()
	box.size=Vector3(LENGTH,HEIGHT-CLEAR,WIDTH)
	probe.shape=box
	probe.collision_mask=1|4
	probe.exclude=[main.walker.get_rid()]
	for pt in world.data.map.walkable:
		rim.append(Vector2(pt[0],pt[1]))

func _expected(id:String,road:String,p:Vector2,offset:float)->bool:
	# Roads clipped beyond the campus are useful to spot boundary changes.
	# A body named CampusLimit in the middle of a road must still fail.
	if id=="CampusLimit":
		if road not in BORDER_ROADS:return false
		for i in range(1,rim.size()):
			if p.distance_to(Geometry2D.get_closest_point_to_segment(p,rim[i-1],rim[i]))<2.6:
				return true
		return false
	# Only the two narrow pedestrian openings, and only their outer tracks.
	if offset==0. or SMALL_PORTALS.get(road,"")!=id:return false
	var gate:Vector3=world.registry[id].position
	return p.distance_to(Vector2(gate.x,gate.z))<5.1

func _move_box(qa,a:Vector2,b:Vector2,label:String):
	# Sweep, rather than relying on isolated poses to catch thin railings.
	# The car follows the local slope, with a new attitude every 50 cm.
	var steps:=ceili(a.distance_to(b)*2.)
	var d:=(b-a).normalized()
	var normal:=Vector3(-d.y,0.,d.x)
	for i in steps:
		var p:=a.lerp(b,float(i)/steps)
		var q:=a.lerp(b,float(i+1)/steps)
		var start:=Vector3(p.x,ground(p),p.y)
		var motion:=Vector3(q.x,ground(q),q.y)-start
		var x:=motion.normalized()
		var up:=normal.cross(x)
		probe.transform=Transform3D(Basis(x,up,normal),start+up*((HEIGHT+CLEAR)*.5))
		var free:=space.intersect_shape(probe,1).is_empty()
		probe.motion=motion
		var cast:=space.cast_motion(probe)
		probe.motion=Vector3.ZERO
		if not free or cast.size()!=2 or cast[0]<.99999:
			qa.check(false,"vehicle sweep blocked on "+label+" at "+str(start))
			return

func _walk_gate(qa,main,centre:Vector2,inward:Vector2,offset:float):
	var side:=inward.orthogonal()
	var start:=centre-inward*28.+side*offset
	main._place(start.x,start.y,atan2(-inward.x,-inward.y),0.)
	var old:Vector3=main.walker.position
	var peak:=0.
	for direction in [1.,-1.]:
		for j in 196:
			main._step(Vector3.FORWARD,true,1./60.)
			var p:Vector3=main.walker.position
			peak=maxf(peak,absf(p.y-old.y))
			old=p
		var reached:=Vector2(old.x,old.z)
		var want:=start+inward*(39.2 if direction>0. else 0.)
		qa.check(reached.distance_to(want)<.14,"north approach: "+str(offset)+" got "+str(reached)+" wanted "+str(want))
		main.yaw+=PI
	qa.check(peak<.07,"north road step "+str(peak))

func crossings(qa,main):
	if not world:_prepare(main)
	var gate:Dictionary
	var link:Dictionary
	for rec in world.data.nodes:
		if rec.id=="north_gate":gate=rec
		if rec.id=="main":link=rec.rear_link
	var index:String=world.data.map.road_ids.find_key(gate.gate_road)
	var approach:Array=world.data.map.roads[index.to_int()][1]
	var junction:=Vector2(approach[0][0],approach[0][1])
	var inward:=(Vector2(approach[1][0],approach[1][1])-junction).normalized()
	var centre:=Vector2(gate.pos[0],gate.pos[2])
	var side:=inward.orthogonal()
	qa.check(centre.distance_to(junction+inward*gate.gate_station)<.01 and gate.gate_station>20.,"north road outside gate")
	qa.check(gate.raised_text=="哈尔滨工业大学" and gate.letter_geometry.size()==7,"north name")
	for s in [-1.,1.]:
		# The open leaf itself and each turnstile must be solid.
		for local in [Vector2(s*3.67,2.),Vector2(s*5.48,1.39),Vector2(s*7.06,1.39)]:
			var p:Vector2=centre+side*local.x+inward*local.y
			var start:=Vector3(p.x,ground(p)+.69,p.y)
			var v:=Vector3(side.x,0.,side.y)*.33
			var hit:=space.intersect_ray(PhysicsRayQueryParameters3D.create(start+v,start-v,1))
			qa.check(not hit.is_empty() and collider_name(hit.collider)=="north_gate","missing north ironwork "+str(p))
	var inscription:=Vector2(gate.plaque[0],gate.plaque[2])
	qa.check(inscription.dot(side)>8. and gate.inscription_side=="left_from_outside","north inscription must be on the left entering campus")
	var caption:Array=gate.signs.filter(func(v):return v[0].begins_with("HARBIN"))[0]
	var normal:=Vector2(-sin(caption[6]),cos(caption[6]))
	qa.check(normal.dot(inward)<-.95 and gate.crosswalk.stripes>=10,"north sign faces street and crossing")
	var at:=centre+inscription
	var sign_base:=Vector3(at.x,ground(at)+.24,at.y)
	var step:=Vector3(inward.x,0.,inward.y)*1.1
	var sign_hit:=space.intersect_ray(PhysicsRayQueryParameters3D.create(sign_base-step,sign_base+step,1))
	qa.check(not sign_hit.is_empty() and collider_name(sign_hit.collider)=="north_gate","missing stone name base")
	for u in [0.,-6.26,6.26]:_walk_gate(qa,main,centre,inward,u)
	var axis:=Vector2((link.west+link.east)*.5,link.street)
	var clearance:=INF
	for u in [0.,-1.5,1.5]:
		var base:Vector2=axis+Vector2.DOWN*u
		var portal:Vector2=centre+side*u
		for direction in [-1.,1.]:
			var shift:Vector2=Vector2.RIGHT*22.*direction
			_move_box(qa,base-shift,base+shift,"H underpass")
			var mid:Vector2=portal+inward*((12.-gate.gate_station)*.5)
			var span:Vector2=inward*((12.+gate.gate_station)*.5*direction)
			_move_box(qa,mid-span,mid+span,"north gate")
		for dx in range(-6,7):
			var p:=base+Vector2.RIGHT*dx
			var pt:=Vector3(p.x,ground(p),p.y)
			var hit:=space.intersect_ray(PhysicsRayQueryParameters3D.create(pt+Vector3.UP*.2,pt+Vector3.UP*9.,1|4))
			qa.check(not hit.is_empty(),"missing bridge over "+str(p))
			if hit:clearance=minf(clearance,hit.position.y-pt.y)
	qa.check(is_finite(clearance) and clearance>5.8 and clearance<link.deck-link.street_y+.02,"H overhead clearance "+str(clearance))
	print("Road crossings: 12 sweeps, H minimum clearance ",clearance," m, north approach ",gate.gate_station," m, 3 walk round trips")
	main.travel(0)
	preload("res://scripts/verify_approaches.gd").new().run(qa,main,self)

func run(qa,main,filename:="roads.csv"):
	_prepare(main)
	crossings(qa,main)
	var path:=OS.get_environment("CAMPUS_QA")
	if not path.is_empty():
		output=FileAccess.open(path.path_join(filename),FileAccess.WRITE)
		qa.check(output!=null,"road audit output path")
		if output:output.store_csv_line(PackedStringArray(["road","station","offset","x","z","support","grade","bank","rise","colliders"]))
	var roads:Array=world.data.map.roads
	var checked:={}
	for j in roads.size():
		var lane:Array=roads[j]
		var width:float=lane[0]
		if width<6.:continue
		var id:String=world.data.map.road_ids.get(str(j),"")
		qa.check(not id.is_empty() and not checked.has(id),"missing or duplicate road "+str(j))
		checked[id]=true
		var route:=Curve2D.new()
		for point in lane[1]:route.add_point(Vector2(point[0],point[1]))
		route.bake_interval=.4
		var length:=route.get_baked_length()
		qa.check(length>.01,"empty road "+id)
		if length<.01:continue
		var steps:=ceili(length/SPACING)
		var peak:=Vector3.ZERO
		var contact:=[0,0,0]
		for i in range(steps+1):
			var dist:=length*i/steps
			var d:=(route.sample_baked(minf(length,dist+AXLE))-route.sample_baked(maxf(0.,dist-AXLE))).normalized()
			if d.length_squared()<.99:
				qa.check(false,"missing tangent on road "+id+" at "+str(dist))
				continue
			for line in range(3):
				var offset:float=[0.,-1.5,1.5][line]
				var p:=route.sample_baked(dist)+offset*Vector2(-d.y,d.x)
				var obs:=sample(id,dist,offset,p,d)
				if obs.blocked:contact[line]+=1
				peak=peak.max(Vector3(obs.grade,obs.bank,obs.rise))
		print("ROAD ",id," m=",roundi(length)," hits=",contact," slope, bank, rise=",peak)
	if output:output.close()
	print("Planned stops: boundary only ",limit_only,", narrow opening only ",narrow_only,", both ",at_both)
	qa.check(contacts==limit_only+narrow_only+at_both,"unclassified road contacts")
	print("ROAD STUDY ",checked.size()," corridors ",samples," poses ",contacts," contacts ",unexpected," unexpected ",high_spots," high spots ",rays," wheel rays ",edge_retries," edge retries ",missed," misses max delta ",deviation)
	qa.check(missed==0 and samples>0 and deviation<.004,"missing or inconsistent road support")
	qa.check(checked.size()==world.data.map.road_ids.size() and checked.has("135176930") and checked.has("110496027"),"corridor inventory")
	qa.check(unexpected==0 and high_spots==0,"road encroachments or ground above underbody")
