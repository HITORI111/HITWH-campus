extends Node3D
const SEASONS := ["春日","盛夏","金秋","冬雪"]
const EVENTS := ["日常","毕业歌会","学子路市集","运动会"]
var world := preload("res://scripts/world.gd").new()
var closet:=preload("res://scripts/wardrobe_store.gd").new()
var wardrobe:=preload("res://scripts/wardrobe.gd").new()
var was_captured:=true
var show_hud:=true
signal outfit_changed(style:Dictionary)
var avatar:=preload("res://scripts/avatar.gd").new()
var wildlife:=preload("res://scripts/wildlife.gd").new()
var eggs:=preload("res://scripts/egg_director.gd").new()
var students:=preload("res://scripts/locals.gd").new()
var contacts:=preload("res://scripts/soft_contact.gd").new()
var contact
var cat_near
var contact_time:=.0
var framing:=false
var indoor:=preload("res://scripts/interior.gd").new()
var puzzles:=preload("res://scripts/puzzle_director.gd").new()
var focus:=preload("res://scripts/interaction_focus.gd").new()
var hud := preload("res://scripts/hud.gd").new()
var meter:=preload("res://scripts/frame_meter.gd").new()
const PREFERENCES:="user://render-06.cfg"
var walker := CharacterBody3D.new()
var cam := Camera3D.new()
var yaw := 0.0
var pitch := 0.0
var flying := false
var rise := 0.0
var immersion:=.0
const WATER_MOTION:=preload("res://scripts/water_motion.gd")
var swimming:=false
var in_basin:=""
signal water_changed(id:String,immersed:bool,afloat:bool)
var jump_speed := 0.0
var event_index := 0
var testing:=Array(OS.get_cmdline_user_args()).any(func(arg):return arg in ["--verify","--photos","--trial","--bench"])
var captured := false
var zones := preload("res://scripts/zones.gd").new()
var grass := preload("res://scripts/grass.gd").new()
var evidence:=preload("res://scripts/evidence.gd").new()
var last_spot:=-1
var flakes:=preload("res://scripts/flurries.gd").new()
var guide := preload("res://scripts/guide.gd").new()
var story := preload("res://scripts/story.gd").new()
var bounds := PackedVector2Array()
signal object_inspected(result: Dictionary)
var inspection_pending:=false
var lamp_time := 0.0

func _ready():
	world.name="World"
	add_child(world)
	for p in world.data.map.walkable:bounds.append(Vector2(p[0],p[1]))
	walker.collision_layer=4
	walker.collision_mask=1
	walker.motion_mode=CharacterBody3D.MOTION_MODE_FLOATING
	var col := CollisionShape3D.new()
	var shape := CapsuleShape3D.new()
	shape.height=1.69
	shape.radius=.32
	col.shape=shape
	col.position.y=.9
	walker.add_child(col)
	add_child(walker)
	cam.near=.07
	cam.far=3300
	cam.fov=68
	cam.current=true
	add_child(cam)
	closet.setup(not testing)
	avatar.name="PlayerModel"
	add_child(avatar)
	avatar.setup(closet,world)
	indoor.setup(self)
	wildlife.name="Residents"
	add_child(wildlife)
	wildlife.setup(world)
	eggs.name="EasterEggs"
	add_child(eggs)
	eggs.setup(self)
	students.name="Students"
	add_child(students)
	students.setup(world,closet)
	add_child(contacts)
	contacts.setup(world)
	if "--empty-campus" in OS.get_cmdline_user_args() or ("--verify" in OS.get_cmdline_user_args() and testing):
		students.set_enabled(false)
	add_child(grass)
	grass.setup(world,cam)
	add_child(flakes)
	flakes.setup(world)
	var ui := CanvasLayer.new()
	add_child(ui)
	puzzles.setup(self,ui)
	ui.add_child(hud)
	hud.setup(world.data)
	hud.add_child(meter)
	meter.setup(world)
	ui.add_child(guide)
	guide.setup(world.data)
	guide.changed.connect(func(open):
		hud.visible=not open
		story.tick(walker.position,cam,open or indoor.inside)
		_capture(not open)
	)
	guide.visit.connect(visit)
	add_child(zones)
	zones.setup(world)
	ui.add_child(story)
	if testing:story.save_path=""
	story.setup(world)
	ui.add_child(evidence)
	evidence.setup(self)
	guide.links=evidence.links
	ui.add_child(wardrobe)
	wardrobe.store=closet
	wardrobe.changed.connect(_dressing)
	wardrobe.accepted.connect(_wear)
	world.building_changed.connect(func(_id,_state):hud.refresh_footprints())
	var overrides=preload("res://scripts/asset_overrides.gd").new()
	add_child(overrides)
	overrides.apply(world)
	hud.travel.connect(travel)
	hud.service_travel.connect(service_travel)
	hud.field_visit.connect(_field_view)
	hud.quit_game.connect(func(): get_tree().quit())
	hud.map_changed.connect(func(open):
		meter.visible=meter.is_processing() and not open
		if not open:meter.reset()
		_capture(not open)
	)
	if not testing:
		var preferences:=ConfigFile.new()
		if preferences.load(PREFERENCES)==OK and preferences.get_value("quality","high",true)==false:
			world.set_trial(false)
	if "--light" in OS.get_cmdline_user_args():world.set_trial(false)
	travel(0)
	_capture(true)
	if testing:
		call_deferred("_test")
	else:
		hud.notify("C 换装    ·    V 切换视角    ·    B 地点    ·    L 画质    ·    J 故事")
		for arg in OS.get_cmdline_user_args():
			if arg.begins_with("--visit="):
				var place_id:=arg.trim_prefix("--visit=")
				for j in world.data.tour.size():
					if world.data.tour[j].id==place_id:
						visit(j)
						print("Starting view ",place_id," ",walker.position," aerial ",flying)
						break

