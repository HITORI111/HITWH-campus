extends RefCounted
func run(q,m):
	var w=m.world
	var total:=0
	var max_gap:=.0
	var swing:=.0
	var tilted:=0
	var models:={}
	# Match by the projected tyre centre, not by draw order. One site
	# can mix car bodies, bicycle racks, trees and pavement colliders.
	var boxes:Array[CollisionShape3D]=[]
	for rec in w.data.nodes:
		if not rec.has("parked_boxes"):continue
		var base:Node3D=w.registry[rec.id]
		for c in base.get_node("Collider").get_children():
			if not c.has_meta("parked"):continue
			boxes.append(c)
	var space:PhysicsDirectSpaceState3D=m.get_world_3d().direct_space_state
	var test:=PhysicsShapeQueryParameters3D.new()
	var point_probe:=SphereShape3D.new()
	point_probe.radius=.025
	test.shape=point_probe
	test.collision_mask=1
	var checked:=0
	var drift:=.0
	for rec in w.data.nodes:
		if rec.id.begins_with("northcar_"):models[rec.id]=rec
	for k in w.data.instances:
		if not k.begins_with("northcar_"):continue
		q.check(models.has(k) and models.has(k+"_far"),"missing pair of car models")
		q.check(models[k+"_far"].count<models[k].count*.36,"distant parked geometry too large")
		for point in w.data.instances[k]:
			var t:Transform3D=w.parked_pose(point)
			# Placement and site-local coordinates are rounded separately.
			# A cell key can split two positions on either side of a tie.
			var expected:Vector3=t*Vector3(0.,.729,0.)
			var index:=boxes.find_custom(func(box):return box.global_position.distance_to(expected)<.002)
			q.check(index>=0,"missing car collider "+str(expected))
			if index>=0:
				var shape:CollisionShape3D=boxes[index]
				drift=maxf(drift,shape.global_position.distance_to(expected))
				q.check(shape.global_basis.x.dot(t.basis.x.normalized())>.99999 and shape.global_basis.y.dot(t.basis.y.normalized())>.99999,"sloped car collision "+str(expected))
				q.check(shape.shape.size.distance_to(Vector3(4.41,1.53,1.876)*float(point[3]))<.001,"car size "+str(expected))
				for sign_x in [-1.,1.]:
					test.transform=Transform3D(Basis.IDENTITY,t*Vector3(sign_x*2.192,.72,0.))
					q.check(space.intersect_shape(test,16).any(func(hit):return hit.collider==shape.get_parent()),"car end not solid "+str(expected))
				boxes.remove_at(index)
				checked+=1
			var h:=t.basis.y.normalized().dot(Vector3.UP)
			q.check(h>.96 and t.is_finite(),"tilted vehicle "+str(t))
			if h<.99985:tilted+=1
			swing=maxf(swing,acos(clampf(h,-1.,1.)))
			for x in models[k].axles:
				for z in [-.843,.843]:
					var p:Vector3=t*Vector3(x,.003,z)
					var floor_y:float=w.terrain_y(p.x,p.z)
					max_gap=maxf(max_gap,absf(p.y-floor_y))
			total+=1
	var levels:=[0,0]
	for layer in w.parked_layers:
		var far:bool=layer.get_meta("far")
		levels[int(far)]+=layer.multimesh.instance_count
	q.check(levels[0]==total and levels[1]==total and total>150,"parked LOD count")
	q.check(max_gap<.152,"suspended tyre "+str(max_gap))
	q.check(checked==total and boxes.is_empty() and drift<.002,"parked car collider inventory")
	print("Parked collisions ",checked," max centre drift ",drift)
	print("Car placements ",total," parked on grade ",tilted," max tilt deg ",rad_to_deg(swing)," max tyre to ground distance ",max_gap)

