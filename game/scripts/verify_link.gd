extends RefCounted
## Test separate routes at one horizontal coordinate. Descending in flight,
## placing via guide, and walking should all pick the intended surface.
func run(q,m):
	var w=m.world
	var link:Dictionary
	for rec in w.data.nodes:
		if rec.id=="main":link=rec.rear_link
	var axis:float=(link.west+link.east)*.5
	var lower:float=link.street_y
	var bridge:float=link.deck
	var upper:float=link.landing
	var z:float=link.street
	var peak:=.0
	var space:PhysicsDirectSpaceState3D=m.get_world_3d().direct_space_state
	for x in [axis-2.,axis,axis+2.]:
		for from_y in [lower+.839,bridge+3.4]:
			var expected:=bridge if from_y>bridge else lower
			m._place(x,z,0.,0.)
			m.flying=true
			m.walker.position.y=from_y
			m._try_ground()
			q.check(not m.flying and absf(m.walker.position.y-expected)<.035,"wrong level "+str(x)+" from "+str(from_y)+": "+str(m.walker.position))
			var ray:=PhysicsRayQueryParameters3D.create(Vector3(x,expected+1.,z),Vector3(x,expected-1.,z),4 if expected==bridge else 2)
			var hit:=space.intersect_ray(ray)
			q.check(not hit.is_empty() and absf(hit.position.y-expected)<.014,"missing walking support "+str(m.walker.position))
	for lane in [-2.,0.,2.]:
		for d in [-1.,1.]:
			m._place(axis-d*22.,z+lane,(-PI*.5 if d>0 else PI*.5),.0)
			var old:Vector3=m.walker.position
			for k in 228:
				m._step(Vector3.FORWARD,true,1./60.)
				peak=maxf(peak,absf(m.walker.position.y-old.y))
				old=m.walker.position
			q.check((old.x-axis)*d>22.56 and absf(old.y-lower)<.167,"underpass obstructed "+str(old))
	var point:Vector3
	for offset in [-2.6,.0,2.6]:
		m._place(axis+offset,-86.,PI,.0)
		var previous:Vector3=m.walker.position
		for j in 206:
			m._step(Vector3.FORWARD,true,1./60.)
			point=m.walker.position
			peak=maxf(peak,absf(point.y-previous.y))
			if point.z> -64.5 and point.z< -50.93:q.check(absf(point.y-bridge)<.039,"bridge floor drift "+str(point))
			previous=point
		q.check(point.z> -48.45 and point.z< -47.012 and absf(point.y-upper)<.04,"upper doorway missing or blocked "+str(point))
		m.yaw=.022 if offset==0 else .0
		for j in 415:
			m._step(Vector3.FORWARD,true,1./60.)
			point=m.walker.position
			peak=maxf(peak,absf(point.y-previous.y))
			previous=point
		q.check(point.z< -129.3 and point.y>16.82,"upper walk to museum interrupted "+str(point))
	q.check(peak<.102,"link or stair jump "+str(peak))
	print("Two levels on H north link: lower ",lower," bridge ",bridge," entrance ",upper," max step ",peak," museum path ",point)
	m.travel(0)
