extends RefCounted
## Exercise the same K / B path as the player. Never capture personal
## photographs in the app bundle. Screenshots are opt-in, into CAMPUS_QA.
var main
func press(code:int,shifted:=false):
	var ev:=InputEventKey.new()
	ev.keycode=code
	ev.pressed=true
	ev.shift_pressed=shifted
	main.handle_input(ev)

func check(q,m,shots:bool):
	main=m
	var gallery=main.evidence
	var tour:Array=main.world.data.tour
	q.check(gallery.links.size()==gallery.available.size(),"orphan photograph link")
	var original_hud:bool=main.hud.visible
	main.hud.visible=true
	var initial_root:String=gallery.source_root
	gallery.source_root=""
	q.check(not gallery.open_at(gallery.available[0]) and not gallery.visible,"reference-free build broken")
	gallery.source_root=initial_root
	q.check(gallery._read({"file":"../unrelated.jpg"})==null,"unexpected external source")
	if initial_root.is_empty():
		print("Standalone without archive. Optional K reader disabled.")
		main.hud.visible=original_hud
		return
	var lookup:={}
	var modes:={}
	for idx in gallery.available:
		var k:String=tour[idx].id
		var rec:Dictionary=gallery.links[k]
		modes[rec.mode]=modes.get(rec.mode,0)+1
		if shots and not lookup.has(rec.file):
			var tex:ImageTexture=gallery._read(rec)
			q.check(tex!=null and tex.get_width()>0 and tex.get_height()>0,"reference unavailable "+k)
			if tex and rec.has("crop"):q.check(tex.get_width()==int(rec.crop[2]),"region size "+k)
			tex=null
			await main.get_tree().process_frame
		lookup[rec.file]=idx
	if shots:print("Decoded reference images ",lookup.size()," files")
	print("Photo guide ",gallery.available.size()," slots ",modes)
	main.travel(0)
	press(KEY_K)
	q.check(main.guide.opened and main.guide._current==6,"K list")
	var original_third:bool=main.avatar.third
	main.avatar.third=true
	press(KEY_K)
	q.check(gallery.visible and gallery.aligned and not main.guide.opened and not main.avatar.third,"K onboard")
	if not gallery.visible:return
	var old:int=gallery.current
	press(KEY_TAB)
	q.check(gallery.current!=old and gallery.aligned,"next photo")
	press(KEY_TAB,true)
	q.check(gallery.current==old,"previous photo")
	if shots:await q.shot("slide_walk")
	press(KEY_SPACE)
	q.check(gallery.full,"image focus")
	press(KEY_SPACE)
	press(KEY_LEFT)
	q.check(absf(gallery.divider-.465)<.001,"keyboard split")
	var a:Vector2=gallery.frame.position+gallery.frame.size*Vector2(.314,.5)
	var click:=InputEventMouseButton.new()
	click.position=a
	click.button_index=MOUSE_BUTTON_LEFT
	click.pressed=true
	main.handle_input(click)
	if shots:q.check(absf(gallery.divider-.314)<.001,"pointer split")
	click.pressed=false
	main.handle_input(click)
	press(KEY_B)
	q.check(not gallery.visible and main.guide.opened and main.avatar.third and not gallery.photo,"guide restore")
	main.guide.toggle()
	main.avatar.third=original_third
	var count:=0
	for i in gallery.available:
		var key:String=tour[i].id
		var entry:Dictionary=gallery.links[key]
		if entry.mode=="inset" and key not in ["seven_stairs","step14c","tennis_e","ref_cottage"]:continue
		m.visit(i)
		if not shots and key not in ["ref_gate07","road14","ref_h_main"]:continue
		press(KEY_K)
		q.check(gallery.visible and gallery.current==i and gallery.aligned==(entry.mode!="inset"),"alignment flag "+key)
		if gallery.aligned:
			var aspect:float=main.get_viewport().get_visible_rect().size.aspect()
			var h:float=tan(deg_to_rad(m.cam.fov*.5))
			var t:float=tan(deg_to_rad(tour[i].lens*.5))
			if entry.mode=="width":t*=float(tour[i].fit_width)/aspect
			q.check(absf(h-t)<.0001,"lens "+key)
		count+=1
		if shots and key in ["road14","ref_gate07","ref_h_main","ref_park","seven_stairs","ref_258","step14c","ref_cottage","ref_h_snow"]:
			if key=="ref_h_snow":m.world.set_climate(3,false)
			await q.shot("slide_"+key)
			if key=="ref_h_snow":m.world.set_climate(1,false)
		press(KEY_ESCAPE)
		q.check(not gallery.visible and not gallery.photo and m.hud.visible,"overlay retained "+key)
		if key=="ref_h_main":
			m.yaw+=.3
			press(KEY_K)
			q.check(not gallery.aligned,"misleading comparison after rotation")
			press(KEY_R)
			q.check(gallery.aligned,"return to pose")
			press(KEY_K)
	main.travel(0)
	main.hud.visible=original_hud
	print("Photo controls ",count," tested. After release ",gallery.photo)
