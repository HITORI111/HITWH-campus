extends RefCounted
## End-to-end acceptance uses the same controller, input dispatcher, camera
## and collision sweeps as the player. Only separate photo poses use warps.
var m
var q
var r
var photos:=false
var args:PackedStringArray
var key:=""
var ticks:=0
var visited:=0
var toggles:=0
var peak:=.0
var completed:=0
var current:Transform3D
var actions:Array=[]
func _observed(target:String,action:String):
	actions.append([target,action])
	check(action.is_valid_ascii_identifier() or action.replace(".","_").is_valid_ascii_identifier(),"unstable interaction "+action)

func check(ok:bool,note:String)->bool:
	q.check(ok,key+"  "+note)
	return ok

func press(code:int):
	var ev:=InputEventKey.new()
	ev.keycode=code
	ev.pressed=true
	m.handle_input(ev)
	if m.inspection_pending:m.inspect()

func step(axis:Vector3=Vector3.ZERO,dt:=1./60.):
	var y:float=m.walker.position.y
	m._step(axis,false,dt)
	peak=maxf(peak,absf(y-m.walker.position.y))
	ticks+=1

func wait_door():
	for _j in 29:step()
	m._view()
	m.nearby()

func look(t:Vector3):
	var d:Vector3=t-m.walker.position
	m.yaw=atan2(-d.x,-d.z)
	m.pitch=-.073
	m._view()
	m.nearby()

func here()->Vector3:
	return current.affine_inverse()*m.walker.position

func go(x:float,d:float,tag:String="",optional:=false)->bool:
	var dest:=current*Vector3(x,0,-d)
	var limit:=ceili(Vector2(here().x-x,here().z+d).length()*(35 if m.avatar.third else 24))+17
	var last:=INF
	var blocked:=0
	for _i in limit:
		var p:Vector3=dest-m.walker.position
		var dist:=Vector2(p.x,p.z).length()
		if dist<.049:return true
		m.yaw=atan2(-p.x,-p.z)
		step(Vector3.FORWARD,minf(1./60.,dist/4.63))
		if dist>last-.001:blocked+=1
		else:blocked=0
		last=dist
		if blocked>8:break
	if not optional:check(false,tag+" blocked at "+str(here())+" towards "+str(Vector2(x,d)))
	return false

func snap(id:String):
	m._view()
	await q.shot("in_"+key+"_"+id)

func enter(id:String)->bool:
	key=id
	peak=0.
	m.visit(r.markers[key])
	current=r.anchor(r.entries[key])
	m._view()
	m.nearby()
	if photos and not "--short-photos" in args:
		m.hud.visible=true
		await snap("street")
	var start:=here()
	var t:=Time.get_ticks_usec()
	if not check(m.focus.shown.get("id","")==r.entries[key].entrance,"entry focus "+str(m.focus.shown.get("id"))+" position "+str(start)):return false
	press(KEY_F)
	for _wait in 100:
		if r.pending.is_empty():break
		await m.get_tree().process_frame
	if not check(r.active!=null and r.active.front.open,"open via F"):return false
	var elapsed:=.001*(Time.get_ticks_usec()-t)
	await m.get_tree().physics_frame
	wait_door()
	if photos and not "--short-photos" in args:
		m.hud.visible=false
		await snap("open")
	var from:=here()
	for i in 155:
		if here().z< -1.43:break
		step(Vector3.FORWARD)
	print("ENTER ",key," ",start," -> ",from," -> ",here(),"  load ms ",snappedf(elapsed,.1),"  walls ",r.active.blocks,"  peak ",peak)
	check(peak<.103,"entrance changed height abruptly "+str(peak))
	if not check(r.inside and here().z< -1.24 and m.walker.collision_mask==8,"entry sweep"):return false
	if photos and not "--short-photos" in args:
		m.hud.visible=true
		await snap("inside")
		press(KEY_M)
		await snap("sheet")
		press(KEY_M)
		m.hud.visible=false
	look(current.origin)
	press(KEY_F)
	wait_door()
	check(not r.active.front.open,"close from inside")
	for i in 41:step(Vector3.FORWARD)
	check(r.inside and here().z< -.28,"closed leaf blocked feet")
	go(0,1.59,"stand clear")
	look(current.origin)
	press(KEY_F)
	wait_door()
	check(r.active.front.open,"release exit")
	if photos and not "--short-photos" in args:await snap("back")
	return true

