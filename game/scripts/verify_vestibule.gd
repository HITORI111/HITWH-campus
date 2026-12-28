extends RefCounted
## Test both independently actuated thresholds, including a turn on the rail.
var space:PhysicsDirectSpaceState3D

func ray(frame:Node3D,u:float)->Dictionary:
	var a:=frame.to_global(Vector3(u,1.24,-.48))
	var b:=frame.to_global(Vector3(u,1.24,.48))
	return space.intersect_ray(PhysicsRayQueryParameters3D.create(a,b,1))

func run(q,m):
	var w=m.world
	var doors=w.doors
	space=m.get_world_3d().direct_space_state
	q.check(doors.pairs.size()==2,"missing two lobby thresholds")
	if doors.pairs.size()!=2:return
	var id:="174336462"
	var host:Node3D=w.registry[id]
	var first:Node3D=doors.pairs[0].frame
	var initial:=first.global_transform
	m.travel(0)
	for section in doors.pairs:
		var f:Node3D=section.frame
		var at:Vector3=f.global_position
		var far:Vector3=at+f.global_basis.z*5.7
		q.check(section.owner==id and f.get_parent()==host,"detached glass door")
		q.check(not ray(f,.25).is_empty() and not ray(f,-.27).is_empty(),"closed glass has no collision")
		q.check(not ray(f,1.47).is_empty(),"missing fixed sidelight")
		var near:Vector3=at-f.global_basis.z*2.
		for j in 90:doors.tick(near,1./60.)
		q.check(not section.open and section.amount==0.,"approach opened manual door")
		q.check(doors.manual(section,near),"manual request from road")
		doors.tick(near,.08)
		q.check(section.amount>.01 and section.amount<.98,"door movement has no intermediate position")
		for j in 30:doors.tick(near,1./60.)
		q.check(ray(f,.81).is_empty() and ray(f,-.81).is_empty(),"invisible barrier across open door")
		q.check(not ray(f,1.47).is_empty(),"side glazing lost collision on opening")
		q.check(not doors.manual(section,at),"accepted close on occupant")
		for j in 125:doors.tick(far,1./60.)
		q.check(section.amount==1. and ray(f,.11).is_empty(),"walking away closed a door")
		var other:Node3D=doors.pairs[1 if f==first else 0].frame
		q.check(not ray(other,.18).is_empty(),"other portal moved without input")
		q.check(doors.manual(section,at+f.global_basis.z*1.5),"manual request from court")
		doors.tick(near,.08)
		var partial:float=section.amount
		for j in 25:doors.tick(at,1./60.)
		q.check(partial<1. and section.amount==partial and ray(f,.12).is_empty(),"moving door pinched visitor")
		for j in 45:doors.tick(near,1./60.)
		q.check(section.amount==0. and not ray(f,.39).is_empty(),"manual close failed")
	var moved:=Vector2(host.position.x+8.,host.position.z-4.5)
	w.set_building_pose(id,moved,.41)
	q.check(first.global_position.distance_to(initial.origin)>2. and first.get_parent()==host,"door did not follow moved building")
	w.damage(id,100.)
	for section in doors.pairs:
		q.check(not section.frame.is_visible_in_tree() and section.left.collision_layer==0 and section.right.collision_layer==0,"orphan door after damage")
	w.reset_building(id)
	q.check(first.global_transform.is_equal_approx(initial) and doors.pairs[0].left.collision_layer==1,"bad restored door")
	m.travel(0)
	print("Vestibule: two independent manual pairs, obstruction hold, side glazing, rotation, damage and restore")
