extends RefCounted
## Unit entrances are photo-based where possible and inferred elsewhere.
## Guard the underside of the eaves, the door contacts and parking aisles.
func run(q,m):
	var w=m.world
	var space:PhysicsDirectSpaceState3D=m.get_world_3d().direct_space_state
	var bases:=0
	var entries:=0
	var worst:=0.
	var tracks:=0
	for rec in w.data.nodes:
		if rec.id=="taoyuan-apron":
			for path in rec.route_checks:
				var a:=Vector2(path[0][0],path[0][1])
				var b:=Vector2(path[1][0],path[1][1])
				var d:=b-a
				m._place(a.x,a.y,atan2(-d.x,-d.y),0.)
				for target in [b,a]:
					for j in roundi(d.length()*10.):
						m._step(Vector3.FORWARD,true,1./120.)
					var here:=Vector2(m.walker.position.x,m.walker.position.z)
					q.check(target.distance_to(here)<.137,"parking lane "+str(target)+" stopped "+str(here))
					m.yaw+=PI
				tracks+=1
		if not rec.has("unit_faces"):continue
		bases+=1
		var host:Node3D=w.registry[rec.id]
		for unit in rec.unit_faces:
			var p:=Vector2(unit.point[0],unit.point[1])
			var normal:=Vector2(unit.normal[0],unit.normal[1])
			var pt:=Vector3(p.x,unit.toe+1.11,p.y)
			# Entrance support boxes are on the same local node as the cap.
			# The point is ~1 metre beyond the outer wall in this direction.
			var dx:=Vector3(normal.x,0.,normal.y)
			var hit:=space.intersect_ray(PhysicsRayQueryParameters3D.create(pt+dx*2.13,pt-dx*2.21,1))
			q.check(not hit.is_empty() and hit.collider.get_parent()==host,"missing entry wall "+rec.id)
			var diff:=absf(unit.toe-w.terrain_y(p.x,p.y))
			worst=maxf(worst,diff)
			entries+=1
	q.check(bases==17 and tracks==4 and entries==46 and worst<.004,"residential block support count "+str(entries)+" or grade "+str(worst))
	print("Row homes ",bases," entrance faces ",entries," foot contacts ",worst," apron walks ",tracks)
	m.travel(0)
