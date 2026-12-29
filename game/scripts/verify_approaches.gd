extends RefCounted
## Follow the centreline with the normal character controller and query
## the finished height triangles. Source heights are design estimates.
var qa
var main
var world
var tests
var steps:=0

func route(id:String)->PackedVector2Array:
	var result:=PackedVector2Array()
	var i:String=world.data.map.road_ids.find_key(id)
	for pt in world.data.map.roads[i.to_int()][1]:
		result.append(Vector2(pt[0],pt[1]))
	return result

func foot()->Vector2:
	return Vector2(main.walker.position.x,main.walker.position.z)

func _follow(line:PackedVector2Array,label:String,slope:int=0)->bool:
	var start:=line[0]
	main._place(start.x,start.y,0.,0.)
	var worst:=0.
	for i in range(1,line.size()):
		var vector:=line[i]-foot()
		var length:=vector.length()
		var n:=maxi(1,ceili(length/.2))
		main.yaw=atan2(-vector.x,-vector.y)
		for step in n:
			var old:float=main.walker.position.y
			main._step(Vector3.FORWARD,true,length/(12.*n))
			steps+=1
			var dy:float=main.walker.position.y-old
			worst=maxf(worst,absf(dy))
			if slope*dy<-.001 or absf(dy)>.048:
				qa.check(false,label+" step "+str(dy)+" near "+str(foot()))
				return false
		if foot().distance_to(line[i])>.17:
			qa.check(false,label+" blocked at "+str(foot())+" before "+str(line[i]))
			return false
	print(label," walked ",start," to ",foot()," max step ",worst)
	return true

func _rise():
	var line:=PackedVector2Array()
	for p in route("110496025"):
		if p.y< -813.:
			var prev:=line[-1]
			line.append(prev.lerp(p,(-813.-prev.y)/(p.y-prev.y)))
			break
		line.append(p)
	var slope_min:=INF
	var slope_max:=-INF
	var length:=0.
	var start:float=tests.ground(line[0])
	var end:float=tests.ground(line[-1])
	for i in range(1,line.size()):
		var a:=line[i-1]
		var b:=line[i]
		var d:=b-a
		length+=d.length()
		var n:=ceili(d.length()*4.)
		for offset in [-2.5,0.,2.5]:
			var shift:Vector2=d.normalized().orthogonal()*offset
			var last:float=tests.ground(a+shift)
			for j in range(1,n+1):
				var value:float=tests.ground(a.lerp(b,float(j)/n)+shift)
				var slope:float=(value-last)*n/d.length()
				slope_min=minf(slope_min,slope)
				slope_max=maxf(slope_max,slope)
				last=value
	qa.check(length>850. and line[-1].y< -812.9 and end-start>19. and slope_min>0. and slope_max<.06,"Xuezi profile")
	var mid:float=tests.ground(Vector2(-259.,51.))
	var margin:float=minf(tests.ground(Vector2(-259.,43.)),tests.ground(Vector2(-259.,63.)))-mid
	qa.check(margin>.15 and margin<.60 and tests.ground(Vector2(-293.,51.))>mid+.1 and tests.ground(Vector2(-221.,51.))>mid+.1,"M forecourt hollow")
	print("Xuezi ",length," m; rise ",end-start," m; min / max grades ",slope_min," / ",slope_max,"; M low point ",mid," m")
	_follow(line,"Xuezi uphill",1)
	line.reverse()
	_follow(line,"Xuezi downhill",-1)

