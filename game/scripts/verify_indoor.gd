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
	for _wait in 360:
		if r.pending.is_empty():break
		await m.get_tree().process_frame
	if not check(r.active!=null and r.active.front.open,"open via F"):return false
	var elapsed:=.001*(Time.get_ticks_usec()-t)
	await m.get_tree().physics_frame
	wait_door()
	if photos and not "--short-photos" in args:
		m.hud.visible=false
		await snap("open")
	if not photos and key=="m" and r.active.study!=null:
		# Asymmetric return recreates the performance sweep at 148 frames.
		# Looking around while backing out leaves the capsule 5 cm off centre
		# clearance. Re-enter using W only. Never bypass the jamb.
		var yaw0:float=m.yaw
		for i in 148:
			m.yaw=yaw0+sin(float(i)*TAU/148.)*.13
			step(Vector3.FORWARD if i<74 else Vector3.BACK)
			if i==73:check(r.inside,"angled entry did not cross")
		m.yaw=yaw0
		check(not r.inside and absf(here().x)>.76,"did not exercise the grazing return")
		# Continue on foot past the opening. The wall next to a door is
		# solid even while that door is open; a strafe is not assisted.
		var edge_x:=here().x
		go(-1.56,-2.962,"beside frame")
		m.yaw=yaw0
		for j in 59:step(Vector3.FORWARD)
		check(not r.inside and here().x< -1.51,"crossed or magnetized onto wall next to open leaf")
		go(-1.56,-2.96,"back away from outside wall")
		go(edge_x,-2.96,"back to grazing line")
		m.yaw=yaw0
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
	if not photos and id=="g":
		# Stop mid-close, simulate the capsule under the track, then release.
		# Only F can reverse the command. A blockage alone cannot open it.
		for j in 4:step()
		var gap:float=r.active.front.progress
		var previous:=actions.size()
		for j in 45:r.active.advance(current.origin,1./60.)
		check(gap>0. and gap<1. and r.active.front.progress==gap and not r.active.front.open,"obstruction reversed door")
		check(actions.size()==previous,"obstruction generated a door input")
	wait_door()
	check(not r.active.front.open and r.active.front.progress==0.,"close from inside")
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
					if part=="all" or name.begins_with(part) or part=="="+name:wanted=true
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

func eat_at(x:float,d:float)->bool:
	look(current*Vector3(x,here().y+1.04,-d))
	if not check(m.focus.shown.get("kind")=="seat","dining chair focus "+str(m.focus.shown.get("id"))):return false
	var anchor:=here()
	press(KEY_F)
	if not check(r.state.has("table") and not r.seats.current.is_empty() and r.active.rooms["fx.tray"].visible,"no tray on table"):return false
	m.nearby()
	press(KEY_F)
	check(r.state.has("empty") and not r.active.rooms["fx.tray"].visible,"meal not finished")
	m.nearby()
	press(KEY_F)
	return check(r.seats.current.is_empty() and here()==anchor,"didn't stand up at aisle")

func route(stop_before_use := "")->bool:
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
				if arg==stop_before_use:return true
				var signals:=actions.size()
				var is_on:bool=item.kind=="lecture" and r.active.screens[arg].visible
				press(KEY_F)
				if not check(actions.size()==signals+1 and actions.back()[0]==key+".item."+arg,tag+" wrong operation count or target"):return false
				if item.kind=="lecture" and not check(is_on!=r.active.screens[arg].visible,tag+" projection didn't change"):return false
				if not check(not m.hud.speech_text.is_empty(),tag+" feedback"):return false
				fixes+=1
			"eat":
				if not eat_at(op[1],op[2]):return false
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
	if not stop_before_use.is_empty():return check(false,"missing fixture on walk "+stop_before_use)
	print("VISIT ",key," route passed ",j," segments, ",fixes," controls; peak ",peak)
	return true

