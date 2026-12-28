extends RefCounted
## Ground placements are inspected in the same physics space as the avatar.
var q
var m
var w
var space:PhysicsDirectSpaceState3D

func _touching()->Array:
	var args:=PhysicsShapeQueryParameters3D.new()
	args.shape=m.walker.get_child(0).shape
	args.transform=Transform3D(Basis.IDENTITY,m.walker.position+Vector3.UP*.9)
	args.collision_mask=1
	return space.intersect_shape(args)

func _walk(frames:int):
	for j in frames:
		m._step(Vector3.FORWARD,true,1./60.)

# The same W walk now waits for a visible prompt at each closed door.
# Charge waiting time separately so it cannot disguise a blocked approach.
func _through_door(close:bool)->bool:
	m.nearby()
	var choice:Dictionary=m.focus.shown
	if choice.get("kind")!="lobby" or choice.rec.open!=close:return false
	q.check(choice.prompt.begins_with("F") and choice.action==("关闭玻璃门" if close else "打开玻璃门"),"manual door prompt")
	var key:=InputEventKey.new()
	key.keycode=KEY_F
	key.pressed=true
	m.handle_input(key)
	m.inspect()
	for j in 26:m._step(Vector3.ZERO,false,1./60.)
	q.check(choice.rec.open!=close and choice.rec.amount==(0. if close else 1.),"F did not finish "+choice.id)
	return true

func run(owner_test,main):
	q=owner_test
	m=main
	w=m.world
	space=m.get_world_3d().direct_space_state
	var doors:=0
	var gate_count:=0
	var air:=0
	for i in w.data.tour.size():
		var site:Dictionary=w.data.tour[i]
		# Exercise the actual guide's group, hit test and selection signal.
		m.guide.toggle()
		m.guide.select_group(int(site.group))
		var k:int=m.guide._buckets[int(site.group)].find(i)
		q.check(m.guide._hit(m.guide._card(k).get_center())==k,"unreachable list item "+str(site.id))
		m.guide._index=k
		m.guide._accept()
		q.check(not m.guide.opened and m.hud.visible,"guide did not close")
		q.check(Vector2(m.walker.position.x,m.walker.position.z).distance_to(Vector2(site.x,site.z))<.005,"wrong landing "+str(site.id))
		var start:Vector3=m.walker.position
		if site.has("height"):
			q.check(m.flying and _touching().is_empty() and m._inside_boundary(start),"invalid aerial viewpoint "+site.id)
			air+=1
			if site.id in ["ref_gate","ref_gate07"]:
				q.check(not m._allowed(start),"aerial view expanded ground access")
				m._try_ground()
				q.check(m.flying and m.walker.position==start,"grounded beyond South gate")
				m._step(Vector3.DOWN,true,1.)
				q.check(m.flying and m._inside_boundary(m.walker.position),"left camera area")
			continue
		q.check(m._allowed(start) and not w.inside_building(start),"invalid tour landing "+site.id)
		var collisions:=_touching()
		if collisions.size():print(site.id," hits ",collisions[0].collider.get_parent().name)
		q.check(collisions.is_empty(),"obstructed tour landing "+site.id)
		var ray:Dictionary=w.inspect_at(m.cam)
		if site.group==3:
			var key:String=site.id.trim_prefix("dorm").split("_")[0]
			q.check(ray.get("id","")==key,"door camera points at "+str(ray.get("id"))+" instead of "+site.id)
			doors+=1
		if site.id in ["museum","coffee","canteen"]:
			var key:String={"museum":"museum","coffee":"657768297","canteen":"174334433"}[site.id]
			q.check(ray.get("id","")==key,"bad doorway sightline "+site.id+" sees "+str(ray))
		if site.id=="coffee":
			q.check(ray.get("name")=="窝窝咖啡","wrong cafe in F readout "+str(ray))
			m._place(-289.4,-588.25,-PI*.5,.01)
			var begin:Vector3=m.walker.position
			var highest:=begin.y
			var worst_step:=.0
			for step in 212:
				var previous:float=m.walker.position.y
				m._step(Vector3.FORWARD,true,1./60.)
				var pos:Vector3=m.walker.position
				highest=maxf(highest,pos.y)
				worst_step=maxf(worst_step,absf(pos.y-previous))
			var end:Vector3=m.walker.position
			print("Coffee forecourt ",begin," -> ",end," peak step ",worst_step)
			q.check(end.x> -257.12 and end.x< -250.2 and highest>24.164 and worst_step<.145,"activity steps or circular porch")
		if site.id=="n_entry":
			m._place(-315,-592.5,PI/2,.015)
			start=m.walker.position
			if not w.data.nodes.any(func(n):return n.id=="174337608" and n.has("entrance_xyz")):
				_walk(360)
				q.check(m.walker.position.x < -386.8 and not w.inside_building(m.walker.position),"obstructed N hall")
				_walk(64)
				q.check(m.walker.position.x > -390.,"N office wall missing")
				continue
			_walk(195)
			m._view()
			m.nearby()
			q.check(absf(m.walker.position.x+342.67)<.133 and not w.inside_building(m.walker.position),"N east door threshold")
			q.check(m.focus.shown.get("id","")=="door.n","N east door has no F action")
			q.check(absf(m.walker.position.y-23.636)<.031,"N 2F east landing did not match the stairs "+str(m.walker.position))
			_walk(64)
			q.check(m.walker.position.x > -343.,"walked through closed N door")
		elif site.group==2:
			var gate:Node3D=w.registry["gate" if site.id=="south_gate" else site.id]
			_walk(138)
			var d:float=Vector2(m.walker.position.x-start.x,m.walker.position.z-start.z).length()
			var threshold:float=Vector2(gate.position.x-start.x,gate.position.z-start.z).length()
			q.check(d>=threshold-.62 and m._inside_boundary(m.walker.position),"gate blocked "+site.id)
			gate_count+=1
			print("Gate ",site.id," approach ",d," threshold ",threshold)
		else:
			_walk(6)
			q.check(m.walker.position.distance_to(start)>.8,"cannot step at "+site.id)
	q.check(doors==17,"one dormitory approach per address")
	var roofs:=0
	for rec in w.data.nodes:
		if rec.id=="gate":
			q.check(rec.rim_top-rec.deck_top>1.251,"south gate roof was filled")
			roofs+=1
		if rec.id=="pump_house":
			q.check(rec.arcade.open_bays==2,"west cottage gallery")
			roofs+=1
	q.check(roofs==2,"south elevation records")
	for lane in [-9.997,0.,9.997]:
		for side in [-1.,1.]:
			m._place(lane,390.+10.*side,0. if side>0. else PI,.0)
			_walk(110)
			q.check((390.-m.walker.position.z)*side>=10.3,"south arch blocked "+str(lane))
	print("South gate: three arches walked in both directions")
	print("Aerial views checked: ",air," ground views: ",w.data.tour.size()-air," dorm approaches: ",doors," gates: ",gate_count)
	terrain_checks()
	m.travel(0)

