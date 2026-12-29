extends RefCounted
## Start a few metres from each sighting. Use the normal swept controller,
## target prompt, key dispatcher and next-tick recheck for every interaction.
var q
var m
var d
const DT := 1./60.

func _step(move := Vector3.ZERO):
	m._step(move,false,DT)
	m.outdoor_animals(DT)

func _walk(there: Vector3,stop: float):
	var start: Vector3 = m.walker.position
	for i in 240:
		var diff := there - (m.walker.position as Vector3)
		m.yaw = atan2(-diff.x,-diff.z)
		if Vector2(diff.x,diff.z).length()<stop: break
		_step(Vector3.FORWARD)
	m._view()
	m.nearby()
	q.check(start.distance_to(m.walker.position)>1., "walk to egg "+str(there))

func _press(code: int):
	var event := InputEventKey.new()
	event.keycode = code
	event.pressed = true
	m.handle_input(event)
	if m.inspection_pending: m.inspect()

func _check_focus(expected: String):
	q.check(m.focus.shown.get("kind")=="egg","egg prompt "+expected+" got "+str(m.focus.shown))
	_press(KEY_F)
	q.check(m.hud.speaker==expected and m.hud.speech_time>0., "egg F "+expected)
	m.hud.speech("","")
	_press(KEY_F)
	q.check(m.hud.speaker==expected, "repeat "+expected)

func _clean():
	d.clear()
	d.clear()
	q.check(d.sessions.is_empty() and d.locks.is_empty() and d.get_child_count()==0,"egg overlay leaked")
	q.check(m.wildlife.cats.size()==6, "visitor leaked")
	for cat in m.wildlife.cats:
		q.check(cat.guard==0. and not cat.approaching and cat.patrol_sign==1.,"cat pose leaked")

func _board(key: String):
	d.stand_site = key
	var site: Vector3 = d.STANDS[key]
	var front := Vector3(sin(site.z),0.,cos(site.z))
	var pos := Vector3(site.x,0.,site.y)
	var at := pos+front*5.2
	m._place(at.x,at.z,site.z,-.29)
	_step()
	if not d.sessions.has(key):
		q.check(false,"missing board "+key)
		return
	var board = d.sessions[key]
	q.check(d.request_transition(key) and d.sessions[key]==board, "duplicate board "+key)
	q.check(board.actor.has_node("Cutout"),"standee mesh "+key)
	_walk(board.position,2.1)
	_check_focus("奶蛙")
	var token: Dictionary = m.focus.shown
	m.hud.speech("","")
	m.focus.request(m,KEY_F)
	d.clear()
	_step()
	m.inspect()
	q.check(m.hud.speech_time==0.,"queued key must not hit replacement "+key)
	board = d.sessions[key]
	q.check(token.generation!=board.generation,"new session generation "+key)
	for i in 60: _step(Vector3.FORWARD)
	q.check(m.walker.position.distance_to(board.position)>.29 and m.walker.position.distance_to(board.position)<.65,"stand collision "+key)
	m.travel(1)
	q.check(not is_instance_valid(board),"board survived travel")
	_step()
	d.observe(token)
	q.check(m.hud.speech_time==0.,"stale interaction after travel")
	_clean()

func _hedgehog(key: String):
	var p: Vector2 = d.GARDENS[key]
	m._place(p.x,p.y+4.6,0.,-.55)
	d.next_roll.clear()
	# Seed the same production roll, without forcing the outcome in gameplay.
	var probe := RandomNumberGenerator.new()
	for i in 10000:
		probe.seed = i
		if probe.randi_range(1,d.DENOMINATOR)==1:
			d.rng.seed = i
			break
	_step()
	if not d.sessions.has(key):
		q.check(false,"missing hedgehog "+key)
		return
	var animal = d.sessions[key]
	_press(KEY_TAB)
	_press(KEY_TAB)
	q.check(not m.flying and is_instance_valid(animal),"landing keeps hedgehog "+key)
	var at: Vector3 = animal.position
	m.pitch = -.68
	_walk(at,1.8)
	_check_focus("刺猬")
	for i in 29: _step()
	q.check(animal.curl>.98 and animal.position.distance_to(at)>.05,"curl "+key)
	for i in 235: _step()
	q.check(animal.curl==0., "uncurl "+key)
	_clean()
	var state: int = d.rng.state
	for i in 12: _step()
	q.check(not d.sessions.has(key) and d.rng.state==state,"no repeated roll "+key)

