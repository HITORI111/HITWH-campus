extends RefCounted
## Exercise the actual Walk, Flight, Dismiss and Dance state paths.
func run(q,m):
	var w=m.world
	var at:=Vector3(5.32,7.8,119.)
	var space:PhysicsDirectSpaceState3D=m.get_world_3d().direct_space_state
	for key in ["","concert","market","sports",""]:
		w.set_event(key)
		var hit:=space.intersect_ray(PhysicsRayQueryParameters3D.create(at+Vector3.UP,at-Vector3.UP*1.1,2))
		var y:float=w.terrain_y(at.x,at.z)
		q.check(not hit.is_empty() and absf(hit.position.y-y)<.012,"event floor miss "+key)
		q.check(absf(y-(8.09 if key=="concert" else 7.8))<.007,"event platform height "+key)
		q.check(w.event_deck.collision_layer==(2 if key=="concert" else 0),"event platform status")
	w.set_event("concert")
	m._place(5.32,100.,PI,0.)
	var step_high:=0.
	for j in 258:
		var before:float=m.walker.position.y
		m._step(Vector3.FORWARD,true,1./120.)
		step_high=maxf(step_high,absf(m.walker.position.y-before))
	q.check(m.walker.position.z>125.68 and absf(m.walker.position.y-8.09)<.01 and step_high<.064,"entrance aisle "+str(m.walker.position))
	m.yaw=.0
	for j in 258:m._step(Vector3.FORWARD,true,1./120.)
	q.check(m.walker.position.distance_to(Vector3(5.32,7.8,100.))<.037,"exit aisle")
	print("Concert walked 25.8m across platform then back, peak frame change ",step_high)
	w.set_event("")
	m.travel(0)

