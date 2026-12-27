extends RefCounted
## Reproducible inspection of articulated assets in the actual world.
var m
var q
func look(eye:Vector3,target:Vector3,fov:=45.):
	m.flying=true
	m.walker.position=eye-Vector3.UP*1.68
	var v:Vector3=(target-eye).normalized()
	m.yaw=atan2(-v.x,-v.z)
	m.pitch=asin(v.y)
	m.cam.fov=fov
	m._view()

func frame(actor:Node3D,target:Vector3,eye:Vector3,key:String,fov:=45.):
	look(actor.to_global(eye),actor.to_global(target),fov)
	await q.shot(key)

func birds():
	m.world.set_climate(1,false)
	m._place(-402.,-512.8,-2.871,-.132)
	for j in 6:await m.get_tree().process_frame
	await q.shot("birds_shore")
	var target=m.world.lakes.mirror
	if target!=null:
		var image:Image=target.get_texture().get_image()
		q.check(image.get_width()>=354 and m.world.lakes.updates>=1,"no direct water reflection")
		image.save_png(OS.get_environment("CAMPUS_QA")+"/mirror_buffer.png")
	var a:Node3D=m.wildlife.birds[1]
	await frame(a,Vector3(0,.33,-.084),Vector3(1.96,.644,-.356),"bird_port",37.)
	await frame(a,Vector3(0,.38,-.117),Vector3(-1.35,.774,-1.39),"bird_three",42.)
	await frame(a,Vector3(0,.61,-.45),Vector3(.749,.73,-1.141),"bird_detail",34.)
	await frame(a,Vector3(0,.21,0.),Vector3(.19,1.19,1.641),"bird_tail",36.)
	look(a.position+Vector3(8.52,4.7,-3.81),a.position,54.)
	await q.shot("birds_summer")
	m.world.set_trial(false)
	await q.shot("birds_light")
	m.world.set_trial(true)
	var origin:Vector3=a.position
	for j in 113:await m.get_tree().process_frame
	await q.shot("birds_later")
	q.check(a.position.distance_to(origin)>.276,"no visible bird displacement")
	m.world.set_climate(3,false)
	await frame(a,Vector3(0,.238,-.04),Vector3(1.75,.561,-.689),"bird_winter",40.)
	look(Vector3(-405.17,16.212,-510.31),Vector3(-404.32,14.496,-506.73),66.)
	await q.shot("birds_winter")
	m.world.set_climate(1,false)

func cats():
	m.world.set_climate(1,false)
	for i in m.wildlife.cats.size():
		var cat=m.wildlife.cats[i]
		# Fix the inspection heading for paired frames.
		cat.companion=2.61
		cat.pause=6.
		var front:=Vector3(.21,.521,-1.057)
		var eye:Vector3=cat.global_position+front
		look(eye,cat.global_position+Vector3.UP*.278,31.)
		m.walker.position=eye-Vector3.UP*1.68
		for j in 36:await m.get_tree().process_frame
		cat.blink=2.
		await q.shot("cat_front_"+str(i))
		if i<2:
			await frame(cat,Vector3(0,.278,-.224),Vector3(.291,.593,-.809),"cat_eyes_"+str(i),25.)
		cat.companion=0.
		cat.pause=.0;cat.mark=cat.time+5.
		look(cat.global_position+Vector3(2.78,.47,.039),cat.global_position+Vector3.UP*.202,20.)
		for j in 26:await m.get_tree().process_frame
		await q.shot("cat_walk_"+str(i))
	var a=m.wildlife.cats[0]
	var center:Vector3=a.global_position
	m._place(center.x,center.z-1.89,PI,-.64)
	q.check(not m.wildlife.interact(m.walker.position).is_empty(),"cat interaction")
	await q.shot("cat_with_player")

func students():
	var store=preload("res://scripts/wardrobe_store.gd").new()
	store.setup(false)
	var actor=store.create(store.presets[0])
	m.add_child(actor)
	var pivot:=Vector3(6.,m.world.terrain_y(6.,95.),95.)
	actor.position=pivot
	m.world.set_climate(1,false)
	m.world.lakes.quality(false)
	var index:=0
	for rec in store.presets:
		store.apply(actor,rec)
		var target:=pivot+Vector3.UP*.936
		actor.rotation.y=PI+.257
		look(target+Vector3(0.,.209,3.71),target,32.9)
		await q.shot("form_%02d_"%index+rec.id)
		var head:Vector3=actor.to_global(Vector3(.0,1.594,-.028))
		look(head+Vector3(.065,.006,.783),head,34.)
		await q.shot("face_%02d_"%index+rec.id)
		if index in [0,5,6,7,8,11,13,15]:
			actor.rotation.y=-.39
			look(target+Vector3(0.,.206,3.24),target,36.8)
			await q.shot("back_%02d_"%index+rec.id)
			actor.rotation.y=1.78
			look(head+Vector3(.0,.052,.781),pivot+Vector3.UP*(1.607*actor.scale.y),33.1)
			await q.shot("profile_%02d_"%index+rec.id)
		index+=1
	actor.queue_free()
	m.world.lakes.quality(true)