func leave()->bool:
	if not go(0,1.38,"return to front"):return false
	look(current.origin)
	if not r.active.front.open:
		press(KEY_F)
		wait_door()
	if not go(0,-1.46,"egress"):return false
	check(not r.inside and not r.passage and m.walker.collision_mask==1,"exit")
	m.travel(0)
	check(r.active==null and m.hud.interior==null and m.avatar.locomotion.terrain==m.world,"clean travel")
	return true

func shoot():
	for v in r.plan.views:
		var name:String=v[0]
		var wanted:=false
		for arg in args:
			if arg.begins_with("--shots="):
				for part in arg.trim_prefix("--shots=").split(","):
					if part=="all" or name.begins_with(part):wanted=true
		if not wanted:continue
		var a:Vector3=current*r.MODEL.pos(v[1])
		var b:Vector3=current*r.MODEL.pos(v[2])
		m.walker.position=a-Vector3.UP*1.68
		r.tick(1./60.)
		var delta:=b-a
		m.yaw=atan2(-delta.x,-delta.z)
		m.pitch=asin(delta.normalized().y)
		m.cam.fov=v[3]
		m.hud.visible=false
		await snap(name)
	m.cam.fov=68.

func route()->bool:
	var j:=0
	var fixes:=0
	for op in r.plan.routes:
		j+=1
		if not op[0] is String:
			if not go(op[0],op[1],"route "+str(j)+" "+r.zone):return false
			continue
		var arg=op[1]
		var tag:=str(op)+" step "+str(j)+" at "+str(here())
		match op[0]:
			"door","locked":
				var leaf:Dictionary=r.active.doors[arg]
				look(leaf.frame.global_position)
				if not check(m.focus.shown.get("id","")==key+".door."+arg,tag+" focused "+str(m.focus.shown.get("id"))):return false
				var before:bool=leaf.open
				press(KEY_F)
				wait_door()
				if not check((before!=leaf.open)==(op[0]=="door"),tag+" F toggle"):return false
				toggles+=1
			"use":
				var item:Dictionary={}
				for candidate in r.plan.items:
					if candidate.id==arg:item=candidate
				if not check(not item.is_empty(),tag+" unknown interaction"):return false
				look(current*r.MODEL.pos(item.p))
				if not check(m.focus.shown.get("id","")==key+".item."+arg,tag+" focused "+str(m.focus.shown.get("id"))):return false
				var signals:=actions.size()
				var is_on:bool=item.kind=="lecture" and r.active.screens[arg].visible
				press(KEY_F)
				if not check(actions.size()==signals+1 and actions.back()[0]==key+".item."+arg,tag+" wrong operation count or target"):return false
				if item.kind=="lecture" and not check(is_on!=r.active.screens[arg].visible,tag+" projection didn't change"):return false
				if not check(not m.hud.speech_text.is_empty(),tag+" feedback"):return false
				fixes+=1
			"zone":
				if not check(r.zone==arg,tag+" actual "+r.zone):return false
				visited+=1
			"floor":
				if not check(r.level==int(arg) and absf(here().y-r.plan.floors[r.level][1])<.05,tag+" floor "+str(r.level)):return false
				print("STEPS ",key," ",here()," ",r.plan.floors[r.level][0]," peak step ",peak)
			"barrier":
				if not check(not go(op[1],op[2],tag,true) and r.inside and absf(here().y-r.plan.floors[r.level][1])<.09,tag+" missing protective collision"):return false
			"state":
				if not check(r.state.has(arg)==op[2],tag+" inventory"):return false
			_:
				check(false,"Unknown route "+str(op))
				return false
	print("VISIT ",key," route passed ",j," segments, ",fixes," controls; peak ",peak)
	return true

func await_open():
	for i in 80:
		if r.pending.is_empty():break
		await m.get_tree().process_frame
	wait_door()

func _guide_to(id:String):
	press(KEY_B)
	var control:=InputEventKey.new()
	control.keycode=KEY_9
	control.pressed=true
	m.guide._input(control)
	check(m.guide.opened and m.guide._current==8,"guide group 9")
	var bucket:Array=m.guide._buckets[8]
	m.guide._index=bucket.find(r.markers[id])
	m.guide._accept()
	check(not m.guide.opened and m.last_spot==r.markers[id],"guide to "+id)
	m._view()
	m.nearby()