func await_open():
	for i in 360:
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
	if r.layouts.m.has("chunk"):
		await classroom_visit()
		m.travel(0)
	else:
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
	if r.plan.has("escalators"):
		go(0.,13.864)
		go(3.522,13.864)
		go(3.522,18.151)
		look(current*Vector3(4.89,1.18,-18.151))
		press(KEY_F)
		await snap("meal")
		go(3.522,17.478)
		go(2.283,17.478)
		look(current*Vector3(1.475,1.,-17.514))
		press(KEY_F)
		m.hud.visible=false
	else:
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
		r.operated.connect(_observed)
		await experience()
		r.operated.disconnect(_observed)
		return
	var picks:Array=r.entries.keys()
	for arg in args:
		if arg.begins_with("--indoors="):picks=Array(arg.trim_prefix("--indoors=").split(","))
	if "--checks-only" in args:picks=[]
	r.operated.connect(_observed)
	if "--dining-trip" in args:
		await canteen_visit()
		r.operated.disconnect(_observed)
		return
	if "--class-trip" in args:
		await classroom_visit()
		r.operated.disconnect(_observed)
		return
	if "--lift-trip" in args:
		await transit_walks(picks)
		r.operated.disconnect(_observed)
		return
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
		if picks.size()==r.entries.size() and "--all-stops" in args:
			await classroom_visit()
			await transit_walks(picks)
			var rides:=actions.filter(func(v):return v[1]=="lift.arrive").size()
			var belts:=actions.filter(func(v):return v[1]=="escalator.arrive").size()
			# Includes a skipped trip that must still land at a safe stop.
			check(rides==85 and belts==8,"incomplete transport coverage")
			print("TRANSIT: ",rides," lift arrivals, ",belts," escalator rides")
	if "food" in picks and not photos:
		var meals:=actions.filter(func(v):return v[1].begins_with("meal.")).map(func(v):return v[1])
		check(meals==["meal.collect","meal.place","meal.finish","meal.return_tray"],"meal order")
	if "lib" in picks and not photos:
		var books:=actions.filter(func(v):return v[1].begins_with("book.")).map(func(v):return v[1])
		check(books==["book.borrow","book.read","book.return"],"reading order")
	r.operated.disconnect(_observed)
	print("Indoor ",completed," / ",picks.size()," sites, ",ticks," steps, ",visited," rooms, ",toggles," controls")

func transit_walks(picks:Array):
	if "food" in picks:await canteen_visit()
	if "n" in picks:
		await lift_visit()
		if not photos:await ride_cleanup()
	for id in ["h","yan"]:
		if id in picks:await academic_ride(id)
	for id in picks:
		if id.begins_with("d13") or id.begins_with("d14"):await tower_visit(id)

func ride_to(level_ix:int,via_mouse:=false,via_arrows:=false)->bool:
	var lift=r.lift
	var start:=here()
	var current_level:int=r.level
	m.nearby()
	if not check(m.focus.shown.get("kind")=="lift","no lift prompt "+str(m.focus.shown.get("id"))+" at "+str(start)):return false
	press(KEY_F)
	if not check(lift.selecting and not lift.riding,"F didn't offer lift"):return false
	m.hud.visible=true
	if photos:await snap("choose_"+str(current_level))
	press(KEY_ESCAPE)
	check(not lift.active() and start.distance_to(here())<.01,"cancel moved player")
	m.nearby()
	press(KEY_F)
	if not check(lift.selecting,"select twice"):return false
	var pos:int=-1
	for i in lift.stops.size():
		if int(lift.stops[i])==level_ix:pos=i
	if not check(pos!=-1,"missing stop"):return false
	var mouse:=InputEventMouseButton.new()
	mouse.button_index=MOUSE_BUTTON_LEFT
	mouse.pressed=true
	for i in lift.stops.size():
		if int(lift.stops[i])==current_level:
			mouse.position=m.hud._corner+lift._cell(i).get_center()*m.hud._hud_scale
			m.handle_input(mouse)
			check(lift.selecting and not lift.riding,"selected current floor")
	if via_arrows:
		for j in lift.stops.size():
			if lift.cursor==pos:break
			press(KEY_RIGHT)
		check(lift.cursor==pos and lift.selecting,"keyboard navigation failed")
		press(KEY_ENTER)
	elif via_mouse:
		mouse.position=m.hud._corner+lift._cell(pos).get_center()*m.hud._hud_scale
		m.handle_input(mouse)
	else:
		var digits:String=lift.labels[level_ix][0].trim_suffix("F")
		for c in digits:press(KEY_0+int(c))
		if lift.selecting and digits=="1":press(KEY_ENTER)
	if not check(lift.riding and lift.dest==level_ix,"selection did not start ride"):return false
	press(KEY_5)
	press(KEY_G)
	press(KEY_M)
	check(lift.riding and not m.hud.map_open and r.inside,"concurrent input escaped ride")
	var prior:=start
	var highest:=.0
	var frames:=0
	var samples:={}
	while lift.riding and frames<2200:
		step(Vector3.FORWARD)
		frames+=1
		highest=maxf(highest,prior.distance_to(here()))
		prior=here()
		if photos and not samples.has(lift.phase) and ((frames==73 or frames==204) or (lift.phase in ["上行","下行"] and frames==293) or lift.phase=="走出电梯"):
			m.hud.visible=true
			await snap("ride_"+str(current_level)+"_"+str(frames))
			samples[lift.phase]=true
	if not check(not lift.riding and r.inside and r.level==level_ix and highest<.16,"lift exit "+str(here())+" peak "+str(highest)):return false
	check(is_finite(r.active.supported(m.walker.position)),"arrival has no floor")
	check(actions.back()[1]=="lift.arrive","missing arrival signal")
	print("LIFT ",key," ",current_level," -> ",level_ix," via ",("arrows" if via_arrows else "click" if via_mouse else "digits")," ",frames," steps, peak ",highest)
	return true