func motion():
	var store=preload("res://scripts/wardrobe_store.gd").new()
	store.setup(false)
	var actor=store.create(store.presets[1])
	m.add_child(actor)
	var stage:=Vector3(9.,m.world.terrain_y(9.,94.),94.)
	var loc=preload("res://scripts/locomotion.gd").new()
	loc.setup(actor,m.world)
	m.world.set_climate(1,false)
	for pair in [["walk",0,1.69],["run",2,5.1],["skirt",8,4.93],["bag",13,2.18],
				["dance",11,.0],["wave",9,.0],["jump",6,2.5],["swim",15,1.95]]:
		store.apply(actor,store.presets[pair[1]])
		loc.reset()
		loc.next_blink=1.77
		loc.play_dance=pair[0]=="dance"
		if pair[0]=="wave":loc.greeting=2.1
		var submerged:bool=pair[0]=="swim"
		var origin:Vector3=stage
		if submerged:
			origin=Vector3(67.875,m.world.lakes.wet_floor(67.875,136.125),136.125)
		if pair[0]=="jump":origin.y+=.676
		for j in 17:
			loc.update(.032,origin,PI,pair[2],.68 if pair[0]=="jump" else 0.,1.24 if submerged else 0.)
		for j in 4:
			var view:float=PI+[.5,1.55,.032,3.5][j]
			loc.t=.39+j*.246
			loc.phase=.022+j*.131
			loc.pose(origin,view,.0,true)
			var target:=origin+Vector3.UP*(1.36 if submerged else .916)
			var eye:=target+Vector3(.0,.77 if submerged else .317,3.682)
			look(eye,target,33.6)
			await q.shot("pose_"+str(pair[0])+"_"+str(j))
	actor.queue_free()

func cards():
	var lens=preload("res://scripts/dressing_stage.gd").new()
	m.add_child(lens)
	lens.setup(m.closet,true)
	lens.activate(true)
	for item in m.closet.presets:
		lens.angle=PI+.226
		lens.outfit(item)
		for j in 4:await m.get_tree().process_frame
		await RenderingServer.frame_post_draw
		var card:Image=lens.get_texture().get_image()
		q.check(card.get_pixel(5,5).a<.1 and card.get_pixel(132,78).a>.6,"unusable card "+item.id)
		q.check(card.save_png(OS.get_environment("CAMPUS_QA")+"/"+item.id+".png")==OK,"portrait write")
	lens.activate(false)
	lens.queue_free()

func clothing():
	var user=preload("res://scripts/verify_avatar.gd").new()
	user.setup(q,m)
	var s=m.wardrobe
	m._place(-310.4,-294.,.046,-.064)
	m.hud.visible=true
	m.hud.notify("")
	user.key(KEY_C)
	await q.shot("wardrobe")
	user.click(s._card(8).get_center())
	await q.shot("wardrobe_club")
	user.key(KEY_TAB)
	user.key(KEY_Z)
	await q.shot("wardrobe_face")
	user.key(KEY_Z)
	user.key(KEY_TAB)
	user.key(KEY_SPACE)
	await q.shot("wardrobe_coat")
	user.key(KEY_TAB)
	user.click(s._arrow(2,1).get_center())
	s._lens.angle=-1.117
	await q.shot("wardrobe_bag")
	user.key(KEY_TAB)
	user.click(s._swatch(2,3))
	s._lens.angle=PI+.193
	await q.shot("wardrobe_color")
	user.click(s.APPLY.get_center())
	m.hud.notify("")
	user.step(96)
	await q.shot("dressed_on_walk")
	m.hud.visible=false
	user.step(52,Vector3.FORWARD,true)
	await q.shot("third_run")
	user.key(KEY_SPACE)
	user.step(17)
	await q.shot("third_jump")
	m._place(68.895,117.465,3.087,-.228)
	for j in 500:
		user.step(1,Vector3.FORWARD,true)
		if m.immersion>.531:break
	await q.shot("third_wade")
	for j in 200:
		user.step(1,Vector3.FORWARD,true)
		if m.avatar.locomotion.swim>.99:break
	user.step(29,Vector3.FORWARD,true)
	await q.shot("third_swim")
	q.check(m.swimming and m.avatar.locomotion.movement=="swim","not a swim capture")
	m._place(9.,41.16,0.,-.117)
	user.step(330,Vector3.FORWARD,true)
	m.yaw=PI
	await q.shot("third_wall")
	user.step(76)
	for j in 63:m._view()
	await q.shot("third_wall_return")
	user.key(KEY_V)

