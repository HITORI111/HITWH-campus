extends Node
var problems: Array[String]=[]
func check(ok:bool,note:String):
	if not ok:
		problems.append(note)
		push_error(note)

func shot(key:String):
	var m=get_parent()
	m._view()
	m.grass.warm_up(m.cam.position)
	for i in range(5):await get_tree().process_frame
	await RenderingServer.frame_post_draw
	var img:=get_viewport().get_texture().get_image()
	var path:=OS.get_environment("CAMPUS_QA")+"/"+key+".png"
	if "--jpeg" in OS.get_cmdline_user_args():
		path=path.get_basename()+".jpg"
		check(img.save_jpg(path,.945)==OK,path)
	else:check(img.save_png(path)==OK,path)
	print("wrote ",key)

func run(main):
	for i in range(6):await get_tree().physics_frame
	print("WORLD LOADED ",main.world.registry.size())
	var inputs:=OS.get_cmdline_user_args()
	if "--campus-audit" in inputs:
		# Compare the same roads at both detail settings in one process.
		# Restore the original quality for the standard campus regression.
		var full:bool=main.world.trial_on
		for high in [true,false]:
			main.world.set_trial(high)
			await get_tree().physics_frame
			preload("res://scripts/verify_roads.gd").new().run(self,main,
					"roads.csv" if high else "roads-light.csv")
		main.world.set_trial(full)
		await get_tree().physics_frame
		await physics(main)
	elif "--road-audit" in inputs:
		preload("res://scripts/verify_roads.gd").new().run(self,main)
	elif "--eggs" in inputs:
		preload("res://scripts/verify_eggs.gd").new().run(self,main)
	elif "--puzzles" in inputs:
		await preload("res://scripts/verify_puzzles.gd").new().run(self,main)
	elif "--indoor-bench" in inputs:
		await preload("res://scripts/indoor_bench.gd").new().run(self,main)
	elif "--indoor" in inputs:
		await preload("res://scripts/verify_indoor.gd").new().run(self,main)
	elif "--overhead" in inputs:
		await preload("res://scripts/overhead.gd").new().run(self,main)
	elif "--cover" in inputs:
		await preload("res://scripts/verify_cover.gd").new().run(self,main)
	elif "--diag" in inputs:
		await preload("res://scripts/profiler.gd").new().run(self,main)
	elif "--circuit" in inputs:
		await preload("res://scripts/circuit.gd").new().run(self,main)
	elif "--walk-audit" in inputs:
		preload("res://scripts/verify_residents.gd").new().run(self,main,true)
	elif "--portraits" in inputs:
		await load("res://scripts/portraits.gd").new().run(self,main,inputs[inputs.find("--portraits")+1])
	elif "--scout" in inputs:
		await load("res://scripts/scout.gd").new().run(self,main,inputs[inputs.find("--scout")+1])
	elif "--bench" in inputs:
		await load("res://scripts/trial.gd").new().bench(self,main)
	elif "--trial" in OS.get_cmdline_user_args():
		await load("res://scripts/trial.gd").new().shoot(self,main)
	elif "--photos" in OS.get_cmdline_user_args():
		await photos(main)
	else:
		await physics(main)
	# Drain the readback and weather/material changes before Metal teardown.
	if DisplayServer.get_name()!="headless":
		for j in 5:await get_tree().process_frame
	print("FAILURES: ",problems.size())
	get_tree().quit(0 if problems.is_empty() else 1)

