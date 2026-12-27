extends RefCounted
# 6.6 m setback and 1.91 m total rise are model hypotheses. This script
# tests only continuity, the registered sightline and real in-game clearance.
func run(q,m):
	var entrance:Dictionary
	var north:Dictionary
	var sign0:Vector3
	var direction:Vector3
	var door9:Vector3
	var space:PhysicsDirectSpaceState3D=m.get_world_3d().direct_space_state
	var visible_names:=0
	for rec in m.world.data.nodes:
		if rec.id=="food_yard":entrance=rec
		if rec.id=="174334433":north=rec.get("north_glazing",{})
		if rec.id not in ["174334433","1226893270","cainiao"] and not rec.has("entry_fascia"):continue
		for label in rec.signs:
			var loc:Vector3=m.world.registry[rec.id].position+Vector3(label[1],label[2],label[3])
			var normal:=Vector3(-sin(label[6]),0,cos(label[6]))
			# Look along the normal and obliquely down from above the
			# canopy. An inset sign can disappear behind a sheet roof.
			for high in [-1.02,3.71]:
				var eye:Vector3=loc+normal*4.4+Vector3.UP*high
				var hit:=space.intersect_ray(PhysicsRayQueryParameters3D.create(eye,loc,1))
				q.check(hit.is_empty(),"occluded name "+str(label[0])+" from "+str(eye))
			visible_names+=1
			match label[0].replace(" ",""):
				"九公寓":door9=loc
				"学子餐厅":
					sign0=loc
					direction=Vector3(-sin(label[6]),0,cos(label[6]))
	q.check(visible_names==11,"dorm, restaurant or service names missing")
	q.check(entrance.flights.size()==3 and entrance.post_count==2,"three level changes or globe lights")
	var line:=sign0-door9
	line.y=.0
	line=line.normalized()
	q.check(line.dot(direction)<-.99999,"dining and dorm axes")
	var start:=door9+line*2.89
	m._place(start.x,start.z,atan2(-line.x,-line.z),.084)
	var initial:Vector3=m.walker.position
	var peak:=.0
	var travel:=.0
	var top:=.0
	var offset:=.0
	for j in 366:
		var p:Vector3=m.walker.position
		m._step(Vector3.FORWARD,true,1./120.)
		var now:Vector3=m.walker.position
		travel=(now-initial).dot(line)
		peak=maxf(peak,absf(now.y-p.y))
		offset=maxf(offset,absf((now-initial).dot(line.cross(Vector3.UP))))
		top=now.y-initial.y
	q.check(travel>35.8 and offset<.052 and peak<.076 and top>1.7 and top<2.1,"dining approach blocked at "+str(m.walker.position)+" dist "+str(travel)+" rise "+str(top)+" deviation "+str(offset))
	m.yaw+=PI
	for j in 366:m._step(Vector3.FORWARD,true,1./120.)
	var loop:float=m.walker.position.distance_to(initial)
	q.check(loop<.06,"dining return "+str(loop))
	print("Nine to restaurant centre: ",travel," m elevation change ",top," m max step ",peak," m reverse miss ",loop)
	q.check(not north.is_empty(),"missing north glazing stair")
	if not north.is_empty():
		var inward:=Vector2(north.direction[0],north.direction[1]).normalized()
		var toe:=Vector2(north.toe[0],north.toe[1])
		for shift in [-1.,0.,1.]:
			var origin:Vector2=toe-inward*.8+inward.orthogonal()*shift
			m._place(origin.x,origin.y,atan2(-inward.x,-inward.y),0.)
			var begin:Vector3=m.walker.position
			var count:=roundi((north.run+1.3)*10.)
			var highest_step:=0.
			for k in count:
				var prior:float=m.walker.position.y
				m._step(Vector3.FORWARD,true,1./120.)
				highest_step=maxf(highest_step,absf(m.walker.position.y-prior))
			var stop:Vector3=m.walker.position
			var gain:float=stop.y-begin.y
			q.check(absf(gain-north.rise)<.063 and highest_step<.064,"north landing rise "+str(gain)+" max "+str(highest_step))
			m.yaw+=PI
			for k in count:m._step(Vector3.FORWARD,true,1./120.)
			q.check(m.walker.position.distance_to(begin)<.061,"north stairs return "+str(m.walker.position))
		print("North restaurant stair, both directions on three lines; ",visible_names," sign positions checked")
	m.travel(0)