func _cats(key: String):
	var host = d.sites[key].host
	host.station = 0.
	host.time = 0.
	host.mark = 16.
	host.pause = 0.
	host.speed = 0.
	host.tick(0.,m.walker.position,m.cam.position)
	var p: Vector2 = host.point(0.)
	var dir := Vector2.RIGHT if key=="cat_ginger" else Vector2.DOWN
	m._place(p.x+4.*dir.x,p.y+4.*dir.y,0.,-.5)
	d.calls_after = 0.
	_step()
	if not d.sessions.has(key):
		q.check(false,"missing visitor "+key)
		return
	var session = d.sessions[key]
	var guest = session.guest
	q.check(host.position.distance_to(guest.position)>1.5 and session.duel<0.,"no distant call")
	var start: Vector3 = guest.position
	for i in 900:
		_step()
		if session.duel>.75: break
	q.check(guest.position.distance_to(start)>.1 and session.next_beat==1,"approach before call "+key)
	q.check(host.position.distance_to(guest.position)<1.4 and guest.guard>.95 and host.guard>.95, "mutual pose "+key)
	var mid: Vector3 = (host.position+guest.position)*.5
	_walk(mid,1.75)
	_check_focus("老吴？")
	for i in 220: _step()
	q.check(session.next_beat==4, "four alternating calls")
	for i in 185: _step()
	q.check(guest.guard==0. and host.guard==0. and guest.position.distance_to(host.position)>2.,"back away")
	_press(KEY_E)
	q.check(not is_instance_valid(guest) and d.sessions.is_empty(),"event teardown")
	_clean()
	for i in 3: _press(KEY_E)

func _failure_paths():
	# A failed reservation must not leave a shape, node or area lock behind.
	d.stand_site = "lake_square"
	var at: Vector2 = d.sites.lake_square.at
	m._place(at.x,at.y,0.,0.)
	q.check(not d.request_transition("lake_square"),"do not spawn inside player")
	q.check(d.locks.is_empty() and d.get_child_count()==0, "placement rollback")
	for i in 40: _step(Vector3.FORWARD)
	q.check(d.sessions.has("lake_square"), "retry after clearing footprint")
	_press(KEY_E)
	for i in 3:
		q.check(not d.request_transition("lake_square") and d.sessions.is_empty(),"exclusive event")
		_press(KEY_E)
	_clean()
	# Enter from outside the hedge on foot. Wait through the cooldown without
	# crossing the exit ring. A miss must stay a miss even at high frame rates.
	var patch: Vector2 = d.GARDENS.lakeside
	m._place(patch.x,patch.y+19.,0.,-.3)
	d.next_roll.clear()
	var probe := RandomNumberGenerator.new()
	probe.seed = 13
	d.rng.seed = 13
	q.check(probe.randi_range(1,d.DENOMINATOR)!=1,"expected miss seed")
	for i in 45: _step(Vector3.FORWARD)
	q.check(d.entered.has("lakeside") and d.rng.state==probe.state,"one roll on arrival")
	d.elapsed += d.RETRY_SECONDS
	for i in 60: _step()
	q.check(not d.sessions.has("lakeside") and d.rng.state==probe.state,"no per-frame reroll")
	_clean()

func run(test,main):
	q = test
	m = main
	d = m.eggs
	var original: String = d.stand_site
	var state: int = d.rng.state
	m.change_event(0)
	_clean()
	q.check(d.sites.size()==d.STANDS.size()+d.GARDENS.size()+d.VISITORS.size(),"unique regions")
	q.check(d.STANDS.has(original),"stand site selection")
	_failure_paths()
	for key in d.STANDS: _board(key)
	for key in d.GARDENS: _hedgehog(key)
	for key in d.VISITORS: _cats(key)
	d.stand_site = original
	d.rng.state = state
	d.calls_after = 0.
	d.next_roll.clear()
	m.travel(0)
	print("EGGS: ",d.STANDS.size()," boards, ",d.GARDENS.size()," hedgehog routes, ",d.VISITORS.size()," cat pairs")
