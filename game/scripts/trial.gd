extends RefCounted
# A reproducible on-device route, with no free-running camera or capture I/O
# in the timed region. Keep the normal display limit and window size.
const SHOTS := [
	["residential",-295,157,1.01,-.146,55.],
	["residential_track",-183,218,1.04,-.204,79.],
	["residential_garden",-366,115,1.1,.15,0.],
	["residential_side",-385,70,.67,-.14,47.],
	["residential_site",-324,55,2.305,-.335,34.],
	["n_bay",-324,-576,1.64,.08,28.],
	["n_street",-312,-587,1.656,.028,29.],
	["activity",-311,-575,-1.174,-.167,35.],
	["g_main",-167.0,83.,.003,-.132,21.],
	["m_main",-258.65,91.,.01,-.104,21.7],
	["m_arch",-254.1,52.,.324,.338,0.],
	["m_front",-259.,62.,0.,.195,0.],
	["g_front",-166.9,62.,0.,.203,0.],
	["m_g",-207.,75.,.18,-.485,46.],
	["gallery",-279,-84.91,-1.595,-.017,0.],
	["guard",-293,165,1.454,.372,7.86],
	["terrace",5.3,274.,.082,-.133,0.],
	["aftergate",2,307,0,-.32,21.],
	["stone_low",2.43,253.,0.,-.052,0.],
	["study",27,337,-1.69,-.34,41.],
	["study_terrace",65,321,-1.98,-.335,24.],
	["study_entry",79.15,337.,-1.731,.192,0.],
	["study_north",157,284,PI,.18,0.],
	["service_east",-204,-83.10,1.593,.026,0.],
	["court_m",-272,48.4,-1.022,.013,0.],
	["court_g",-182.5,50.8,-.863,.104,0.],
	["gate_junction",0,317,0,-.045,0.],
	["newstands",-353.5,38.9,-2.545,-.441,53.1],
	["grandstand",-259,161,PI*.5,.113,0.],
	["porch9",-322,-382.55,1.559,.172,0.],
	["side8",-352,-268,.47,.012,25.],
	["s7",-333,-94,.74,-.228,30.],
	["street",-319.4,-287,.012,-.146,2.4],
	["walk",-310.4,-294,.046,-.165,0.],
	["bark",-311.86,-307.4,.417,.164,0.],
	["crown",-321,-275,.039,.42,0.],
	["avenue8",-318, -255,.892,-.15,31.],
	["avenue9",-318,-335,1.065,-.13,32.],
	["nine",-313,-382.35,1.56,.12,20.],
	["canteen",-313,-382.38,-1.58255,.11,0.],
	["facade",-331.6,-284.4,2.27,.22,0.],
	["cross",-318.7,-378,.017,-.103,1.8],
	["east",-310,-222,-.846,.14,0.],
	["motto",2.433,257,0,.01,0.],
	["rock",6.64,249.7,.568,-.078,0.],
	["axis",2,331,0,-.283,27.],
	["boundary",4.6,281.4,.089,-.077,0.],
	["gate_inside",.2,366,0,-.23,15.],
	["gate_out",0,423,0,-.445,19.],
	["gate_plan",0,349,0,-1.565,124.],
	["institute",99.2,348,-1.56,.19,0.],
	["dome",58,326,-1.9,-.47,41.],
	["m",-258.65,54.,0.,.121,0.],
	["g",-167.,50.8,0.,.132,0.],
	["dafu",-305.,-85.51,-1.5948,.006,0.],
	["df_inside",-252,-84,-1.56,.04,0.],
	["mg_air",-201,89,.04,-.748,75.],
	["west",-262.,156.,1.57,.055,0.],
	["lane",-218,189,0,-.384,10.],
	["field",-261.,161.,1.57,-1.559,170.]]
