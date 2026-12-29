extends Node3D
## Local -Z is forward. Geometry dimensions below are in millimetres.
const COAT := Vector3(78, 68, 111)
var _body: MeshInstance3D
var _head: MeshInstance3D
var _feet: Array[MeshInstance3D] = []
var _surface := SurfaceTool.new()
var _material := ShaderMaterial.new()
var _index := 0

func _ready():
	_material.shader = preload("res://scripts/animal.gdshader")
	_begin()
	_oval(Vector3.ZERO, COAT, "654638")
	_oval(Vector3(0, -12, -18), Vector3(73, 54, 95), "d7b489")
	_quills()
	_body = _part("Coat", _surface.commit())

	_begin()
	_oval(Vector3.ZERO, Vector3(58, 49, 54), "c0976a")
	_oval(Vector3(0, -7, -21), Vector3(53, 39, 42), "eed4a5")
	_oval(Vector3(0, -13, -51), Vector3(31, 23, 33), "d7b188")
	_oval(Vector3(0, -16, -74), Vector3(20, 15, 22), "a97b5b")
	_oval(Vector3(0, -15, -93), Vector3(12, 9, 9), "2f201d", 2)
	for side: int in [-1, 1]:
		_oval(Vector3(48*side, 27, -5), Vector3(15, 18, 9), "784839")
		_oval(Vector3(50*side, 28, -10), Vector3(10, 13, 6), "cb8875")
		_oval(Vector3(33*side, 5, -44), Vector3(17, 15, 14), "79503c")
		_oval(Vector3(36*side, 7, -53), Vector3(9, 10, 9), "211819", 2)
		_oval(Vector3(39*side, 11, -60), Vector3.ONE * 2.6, "ffefcf", 5)
	_head = _part("Snout", _surface.commit())

	_begin()
	_oval(Vector3(0, 23, 0), Vector3(11, 23, 11), "906046")
	_oval(Vector3(0, 6, -5), Vector3(11, 6, 17), "704638")
	for i in range(-1, 2):
		_oval(Vector3(i*6, 4, -19), Vector3(3, 3, 6), "452e26")
	var paw := _surface.commit()
	for i in 4:
		_feet.append(_part("Paw%d" % i, paw))
	_surface = null
	animate(0., 0., 0.)

func _part(label: String, mesh: ArrayMesh) -> MeshInstance3D:
	var part := MeshInstance3D.new()
	part.name = label
	part.mesh = mesh
	part.material_override = _material
	add_child(part)
	return part

func _begin():
	_index = 0
	_surface.begin(Mesh.PRIMITIVE_TRIANGLES)

func _vertex(point: Vector3, normal: Vector3, color: Color):
	_surface.set_color(color)
	_surface.set_normal(normal)
	_surface.add_vertex(point * .001)
	_index += 1

func _triangle(a: int, b: int, c: int):
	_surface.add_index(a)
	_surface.add_index(b)
	_surface.add_index(c)

func _oval(center: Vector3, radius: Vector3, hex: String, kind := 0):
	var color := Color(hex)
	color.a = kind / 255.
	var sides := 8 if radius.length() < 30. else 12
	var rings := 6 if sides == 8 else 8
	for j in rings + 1:
		var latitude := PI * (float(j)/rings - .5)
		var first := _index
		for i in sides:
			var phi := TAU * i / sides
			var v := Vector3(cos(phi)*cos(latitude), sin(phi)*cos(latitude), sin(latitude))
			_vertex(center + radius*v, (v/radius).normalized(), color)
			if j == 0:
				continue
			var a := first + i
			var b := first + (i+1) % sides
			if j > 1:
				_triangle(a-sides, a, b-sides)
			if j < rings:
				_triangle(b-sides, a, b)

func _quills():
	# A golden-angle spiral packs the spines without horizontal rows.
	var rng := RandomNumberGenerator.new()
	rng.seed = 581
	for i in 850:
		var y := (i+.5) / 425. - 1.
		var v := Vector3(sqrt(1.-y*y), y, 0).rotated(Vector3.UP, i*2.39996323)
		if y < -.37 or v.z < -.68 - .35*y:
			continue
		var n := (v / COAT).normalized()
		var root := COAT*v - 2.*n
		var direction := (n + Vector3(rng.randf_range(-.17, .17), 0., .52)).normalized()
		var length := rng.randf_range(21., 30.)
		var radius := direction.cross(Vector3.UP).normalized()*rng.randf_range(4., 7.)
		var buff := Color("bc8861").lerp(Color("ffebbf"), rng.randf())
		buff.a = 0.
		var first := _index
		for k in 3:
			var edge := radius.rotated(direction, k*TAU/3.)
			var normal := (direction + edge.normalized()*.8).normalized()
			_vertex(root + edge, normal, Color("47312600"))
			_vertex(root + direction*length*.62 + edge*.49, normal, buff)
		var apex := _index
		_vertex(root + direction*length, direction, Color("51362600"))
		for k in 3:
			var a := first + 2*k
			var b := first + 2*((k+1)%3)
			_triangle(a, a+1, b)
			_triangle(b, a+1, b+1)
			_triangle(a+1, apex, b+1)

func animate(elapsed: float, distance: float, curl: float):
	var tuck := smoothstep(0., 1., curl)
	var phase := TAU * distance / .147
	var breath := .0017*sin(4.7*elapsed)
	var sniff := .5 + .5*sin(12.*elapsed + sin(3.*elapsed))
	var lift := .087+breath+.002*absf(sin(phase))
	# Lower onto the belly before the paws fold in, then roll onto the quills.
	var rest := .075 + .008*smoothstep(.34, .74, tuck)
	_body.position = Vector3(0., lerpf(lift, rest, smoothstep(0., .34, tuck)), .022)
	_body.scale = Vector3.ONE.lerp(Vector3(1., 1.13, .71), tuck)
	_body.rotation.x = -.85*tuck
	_head.position = Vector3(0., .069+breath, -.079).lerp(Vector3(0., .052, .012), tuck)
	_head.rotation = Vector3(-.07-.23*sniff-.76*tuck, .16*sin(2.6*elapsed), 0.)
	_head.scale = Vector3.ONE * (1.-.61*tuck)
	for i in 4:
		var step := phase + (PI if i == 1 or i == 2 else 0.)
		var foot := Vector3(.042 if i%2 else -.042, .012*maxf(0., sin(step)), -.045 if i<2 else .072)
		foot.z += .019*cos(step)
		_feet[i].position = foot.lerp(Vector3(0., .046, .02), smoothstep(.32, .9, tuck))
