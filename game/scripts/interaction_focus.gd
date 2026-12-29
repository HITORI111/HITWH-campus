extends RefCounted
## One stable interaction for the prompt and the next physics tick.
## A distant tracked story cannot take either action away from nearby objects.
var shown:Dictionary={}
var queued:=""
var button:=0

func clear():
	shown={}
	queued=""
	button=0

func _pick(m)->Dictionary:
	if m.puzzles.opened() or m.hud.map_open or m.guide.opened or m.wardrobe.opened or m.evidence.visible:return {}
	if not m.flying and not m.swimming:
		var indoor:Dictionary=m.indoor.focus()
		if not indoor.is_empty() or m.indoor.inside or m.indoor.passage:
			return m.puzzles.registry.offer(m,indoor)
		if m.story.can_interact():
			return {"kind":"story","id":"story."+m.story.stage,"prompt":""}
		var egg:Dictionary=m.eggs.offer()
		if not egg.is_empty():return egg
		var actor=m.students.choose(m.walker.position,m.yaw)
		var cat=m.wildlife.target(m.walker.position)
		if cat!=null and cat.guard>0.:cat=null
		if cat!=null:
			var delta:Vector3=cat.position-m.walker.position
			if delta.dot(Vector3(-sin(m.yaw),0,-cos(m.yaw)))<-.3 or not m.students.visible_line(m.walker.position+Vector3.UP*1.17,cat.position+Vector3.UP*.32):
				cat=null
		if actor!=null and (cat==null or actor.position.distance_to(m.walker.position)<cat.position.distance_to(m.walker.position)):
			return {"kind":"student","id":"student."+actor.data.id,"actor":actor,
				"prompt":"F   和"+actor.data.name+"打招呼      ·      G   试穿同款"}
		if cat!=null:
			return {"kind":"cat","id":"cat."+cat.data.id,"actor":cat,"prompt":"F   和"+cat.data.name+"打招呼"}
	if m.indoor.inside:return {}
	var hit:Dictionary=m.world.inspect_at(m.cam)
	if hit.is_empty():return {}
	return {"kind":"inspect","id":"inspect."+hit.id,"hit":hit,"prompt":""}

func resolve(m):
	m.story.tick(m.walker.position,m.cam,m.indoor.inside or m.hud.map_open or m.guide.opened or m.evidence.visible or m.wardrobe.opened)
	var prior:String=shown.get("id","")
	shown=_pick(m)
	if m.indoor.inside and prior!=shown.get("id","") and not shown.is_empty():m.hud.speech("","")
	var kind:String=shown.get("kind","")
	m.contact=shown.actor if kind=="student" else null
	m.cat_near=shown.actor if kind=="cat" else null
	m.hud.prompt(shown.get("prompt",""))
	m.story.show_actions(kind=="story")

func _token()->String:
	return "%s|%s|%s|%s|%s"%[shown.get("kind",""),shown.get("id",""),shown.get("action",""),shown.get("generation",0),shown.get("puzzle","")]

func request(m,key:int):
	if m.inspection_pending:return
	if shown.is_empty() or shown.get("prompt","")=="":resolve(m)
	button=key
	queued=_token()
	m.inspection_pending=true

func execute(m):
	if not m.inspection_pending:return
	m.inspection_pending=false
	var pressed:=button
	button=0
	var expected:=queued
	queued=""
	resolve(m)
	if expected!=_token():return
	var kind:String=shown.get("kind","")
	if kind=="story":
		m.story.handle_key(pressed)
	elif pressed==KEY_G and shown.has("puzzle"):
		m.puzzles.request_transition(shown)
	elif pressed==KEY_G:
		if m.contact==null:
			m.hud.notify("靠近一位同学，按 G 试穿同款")
			return
		var look:Dictionary=m.students.style(m.contact)
		m.wardrobe.show_closet()
		m.wardrobe.try_on(look)
		return
	elif kind in ["outside","leaf","fixture","lobby","lift","escalator","seat"]:
		m.indoor.operate(shown)
	elif kind=="student":
		var line:String=m.students.talk(m.contact,m.walker.position)
		m.hud.speech(m.contact.data.name+"    /    "+m.contact.data.role,line)
		if m.avatar.third:m.avatar.gesture(false)
	elif kind=="egg":
		m.eggs.observe(shown)
	elif kind=="cat":
		m.hud.speech("",m.wildlife.interact(m.walker.position))
	elif kind=="inspect":
		var hit:Dictionary=shown.hit
		var label:String=hit.name if not hit.name.begins_with("楼宇 ") else "未命名建筑 · 体量参考"
		m.hud.notify(label+"    /    "+str(roundi(m.cam.position.distance_to(hit.position)))+" m")
		m.object_inspected.emit(hit)
	else:
		m.hud.notify("靠近门或设施，面向它按 F" if m.indoor.inside else "请对准附近的建筑或设施")
	resolve(m)
