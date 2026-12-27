extends RefCounted
## Enter from the ring road, walk under the canopy, then reverse.
## The north and west stairs are exercised independently in verify_trial.
func run(q,m):
	var defs:={}
	for obj in m.world.data.nodes:
		if obj.id in ["174335473","174335474","yanxue-south","research-apron"]:
			defs[obj.id]=obj
	q.check(defs.size()==4,"missing research wing or court")
	if defs.size()!=4:
		return
	var campus=m.world.registry
	q.check(campus["dome"].get_parent()==campus["174335473"],"research dome detached from host")
	q.check(defs["174335474"].upper_tiers.size()==2,"east return changed height")
	q.check(defs["research-apron"].parked.cars>0,"missing parking on east apron")
	q.check(defs["yanxue-south"].parked.cars>0,"missing south curb parking")
	var space:PhysicsDirectSpaceState3D=m.get_world_3d().direct_space_state
	for item in [["174335473",2,16.6,-5.048],["174335473",2,16.6,5.048],["174335474",0,17.6,0.]]:
		var portal:Dictionary=defs[item[0]].entry_zones[item[1]]
		var normal:=Vector2(portal.normal[0],portal.normal[1]).normalized()
		var center:=Vector2(portal.pos[0],portal.pos[1])+Vector2(normal.y,-normal.x)*float(item[3])
		var toe:Vector2=center+normal*float(item[2])
		var frames:=roundi((float(item[2])-2.4)*5.)
		m._place(toe.x,toe.y,atan2(normal.x,normal.y),0.)
		var origin:Vector3=m.walker.position
		var peak:=.0
		var drift:=.0
		for j in range(frames):
			var last:Vector3=m.walker.position
			m._step(Vector3.FORWARD,true,1./60.)
			var at:Vector3=m.walker.position
			peak=maxf(peak,absf(at.y-last.y))
			if j%3==0:
				var hit:=space.intersect_ray(PhysicsRayQueryParameters3D.create(at+Vector3.UP,at-Vector3.UP,2))
				if hit.is_empty():
					drift=1000.
				else:
					drift=maxf(drift,absf(hit.position.y-at.y))
		var top:Vector3=m.walker.position
		q.check(Vector2(top.x,top.z).distance_to(center+normal*2.4)<.23,"blocked entry "+item[0]+" "+str(top))
		q.check(peak<.09 and drift<.032,"uneven surface "+item[0]+" peak "+str(peak)+" mismatch "+str(drift))
		if item[1]==2:
			q.check(absf(top.y-origin.y-defs["yanxue-south"].rise_m)<.035,"south stair rise")
		m.yaw+=PI
		for j in range(frames):m._step(Vector3.FORWARD,true,1./60.)
		q.check(origin.distance_to(m.walker.position)<.22,"failed return "+item[0])
		print("Research walk ",item[0]," from ",origin," to ",top," peak ",peak," mismatch ",drift)
	m.travel(0)