func photos(main):
	main.hud.notify("")
	main.hud.visible=false
	for j in main.world.data.tour.size():
		var site:Dictionary=main.world.data.tour[j]
		if site.id not in ["promenade","seven_stairs","six_court","six_tunnel","steps","lake_walk","car","fly_training","fly_steps","fly_muhly","sun","plaza","muhly","dorm174336462_0","dorm636443696_0"]:continue
		main.visit(j)
		await shot("view_"+site.id)
	for r in [["causeway",3,179,0,.038],["causeway_reverse",3,132,PI,-.137],["six_dawn",-202,-344,2.541,.042],["hill_steps",-77.6,-354.8,-1.394,.192],["globe",-294,-592,-1.26,.212],["lamp_avenue",-320,-290,.432,.397],["entry_road",-322,-312,.187,-.314],["tree_pool",-311,-290,.42,-.448],["walk_grass",-128.05,194,.06,-.396],["interlock",-227.25,-289.4,-.31,-.463],["crossing",-326.52,-180.62,2.02458,-.19],["stepclose",-9.7,65.5,.136,-.18],["pavers",-126.5,201,0,-.43],["curve",-79,-337,0,-.48],["walk_xuezi",-323,-188,-.24,-.188],["six_in",-202.08,-322.22,2.84838,.004],["six_bikes",-214.1,-342.6,-2.24,-.124],["seven_top",-321.38,-183.12,2.02458,-.163],["seven_up",-343.53,-172.32,-1.117,.181],["stairs_up",3,66,0,-.11],["stairs_down",-6,49.9,PI,-.25],["lamp_post",-322.4,-321,.35,.17],["lamp_garden",-283.1,-593,-.73,.18]]:
		main._place(r[1],r[2],r[3],r[4])
		await shot(r[0])
	main.flying=true
	for r in [["causeway_air",3,13,202,0,-.16],["north_stairs",3,14,93,0,-.13],["vista",3,37,175,0,-.237],["top_bay",1,27,92,0,-.41],["light",-321,14,-182,.51,.255],["light_west",-320,13.8,-195,2.68,.292],["light_arm",-319.8,14.1,-188.5,1.51,.55],["step_aerial",-68.9,28,-336.2,-.59,-.54],["wowo_light",-307,25,-586,-1.4,.137],["upper_court",-7,30,31,3.02,-.478],["park_low",-78,33,-321,-.751,-.245],["testcar",-10,35,-459,-.43,-.32],["road_front",-192,26,-355,2.846,-.236],["training_edge",-39,40,-441,-.28,-.38],["air_six",-246,68,-269,-.568,-.681],["air_seven",-281,45,-168,1.72,-.407],["air_steps",28,42,30,3.58,-.56],["road_grade",-311,24,-136,.42,-.54]]:
		main.walker.position=Vector3(r[1],r[2],r[3])
		main.yaw=r[4]
		main.pitch=r[5]
		await shot(r[0])
	main.world.set_climate(1,true)
	for r in [["night_drive",-321,-300,.238,-.031],["night_steps",3,83,0,.105],["night_court",-210,-300,-.302,.08]]:
		main._place(r[1],r[2],r[3],r[4])
		main.world.nearby_lamps(main.walker.position)
		await shot(r[0])
	main.world.set_climate(3,false)
	main._place(-6,49.9,PI,-.25)
	await shot("stairs_winter")
	main.world.set_climate(1,false)
	main.hud.visible=true
	main.travel(0)
	main.hud.notify("")
	if "--v4-only" in OS.get_cmdline_user_args():return
	await shot("start")
	main.story.handle_key(KEY_J)
	await shot("story")
	main.story.handle_key(KEY_J)
	main.hud.toggle_map()
	await shot("map")
	main.hud.evidence=true
	main.hud.queue_redraw()
	await shot("evidence")
	main.hud.evidence=false
	main.hud.toggle_map()
	main.guide.toggle()
	for j in main.guide.TITLES.size():
		main.guide.select_group(j)
		await shot("guide"+str(j))
	main.guide.toggle()
	for j in main.world.data.tour.size():
		main.visit(j)
		main.hud.notify("")
		await shot(main.world.data.tour[j].id)
	main.flying=true
	main.hud.visible=false
	for r in [["over_park",-138,104,-271,-1.18,-.669],["canopy",1,93,283,0,-.437],["greenery",-141,99,-310,-1.53,-.80],["hill",-260,211,-640,-1.38,-1.03],["summer_view",33,126,367,.114,-.39],["waterfront",62,17,177,.28,-.49],["flower_meadow",-38,36,-399,-.21,-.31],["north_air",-294,57,-656,-.13,-.88],["n_air",-280,60,-592,1.57,-.48],["library_air",-335,70,-714,-1.57,-.565],["muhly_air",-25,33.5,-309,.09,-.15],["museum_air",-47,53,-95,-.76,-.63],["food_air",-320,43,-378,-1.45,-.49],["cafe_air",-304,42,-609,-1.9,-.32]]:
		main.walker.position=Vector3(r[1],r[2],r[3])
		main.yaw=r[4]
		main.pitch=r[5]
		await shot(r[0])

	for site in main.world.data.map.service_views:
		main._place(site[1],site[2],site[3],site[4])
		await shot("food" if site[0]=="学子餐厅" else ("cainiao" if site[0]=="菜鸟驿站" else "parcel"))
		if site[0]=="学子餐厅":
			main.yaw+=PI
			main.pitch=.16
			await shot("dorm9")
	main.flying=true
	main.walker.position=Vector3(-175,43,-320)
	main.yaw=.18
	main.pitch=-.58
	await shot("services")
	main._place(21,202,.5,-.44)
	await shot("turf")
	main._place(66,407,0,0)
	main.yaw=PI
	await shot("rim")
	main._place(-283,108,1.116,.045)
	await shot("stadium-gate")
	main.flying=true
	main.walker.position=Vector3(-261,180,161)
	main.pitch=-1.555
	main.yaw=PI/2
	await shot("track")
	main.walker.position=Vector3(-230,89,-518)
	main.pitch=-.87
	main.yaw=.13
	await shot("roofs")
	main.hud.visible=true
	main._place(-126,181,PI/2,.015)
	main.hud.notify("")
	await shot("court")
	main._place(-318,-328,0,0)
	main.flying=true
	main.walker.position.y+=3.4
	main.pitch=-.102
	await shot("avenue")
	for i in range(1,9):
		main.travel(i)
		main.hud.notify("")
		await shot("spot"+str(i))
	main.world.set_climate(3,false)
	main.flying=true
	main.walker.position=Vector3(51,110,280)
	main.yaw=.23
	main.pitch=-.38
	await shot("snow")
	main.world.set_climate(0,false)
	main.walker.position=Vector3(4,62,254)
	main.yaw=0
	main.pitch=-.29
	await shot("air")
	main.world.set_climate(1,false)
	for i in range(1,4):
		main.change_event(i)
		main.hud.notify("")
		await shot("event"+str(i))
	main.change_event(2)
	main.hud.notify("")
	main.flying=true
	main.walker.position=Vector3(-314,30,-295)
	main.yaw=-.06
	main.pitch=-.59
	await shot("street")
	main.change_event(0)
	main.world.set_climate(2,true)
	main.travel(0)
	main.hud.notify("")
	await shot("night")
	main.world.set_climate(1,false)
	for index in [0,6,-1,-2]:
		if index>=0:main.travel(index)
		if index==-1:
			main.flying=true
			main.walker.position=Vector3(33,126,367)
			main.yaw=0
			main.pitch=-.39
		if index==-2:main._place(-22,-314,.12,-.15)
		main._view()
		main.grass.warm_up(main.cam.position)
		for i in range(12):await get_tree().process_frame
		var before=Time.get_ticks_msec()
		for i in range(90):
			main.yaw=sin(i*.035)*.56
			await get_tree().process_frame
		print("render test ",index," ",90000./(Time.get_ticks_msec()-before)," fps average")