func _dressing(open:bool):
	if open:
		was_captured=captured
		show_hud=hud.visible
		inspection_pending=false
	hud.visible=not open and show_hud
	story.tick(walker.position,cam,open or indoor.inside)
	_capture(not open and was_captured)

func _wear(style:Dictionary,stored:bool):
	avatar.wear(style)
	indoor._layer(avatar.actor)
	if not avatar.third:avatar.toggle_view(self)
	else:avatar.warp(walker.position,yaw,immersion)
	hud.notify("已换装    ·    V 切换视角" if stored else "已换装，本次未能保存到本机")
	outfit_changed.emit(style)

func _capture(on:bool):
	if not on and inspection_pending and focus.button==KEY_G and focus.shown.has("puzzle"):
		clear_interaction()
	captured=on
	if not testing:
		Input.mouse_mode=Input.MOUSE_MODE_CAPTURED if on else Input.MOUSE_MODE_VISIBLE

func _notification(what:int):
	if not is_node_ready() or testing:return
	if what==NOTIFICATION_APPLICATION_FOCUS_OUT:
		_capture(false)
		Engine.max_fps=12
	if what==NOTIFICATION_APPLICATION_FOCUS_IN:
		Engine.max_fps=60
		if meter!=null and meter.is_inside_tree():meter.reset()

func floor_for(x:float,z:float,feet:float)->float:
	return world.decks.accessible(x,z,world.lakes.wet_floor(x,z),feet)

func _place(x:float,z:float,angle:float,tilt:float,from_height:float=-INF,landing:=false):
	if not landing:eggs.clear()
	indoor.reset()
	last_spot=-1
	clear_interaction()
	if framing:
		cam.fov=68.
		framing=false
	walker.position=Vector3(x,floor_for(x,z,from_height),z)
	walker.velocity=Vector3.ZERO
	yaw=angle
	pitch=tilt
	flying=false
	rise=0
	jump_speed=0
	_sync_water(false)
	avatar.warp(walker.position,yaw,immersion)
	_view()

func travel(index:int):
	if hud.map_open:hud.toggle_map()
	var p:Dictionary=world.data.places[index]
	var tilts:=[.32,.15,.48,.24,.36,.02,.02,-.115,.24]
	_place(p.x,p.z,p.yaw,tilts[index])
	hud.notify(p.name)

func visit(index:int):
	var spot:Dictionary=world.data.tour[index]
	if guide.opened:guide.toggle()
	if spot.has("target") and not indoor.refresh(spot):
		hud.notify("这栋建筑目前无法使用")
		return
	_place(spot.x,spot.z,spot.yaw,spot.pitch,spot.get("landing_y",-INF))
	last_spot=index
	frame_lens(spot)
	if spot.has("height"):
		flying=true
		walker.position.y=spot.height
		_view()
	if spot.has("target"):
		hud.notify(spot.name+"   ·   F 开门    W 进入    M 楼层图")
		return
	hud.notify(spot.name+"   ·   "+spot.hint+("    K 对照" if evidence.can_use(index) else ""))