func save_compatibility():
	# Use a unique scratch file. Neither story nor wardrobe ever opens
	# the player's normal save from the test runner.
	var path:="user://indoor-test-%d-%d.json"%[OS.get_process_id(),Time.get_ticks_usec()]
	var file:=FileAccess.open(path,FileAccess.WRITE)
	if file==null:
		check(false,"temporary test save")
		return
	file.store_string(JSON.stringify({"id":"letter_between_seasons","version":1,"stage":"stall","flags":{"postcard":true}}))
	file.close()
	var story=m.story
	check(story.save_path=="" and not m.closet.write_enabled,"tests isolated from real saves")
	story.save_path=path
	story.setup(m.world)
	check(story.stage=="stall" and story.flags.get("postcard",false),"read v0.6 save")
	m.travel(6)
	if not story.enabled:press(KEY_J)
	m.nearby()
	check(m.focus.shown.get("kind","")=="story","choice not available")
	press(KEY_G)
	check(story.stage=="archive" and not m.wardrobe.opened,"story branch arbitration")
	m.visit(r.markers.lib)
	var old:=FileAccess.get_file_as_string(path)
	var parsed=JSON.parse_string(old)
	check(parsed is Dictionary and parsed.stage=="archive" and not parsed.has("doors"),"semantic save contents")
	story.setup(m.world)
	check(story.stage=="archive" and story.flags.get("route")=="archive","story reload")
	check(FileAccess.get_file_as_string(path)==old,"reload mutated saved story")
	if story.enabled:press(KEY_J)
	story.save_path=""
	story.setup(m.world)
	check(DirAccess.remove_absolute(ProjectSettings.globalize_path(path))==OK,"scratch teardown")
	print("SAVE: v0.6 postcard -> tracking -> G choice -> library -> v1 semantic reload")

