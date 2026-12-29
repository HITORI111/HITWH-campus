extends Node3D
## Ambient encounters own only their outdoor overlay. They never claim quest
## progress, change the global campus event, or serialize nodes into a save.
const DUEL := "egg.lao_wu"
const BOARD := "egg.milk_frog"
const HOG := "egg.hedgehog"
const VERSION := 1
const DENOMINATOR := 100
const RETRY_SECONDS := 120.
# Authored open ground, in campus X/Z metres. Last component is print yaw.
const STANDS := {
	"lake_square": Vector3(12.5,101.,-.9),
	"south_gate": Vector3(11.4,409.,-.69),
	"main_hall": Vector3(14.,38.,-1.),
	"clock": Vector3(-114.,-349.,-.9),
	"six_court": Vector3(-204.,-304.,-.8),
	"study_west": Vector3(83.,333.,-.77),
}
const GARDENS := {
	"lakeside": Vector2(6.,194.),
	"crabapple": Vector2(-343.,-475.),
	"lilac": Vector2(-121.,-468.),
	"muhly": Vector2(-17.55,-320.5),
}
const VISITORS := {
	"cat_ginger": {"id":"cat_sesame","name":"芝麻","pattern":1,"coat":"383337","mark":"17151b","size":.95},
	"cat_tux": {"id":"cat_yam","name":"地瓜","pattern":0,"coat":"e0a261","mark":"a56639","size":1.06},
}
const Pair := preload("res://scripts/egg_duel.gd")
const Sighting := preload("res://scripts/egg_sighting.gd")
var campus
var rng := RandomNumberGenerator.new()
var stand_site: String
var sessions := {}
var locks := {}
var entered := {}
var next_roll := {}
var elapsed := 0.
var calls_after := 0.
var serial := 0
var sites := {}

func setup(m):
	campus = m
	if m.testing: rng.seed = 314159
	else: rng.randomize()
	stand_site = STANDS.keys()[rng.randi_range(0, STANDS.size()-1)]
	for key in STANDS:
		var p: Vector3 = STANDS[key]
		sites[key] = {"event":BOARD, "at":Vector2(p.x,p.y), "radius":74.}
	for key in GARDENS:
		sites[key] = {"event":HOG, "at":GARDENS[key], "radius":18.}
	for cat in m.wildlife.cats:
		if VISITORS.has(cat.data.id):
			sites[cat.data.id] = {"event":DUEL, "at":cat.point(0.), "radius":21., "host":cat}
	m.world.event_changed.connect(func(_id): clear())
	m.world.building_changed.connect(func(_id,_state): clear())
	m.indoor.crossed.connect(func(_id,inside):
		if inside: clear()
	)

func clear():
	for key in sessions.keys(): _close(key)
	entered.clear()

func _close(key: String):
	var session = sessions[key]
	sessions.erase(key)
	locks.erase(session.region_id)
	session.release(campus)
	session.free()

func request_transition(key: String) -> bool:
	if not sites.has(key) or not campus.world.active_event.is_empty() or campus.indoor.inside:
		return false
	var site: Dictionary = sites[key]
	var region := "outdoor." + key
	if locks.has(region): return sessions.has(key)
	if site.event==BOARD and key!=stand_site: return false
	var overlay
	match site.event:
		DUEL: overlay = Pair.new()
		BOARD, HOG: overlay = Sighting.new()
		_: return false
	serial += 1
	overlay.region_id = region
	overlay.target_id = site.event + "." + key
	overlay.generation = serial
	overlay.set_meta("event_version",VERSION)
	locks[region] = overlay.target_id
	add_child(overlay)
	var ok: bool
	if site.event==DUEL:
		ok = overlay.prepare(campus, site.host, VISITORS[key])
	else:
		ok = overlay.prepare(campus, site.at, site.event==HOG, STANDS.get(key,Vector3.ZERO).z)
	if not ok:
		overlay.release(campus)
		overlay.free()
		locks.erase(region)
		return false
	sessions[key] = overlay
	return true

func tick(dt: float):
	if campus.indoor.inside or not campus.world.active_event.is_empty(): return
	elapsed += dt
	var p: Vector3 = campus.walker.position
	var xz := Vector2(p.x,p.z)
	for key in sites:
		var site: Dictionary = sites[key]
		if site.event==BOARD and key!=stand_site: continue
		var distance := xz.distance_to(site.at)
		if entered.has(key):
			if distance > site.radius+9.:
				if sessions.has(key): _close(key)
				entered.erase(key)
			continue
		if distance>site.radius: continue
		if site.event==BOARD and distance<.9: continue
		if site.event!=BOARD and (campus.flying or campus.swimming): continue
		if site.event==HOG:
			if elapsed<next_roll.get(key,0.):
				entered[key] = true
				continue
			next_roll[key] = elapsed+RETRY_SECONDS
			if rng.randi_range(1,DENOMINATOR)!=1:
				entered[key] = true
				continue
		entered[key] = true
		request_transition(key)
	for session in sessions.values(): session.advance(self,dt)

func offer() -> Dictionary:
	for session in sessions.values():
		var hit: Dictionary = session.offer(campus)
		if not hit.is_empty(): return hit
	return {}

func observe(hit: Dictionary):
	for session in sessions.values():
		if session.generation==hit.generation and session.target_id==hit.id:
			session.observe(campus)
			return