# A model inspection point, not a claim about a legal route or photo pose.
func _field_view(card:Dictionary):
	if not card.has("view"):return
	var base:Node3D=world.registry[card.id]
	if not base.visible:return
	var v:Array=card.view
	var here:=Vector3(v[0],v[4],v[1])
	var shift:Transform3D=base.transform*world.original[card.id].affine_inverse()
	here=shift*here
	if not _allowed(here) or here.y<world.terrain_y(here.x,here.z)+.1:return
	if hud.map_open:hud.toggle_map()
	_place(here.x,here.z,v[2]+shift.basis.get_euler().y,v[3])
	frame_lens({"lens":v[5],"fit_width":16./9.,"height":here.y})
	flying=true
	walker.position=here
	_sync_water(false)
	_view()
	hud.notify("B"+card.num+"   "+card.label+"   ·   模型观察点")

func frame_lens(spot:Dictionary):
	if spot.has("lens") and (not avatar.third or spot.has("height")):
		cam.fov=spot.lens
		if spot.get("fit_width",.0)>0.:
			var screen:=get_viewport().get_visible_rect().size
			var f:float=tan(deg_to_rad(spot.lens*.5))*spot.fit_width*screen.y/screen.x
			cam.fov=clampf(rad_to_deg(2.*atan(f)),20.,110.)
		framing=true

func _inspect_images():
	if hud.map_open:hud.toggle_map()
	if guide.opened:
		var chosen:int=guide._buckets[guide._current][guide._index]
		if evidence.can_use(chosen):
			guide._accept()
			evidence.open_at(chosen)
		else:
			guide.select_group(6)
		return
	if evidence.can_use(last_spot):
		evidence.open_at(last_spot)
	else:
		guide.toggle()
		guide.select_group(6)

func _view():
	avatar.camera(self)
	if not indoor.seats.current.is_empty():cam.position=indoor.seats.current.pos
	indoor.lens()
	hud.update_state(walker.position,yaw,flying,SEASONS[world.season],world.dark,EVENTS[event_index])

func change_event(index:int):
	if index==0 and (indoor.inside or indoor.passage):visit(indoor.markers[indoor.front_key])
	event_index=index
	world.set_event(world.EVENTS[index])
	match index:
		1:_place(5.32,94.,PI,.1)
		2:_place(-304.2,-303,0,.01)
		3:_place(-301.21,211.36,-.061,-.022)
	hud.notify("活动布置  /  "+EVENTS[index])
	_view()

func _try_ground():
	var p:=walker.position
	if not _allowed(p):
		hud.notify("南门外取景区仅限飞行，向校门前进后再落地")
		return
	p.y=floor_for(p.x,p.z,walker.position.y)
	if walker.position.y>p.y+.08 and walker.test_move(walker.global_transform,p-walker.position):
		hud.notify("下方有建筑或设施，请移至空地后降落")
		return
	var shape:=PhysicsShapeQueryParameters3D.new()
	shape.shape=walker.get_child(0).shape
	shape.transform=Transform3D(Basis.IDENTITY,p+Vector3.UP*.9)
	shape.collision_mask=1
	if not _allowed(p) or world.inside_building(p) or not get_world_3d().direct_space_state.intersect_shape(shape,1).is_empty():
		hud.notify("下方有障碍，请移至空地再降落")
		return
	_place(p.x,p.z,yaw,0,p.y,true)

func service_travel(i:int):
	if hud.map_open:hud.toggle_map()
	var site=world.data.map.service_views[i]
	_place(site[1],site[2],site[3],site[4])
	hud.notify("按 P 切换前后两排" if i>0 else "学子餐厅    /    正对九公寓")

func _input(ev:InputEvent):
	if not is_inside_tree() or not is_node_ready() or testing:return
	handle_input(ev)

