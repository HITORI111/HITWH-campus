extends RefCounted
## Distances are on XZ, with the same terrain/deck height sampler as the player.
var curve:=Curve2D.new()
var closed:=false
var length:=0.
var start:=Vector2.ZERO
var key:=""
var bounds:=Rect2()

func setup(id:String,data:Dictionary):
	key=id
	closed=data.loop
	var points:=PackedVector2Array()
	for p in data.vertices:points.append(Vector2(p[0],p[1]))
	# The existing 0.7 LFS roster crosses two doors that now require F.
	# Clip just that old path to its last eight metres in the courtyard.
	# Rebuilt and custom rosters already supply their own complete route.
	if id=="six" and points==PackedVector2Array([Vector2(-196.4,-341.43),Vector2(-201.86,-323.08),Vector2(-207.56,-303.44)]):
		points=PackedVector2Array([points[2].move_toward(points[1],8.),points[2]])
	start=points[0]
	bounds=Rect2(start,Vector2.ZERO)
	curve.bake_interval=.125
	for j in points.size()+(1 if closed else 0):
		var i:=j%points.size()
		var a:=points[i]
		var control:=Vector2.ZERO
		if closed or (i>0 and i+1<points.size()):
			var before:=points[posmod(i-1,points.size())]
			var after:=points[(i+1)%points.size()]
			control=(after-before).normalized()*minf((after-before).length()/6.,minf(a.distance_to(before),a.distance_to(after))*.36)
		curve.add_point(a,-control,control)
		bounds=bounds.expand(a)
	length=curve.get_baked_length()
	bounds=bounds.grow(2.)
	return self

func sample(s:float)->Vector2:
	if length<.001:return start
	return curve.sample_baked(fposmod(s,length) if closed else clampf(s,0.,length),true)

func direction(s:float)->Vector2:
	return (sample(s+.31)-sample(s-.31)).normalized()