func visit_stops(target:Vector3)->bool:
	# A floor without a stop (e.g. the main building basement) is reached by stairs.
	var entry:int=r.level
	var stops:Array=r.plan.lifts[0].levels
	var route:Array=[int(stops.back())]
	if "--all-stops" in args and not photos:
		for i in range(stops.size()-2,-1,-1):
			if int(stops[i])!=entry:route.append(int(stops[i]))
	route.append(entry)
	for j in route.size():
		look(target)
		if not await ride_to(route[j],j%2==1,j==2):return false
	return true

func lift_visit():
	if not await enter("n"):return
	if not go(0.,6.38) or not go(8.415,6.38):return
	if not await visit_stops(current*Vector3(8.415,.0,-8.218)):return
	go(.0,6.38)
	leave()

func tower_visit(id:String):
	if not await enter(id):return
	var across:=10.722 if id.begins_with("d13") else 11.582
	if not go(.0,across):return
	var row:Array=r.plan.lifts
	var sign0:=1. if id.begins_with("d13") else -1.
	var aisle:float=row[0].x-sign0*1.79
	if not go(aisle,across):return
	var sequence:=[12,1,0] if photos or not "--all-stops" in args else [12,11,10,9,8,7,6,5,4,3,2,1,0]
	var j:=0
	for stop in sequence:
		var item:Dictionary=row[j%row.size()]
		if not go(aisle,item.y,"walk to lift"):return
		look(current*Vector3(item.x,.0,-float(item.y)))
		if not await ride_to(stop,j%2==1):return
		if stop==12 and r.active.study==null:
			if not go(aisle,across) or not go(-2.425*sign0,across):return
			var door:Dictionary=r.active.doors["f13.w0"]
			look(door.frame.global_position)
			press(KEY_F)
			wait_door()
			if not check(door.open,"top-floor door"):return
			if not go(-2.425*sign0,across-sign0*3.11):return
			if not check(r.level==12 and r.zone=="f13.w0","top-floor room"):return
			if photos:
				m.hud.visible=false
				await snap("top-room")
			go(-2.425*sign0,across)
			look(door.frame.global_position)
			press(KEY_F)
			wait_door()
			if not go(aisle,across) or not go(aisle,item.y):return
		if stop==12 and r.plan.has("upper_test"):
			if not go(aisle,item.y):return
			var way:Array=r.plan.upper_test.duplicate()
			for xy in way:
				if not go(xy[0],xy[1],"13F room"):return
			if photos:
				m.hud.visible=false
				await snap("top-room")
			check(r.level==12 and r.zone!="","missing 13F room")
			way.reverse()
			for xy in way:
				if not go(xy[0],xy[1],"13F room return"):return
			if not go(aisle,item.y):return
		if not go(aisle-sign0*1.037,item.y,"step out"):return
		if photos:
			m.hud.visible=true
			press(KEY_M)
			await snap("map_"+str(stop))
			press(KEY_M)
		if not go(aisle,item.y,"return to bank"):return
		j+=1
	go(aisle,across)
	go(.0,across)
	leave()