func handle_input(ev:InputEvent):
	if puzzles.opened():
		puzzles.handle(ev)
		get_viewport().set_input_as_handled()
		return
	if indoor.lift.active():
		indoor.lift.handle(indoor,ev)
		get_viewport().set_input_as_handled()
		return
	if evidence.visible:
		evidence.handle(ev)
		get_viewport().set_input_as_handled()
		return
	if ev is InputEventKey and ev.pressed and not ev.echo and ev.keycode==KEY_K and not wardrobe.opened:
		_inspect_images()
		get_viewport().set_input_as_handled()
		return
	if wardrobe.opened:
		wardrobe.handle(ev)
		get_viewport().set_input_as_handled()
		return
	if ev is InputEventKey and ev.pressed and not ev.echo:
		if ev.keycode==KEY_B or (guide.opened and ev.keycode==KEY_ESCAPE):
			if hud.map_open:hud.toggle_map()
			guide.toggle()
			return
	if guide.opened:return
	if ev is InputEventMouseMotion and captured and not hud.map_open:
		yaw=wrapf(yaw-ev.relative.x*.00235,-PI,PI)
		pitch=clampf(pitch-ev.relative.y*.00235,-1.569,1.569)
	if ev is InputEventMouseButton and ev.pressed and not hud.map_open and ev.button_index==MOUSE_BUTTON_LEFT:
		_capture(true)
	if not ev is InputEventKey or not ev.pressed or ev.echo:return
	var key=ev.keycode
	if not hud.map_open and not indoor.seats.current.is_empty():
		if key in [KEY_LEFT,KEY_RIGHT]:
			indoor.seats.change(indoor,1 if key==KEY_RIGHT else -1)
			return
		if key in [KEY_V,KEY_C,KEY_Z,KEY_X]:
			indoor.seats.stand(indoor)
	if key==KEY_0 or key==KEY_P:
		var front=world.data.map.service_views[1]
		var rear=world.data.map.service_views[2]
		var pos=Vector2(walker.position.x,walker.position.z)
		var near_front=pos.distance_to(Vector2(front[1],front[2]))
		var near_back=pos.distance_to(Vector2(rear[1],rear[2]))
		service_travel(0 if key==KEY_0 else (2 if near_front<minf(near_back,16.) else 1))
		return
	if key>=KEY_1 and key<=KEY_9:
		travel(key-KEY_1)
		return
	if key==KEY_M or (hud.map_open and key==KEY_ESCAPE):
		hud.visible=true
		hud.toggle_map()
		return
	if hud.map_open:
		if indoor.inside:
			if key in [KEY_UP,KEY_DOWN]:
				hud.indoor_plan.shown=posmod(hud.indoor_plan.shown+(1 if key==KEY_UP else -1),indoor.plan.floors.size())
				hud.queue_redraw()
			return
		if key==KEY_F:
			hud.field.toggle(hud)
		elif hud.field.active:
			hud.field.key(hud,key)
		elif key==KEY_V:
			hud.evidence=not hud.evidence
			hud.queue_redraw()
		return
	if key in [KEY_F,KEY_G]:
		focus.request(self,key)
		return
	if key in [KEY_J,KEY_Y]:
		story.tick(walker.position,cam,indoor.inside)
		if not indoor.inside:story.handle_key(key)
		else:hud.notify("返回校园后可继续故事")
		nearby()
		return
	if (indoor.inside or indoor.passage) and key in [KEY_TAB,KEY_SPACE]:
		if key==KEY_TAB:hud.notify("室内仅限步行    ·    M 楼层图    B 地点")
		return
	match key:
		KEY_F4:
			if world.season!=3:world.set_climate(3,world.dark)
			else:flakes.choose()
			hud.notify("冬季    ·    "+flakes.PRESETS[flakes.amount]+"    F4 调整降雪")
		KEY_F3:
			if not hud.visible:hud.visible=true
			meter.toggle()
		KEY_I:
			students.set_enabled(not students.live)
			clear_interaction()
			hud.notify("已显示同学" if students.live else "已隐藏同学    ·    I 恢复")
		KEY_O:
			world.set_surroundings(not world.skyline.visible)
			hud.notify("校外远景    ·    轮廓和估算楼高" if world.skyline.visible else "已隐藏校外估算楼群和道路")
		KEY_Z,KEY_X:
			if not flying and not swimming:
				if not avatar.third:avatar.toggle_view(self)
				avatar.gesture(key==KEY_X)
		KEY_C:
			if flying:
				_try_ground()
				if flying:return
			wardrobe.show_closet()
		KEY_V:
			if flying:
				_try_ground()
				if flying:return
			avatar.toggle_view(self)
		KEY_L:
			world.set_trial(not world.trial_on)
			var message:="全校画质    ·    "+("写实" if world.trial_on else "轻量")+"    ·    F3 帧时间"
			if not testing:
				var preferences:=ConfigFile.new()
				preferences.set_value("quality","high",world.trial_on)
				if preferences.save(PREFERENCES)!=OK:message+="    未保存"
			hud.notify(message)
		KEY_H:
			hud.visible=not hud.visible
			if not hud.visible and story.enabled:story.handle_key(KEY_J)
		KEY_ESCAPE:
			_capture(false)
			hud.notify("点击画面继续漫游   ·   M 打开地图或退出")
		KEY_TAB:
			if flying:_try_ground()
			else:
				flying=true
				avatar.actor.visible=false
				_sync_water(false)
				walker.move_and_collide(Vector3.UP*3.0)
				hud.notify("自由飞行    ·    空格升高    Q 下降    Shift 加速")
		KEY_SPACE:
			if not flying and rise<=0.001 and not swimming:jump_speed=5.7
		KEY_T:
			world.set_climate(world.season+1,world.dark)
			hud.notify("季节  /  "+SEASONS[world.season]+("    F4 调整降雪" if world.season==3 else ""))
		KEY_N:world.set_climate(world.season,not world.dark)
		KEY_E:change_event((event_index+1)%4)
		KEY_R:travel(0)
		KEY_F11:
			var win=get_window()
			win.mode=Window.MODE_WINDOWED if win.mode==Window.MODE_FULLSCREEN else Window.MODE_FULLSCREEN

