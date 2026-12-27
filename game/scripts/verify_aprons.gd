extends RefCounted
var m
var q
var w
var space:PhysicsDirectSpaceState3D
func ground(p:Vector3)->float:
	var hit:=space.intersect_ray(PhysicsRayQueryParameters3D.create(p+Vector3.UP*1.1,p-Vector3.UP*1.2,2))
	return -1000. if hit.is_empty() else hit.position.y

func run(test,main):
	m=main
	w=m.world
	q=test
	space=m.get_world_3d().direct_space_state
	var tested:=0
	var contacts:=0
	var max_error:=.0
	var extra:={"museum":true,"174336170":true,"174332835":true,"174337191":true,"252143266":true,"252143256":true,"174337032":true,"287735661":true,"85001":true,"287735950":true,"287830610":true,"174335476":true,"657768305":true,"1226893268":true}
	# Walk through the full-width landing to the glass. Separately
	# exercise the threshold collision beyond the walking support.
	for rec in w.data.nodes:
		if not rec.has("entrances") or not rec.id in w.decks.sources:continue
		var data:Dictionary=rec.entrances[0]
		var v:=Vector2(data.normal[0],data.normal[1])
		var entry:=Vector2(data.pos[0],data.pos[1])
		var s:=entry+v*4.11
		m._place(s.x,s.y,atan2(v.x,v.y),0.)
		var peak:=.0
		for j in 54:
			var prior:float=m.walker.position.y
			m._step(Vector3.FORWARD,false,1./90.)
			var p:Vector3=m.walker.position
			peak=maxf(peak,absf(prior-p.y))
			if j%4==0:
				var err:=absf(p.y-ground(p))
				if err>.032 and err>max_error:print("Support drift ",rec.id," at ",p," err ",err)
				max_error=maxf(max_error,err)
				contacts+=1
		var stop:Vector3=m.walker.position
		var d:float=Vector2(stop.x,stop.z).distance_to(entry)
		q.check(d<1.94 and d>1.18 and peak<.077,"dorm stoop "+rec.id+" distance "+str(d)+" slope "+str(peak))
		for j in 25:m._step(Vector3.FORWARD,true,1./120.)
		d=Vector2(m.walker.position.x,m.walker.position.z).distance_to(entry)
		q.check(d>1.11 and d<1.949,"missing glass threshold "+rec.id+" "+str(d))
		tested+=1
		extra.erase(rec.id)
	q.check(tested==30 and extra.is_empty(),"unregistered door apron "+str(tested))
	print("Dorm thresholds ",tested," floor samples ",contacts," max walk/physical error ",max_error)
	q.check(max_error<.032,"threshold support "+str(max_error))
	var point:=Vector3.ZERO
	for offset in [0.,-8.,8.]:
		m._place(-283.17,-714.+offset,-PI*.5,.043)
		var s:Vector3=m.walker.position
		var gap:=.0
		var peak:=.0
		var inside:=false
		for j in 217:
			var prior:float=m.walker.position.y
			m._step(Vector3.FORWARD,true,1./120.)
			var p:Vector3=m.walker.position
			peak=maxf(peak,absf(prior-p.y))
			inside=inside or w.inside_building(p)
			if j%3==0:gap=maxf(gap,absf(ground(p)-p.y))
		var top:Vector3=m.walker.position
		if offset==0.:point=top
		q.check(absf(top.y-s.y-5.076)<.04 and top.x>-262.56 and peak<.071,"library steps "+str(offset)+" position "+str(top)+" peak "+str(peak))
		q.check(not inside and gap<.01,"library stair support or footprint "+str(gap))
		m.yaw+=PI
		for j in 217:m._step(Vector3.FORWARD,true,1./120.)
		q.check(m.walker.position.distance_to(s)<.069,"library descent "+str(offset))
		print("Library stairs ",offset," ",s," to ",top," support error ",gap," peak ",peak)
	if point.x>-262.8:
		var host:Node3D=w.registry["library"]
		var local:=host.to_local(point)
		var base:float=w.land_height(point.x,point.z)
		q.check(w.damage("library",110.),"library hide")
		q.check(absf(w.terrain_y(point.x,point.z)-base)<.005 and host.get_node("WalkingSurface").collision_layer==0,"stair after hiding")
		w.reset_building("library")
		q.check(w.set_building_pose("library",Vector2(-191.,-721.),.209),"library relocation")
		var moved:=host.to_global(local)
		q.check(absf(w.terrain_y(point.x,point.z)-base)<.005 and absf(w.terrain_y(moved.x,moved.z)-moved.y)<.01,"detached stair after moving")
		w.reset_building("library")
		q.check(absf(w.terrain_y(point.x,point.z)-point.y)<.01,"unrestored stair")
	m.travel(0)
