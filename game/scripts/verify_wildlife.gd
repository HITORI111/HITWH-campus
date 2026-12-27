extends RefCounted
## Check entire closed splines rather than trusting a few safe-looking knots.
func run(q,m):
	var scene=m.world
	var life=m.wildlife
	var points:=0
	var space:PhysicsDirectSpaceState3D=m.get_world_3d().direct_space_state
	var sphere:=SphereShape3D.new()
	sphere.radius=.254
	var query:=PhysicsShapeQueryParameters3D.new()
	query.collision_mask=1
	query.shape=sphere
	var ids:={}
	for cat in life.cats:
		q.check(not ids.has(cat.data.id),"cat id")
		ids[cat.data.id]=true
		var worst:=.0
		var last:=cat.point(.0) as Vector2
		var prior:float=scene.terrain_y(last.x,last.y)
		var hits:=0
		var obstacle:=""
		var count:=ceili(cat.route.get_baked_length()/.095)
		var wet:=false
		for j in count+1:
			var s:Vector2=cat.point(j*.095)
			var p:=Vector3(s.x,scene.terrain_y(s.x,s.y),s.y)
			if scene.water(s.x,s.y):wet=true
			worst=maxf(worst,absf(prior-p.y))
			prior=p.y
			query.transform=Transform3D(Basis.IDENTITY,p+Vector3.UP*.279)
			var contacts:=space.intersect_shape(query,1)
			if not contacts.is_empty():
				hits+=1
				if obstacle.is_empty():obstacle=str(s)+" / "+str(contacts[0].collider.get_parent().name)
			points+=1
		q.check(not wet and worst<.052 and hits==0,"cat route "+cat.data.id+" hits "+str(hits)+" "+obstacle+" peak "+str(worst))
		var start:Vector3=cat.position
		var paw:Vector3=cat.actor.point("fl_p")
		cat.pause=.0
		cat.mark=cat.time+8.
		for j in 63:cat.tick(1./60.,Vector3(0.,40.,0.),start)
		q.check(cat.position.distance_to(start)>.31 and cat.actor.point("fl_p").distance_to(paw)>.19,"cat walk "+cat.name)
		q.check(not life.interact(cat.position).is_empty() and cat.companion>2.,"cat greet "+cat.name)
		for j in 64:cat.tick(1./60.,cat.position+Vector3.BACK,cat.position)
		q.check(cat.seat>.98 and cat.speed<.01,"cat sit "+cat.name)
		q.check(cat.actor.armature.get_bone_count()>=28,"cat skeleton")
		q.check(cat.actor.point("face").y-cat.position.y>.165,"cat head placement")
		cat.companion=0.
		cat.pause=0.
	q.check(life.cats.size()==6 and life.birds.size()==4,"current wildlife cast")
	q.check(life.interact(Vector3(0.,32.,0.)).is_empty(),"cat greet at long range")
	print("Cat swept spline ",points," contacts at 9.5cm sample distance; ",life.cats.size()," seated IK poses")
	var loop:float=life.swimming_course.get_baked_length()
	var clearance:=100.
	var bed:=100.
	for i in ceili(loop/.098):
		var pos:Vector2=life.course(i*.098)
		bed=minf(bed,scene.lakes.depth_at(pos.x,pos.y))
		clearance=minf(clearance,life.afloat.distance_to(pos))
	q.check(bed>.316 and clearance>3.65,"swan clearance "+str(bed)+"/"+str(clearance))
	var eye:Vector3=life.birds[1].point("head")
	var start:Vector3=life.birds[1].position
	var spacing:=100.
	var shake:=.0
	var original:float=life.headway
	for step in 1080:
		life.headway=original+loop*step/1080.
		life.clock_time=step*.103
		for j in life.birds.size():
			life.place_swan(j,.1,Vector3(1000,9,0),step%24==0)
			var actor=life.birds[j]
			for k in j:spacing=minf(spacing,actor.position.distance_to(life.birds[k].position))
		if step%24==0:
			var p:Vector3=life.birds[1].point("head")
			shake=maxf(shake,absf(p.y-eye.y))
	q.check(eye.is_finite() and start.is_finite() and shake>.142,"swan neck did not move "+str(shake))
	q.check(spacing>1.47,"swan crowding "+str(spacing))
	scene.set_climate(3,false)
	for bird in life.birds:
		var p:Vector3=bird.position
		q.check(absf(scene.lakes.floor_level(p.x,p.z)-life.current_level-.016)<.015,"bird standing over open water")
		q.check(bird.point("paddle_l").y>life.current_level+.01,"winter feet")
	life.headway=original
	scene.set_climate(1,false)
	print("Swan path ",loop," m, least raft distance ",clearance,", least water depth ",bed,", minimum separation ",spacing)
	m.travel(0)