func terrain_checks():
	var sampled:=0
	var delta:=0.
	for route in [["six",-195.85548,-342.83306,2.848384,220,43.7],["east7",-326.52,-180.62,2.02458,102,20.24],["steps",8.77,91.87,0.,100,19.9],["causeway",3.,184.,0.,282,56.2]]:
		m._place(route[1],route[2],route[3],0.)
		var first:Vector3=m.walker.position
		var before:=first
		var mismatch:=false
		var entered:=false
		var lofted:=0.
		var opened:=0
		for j in range(route[4]):
			if route[0]=="six" and _through_door(false):opened+=1
			_walk(1)
			var p:Vector3=m.walker.position
			if w.inside_building(p):mismatch=true
			lofted=maxf(lofted,absf(p.y-before.y))
			before=p
			m.zones.tick(p)
			var key:String={"six":"six.passage","east7":"door.636443696.0","steps":"steps.north","causeway":"lake.axis"}[route[0]]
			if m.zones.active.has(key):entered=true
			if j%4==0:
				var ray:=PhysicsRayQueryParameters3D.create(p+Vector3.UP*2.,p-Vector3.UP*2.,2)
				var h:Dictionary=space.intersect_ray(ray)
				if h.is_empty():mismatch=true
				else:delta=maxf(delta,absf(h.position.y-w.terrain_y(p.x,p.z)))
				sampled+=1
		var end:Vector3=m.walker.position
		var level:=end.y-first.y
		var run:=Vector2(end.x-first.x,end.z-first.z).length()
		print("Route ",route[0]," from ",first," to ",end," planar ",run," rise ",level," peak frame ",lofted)
		q.check(run>=route[5] and entered and not mismatch and lofted<.125,"approach "+route[0]+" walk/zone/floor")
		if route[0]=="causeway":q.check(absf(level-1.35)<.007,"invalid south steps")
		if route[0]=="steps":q.check(absf(level-1.4)<.006,"sunken square")
		if str(route[0]).ends_with("7"):q.check(level< -2.31,"No 7 has no drop")
		if route[0]=="six":q.check(m.zones.dispatch("six.court","inspect"),"missed inner yard")
		m.yaw+=PI
		if route[0]=="six":
			q.check(opened==2,"did not discover both lobby doors")
			var closed:=0
			for j in range(route[4]):
				_walk(1)
				for door in w.doors.pairs:
					if door.open and door.frame.to_local(m.walker.position).z< -1.:
						m.yaw-=PI
						if _through_door(true):closed+=1
						m.yaw+=PI
			q.check(closed==2,"return walk did not close both doors")
		else:_walk(route[4])
		q.check(m.walker.position.distance_to(first)<.22,"not reversible "+route[0])
	q.check(delta<.004,"physics floor mismatch")
	print("Terrain collider rays ",sampled," worst difference ",delta," m")
	q.check(not w.inside_building(Vector3(-386.4,9.26,-151.4)),"No 7 courtyard sealed")
	q.check(w.inside_building(Vector3(-201.81,26.,-323.18)),"Six upper floor missing")
	m._place(-3.31,-463.3,-.78,-.26)
	m.zones.tick(m.walker.position)
	q.check(m.zones.dispatch("training.pad","inspect"),"no test pad")
	w.set_climate(1,true)
	w.nearby_lamps(Vector3(-320,15,-300))
	var on:=0
	for bulb in w.lights:
		if bulb.visible:on+=1
	q.check(on>=1 and on<=6,"night light pool")
	w.set_climate(1,false)
	for bulb in w.lights:q.check(not bulb.visible,"daytime active lamp")
	print("Night fixtures ",w.lamp_positions.size()," nearby enabled ",on)
	m._place(-80.064,-354.567,-1.386,.1)
	var start:Vector3=m.walker.position
	_walk(223)
	var finish:Vector3=m.walker.position
	print("Hill stairs from ",start," to ",finish)
	q.check(finish.x> -36.8 and finish.y-start.y>11.5,"flower slope blocked")
	m.yaw+=PI
	_walk(223)
	q.check(m.walker.position.distance_to(start)<.19,"downhill path blocked")
	m._place(-27,-536,0.,0.)
	m.zones.tick(m.walker.position)
	q.check(m.zones.dispatch("hill.pitch","inspect") and not m.zones.dispatch("training.pad","inspect"),"pitch/training overlap")
