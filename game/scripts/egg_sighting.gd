extends Node3D
## Session-owned target, including the printed panel's collision shape.
const Stand := preload("res://scripts/egg_standee.gd")
const Animal := preload("res://scripts/egg_hedgehog.gd")
var target_id: String
var region_id: String
var generation: int
var actor
var animal := false
var age := 0.
var distance := 0.
var curl := 0.
var startled := 0.
var origin: Vector2

func _ground(m,p: Vector2) -> Vector3:
	return Vector3(p.x,m.world.terrain_y(p.x,p.y),p.y)

func prepare(m, at: Vector2, is_animal: bool, yaw: float) -> bool:
	animal = is_animal
	origin = at
	position = _ground(m,at)
	if not m._allowed(position) or m.world.inside_building(position): return false
	for i in 12:
		var p := at+Vector2.from_angle(TAU*i/12.)*(.7 if animal else .43)
		var h: float = m.world.terrain_y(p.x,p.y)
		if absf(h-position.y)>.09 or not m.students.clear_step(p,h): return false
	if animal:
		position = _ground(m,origin+Vector2.RIGHT*.61)
		actor = Animal.new()
		add_child(actor)
		return true
	if position.distance_to(m.walker.position)<.9 or not FileAccess.file_exists(Stand.ART): return false
	rotation.y = yaw
	actor = Stand.new()
	add_child(actor)
	if not actor.has_node("Cutout"): return false
	var body := StaticBody3D.new()
	body.collision_mask = 0
	var box := BoxShape3D.new()
	box.size = Vector3(.69,1.52,.12)
	var shape := CollisionShape3D.new()
	shape.shape = box
	shape.position = Vector3(0.,.76,-.046)
	body.add_child(shape)
	add_child(body)
	return true

func release(_m):
	pass # Children are freed with the overlay.

func advance(d,dt: float):
	if not animal: return
	var m = d.campus
	age += dt
	startled = maxf(0.,startled-dt)
	var close := position.distance_to(m.walker.position)<.87 or startled>0.
	curl = move_toward(curl,1. if close else 0.,dt*(3.8 if close else 1.3))
	distance += (1.-curl)*(.16+.11*sin(age*1.9))*dt
	var angle := distance/.61
	position = _ground(m,origin+Vector2.from_angle(angle)*.61)
	rotation.y = -angle+PI
	actor.animate(age,distance,curl)

func offer(m) -> Dictionary:
	var delta: Vector3 = position-m.walker.position
	var direction := Vector2(delta.x,delta.z)
	if absf(delta.y)>.8 or direction.length()>(2.4 if animal else 3.1): return {}
	if direction.normalized().dot(Vector2(-sin(m.yaw),-cos(m.yaw)))<.65: return {}
	var aim := position+Vector3.UP*(.12 if animal else .86)
	if not animal:
		var normal := transform.basis.z
		aim += normal*(.10 if normal.dot(delta)<0. else -.16)
	if not m.cam.is_position_in_frustum(aim): return {}
	if not m.students.visible_line(m.walker.position+Vector3.UP*1.45,aim): return {}
	return {"kind":"egg","id":target_id,"generation":generation,"action":"observe",
		"prompt":"F   悄悄观察刺猬" if animal else "F   看看奶蛙立牌"}

func observe(m):
	if animal:
		startled = 2.6
		m.hud.speech("刺猬","小家伙缩成了一颗带刺的栗子。退后一点，等它探头。")
	else:
		m.hud.speech("奶蛙","别看我站得这么稳，背后全靠一块纸板撑着。")
