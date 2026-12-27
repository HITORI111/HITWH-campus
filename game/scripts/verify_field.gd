extends RefCounted
func key(m,code:int):
	var e:=InputEventKey.new()
	e.keycode=code
	e.pressed=true
	m.handle_input(e)

func inspect(q,m):
	var h=m.hud
	key(m,KEY_M)
	key(m,KEY_F)
	var ui=h.field
	q.check(h.map_open and ui.active,"field layer hotkey")
	q.check(ui.pins.size()==ui.cards.size(),"missing inspection markers")
	for k in ui.pins:
		var pos:Vector2=ui.pins[k]
		q.check(h.PAPER.has_point(pos)and ui.hit(h,pos)==k,"bad pin "+ui.cards[k].num)
		for j in ui.pins:
			if j<k:q.check(pos.distance_to(ui.pins[j])>24.9,"overlap "+ui.cards[k].num+"/"+ui.cards[j].num)
	var total:=0
	var probes:=0
	for mode in 5:
		key(m,KEY_TAB)
		for k in range(1,5):
			var p=ui.grade_rect(k).get_center()
			ui.choose(h,ui.hit(h,p))
			if not ui.counts[k]:continue
			q.check(ui.rows.size()==ui.counts[k] and ui.rank==k,"field count")
			for code in ui.rows:
				q.check(ui.grade(ui.cards[code])==k,"field filter")
				probes+=1
			ui.choose(h,100)
	ui.choose(h,-7)
	var space:PhysicsDirectSpaceState3D=m.get_world_3d().direct_space_state
	var shape:=PhysicsShapeQueryParameters3D.new()
	shape.shape=m.walker.get_child(0).shape
	shape.collision_mask=1
	for i in ui.cards.size():
		var card:Dictionary=ui.cards[i]
		if not card.grade:continue
		q.check(card.has("view"),"no flight "+card.num)
		if not card.has("view"):continue
		ui.choose(h,ui.hit(h,ui.pins[i]))
		q.check(ui.current==i,"wrong selected ID "+card.num)
		key(m,KEY_ENTER)
		q.check(not h.map_open and m.flying,"failed view "+card.num)
		var p:=Vector3(card.view[0],card.view[4],card.view[1])
		q.check(p.distance_to(m.walker.position)<.033 and m._allowed(p),"outside or incorrect flight "+card.num)
		shape.transform=Transform3D(Basis.IDENTITY,m.walker.position+Vector3.UP*.9)
		var hit:=space.intersect_shape(shape,1)
		if not hit.is_empty():q.check(false,"blocked "+card.num+" by "+str(hit[0].collider.get_parent().name))
		total+=1
		key(m,KEY_M)
		key(m,KEY_F)
	q.check(total==ui.field_total and probes==5*total,"inconsistent photo map")
	print("Field atlas ",ui.cards.size()," pins, ",probes," filtered addresses and ",total," flight clearances")
	ui.current=ui.by_uid["174336464"]
	key(m,KEY_M)
	m.travel(0)
	h.notify("")

func images(q,m):
	var h=m.hud
	h.visible=true
	key(m,KEY_M)
	await q.shot("travel_map")
	key(m,KEY_F)
	await q.shot("field")
	h.field.choose(h,101)
	await q.shot("field_urgent")
	h.field.choose(h,111)
	h.field.choose(h,101)
	await q.shot("field_doors")
	h.field.choose(h,-7)
	h.field.choose(h,h.field.by_uid["636443696"])
	await q.shot("field_seven")
	key(m,KEY_ENTER)
	await q.shot("field_visit")