func step_frames(main,frames):
	for i in range(frames):
		await get_tree().physics_frame
		main._step(Vector3.FORWARD,true,1.0/60)

func physics(m):
	var w=m.world
	preload("res://scripts/verify_floor.gd").new().run(self,m)
	preload("res://scripts/verify_envelopes.gd").new().run(self,m)
	preload("res://scripts/verify_field.gd").new().inspect(self,m)
	preload("res://scripts/verify_locations.gd").new().run(self,m)
	preload("res://scripts/verify_vestibule.gd").new().run(self,m)
	await preload("res://scripts/verify_evidence.gd").new().check(self,m,false)
	preload("res://scripts/verify_trial.gd").new().run(self,m)
	preload("res://scripts/verify_research.gd").new().run(self,m)
	preload("res://scripts/verify_fences.gd").new().run(self,m)
	preload("res://scripts/verify_ridge.gd").new().run(self,m)
	preload("res://scripts/verify_hall.gd").new().run(self,m)
	preload("res://scripts/verify_link.gd").new().run(self,m)
	preload("res://scripts/verify_roads.gd").new().crossings(self,m)
	preload("res://scripts/verify_residential.gd").new().run(self,m)
	preload("res://scripts/verify_junction.gd").new().run(self,m)
	preload("res://scripts/verify_aprons.gd").new().run(self,m)
	preload("res://scripts/verify_east_apron.gd").new().run(self,m)
	preload("res://scripts/verify_quarter.gd").new().run(self,m)
	preload("res://scripts/verify_terrace.gd").new().run(self,m)
	preload("res://scripts/verify_terrace_rows.gd").new().run(self,m)
	preload("res://scripts/verify_parked.gd").new().run(self,m)
	preload("res://scripts/verify_stage.gd").new().run(self,m)
	preload("res://scripts/verify_water.gd").new().run(self,m)
	preload("res://scripts/verify_wildlife.gd").new().run(self,m)
	preload("res://scripts/verify_avatar.gd").new().run(self,m)
	var walkers=preload("res://scripts/verify_residents.gd").new()
	walkers.run(self,m)
	walkers.roster(self,m)
	# The greeting fixture above expects the original patrol station.
	preload("res://scripts/verify_eggs.gd").new().run(self,m)
	for i in range(9):
		m.travel(i)
		var origin:Vector3=m.walker.position
		await get_tree().physics_frame
		check(m._allowed(origin),"invalid ground at "+str(i+1))
		await step_frames(m,18)
		print("Spawn ",i+1," moved ",origin.distance_to(m.walker.position))
		check(m.walker.position.distance_to(origin)>3.0,"blocked spawn "+str(i+1))
	m.travel(1)
	await step_frames(m,300)
	check(m.walker.position.z<359,"south gate blocked")
	m._place(8.89,65.,0.,0.)
	await step_frames(m,76)
	check(m.walker.position.z>57.16 and m.walker.position.z<57.62,"missing flag platform")
	m._place(9.,41.16,0.,0.)
	await step_frames(m,133)
	print("H wall contact: ",m.walker.position)
	check(m.walker.position.z>=19 and m.walker.position.z<=32,"main entrance collision")
	for k in range(4):
		m.change_event(k)
		await get_tree().physics_frame
		for key in ["concert","market","sports"]:
			var active=key==w.EVENTS[k]
			check(w.registry[key].visible==active and (w.registry[key].get_node("Collider").collision_layer==1)==active,"event mismatch "+key)
		if k==2:
			await step_frames(m,270)
			print("market walk: ",m.walker.position)
			check(m.walker.position.z < -354,"aisle blocked")
			m._place(-319,-299,0,0)
			await step_frames(m,300)
			check(m.walker.position.z < -356,"driving lane obstructed")
		w.set_climate(k,k%2==1)
		check(w.season==k and w.dark==(k%2==1),"climate mismatch")
	m.change_event(0)
	m.travel(0)
	m.flying=true
	m._step(Vector3.UP,true,.4)
	check(m.walker.position.y>30,"flight")
	m._try_ground()
	check(not m.flying,"landing")
	check(w.water(-40,135) or w.water(48,151),"lake mask missing")
	var obj=w.registry["1401"]
	var original:Transform3D=obj.transform
	check(w.set_building_pose("1401",Vector2(30,-505),.52),"move")
	check(absf(obj.position.x-30)<.01,"transform")
	check(w.inside_building(Vector3(30,0,-505)), "footprint not moved")
	check(w.damage("1401",125) and not obj.visible and obj.get_node("Collider").collision_layer==0,"despawn")
	w.reset_building("1401")
	check(obj.transform==original and obj.visible and w.status["1401"]==100,"restore")

	check(w.inside_building(original.origin),"restored outline")
	m.travel(0)
	m.zones.tick(m.walker.position)
	check(m.zones.dispatch("plaza","inspect"),"missing plaza zone")
	check(not m.zones.dispatch("stage","attend"),"inactive stage")
	m.change_event(1)
	m.zones.tick(m.walker.position)
	check(m.zones.dispatch("stage","attend"),"active stage")
	m.change_event(0)
	m.zones.tick(m.walker.position)
	check(not m.zones.dispatch("stage","attend"),"stage remained active")
	m.travel(0)
	m.pitch=.213
	m.yaw=-.144
	m._view()
	await get_tree().physics_frame
	var detail=w.inspect_at(m.cam,90)
	check(detail.get("id","")=="main","inspect facade")
	var s=m.story
	s.handle_key(KEY_J)
	for action in [KEY_F,KEY_G]:
		m.travel(0)
		s.tick(m.walker.position,m.cam,false)
		check(s.handle_key(KEY_F),"pick up")
		m.travel(6)
		s.tick(m.walker.position,m.cam,false)
		check(s.handle_key(action),"branch")
		m.travel(7 if action==KEY_F else 3)
		s.tick(m.walker.position,m.cam,false)
		check(s.handle_key(KEY_F),"detail")
		m.travel(1)
		s.tick(m.walker.position,m.cam,false)
		check(s.handle_key(KEY_F) and s.is_complete(),"finish")
		print("Story end ",s.stage)
		s.handle_key(KEY_Y)
	s.handle_key(KEY_J)
	await preload("res://scripts/verify_puzzles.gd").new().run(self,m)
	await preload("res://scripts/verify_indoor.gd").new().run(self,m)