func company():
	var user=preload("res://scripts/verify_avatar.gd").new()
	user.setup(q,m)
	var c=m.students
	c.set_enabled(true)
	m.world.set_climate(1,false)
	m._place(-310.4,-294.,.046,-.118)
	m.hud.notify("")
	await q.shot("walk_morning")
	m._place(-306.88,-299.34,.014,-.222)
	m.hud.visible=true
	m.hud.notify("")
	for j in 7:await m.get_tree().process_frame
	m.nearby()
	await q.shot("meet_prompt")
	user.key(KEY_F)
	m.inspect()
	q.check(c.picked=="tian_an","contact in moving scene "+str(c.picked))
	for j in 42:await m.get_tree().process_frame
	await q.shot("meet_greeting")
	user.key(KEY_G)
	m.inspect()
	await q.shot("borrow_outfit")
	user.key(KEY_ESCAPE)
	user.key(KEY_I)
	m.hud.visible=false
	await q.shot("hidden_students")
	user.key(KEY_I)
	m._place(-286.55,-584.14,-1.407,-.145)
	await q.shot("dance_plaza")
	m._place(-284.55,-584.97,-1.356,-.203)
	await q.shot("dance_near")
	for j in 22:await m.get_tree().process_frame
	await q.shot("dance_later")
	m._place(-288.2,-583.75,-1.495,-.151)
	user.key(KEY_X)
	for j in 48:user.step(1,Vector3.ZERO)
	await q.shot("dance_third")
	user.key(KEY_V)
	m._place(5.11,111.01,.126,-.135)
	await q.shot("lake_walker")
	m._place(68.895,117.465,3.087,-.196)
	await q.shot("swim_entry")
	var runner=c.people["an_yan"]
	var facing:=Vector3.FORWARD.rotated(Vector3.UP,runner.rotation)
	look(runner.position+6.17*facing+Vector3.UP*1.34+facing.cross(Vector3.UP)*1.468,runner.position+Vector3.UP*.83,33.)
	await q.shot("runner")
	m.cam.fov=68.
	m._place(140.5,-519.45,-1.008,.178)
	await q.shot("ridge_walker")
	m._place(-310.54,-299.46,-.53,-.083)
	m.world.set_climate(3,false)
	await q.shot("walk_winter")
	m.world.set_climate(2,true)
	m.world.nearby_lamps(m.walker.position)
	await q.shot("walk_night")
	m.world.set_climate(1,false)
	for k in [1,2,3]:
		m.change_event(k)
		await q.shot("participants_"+str(k))
		if k==2:
			m._place(-303.46,-329.25,.015,-.077)
			await q.shot("inside_market")
	m.change_event(0)
	m._place(-310.35,-300.,-1.243,-.163)
	var visitor=c.people["tian_an"]
	c.frozen=true
	for j in 3:
		visitor.display(c,j)
		await q.shot("distance_"+str(j))
	c.frozen=false

func guide():
	m.hud.visible=true
	m.hud.notify("")
	m.hud.toggle_map()
	await q.shot("controls")
	m.hud.toggle_map()
	m.guide.toggle()
	var key:=InputEventKey.new()
	key.pressed=true
	key.keycode=KEY_6
	m.guide._input(key)
	q.check(m.guide._current==5 and m.guide._count()==20,"missing new guide group")
	await q.shot("visits")
	key.keycode=KEY_7
	m.guide._input(key)
	q.check(m.guide._current==6 and m.guide._count()==20,"missing imagery group")
	await q.shot("cameras")
	m.guide.toggle()
	var taken:=0
	for i in m.world.data.tour.size():
		var rec:Dictionary=m.world.data.tour[i]
		if int(rec.group) not in [5,6] and rec.id not in ["lib_flights","main_name","fly_library"]:continue
		m.visit(i)
		m.hud.visible=false
		await q.shot("visit_"+rec.id)
		taken+=1
	q.check(taken==43,"incomplete photo visits "+str(taken))