func _inside_boundary(p:Vector3)->bool:
	if _allowed(p):return true
	# Photo 07 and 814528380 @ 00:00 were taken just beyond the
	# walkable approach. No flight through the adjacent neighbourhoods.
	return flying and absf(p.x)<12. and p.z>=430. and p.z<=446. and p.y>=world.terrain_y(p.x,p.z)+5.

func _allowed(p:Vector3)->bool:
	return Geometry2D.is_point_in_polygon(Vector2(p.x,p.z),bounds)

func _sync_water(fast:bool):
	var point:=walker.position
	var level:=world.lakes.level_at(point.x,point.z)
	var current:=.0 if flying else clampf(level-point.y,.0,1.65)
	var afloat:=WATER_MOTION.afloat(current,swimming)
	var next_basin:="" if current<.04 else world.lakes.basin_at(Vector2(point.x,point.z))
	var changed:=next_basin!=in_basin or swimming!=afloat
	immersion=current
	swimming=afloat
	in_basin=next_basin
	world.lakes.avatar(point,current,fast)
	if changed:
		hud.water_mode="游泳" if swimming else "涉水" if not in_basin.is_empty() else ""
		hud.queue_redraw()
		water_changed.emit(in_basin,current>.04,swimming)
		if current>.04 and not testing:hud.notify("游泳    ·    WASD 靠岸" if swimming else "浅水    ·    继续往深处走即可游泳")

func clear_interaction():
	contact=null
	cat_near=null
	contact_time=.0
	inspection_pending=false
	focus.clear()
	hud.prompt("")
	hud.speech("","")

func nearby():
	focus.resolve(self)

func inspect():
	focus.execute(self)

func _physics_process(dt):
	if testing or puzzles.opened():return
	if not captured or hud.map_open or guide.opened or wardrobe.opened or evidence.visible:
		world.doors.tick(walker.position,dt)
		return
	if inspection_pending:
		inspect()
		if wardrobe.opened or puzzles.opened():return
	var rx:=float(Input.is_physical_key_pressed(KEY_D))-float(Input.is_physical_key_pressed(KEY_A))
	var rz:=float(Input.is_physical_key_pressed(KEY_S))-float(Input.is_physical_key_pressed(KEY_W))
	var up:=float(Input.is_physical_key_pressed(KEY_SPACE))-float(Input.is_physical_key_pressed(KEY_Q))
	var fast:=Input.is_physical_key_pressed(KEY_SHIFT)
	_step(Vector3(rx,up,rz),fast,dt)

