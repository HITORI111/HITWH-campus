extends RefCounted
## Verify the high east apron and its low outer walk independently.
## The three original west stair lanes are checked by verify_aprons.
func run(q,m):
	var w=m.world
	var lib:Dictionary={}
	for rec in w.data.nodes:
		if rec.id=="library":
			lib=rec
			break
	q.check(lib.has("rear_level") and lib.walk_surfaces.size()==7,"missing library rear apron")
	if not lib.has("rear_level"):return
	var height:float=lib.rear_level
	var low:float=lib.pos[1]
	var space:PhysicsDirectSpaceState3D=m.get_world_3d().direct_space_state
	for test in [
		["library_ring",Vector2(-178.8,-662.),Vector2(-178.8,-766.)],
		["low_perimeter",Vector2(-191.89,-689.),Vector2(-191.89,-739.)],
		["service_apron",Vector2(-178.8,-714.),Vector2(-196.6,-714.)],
		["service_side",Vector2(-178.8,-721.2),Vector2(-196.6,-721.2)],
		["cycle_aisle",Vector2(-282.77,-698.),Vector2(-282.77,-686.)]]:
		var start:Vector2=test[1]
		var end:Vector2=test[2]
		var dir:Vector2=start.direction_to(end)
		var steps:=roundi(start.distance_to(end)*5.)
		m._place(start.x,start.y,atan2(-dir.x,-dir.y),0.)
		var origin:Vector3=m.walker.position
		var drift:=.0
		var peak:=.0
		var clearance:=.0
		var inside:=false
		for side in range(2):
			for i in range(steps):
				var last:Vector3=m.walker.position
				m._step(Vector3.FORWARD,true,1./60.)
				var at:Vector3=m.walker.position
				peak=maxf(peak,absf(at.y-last.y))
				if i%4==1:
					var ray:=PhysicsRayQueryParameters3D.create(at+Vector3.UP*.7,at-Vector3.UP*.71,6,[m.walker.get_rid()])
					var hit:=space.intersect_ray(ray)
					drift=maxf(drift,100. if hit.is_empty() else absf(hit.position.y-at.y))
					inside=inside or w.inside_building(at)
					if test[0]=="low_perimeter":
						clearance=maxf(clearance,absf(at.y-low))
					elif test[0].begins_with("service"):
						clearance=maxf(clearance,absf(at.y-low-height))
			var here:Vector3=m.walker.position
			var target:=end if side==0 else start
			q.check(Vector2(here.x,here.z).distance_to(target)<.12,"blocked "+test[0]+" at "+str(here))
			m.yaw+=PI
		q.check(not inside and clearance<.028 and drift<.032 and peak<.055,"bad support "+test[0]+" peak "+str(peak)+" drift "+str(drift)+" plane "+str(clearance))
		q.check(origin.distance_to(m.walker.position)<.12,"failed return "+test[0])
		print("Library ",test[0]," peak ",peak," support error ",drift," plane error ",clearance)
	var host:Node3D=w.registry["library"]
	var hi:=low+height
	var above:=Vector3(-191.89,hi,-714.)
	var local:=host.to_local(above)
	var where:=Vector2(above.x,above.z)
	q.check(absf(m.floor_for(where.x,where.y,hi)-hi)<.01 and absf(m.floor_for(where.x,where.y,low)-low)<.01,"ambiguous library decks")
	q.check(w.damage("library",110.),"failed to hide library")
	q.check(absf(m.floor_for(where.x,where.y,hi)-low)<.01 and host.get_node("UpperWalkingSurface").collision_layer==0,"left suspended east apron")
	w.reset_building("library")
	q.check(w.set_building_pose("library",Vector2(-243.,-718.),.08),"failed to move library")
	var moved:=host.to_global(local)
	q.check(absf(m.floor_for(moved.x,moved.z,hi)-moved.y)<.01 and absf(m.floor_for(where.x,where.y,hi)-low)<.01,"detached library east apron")
	w.reset_building("library")
	q.check(absf(m.floor_for(where.x,where.y,hi)-hi)<.01,"unrestored library east apron")
	m.travel(0)