func classroom_visit():
	if photos:
		press(KEY_B)
		m.guide.select_group(8)
		await q.shot("entry-list")
		press(KEY_B)
	if not await enter("m"):return
	if r.active.study==null:
		await native_class()
		return
	if not go(9.138,27.956) or not go(11.897,32.212):return
	look(r.active.doors["M104.1"].frame.global_position)
	if not check(m.focus.shown.get("id")=="m.door.M104.1","no M104 prompt"):return
	if photos:
		# Physics in this walkthrough is driven faster than real time.
		# Wait out the entry notification before photographing the next door.
		m.hud.visible=true
		await m.get_tree().create_timer(2.3).timeout
		await snap("before_open")
	press(KEY_F)
	for j in 9:step()
	if photos:await snap("opening")
	wait_door()
	if not go(13.947,32.212) or not go(15.19,33.83) or not go(15.297,38.32):return
	look(current*Vector3(14.746,1.1,-38.32))
	press(KEY_F)
	if not check(r.active.screens["M104.screen"].visible,"no M104 projection"):return
	if not go(15.24,35.634) or not go(22.01,35.634):return
	look(current*Vector3(22.013,.564,-34.482))
	if not check(m.focus.shown.get("kind")=="seat","no seat prompt, "+str(m.focus.shown.get("id"))):return
	if photos:await snap("chair")
	var pos:=here()
	var id:String=m.focus.shown.id
	press(KEY_F)
	check(r.seats.current.get("id")==id and here()==pos,"did not sit")
	if photos:
		m.hud.visible=false
		await snap("class")
	else:
		press(KEY_M)
		press(KEY_LEFT)
		press(KEY_RIGHT)
		press(KEY_F)
		check(m.hud.map_open and r.seats.current.get("id")==id and actions.back()[0]==id,"map operated a seat")
		press(KEY_ESCAPE)
	press(KEY_RIGHT)
	if r.seats.current.get("id")==id:press(KEY_LEFT)
	check(r.seats.current.get("id")!=id and here()==pos,"did not move along row")
	press(KEY_F)
	check(r.seats.current.is_empty() and here()==pos,"did not stand in the aisle")
	look(current*Vector3(22.013,.564,-34.482))
	press(KEY_F)
	step(Vector3.FORWARD)
	check(r.seats.current.is_empty(),"did not stand on W")
	go(22.01,35.634)
	go(15.24,35.634)
	go(15.297,38.32)
	look(current*Vector3(14.746,1.1,-38.32))
	press(KEY_F)
	check(not r.active.screens["M104.screen"].visible,"did not switch projector off")
	go(15.19,33.83)
	go(13.947,32.212)
	go(11.897,32.212)
	look(r.active.doors["M104.1"].frame.global_position)
	press(KEY_F)
	wait_door()
	check(not r.active.doors["M104.1"].open,"M104 still open")
	go(9.138,27.956)
	go(0.,1.59)
	leave()
	if q.problems.is_empty():print("CLASS: M104 approach, manual door, projector, seat, move, stand F / W, aisle and exit")

func academic_ride(id:String):
	if not await enter(id):return
	var hall:=id=="h"
	var path:Array=[[4.398,11.879],[10.272,13.303],[43.564,13.552]] if hall else [[-7.829,6.418],[-11.417,8.109]]
	if r.active.study==null:path=[[0.,6.38],[8.415,6.38]]
	for p in path:
		if not go(p[0],p[1],"lift approach"):return
	var unit:Dictionary=r.plan.lifts[0]
	var target:=current*Vector3(unit.x,0,-float(unit.y))
	if not await visit_stops(target):return
	path.reverse()
	for p in path:
		if not go(p[0],p[1],"lift return"):return
	leave()

func ride_cleanup():
	# Menu cancellation, interruption during a ride, and a fast arrival must
	# all release the camera. Only the completed trip can emit lift.arrive.
	for action in ["menu","ride","skip"]:
		if not await enter("n"):return
		if not go(.0,6.38) or not go(8.415,6.38):return
		look(current*Vector3(8.415,0,-8.218))
		if not m.avatar.third:press(KEY_V)
		press(KEY_F)
		if not check(r.lift.selecting,"lift cleanup test has no menu"):return
		var before:=actions.size()
		if action=="menu":
			m.travel(0)
			check(actions.size()==before,"travel chose a destination")
		else:
			press(KEY_5)
			for j in 277:step()
			check(r.lift.riding and not m.avatar.third,"uncontrolled cabin camera")
			if action=="ride":
				m.change_event(2)
				check(actions.size()==before+1 and not r.lift.active(),"interruption committed stale arrival")
				m.change_event(0)
			else:
				press(KEY_ESCAPE)
				check(not r.lift.active() and r.level==4 and is_finite(r.active.supported(m.walker.position)),"skip left the player in the shaft")
				m.travel(0)
		check(r.active==null and not r.lift.active() and m.captured and m.avatar.third and m.walker.collision_mask==1,"failed lift cleanup")
		if m.avatar.third:press(KEY_V)
	if q.problems.is_empty():print("LIFT CLEANUP: travel during selection, event during ride, skip, camera and focus")