func venues():
	m.world.set_climate(1,false)
	m.hud.visible=false
	m.students.set_enabled(true)
	for key in [2,1,3]:
		m.change_event(key)
		for k in 24:await m.get_tree().process_frame
		await q.shot("e%d"%key)
		var views:Array
		match key:
			1:views=[["show_frame",5.45,99.38,PI,-.226,15.67,41.5],
				["show_row",5.3,108.88,PI,.012,0.,54.],
				["show_scene",5.3,113.45,PI,.038,0.,56.],
				["show_on_stage",5.32,121.7,0.,-.073,0.,61.],
				["show_seats",7.43,109.12,-2.462,-.394,0.,54.],
				["show_night",5.34,104.386,PI,.024,0.,52.]]
			2:views=[["street_frame",-303.355,-306.78,.042,-.104,15.71,53.],
				["street_2",-303.46,-309.61,.0,-.074,0.,50.],
				["street_in",-303.21,-325.54,-.018,-.067,0.,57.],
				["street_far",-319.8,-308.,-.512,-.178,23.92,64.],
				["counter",-303.33,-332.36,1.073,-.096,0.,54.]]
			3:views=[["sport_frame",-302.45,213.8,-.136,-.128,10.81,42.],
				["sport_seats",-297.18,150.3,1.509,.167,0.,51.],
				["sport_upper",-280.,182.,1.23,.043,14.75,54.],
				["sport_side",-303.22,126.,1.934,.281,0.,44.],
				["sport_track",-300.,206.,-.146,-.092,0.,58.],
				["sport_people",-309.47,166.83,1.707,.198,8.628,51.]]
		for v in views:
			if v[0]=="show_night":m.world.set_climate(1,true)
			if v[0]=="sport_frame":
				var overhead:=Vector3(-301.8,11.,211.)
				# Step the same simulation to a view shortly before the line.
				for j in 219:m.students.tick(overhead,overhead+Vector3.UP*6.,.05)
			m.cam.fov=v[6]
			m._place(v[1],v[2],v[3],v[4])
			if v[5]>0:
				m.flying=true
				m.walker.position.y=v[5]
			await q.shot(v[0])
			if v[0] in ["sport_upper","street_frame","show_frame"]:
				m.world.set_trial(false)
				await q.shot(v[0]+"_light")
				m.world.set_trial(true)
		m.world.set_climate(1,false)
		m.cam.fov=68.
	m.change_event(0)

func quality():
	var user=preload("res://scripts/verify_avatar.gd").new()
	user.setup(q,m)
	m.hud.visible=true
	m._place(-310.41,-293.8,.041,-.12)
	m.hud.notify("")
	user.key(KEY_F3)
	for j in 62:await m.get_tree().process_frame
	await q.shot("meter")
	user.key(KEY_L)
	q.check(m.get_viewport().scaling_3d_scale<.86 and not m.world.trial_on,"low viewport")
	for j in 62:await m.get_tree().process_frame
	m.hud.notify("")
	await q.shot("meter_low")
	q.check(m.meter.visible and m.meter.mean_fps>1. and m.meter.p95>1.,"live frame meter")
	user.key(KEY_F3)
	user.key(KEY_L)
	q.check(m.get_viewport().scaling_3d_scale==1. and m.world.trial_on,"restored viewport")
	m.hud.visible=false
	m.students.set_enabled(false)
	for r in [["dining",-315.06,-382.41,-1.58255,.215],["ridge",150.9454,-445.2885,-.47868,.465924],["west",-410.,-507.73,-2.734,-.054],["lake",8.72,152.1,-1.43,-.127],["tree",-310.71,-292,.162,.05]]:
		m._place(r[1],r[2],r[3],r[4])
		for k in [true,false]:
			m.world.set_trial(k)
			for j in 12:await m.get_tree().process_frame
			await q.shot(r[0]+("_high" if k else "_light"))
	m.world.set_trial(true)
	m.students.set_enabled(true)

func run(test,main,section:String):
	m=main;q=test
	m.hud.visible=false
	var fov:float=m.cam.fov
	if section=="birds":await birds()
	elif section=="cats":await cats()
	elif section=="students":await students()
	elif section=="motion":await motion()
	elif section=="cards":await cards()
	elif section=="clothing":await clothing()
	elif section=="company":await company()
	elif section=="guide":await guide()
	elif section=="seasons":await preload("res://scripts/verify_seasons.gd").new().run(q,m)
	elif section=="field":await preload("res://scripts/verify_field.gd").new().images(q,m)
	elif section=="evidence":await preload("res://scripts/verify_evidence.gd").new().check(q,m,true)
	elif section=="venues":await venues()
	elif section=="quality":await quality()
	else:q.check(false,"unknown portrait set "+section)
	m.cam.fov=fov
	m.hud.visible=true
	m.travel(0)