func extra():
	key="transitions"
	var world=m.world
	var start_quality:bool=world.trial_on
	var weather:int=world.season
	var dark:bool=world.dark
	if m.avatar.third:press(KEY_V)
	m.travel(0)
	var original_view:int=m.cam.cull_mask
	var original_registry:int=world.registry.size()
	var original_walk:int=world.decks.count
	var baseline_zones:int=m.zones.definitions.size()
	var nodes:int=world.get_child_count()
	save_compatibility()
	m.travel(0)
	var original_choices:Dictionary=m.story.flags.duplicate()
	var original_stage:String=m.story.stage
	if not m.story.enabled:press(KEY_J)
	_guide_to("lib")
	var icon:Dictionary=r.entries.lib
	# A queued action cannot be delivered to a different target after a turn.
	m.focus.request(m,KEY_F)
	m.yaw+=PI
	m._view()
	m.inspect()
	check(r.active==null and r.pending.is_empty(),"stale F fired")
	m.yaw-=PI
	m._view()
	m.nearby()
	press(KEY_F)
	check(r.pending==icon.entrance,"no request queued on a cold visit")
	m.yaw+=PI
	m._view()
	await await_open()
	check(r.active==null,"loaded behind the visitor")
	m.travel(0)
	check(r.prepared==null and r.pending.is_empty(),"prepared model retained on travel")
	_guide_to("m")
	press(KEY_F)
	press(KEY_B)
	await m.get_tree().process_frame
	await m.get_tree().process_frame
	check(r.active==null and r.pending.is_empty(),"guide prompt opened a door")
	press(KEY_B)
	m.travel(0)
	_guide_to("g")
	current=r.anchor(r.entries.g)
	press(KEY_G)
	check(not m.wardrobe.opened and r.pending.is_empty(),"G operated a door")
	press(KEY_V)
	press(KEY_F)
	await await_open()
	if not check(r.active!=null and r.active.front.open,"third person entrance"):return
	var camera_peak:=.0
	var previous_camera:Vector3=m.cam.position
	for j in 156:
		step(Vector3.FORWARD)
		m._view()
		var foot:=here()
		if absf(foot.z)<.12:
			look(current.origin)
			press(KEY_F)
			check(r.active.front.open,"door closed on body")
			m.yaw=r.active.facing.basis.get_euler().y
		camera_peak=maxf(camera_peak,m.cam.position.distance_to(previous_camera))
		previous_camera=m.cam.position
		if foot.z< -1.231:break
	check(r.inside and m.avatar.third and camera_peak<.247,"failed smooth following view crossing")
	check(m.zones.active.is_empty() and m.zones.indoor_region==r.entries.g.region,"outdoor zones retained")
	press(KEY_TAB)
	press(KEY_SPACE)
	check(not m.flying and m.jump_speed==0.,"flew out of the building")
	press(KEY_M)
	press(KEY_UP)
	check(m.hud.map_open and m.hud.indoor_plan.shown==1,"floor selector")
	press(KEY_F)
	check(not m.inspection_pending and not m.hud.field.active,"outdoor atlas in room")
	press(KEY_ESCAPE)
	press(KEY_C)
	check(m.wardrobe.opened,"wardrobe inside")
	press(KEY_ESCAPE)
	check(not m.wardrobe.opened and r.inside,"dressing cleanup")
	press(KEY_L)
	press(KEY_N)
	press(KEY_F4)
	for j in 36:
		step(Vector3.FORWARD)
		m._view()
	check(m.avatar.actor.visible and m.avatar.query.collision_mask==24,"player camera mask")
	check(r.inside and world.season==3,"weather affected traversal")
	press(KEY_V)
	check(m.story.flags==original_choices and m.story.stage==original_stage,"unrelated indoor interaction advanced story")
	press(KEY_E)
	check(r.active==null and not r.inside and m.walker.collision_mask==1 and m.cam.cull_mask==original_view,"event travel cleanup")
	m.change_event(0)
	world.set_climate(weather,dark)
	world.set_trial(start_quality)
	if m.story.enabled:press(KEY_J)
	# Move a host with a visitor inside. Disabling/destroying it must not
	# leave an invisible collision volume, focus target or door preview.
	_guide_to("d14b")
	press(KEY_F)
	await await_open()
	for j in 90:step(Vector3.FORWARD)
	if not check(r.inside and r.front_key=="d14b","initial tower"):return
	var host:String=r.entries.d14b.host
	var node:Node3D=world.registry[host]
	var old:Transform3D=node.transform
	var initial:Transform3D=r.anchor(r.entries.d14b)
	world.set_building_pose(host,Vector2(old.origin.x+2.,old.origin.z-3.),-.314)
	var changed:Transform3D=r.anchor(r.entries.d14b)
	check(r.active==null and not r.inside and not changed.is_equal_approx(initial),"host relocation cleanup")
	var marker:Dictionary=world.data.tour[r.markers.d14b]
	var stood:Vector3=changed*(Vector3.BACK*r.entries.d14b.extent)
	check(Vector2(marker.x,marker.z).distance_to(Vector2(stood.x,stood.z))<.002,"marker not attached")
	world.damage(host,101.)
	var prev:Vector3=m.walker.position
	m.visit(r.markers.d14b)
	check(m.walker.position==prev and not node.visible,"destroyed building still accessible")
	world.reset_building(host)
	check(r.anchor(r.entries.d14b).is_equal_approx(initial),"restored anchor")
	# From each side, waiting or walking up to the glass never operates it.
	for pair in world.doors.pairs:
		var f:Node3D=pair.frame
		var sign0:=-1. if pair==world.doors.pairs[0] else 1.
		var p:Vector3=f.global_position+sign0*f.global_basis.z*1.87
		m._place(p.x,p.z,.0,.0,p.y)
		look(f.global_position)
		wait_door()
		check(pair.amount==0. and m.focus.shown.get("id")==pair.id,"manual through door focus")
		var count:=actions.size()
		press(KEY_G)
		for j in 45:step(Vector3.FORWARD)
		check(f.to_local(m.walker.position).z*sign0>.302 and actions.size()==count,"closed glass pass-through")
		look(f.global_position)
		press(KEY_F)
		wait_door()
		check(pair.amount==1. and actions.size()==count+1 and actions.back()==[pair.id,"open"],"F at closed glass")
		for j in 32:step(Vector3.FORWARD)
		check(f.to_local(m.walker.position).z*sign0<-.72,"walk through manual glass")
		look(f.global_position)
		press(KEY_F)
		wait_door()
		check(pair.amount==0. and actions.size()==count+2 and actions.back()==[pair.id,"close"],"F to close after passage")
	m.travel(0)
	r.reset()
	r.reset()
	check(world.registry.size()==original_registry and world.decks.count==original_walk and world.get_child_count()==nodes,"base geometry changed")
	check(m.zones.indoor_region.is_empty() and m.zones.definitions.size()==baseline_zones,"zone leak")
	check(m.cam.cull_mask==original_view and m.walker.collision_mask==1,"mask leak")
	check(m.avatar.query.collision_mask==3 and m.avatar.locomotion.terrain==world,"avatar state leak")
	print("TRANSITIONS day/night, snow, guide, pending cancellation, contact, manual through doors, event, travel, moved/damaged/reset, third-person peak ",camera_peak)