func ride_belt(x:float,up:bool)->bool:
	var from:int=r.level
	var d:=2.792 if up else 11.185
	if not go(x,d+(-1.11 if up else 1.082),"approach incline"):return false
	look(current*Vector3(x,here().y,-d))
	var prompt:Dictionary=m.focus.shown
	if not check(prompt.get("kind")=="escalator","no F for belt "+str(here())+" "+str(prompt.get("id"))):return false
	for k in 47:step()
	check(not r.lift.active() and r.level==from,"automatic boarding")
	press(KEY_F)
	if not check(r.lift.riding and not r.lift.belt.is_empty(),"no escalator travel"):return false
	var anchor:Vector3=here()
	var distance:=.0
	for j in 954:
		if not r.lift.riding:break
		var prev:=here()
		step(Vector3.RIGHT)
		distance=maxf(distance,prev.distance_to(here()))
		if j==173:
			press(KEY_F)
			press(KEY_4)
			if photos:await snap("belt_"+str(from)+"_"+str(up))
	var destination:=from+(1 if up else -1)
	print("ESCALATOR ",prompt.id," ",from," -> ",r.level," peak ",distance)
	return check(not r.lift.active() and r.level==destination and absf(here().y-anchor.y)>4.
		and distance<.115 and actions.back()==[prompt.id,"escalator.arrive"]
		and is_finite(r.active.supported(m.walker.position)),"incline landing failed")

func canteen_visit():
	if not await enter("food"):return
	for side in [-1.,1.]:
		if not go(0.,1.682):return
		for level in range(2):
			if not await ride_belt(side*4.479,true):return
			if level==0:
				if not go(side*6.12,12.351) or not go(side*6.12,2.518) or not go(side*5.523,1.68):return
		for level in range(2):
			if not await ride_belt(side*4.479,false):return
			if level==0:
				if not go(side*5.563,1.801) or not go(side*6.126,2.744) or not go(side*6.126,12.321):return
	if not go(0.,1.743) or not go(-5.569,1.743) or not go(-6.776,2.69) or not go(-10.697,2.69):return
	if not await visit_stops(current*Vector3(-10.697,0.,-4.27)):return
	go(-6.871,2.67)
	go(-5.622,1.762)
	go(0.,1.672)
	leave()
	if q.problems.is_empty():print("DINING: four escalators both ways, lift and exit")


func native_class():
	if not go(0.,19.372) or not go(6.064,19.372):return
	var door:Dictionary=r.active.doors["M104.1"]
	look(door.frame.global_position)
	press(KEY_F)
	wait_door()
	if not check(door.open,"M104 door"):return
	if not go(6.064,14.134) or not go(9.656,14.134):return
	look(current*Vector3(9.647,1.37,-14.847))
	press(KEY_F)
	check(r.active.screens["M104.screen"].visible,"no M104 projection")
	if not go(13.995,14.13) or not go(13.995,10.63):return
	look(current*Vector3(13.,.45,-10.63))
	if not check(m.focus.shown.get("kind")=="seat","no seat at M104 aisle"):return
	press(KEY_F)
	var chair:String=r.seats.current.id
	var anchor:=here()
	if photos:
		m.hud.visible=false
		await snap("class")
	press(KEY_M)
	press(KEY_LEFT)
	press(KEY_F)
	check(r.seats.current.get("id")==chair and m.hud.map_open,"map used a seat")
	press(KEY_ESCAPE)
	press(KEY_LEFT)
	check(r.seats.current.get("id")!=chair,"no adjacent seat")
	press(KEY_F)
	check(r.seats.current.is_empty() and here()==anchor,"did not return to aisle")
	look(current*Vector3(13.,.45,-10.63))
	press(KEY_F)
	step(Vector3.FORWARD)
	check(r.seats.current.is_empty(),"cannot stand on W")
	go(13.995,14.13)
	go(9.656,14.134)
	look(current*Vector3(9.647,1.37,-14.847))
	press(KEY_F)
	check(not r.active.screens["M104.screen"].visible,"M104 projection still on")
	go(6.064,14.134)
	go(6.064,19.372)
	look(door.frame.global_position)
	press(KEY_F)
	wait_door()
	check(not door.open,"M104 door still open")
	go(0.,19.372)
	leave()
	if q.problems.is_empty():print("CLASS: M104 manual door, projector, seat, map, change seat, stand and exit")
