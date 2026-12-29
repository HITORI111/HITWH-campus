extends Node3D
## Visitors share a surveyed loop with the resident. Neither cat is moved
## to a meeting mark. They turn away at the same point where they met.
const Call := preload("res://scripts/egg_cat_call.gd")
const BEATS := [.42, 1.72, 3.02, 4.32]
const END := 5.85
var region_id: String
var target_id: String
var generation: int
var host
var guest
var calls := []
var duel := -1.
var next_beat := 0
var parting := false
var initial_sign: float

func prepare(m, resident, style: Dictionary) -> bool:
	if not is_instance_valid(resident) or resident.route.get_baked_length()<10.: return false
	host = resident
	initial_sign = host.patrol_sign
	guest = m.wildlife.CAT.new()
	add_child(guest)
	var record := style.duplicate()
	record.route = host.data.route
	guest.setup(record,m.wildlife.book,m.world,7)
	guest.patrol_sign = -initial_sign
	guest.pause = 0.
	guest.mark = guest.time+8.
	guest.station = fposmod(host.station + initial_sign*5.,host.route.get_baked_length())
	guest.tick(0.,m.walker.position,m.cam.position)
	var facing: Vector3 = host.position-guest.position
	guest.rotation.y = atan2(-facing.x,-facing.z)
	m.wildlife.cats.append(guest)
	for cat in [host,guest]:
		var call := Call.new()
		add_child(call)
		calls.append(call)
	return true

func release(m):
	if is_instance_valid(host):
		host.confront(Vector3.ZERO,0.,0.)
		host.patrol_sign = initial_sign
		host.approaching = false
	if guest!=null: m.wildlife.cats.erase(guest)

func _turn():
	for cat in [host,guest]:
		cat.confront(Vector3.ZERO,0.,0.)
		cat.patrol_sign *= -1.
		cat.approaching = true
		cat.pause = 0.
		cat.mark = cat.time+3.
	parting = true
	duel = -1.

func advance(d, dt: float):
	var pair := [host,guest]
	var gap: float = host.position.distance_to(guest.position)
	if parting:
		if gap>2.3:
			parting = false
			for cat in pair: cat.approaching = false
		return
	if duel<0.:
		for cat in pair: cat.approaching = gap<5.2
		if gap>1.38: return
		var m = d.campus
		var point: Vector3 = (host.position+guest.position)*.5
		if d.elapsed<d.calls_after or point.distance_to(m.walker.position)>14. or not m.students.visible_line(m.walker.position+Vector3.UP*1.5,point+Vector3.UP*.38):
			_turn()
			return
		duel = 0.
		next_beat = 0
		d.calls_after = d.elapsed+45.
	duel += dt
	if duel>=END:
		_turn()
		return
	if next_beat<BEATS.size() and duel>=BEATS[next_beat]:
		var speaker := next_beat%2
		calls[speaker].position = pair[speaker].position
		calls[speaker].play(speaker==1)
		next_beat += 1
	var weight := smoothstep(0.,.34,duel)*smoothstep(0.,.38,END-duel)
	for i in 2:
		var calling := 0.
		if next_beat>0 and (next_beat-1)%2==i:
			calling = 1.-(duel-BEATS[next_beat-1])/.9
		pair[i].confront(pair[1-i].position,weight,calling)

func offer(m) -> Dictionary:
	if duel<0.: return {}
	for cat in [host,guest]:
		var delta: Vector3 = cat.position-m.walker.position
		if delta.length()>2.85: continue
		var aim: Vector3 = cat.position+Vector3.UP*.3
		if not m.cam.is_position_in_frustum(aim): continue
		if not m.students.visible_line(m.walker.position+Vector3.UP*1.45,aim): continue
		return {"kind":"egg","id":target_id,"generation":generation,"action":"watch",
			"prompt":"F   围观「老吴」对峙"}
	return {}

func observe(m):
	m.hud.speech("老吴？","两只猫吵了半天，谁也没承认自己叫老吴。")