func experience():
	m.hud.visible=true
	m.travel(0)
	press(KEY_B)
	m.guide.select_group(8)
	await q.shot("indoor-guide")
	press(KEY_B)
	if not await enter("m"):return
	m.hud.visible=true
	go(0,9.83,"first follow")
	m.yaw=.071
	m.pitch=-.112
	press(KEY_V)
	m.avatar.warp(m.walker.position,m.yaw,.0)
	for j in 61:
		step()
		m._view()
	await snap("follow")
	go(0,19.352,"lobby")
	go(6.064,19.227,"M104")
	look(r.active.doors["M104.1"].frame.global_position)
	await snap("closed")
	press(KEY_F)
	wait_door()
	m.hud.visible=false
	await snap("access")
	go(6.064,15.598,"follow inside")
	go(6.064,14.28,"front")
	m.yaw=-.965
	m.pitch=-.05
	for j in 56:
		step()
		m._view()
	await snap("learner")
	press(KEY_V)
	m.hud.visible=true
	press(KEY_M)
	await snap("floor1")
	press(KEY_UP)
	await snap("floor2")
	press(KEY_M)
	press(KEY_N)
	m.hud.visible=false
	m.yaw=-1.981
	m.pitch=-.19
	await snap("night")
	press(KEY_N)
	m.travel(0)
	if not await enter("food"):return
	m.hud.visible=true
	go(0,4.56)
	go(1.92,4.56)
	go(1.964,9.178)
	look(current*Vector3(3.34,0,-9.168))
	press(KEY_F)
	await snap("meal")
	go(1.91,10.973)
	go(-3.25,10.973)
	go(-3.25,11.199)
	look(current*Vector3(-3.231,0,-12.281))
	m.pitch=-.427
	press(KEY_F)
	await snap("tray")
	m.travel(0)
	if not await enter("d6w"):return
	m.hud.visible=true
	go(0.,4.931)
	look(r.active.doors["study"].frame.global_position)
	press(KEY_F)
	wait_door()
	press(KEY_V)
	m.hud.visible=false
	for j in 40:step()
	m._view()
	await snap("entry")
	press(KEY_V)
	m.travel(0)

func run(qa,main):
	m=main
	q=qa
	r=m.indoor
	args=OS.get_cmdline_user_args()
	photos="--photos" in args
	if m.avatar.third:press(KEY_V)
	if m.story.enabled:press(KEY_J)
	m.travel(0)
	if photos and "--experience" in args:
		await experience()
		return
	var picks:Array=r.entries.keys()
	for arg in args:
		if arg.begins_with("--indoors="):picks=Array(arg.trim_prefix("--indoors=").split(","))
	if "--checks-only" in args:picks=[]
	r.operated.connect(_observed)
	for id in picks:
		if not await enter(id):
			m.travel(0)
			continue
		if photos:await shoot()
		else:
			if route() and leave():completed+=1
		m.travel(0)
		await m.get_tree().physics_frame
	if not photos:
		check(completed==picks.size(),"incomplete walks")
		if picks.size()==r.entries.size() or "--checks-only" in args:await extra()
	if "food" in picks and not photos:
		var meals:=actions.filter(func(v):return v[1].begins_with("meal.")).map(func(v):return v[1])
		check(meals==["meal.collect","meal.place","meal.finish","meal.return_tray"],"meal order")
	if "lib" in picks and not photos:
		var books:=actions.filter(func(v):return v[1].begins_with("book.")).map(func(v):return v[1])
		check(books==["book.borrow","book.read","book.return"],"reading order")
	r.operated.disconnect(_observed)
	print("Indoor ",completed," / ",picks.size()," sites, ",ticks," steps, ",visited," rooms, ",toggles," controls")
