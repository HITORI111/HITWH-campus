extends RefCounted
var q
var m
var sheet
var store

func setup(test,main):
	q=test
	m=main
	sheet=m.wardrobe
	store=m.closet

func key(code:int):
	var e:=InputEventKey.new()
	e.pressed=true
	e.keycode=code
	m.handle_input(e)

func click(p:Vector2):
	for b in [true,false]:
		var e:=InputEventMouseButton.new()
		e.position=sheet._offset+p*sheet._scale
		e.button_index=MOUSE_BUTTON_LEFT
		e.pressed=b
		m.handle_input(e)

func step(n:int,dir:=Vector3.FORWARD,sprint:=false):
	for j in n:m._step(dir,sprint,1./60.)
	m._view()

func run(test,main):
	setup(test,main)
	var orig:Dictionary=store.saved.duplicate()
	q.check(not store.write_enabled,"never save over the user's character in tests")
	m.world.set_climate(1,false)
	m._place(-310.4,-294.,.046,-.06)
	m.hud.visible=true
	m._capture(true)
	key(KEY_C)
	q.check(sheet.opened and sheet.visible and not m.hud.visible and not m.captured and sheet._lens.showing,"wardrobe routing")
	q.check(sheet._previews.size()==store.presets.size(),"incomplete wardrobe icons")
	var choices:=0
	var ids:={}
	for i in store.presets.size():
		click(sheet._card(i).get_center())
		var item:Dictionary=store.presets[i]
		q.check(sheet.current==i and sheet.draft.id==item.id and not ids.has(item.id),"style index "+item.id)
		ids[item.id]=i
		var parts:Dictionary=store.outfit(item)
		for slot in parts:
			var part:String=parts[slot]
			var scene=sheet._lens.actor.pieces.get(slot)
			q.check((scene==null if part.is_empty() else scene!=null and scene.get_meta("part")==part),"equipped "+slot)
	click(sheet._card(0).get_center())
	for body in 2:
		for p in range(1,sheet.PAGES.size()):
			click(sheet._tab(p).get_center())
			q.check(sheet.page==p,"wardrobe tab "+str(p))
			for r in sheet.SECTIONS[p].size():
				var k:String=sheet.SECTIONS[p][r]
				var v=sheet.draft[k]
				for j in store.duration(k):
					if p==4:
						click(sheet._swatch(r,j))
						q.check(sheet.draft[k]==j,"palette "+k)
					else:
						click(sheet._arrow(r,1).get_center())
						var idx:int=store.index_of(k,v)
						q.check(sheet.draft[k]==store.choice(k,(idx+j+1)%store.duration(k)),"slot "+k)
					choices+=1
		click(sheet._tab(1).get_center())
		click(sheet._arrow(0,1).get_center())
		q.check(sheet.draft.form==1-body,"morph "+str(body))
	q.check(store.book.data.parts.size()==store.book.cache.size(),"unused component "+str(store.book.cache.size()))
	key(KEY_SPACE)
	key(KEY_Z)
	key(KEY_Q)
	q.check(sheet._lens.action==1 and sheet._lens.close_up,"pose and zoom")
	key(KEY_ESCAPE)
	q.check(not sheet.opened and not sheet._lens.showing and m.hud.visible and m.captured and store.saved==orig,"cancel mutated player")
	var safe:Dictionary=store.validated({"id":"..","hair":"bogus","height":256,"form":-1,"jacket":[],"shoe":{}})
	q.check(safe.id==orig.id and safe.hair==orig.hair and safe.form==0 and safe.height==4,"invalid appearance input")
	key(KEY_C)
	key(KEY_DOWN)
	key(KEY_RIGHT)
	key(KEY_TAB)
	key(KEY_RIGHT)
	key(KEY_ENTER)
	q.check(not sheet.opened and m.avatar.third and m.avatar.actor.visible and store.saved.id==store.presets[5].id,"apply in game")
	q.check(m.avatar.actor.get_meta("style").form!=store.presets[5].form,"changed body")
	var actor=m.avatar.actor
	var loc=m.avatar.locomotion
	var start:Vector3=m.walker.position
	step(60)
	q.check(actor.position.distance_to(m.walker.position)<.01 and absf(start.distance_to(m.walker.position)-1.831)<.04 and loc.movement=="walk","on-foot follow")
	step(38,Vector3.FORWARD,true)
	q.check(loc.movement=="run" and m.avatar.camera_distance>1.41,"sprint follow")
	key(KEY_SPACE)
	step(19)
	q.check(loc.movement=="jump" and m.rise>.782,"controlled jump")
	step(46)
	q.check(m.rise<.001 and loc.jump<.02,"jump landing")
	key(KEY_TAB)
	q.check(m.flying and not actor.visible,"aerial view hides body")
	key(KEY_TAB)
	q.check(not m.flying and actor.visible,"grounded view restored")
	m._place(9.,41.16,0.,-.075)
	step(330,Vector3.FORWARD,true)
	m.yaw=PI
	m._view()
	var pull:float=m.avatar.camera_distance
	q.check(pull<.72 and not actor.visible,"camera clips into H "+str(pull))
	step(120)
	for j in 60:m._view()
	q.check(m.avatar.camera_distance>2.78 and actor.visible,"camera never recovered")
	m._place(68.895,117.465,3.087,-.192)
	var shallow:=false
	var deep:=false
	for j in 634:
		m._step(Vector3.FORWARD,true,1./60.)
		if loc.movement=="wade":shallow=true
		if loc.movement=="swim" and loc.swim>.96:
			deep=true
			break
	m._view()
	var water:float=m.world.lakes.level_at(m.walker.position.x,m.walker.position.z)
	var head:Vector3=actor.point("head")
	q.check(shallow and deep and head.y>water-.049 and m.cam.position.y>water,"third person submerged head "+str(head.y-water))
	step(55,Vector3.BACK,true)
	q.check(loc.damp>.01,"wet clothes")
	key(KEY_V)
	q.check(not m.avatar.third and not actor.visible,"third person toggle")
	store.set_saved(orig)
	m.avatar.wear(store.saved)
	m.travel(0)
	print("Wardrobe ",choices," options, ",ids.size()," styles, ",store.book.cache.size()," shared pieces. Boom at wall ",pull," m, head over water ",head.y-water," m")