func shoot(q,m):
	m.hud.visible=false
	for r in SHOTS:
		if "--trees" in OS.get_cmdline_user_args() and r[0]=="motto":break
		m._place(r[1],r[2],r[3],r[4])
		if r[5]>0:
			m.flying=true
			m.walker.position.y=r[5] if r[5]>5 else m.walker.position.y+r[5]
		await q.shot(r[0])
		if r[0] in ["street","walk","bark","side8","avenue9","porch9","n_bay","activity","canteen"]:
			m.world.set_trial(false)
			await q.shot("base_"+r[0])
			m.world.set_trial(true)
	var camera:Camera3D=m.cam
	var original:=camera.fov
	for r in [["m_elevation",-258.65,22.3,98.,.01,-.119,46.],["g_elevation",-166.98,21.,83.,.018,-.12,46.],
			  ["stadium_frame",-367.6,52.7,62.5,-2.251,-.385,47.8],
			  ["stone_front",2.43,7.03,260.7,0,-.035,43.],
			  ["road_frame",-319.6,16.95,-284.,.017,-.061,54.5],
			  ["guarded",-388.,14.,81.,.92,.159,52.]]:
		camera.fov=r[6]
		m.flying=true
		m.walker.position=Vector3(r[1],r[2],r[3])
		m.yaw=r[4]
		m.pitch=r[5]
		await q.shot(r[0])
	camera.fov=original
	m._place(2.433,257.,0.,-.015)
	m.world.set_climate(3,false)
	await q.shot("stone_snow")
	m.world.set_climate(1,false)
	m.guide.toggle()
	m.guide.select_group(4)
	await q.shot("guide5")
	m.guide.toggle()
	m.hud.visible=false
	m._place(-319.4,-287,.012,-.12)
	for index in [0,2,3,1]:
		m.world.set_climate(index,index==1)
		await q.shot("climate"+str(index))
	m.world.set_climate(1,false)

func _pose(m,k:int):
	var t:=float(k%180)/179.
	var path:=int(k/180)
	var x:float
	var z:float
	var h:=.0
	match path:
		0:
			x=-319.48+t*.82
			z=-269.-t*63.
			m.yaw=sin(t*6.28)*.27
			m.pitch=-.097
			h=1.19
		1:
			x=-310.17+t
			z=-281.-t*41.
			m.yaw=.16+.92*sin(t*3.14)
			m.pitch=.022+.089*sin(t*4.2)
		2:
			x=-318.8+t*2.05
			z=-348.-t*46.
			m.yaw=-1.5*cos(t*3.14)
			m.pitch=.12
			h=2.
		_:
			x=-315.5-t*33.
			z=-251.-t*16.
			m.yaw=1.268-.774*t
			m.pitch=-.137+.167*t
			h=16.4
	m.walker.position=Vector3(x,m.world.terrain_y(x,z)+h,z)
	m._view()

func bench(q,m):
	q.check(Engine.max_fps==60,"performance run has a background throttle")
	m.hud.visible=false
	var tree=m.get_tree()
	var report:=[]
	# Some macOS window sizes settle only after the first draw. Measure the
	# same back buffer as the screenshot test, with readback OUTSIDE timing.
	for j in 14:await tree.process_frame
	await RenderingServer.frame_post_draw
	var pixels:Image=m.get_viewport().get_texture().get_image()
	var viewport_size:Vector2i=pixels.get_size()
	print("window ",m.get_window().size," output ",viewport_size," scale_3d ",m.get_viewport().scaling_3d_scale)
	print("MEM static_MiB=",Performance.get_monitor(Performance.MEMORY_STATIC)/1048576., " video_MiB=",Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED)/1048576., " total_nodes=",Performance.get_monitor(Performance.OBJECT_NODE_COUNT), " drawn=",Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME))
	q.check(viewport_size.x>800,"unexpected render size")
	q.check(pixels.save_png(OS.get_environment("CAMPUS_QA")+"/resolution.png")==OK,"resolution proof")
	pixels=null
	for j in 8:await tree.process_frame
	if "--probe" in OS.get_cmdline_user_args():return
	var passes:=[0,1,1,0] if m.world.has_method("set_trial") else [0]
	for v in passes:
		if m.world.has_method("set_trial"):m.world.set_trial(v==1)
		var frames:=[]
		for clip in 4:
			var k:int=clip*180
			_pose(m,k)
			m.grass.warm_up(m.cam.position)
			for j in 28:await tree.process_frame
			var last:=Time.get_ticks_usec()
			for j in 180:
				_pose(m,k+j)
				await tree.process_frame
				var now:=Time.get_ticks_usec()
				frames.append(now-last)
				last=now
		await RenderingServer.frame_post_draw
		var check_size:Vector2i=m.get_viewport().get_texture().get_image().get_size()
		q.check(viewport_size==check_size,"window size changed during measurement")
		var elapsed:int=frames.reduce(func(a,b):return a+b,0)
		report.append({"high":v,"us":frames,"fps":frames.size()*1.e6/elapsed,
			"memory":Performance.get_monitor(Performance.MEMORY_STATIC),"draws":Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME),
			"res":[viewport_size.x,viewport_size.y],"clips":["road","pavement","canteen","windows"]})
		print("BENCH quality=",v," fps=",report[-1].fps)
		var f:=FileAccess.open(OS.get_environment("CAMPUS_QA")+"/timing.json",FileAccess.WRITE)
		f.store_string(JSON.stringify(report))
		f.close()
		for j in 8:await tree.process_frame
