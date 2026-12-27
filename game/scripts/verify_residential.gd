extends RefCounted
## The first twelve halls have no retrofitted shafts. Check sky and roof
## contacts independently from the inventory of pre-existing stair windows.
const EARLY:=["155225091","174336463","174336460","174336461","155225090","174336462","636443696","425467441","425467442","424022301","425467438","657768306"]
const LINKED:=["636443696","425467441","425467442","424022301","425467438"]
func run(q,m):
	var w=m.world
	var space:PhysicsDirectSpaceState3D=m.get_world_3d().direct_space_state
	var shape:=PhysicsShapeQueryParameters3D.new()
	var s:=SphereShape3D.new()
	s.radius=.099
	shape.shape=s
	shape.collision_mask=1
	var count:=0
	var wings:=0
	for rec in w.data.nodes:
		if rec.id not in EARLY:continue
		q.check(not rec.has("lifts") and not rec.has("lift_source"),"unexpected proposed addition "+rec.id)
		q.check(rec.entrances.size()==1,"entrance count "+rec.id)
		count+=1
		if rec.id not in LINKED:continue
		var base:Node3D=w.registry[rec.id]
		var door:Dictionary=rec.entrances[0]
		var p:=Vector3(door.pos[0],base.position.y+14.,door.pos[1])-Vector3(door.normal[0],0,door.normal[1])*3.15
		shape.transform=Transform3D(Basis.IDENTITY,p)
		q.check(space.intersect_shape(shape,1).is_empty(),"high wall still spans gallery "+rec.id)
		var ray:=PhysicsRayQueryParameters3D.create(p,p-Vector3.UP*10.,1)
		var hit:=space.intersect_ray(ray)
		q.check(not hit.is_empty() and absf(hit.position.y-base.position.y-rec.cap_y)<.158,"no gallery cap "+rec.id)
		wings+=1
	q.check(count==EARLY.size() and wings==LINKED.size(),"dorm and bridge inventory")
	for direction in [1.,-1.]:
		var entrance:=Vector2(-399.95,-177.64)
		var d:=Vector2(.438371,.898794)
		var a:=entrance+d*(-2.35 if direction>0. else 18.58)
		m._place(a.x,a.y,atan2(-d.x*direction,-d.y*direction),0.)
		var crossed:=false
		for j in 210:
			m._step(Vector3.FORWARD,true,1./120.)
			if w.inside_building(m.walker.position):crossed=true
		var end:Vector2=a+d*21.*float(direction)
		var actual:=Vector2(m.walker.position.x,m.walker.position.z)
		q.check(end.distance_to(actual)<.18 and not crossed,"7 covered route at "+str(actual)+" target "+str(end)+" inside "+str(crossed))
	print("Unmodified dorm cores ",count," open low links ",wings," 7 central passage checked both ways")
	m.travel(0)
