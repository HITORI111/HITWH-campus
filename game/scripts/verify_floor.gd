extends RefCounted
## Compare contact heights on both sides of every resolution transition.
func run(q,m):
	var w=m.world
	var space:PhysicsDirectSpaceState3D=m.get_world_3d().direct_space_state
	var points:=PackedVector2Array()
	var g:=RandomNumberGenerator.new()
	g.seed=801249
	for j in 12000:
		if j%3==0:points.append(Vector2(g.randf_range(-1549.9,1349.9),g.randf_range(-1849.9,1299.9)))
		else:points.append(Vector2(g.randf_range(-799.99,399.99),g.randf_range(-1099.99,499.99)))
	for j in 100:
		for delta in [-.015,.015]:
			for x in [-800.,400.]:points.append(Vector2(x+delta,g.randf_range(-1099.98,499.98)))
			for z in [-1100.,500.]:points.append(Vector2(g.randf_range(-799.96,399.96),z+delta))
	var error:=0.
	var missed:=0
	for p in points:
		var y:float=w.terrain_y(p.x,p.y)
		var ray:=PhysicsRayQueryParameters3D.create(Vector3(p.x,y+2.2,p.y),Vector3(p.x,y-2.2,p.y),2)
		var hit:=space.intersect_ray(ray)
		if hit.is_empty():
			if missed<4:print("Uncovered terrain ",p)
			missed+=1
			continue
		error=maxf(error,absf(hit.position.y-y))
	q.check(error<.004 and not missed,"physics heightfield sample mismatch")
	print("Heightfield rays ",points.size()," misses ",missed," max delta ",error)
