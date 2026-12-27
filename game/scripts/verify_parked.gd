extends RefCounted
func run(q,m):
	var w=m.world
	var total:=0
	var max_gap:=.0
	var swing:=.0
	var tilted:=0
	var models:={}
	for rec in w.data.nodes:
		if rec.id.begins_with("northcar_"):models[rec.id]=rec
	for k in w.data.instances:
		if not k.begins_with("northcar_"):continue
		q.check(models.has(k) and models.has(k+"_far"),"missing pair of car models")
		q.check(models[k+"_far"].count<models[k].count*.36,"distant parked geometry too large")
		for point in w.data.instances[k]:
			var t:Transform3D=w.parked_pose(point)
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
	print("Car placements ",total," parked on grade ",tilted," max tilt deg ",rad_to_deg(swing)," max tyre to ground distance ",max_gap)