func _sweep(delta:Vector3):
	# Swept capsule in both modes, including vertical changes. Do not snap
	# the camera to a destination on the far side of a wall or a roof.
	for pass_index in range(4):
		if delta.length_squared()<1.e-9:break
		var hit:=walker.move_and_collide(delta,false,.003)
		if not hit:break
		var normal:=hit.get_normal()
		delta=hit.get_remainder().slide(normal)
		if normal.y<-.5:jump_speed=minf(0,jump_speed)

func _step(axis:Vector3,fast:bool,dt:float):
	if puzzles.opened():return
	if indoor.lift.active():
		indoor.lift.advance(indoor,dt)
		return
	world.doors.tick(walker.position,dt)
	if not indoor.seats.current.is_empty():
		if axis.x==0. and axis.z==0.:return
		indoor.seats.stand(indoor)
	indoor.tick(dt)
	if indoor.walk(axis,fast,dt):return
	var old:=walker.position
	if framing and axis.length_squared()>.0:
		cam.fov=move_toward(cam.fov,68.,dt*16.)
		framing=absf(cam.fov-68.)>.001
	var dest:=old
	if flying:
		var dir:=Basis.from_euler(Vector3(pitch,yaw,0))*Vector3(axis.x,0,axis.z)+Vector3.UP*axis.y
		dest+=dir.limit_length()*(70.0 if fast else 21.0)*dt
		dest.y=clampf(dest.y,maxf(world.terrain_y(dest.x,dest.z),world.lakes.level_at(dest.x,dest.z))+.07,365)
	else:
		var pace:=WATER_MOTION.pace(avatar.third,fast,immersion)
		var vel:=Vector3(axis.x,0,axis.z).limit_length().rotated(Vector3.UP,yaw)*pace
		vel=indoor.approach_velocity(vel,dt)
		dest+=vel*dt
		dest=students.steer(old,dest)
		jump_speed-=17.*dt
		rise=maxf(0,rise+jump_speed*dt)
		if rise==0:jump_speed=0
		dest.y=floor_for(dest.x,dest.z,old.y)+rise
	_sweep(dest-old)
	var actual:=walker.position
	if not _inside_boundary(actual):
		walker.position=old
		# Slide along a boundary instead of accepting an exterior position.
		for v in [Vector3(dest.x,old.y,old.z), Vector3(old.x,old.y,dest.z)]:
			if _inside_boundary(v):
				_sweep(v-old)
				if _inside_boundary(walker.position) and (flying or _allowed(walker.position)):break
				walker.position=old
	var floor_y:=floor_for(walker.position.x,walker.position.z,walker.position.y)
	if walker.position.y<floor_y-.001:_sweep(Vector3.UP*(floor_y-walker.position.y))
	_sync_water(fast)
	avatar.tick(walker.position,walker.position-old,dt,rise,immersion,flying)

func _exit_tree():
	puzzles.close(true)
	indoor.cancel()

func outdoor_animals(dt:float):
	eggs.tick(minf(dt,.1))
	var player:=walker.position if not indoor.inside else Vector3(0.,-500.,0.)
	wildlife.tick(cam.position,player,dt)

func _process(dt):
	indoor.service(dt)
	if wardrobe.opened:return
	if not puzzles.opened():_view()
	# Indoor culling must not pause a race or advance an NPC twice.
	var exterior_player:=walker.position if not indoor.inside else Vector3(0.,-500.,0.)
	outdoor_animals(dt)
	students.tick(cam.position,exterior_player,dt)
	if puzzles.opened():return
	if not indoor.inside or indoor.passage:
		world.update_view(cam.position)
		contacts.tick(self)
	contact_time-=dt
	if contact_time<=.0:
		nearby()
		contact_time=.082
	if indoor.inside:return
	world.lakes.update_reflection(cam,dt)
	grass.tick(cam.position,dt)
	flakes.tick(cam.position,dt)
	zones.tick(walker.position)
	story.tick(walker.position,cam,hud.map_open or guide.opened or evidence.visible)

	lamp_time-=dt
	if lamp_time<=0:
		world.nearby_lamps(walker.position)
		lamp_time=.25

func _test():
	var test=load("res://scripts/verify.gd").new()
	add_child(test)
	test.run(self)