func _turn(a:Vector2,corner:Vector2,b:Vector2,label:String):
	# Fillet a turn at a junction with a 5.6 m centre radius. Sweep the
	# full box along chords at most 35 cm long, updating yaw per chord.
	var incoming:=(corner-a).normalized()
	var outgoing:=(b-corner).normalized()
	var angle:=incoming.angle_to(outgoing)
	var radius:=5.6
	var cut:=radius*tan(absf(angle)*.5)
	var p:=corner-incoming*cut
	var centre:=p+incoming.rotated(signf(angle)*PI*.5)*radius
	var axis:=p-centre
	var steps_at_turn:=ceili(absf(angle)*radius/.35)
	tests._move_box(qa,a,p,label)
	for j in range(1,steps_at_turn+1):
		var target:=centre+axis.rotated(angle*j/steps_at_turn)
		tests._move_box(qa,p,target,label)
		p=target
	qa.check(p.distance_to(corner+outgoing*cut)<.001,"parking turn tangent")
	tests._move_box(qa,p,b,label)

func _parking():
	var lot:Dictionary
	for rec in world.data.nodes:
		if rec.id=="m_rear_parking":lot=rec
	qa.check(not lot.is_empty(),"M rear court")
	if lot.is_empty():return
	var occupied:=0
	var free:=0
	var probe:=PhysicsShapeQueryParameters3D.new()
	var box:=BoxShape3D.new()
	box.size=Vector3(tests.LENGTH,tests.HEIGHT-tests.CLEAR,tests.WIDTH)
	probe.shape=box
	probe.collision_mask=1|4
	probe.exclude=[main.walker.get_rid()]
	for slot in lot.spaces:
		var p:=Vector2(slot[0],slot[1])
		var y:float=tests.ground(p)
		probe.transform=Transform3D(Basis(Vector3.UP,PI/2.),Vector3(p.x,y+(tests.HEIGHT+tests.CLEAR)*.5,p.y))
		var hits:Array=tests.space.intersect_shape(probe,16)
		if slot[2]:
			occupied+=1
			qa.check(hits.size()==1 and hits[0].collider.get_parent()==world.registry.m_rear_parking,"M occupied bay "+str(p))
		else:
			free+=1
			qa.check(hits.is_empty(),"M empty bay obstructed "+str(p))
	qa.check(occupied==lot.parked.cars and occupied+free==72 and free>0,"M spaces")
	var entry:=route("m_entry")
	var nearest:=INF
	var approach:=Vector2.ZERO
	var side:=route("142930358")
	for i in range(1,side.size()):
		var d:=entry[0].distance_to(Geometry2D.get_closest_point_to_segment(entry[0],side[i-1],side[i]))
		if d<nearest:
			nearest=d
			approach=(side[i]-side[i-1]).normalized()
	qa.check(nearest<.01 and entry[0].x> -214 and entry[-1].x> -296,"M must enter from G, not across Xuezi")
	var loop:=route("m_loop")
	qa.check(loop[0].distance_to(loop[-1])<.001,"M parking circuit")
	# The two straight passes do not test entry into a curved lane.
	# Join the G road to the mouth, then turn north/south into the ring.
	var junction:=Vector2(-INF,entry[0].y)
	for p in loop:junction.x=maxf(junction.x,p.x)
	for side_sign in [-1.,1.]:
		_turn(entry[0]+approach*11.*side_sign,entry[0],junction,"G to M")
		for gate in [junction,entry[-1]]:
			var from_x:Vector2=entry[0] if gate==junction else gate+Vector2.RIGHT*11.
			_turn(from_x,gate,gate+Vector2.DOWN*6.7*side_sign,"M ring")
	for line in [entry,loop]:
		for k in 2:
			for i in range(1,line.size()):tests._move_box(qa,line[i-1],line[i],"M parking")
			line.reverse()
	_follow(entry,"M drive from G")
	_follow(PackedVector2Array([Vector2(-257.,-9.84),Vector2(-257.,-62.8)]),"M crosswalk to services")
	print("M parking ",occupied," occupied + ",free," free bays, 6 turning arcs, inlet and loop swept both ways")

func run(q,m,roads):
	qa=q
	main=m
	world=m.world
	tests=roads
	_rise()
	_parking()
	print("Approach steps ",steps)
	main.travel(0)
