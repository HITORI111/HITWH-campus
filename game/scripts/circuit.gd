extends RefCounted
## Fixed route with the shipped controller and materials, and no capture
## readbacks inside timed intervals. --bench --circuit [--short].
const SCENARIOS:=["avenue","hill","crowded_market","stage","track","wading","swans","aerial","snow_night"]
var q
var m
var w
var tree
var viewport
var rid:RID
var size:Vector2i
var output:=[]
var frames:=216
var warm:=38
var quick:=false

func prepare(id:String):
	w.set_event("")
	m.event_index=0
	m.flying=false
	m.avatar.third=id in ["hill","crowded_market","wading","avenue"]
	m.cam.fov=68.
	m.hud.visible=true
	m.hud.notify("")
	if w.season!=1 or w.dark:w.set_climate(1,false)
	match id:
		"avenue":m._place(-308.52,-289.821,.028,-.136)
		"hill":m._place(158.97,-511.43,.0227,-.082)
		"crowded_market":
			m.change_event(2)
			m._place(-303.79,-312.7,-.01945,-.117)
		"stage":
			m.change_event(1)
			m._place(5.32,107.85,PI,.019)
			w.set_climate(1,true)
		"track":
			m.change_event(3)
			m._place(-298.72,158.,1.577,.263)
		"wading":
			m._place(68.895,117.465,3.087,-.198)
			for i in 54:m._step(Vector3.FORWARD,true,1./60.)
		"swans":m._place(-402.,-512.8,-2.871,-.132)
		"aerial":
			m._place(58.,281.,.266,-.452)
			m.flying=true
			m.walker.position.y=114.
		"snow_night":
			w.set_climate(3,true)
			m._place(-318.25,-358.471,-.139,.071)
			w.nearby_lamps(m.walker.position)
	m.hud.notify("")
	m._view()
	w.update_view(m.cam.position)
	m.grass.warm_up(m.cam.position)
	for j in warm:await tree.process_frame

func steer(id:String,u:float):
	match id:
		"avenue","hill","crowded_market","wading":
			m._step(Vector3.FORWARD,true,1./60.)
			if id=="wading":m.pitch=-.236+.067*sin(u*4.01)
		"stage":
			m.walker.position.z=107.85+u*6.72
			m.yaw=PI+.189*sin(u*TAU)
		"track":
			m.walker.position.z=158.+u*17.8
			m.yaw=1.579-.647*cos(u*PI)
		"swans":
			m.yaw=-2.91-.453*sin(u*TAU)
			m.pitch=-.168+.079*sin(u*3.1)
		"aerial":
			m.walker.position=Vector3(58.-u*105.,114.+28.*sin(PI*u),281.-u*91.)
			m.yaw=.266-.423*u
		"snow_night":
			m.walker.position=Vector3(-318.25+.237*u,w.terrain_y(-318.25+.237*u,-358.471-30.*u),-358.471-30.*u)
			m.yaw=-.132-1.189*sin(u*PI)
	m._view()

func track(label:String,pass_no:int):
	await prepare(label)
	var counts:=0
	var primitives:=0
	var quality:bool=w.trial_on
	var start:Vector3=m.walker.position
	var mirror:int=w.lakes.updates
	var dt:=PackedInt64Array()
	var gpu:=PackedFloat32Array()
	var cpu:=PackedFloat32Array()
	var interactive:=0
	var visible_people:=0
	var was:=Time.get_ticks_usec()
	var first:=was
	for j in frames:
		steer(label,j/float(frames-1))
		await tree.process_frame
		var now:=Time.get_ticks_usec()
		dt.append(now-was)
		was=now
		gpu.append(RenderingServer.viewport_get_measured_render_time_gpu(rid))
		cpu.append(RenderingServer.viewport_get_measured_render_time_cpu(rid))
		counts+=int(Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME))
		primitives+=int(Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME))
		if m.get_window().has_focus():interactive+=1
		visible_people=maxi(visible_people,m.students.count_lod[0]+m.students.count_lod[1]+m.students.count_lod[2])
	var sum:=was-first
	var fps:=frames*1.e6/sum
	var sorted:=dt.duplicate()
	sorted.sort()
	var p95:float=sorted[ceili(frames*.95)-1]/1000.
	var here:Vector3=m.walker.position
	var moved:=here.distance_to(start)
	var record:={"scene":label,"pass":pass_no,"high":quality,"res":[size.x,size.y],"us":Array(dt),"gpu":Array(gpu),"cpu":Array(cpu),
		"scale":viewport.scaling_3d_scale,"fps":fps,"memory":Performance.get_monitor(Performance.MEMORY_STATIC),
		"video":Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED),"draws":counts/float(frames),"triangles":primitives/float(frames),
		"people":visible_people,"audience":w.audience.visible_count,"mirrors":int(w.lakes.updates-mirror),"travel":moved,
		"foreground":interactive,"frames":frames,"settle":warm,"cap":Engine.max_fps}
	output.append(record)
	print("CIRCUIT %02d %s %d   %.2f fps   p95 %.2f ms  %.3f M triangles  contacts %d  people %d gallery %d  move %.1f m"%
		  [pass_no,label,int(quality),fps,p95,record.triangles/1.e6,record.mirrors,record.people,record.audience,moved])
	q.check(Engine.max_fps==60 and dt.size()==frames and fps>0,"unexpected timing protocol")
	q.check(viewport.scaling_3d_scale==(1. if quality else w.LOW_SCALE),"quality scale mismatch")
	if label in ["avenue","hill","crowded_market"]:q.check(moved>frames*.078,"obstructed route "+label+" "+str(moved))
	if label=="hill" and not quick:q.check(here.y>start.y+2.75,"missed the upper landing")
	if label=="wading":q.check(m.swimming,"dry wading clip")
	if label in ["swans","wading"]:q.check((w.lakes.updates>mirror)==quality,"reflection mode mismatch "+label)
	if label=="track":q.check(record.audience>240,"no stand audience")
	if label=="stage":q.check(record.audience>45,"empty stage")
	var handle:=FileAccess.open(OS.get_environment("CAMPUS_QA")+"/circuit.json",FileAccess.WRITE)
	handle.store_string(JSON.stringify(output))
	handle.close()

func run(test,main):
	q=test
	m=main
	w=m.world
	tree=m.get_tree()
	viewport=m.get_viewport()
	rid=viewport.get_viewport_rid()
	RenderingServer.viewport_set_measure_render_time(rid,true)
	quick="--short" in OS.get_cmdline_user_args()
	if quick:
		frames=141
		warm=24
	for k in 20:await tree.process_frame
	await RenderingServer.frame_post_draw
	size=viewport.get_texture().get_image().get_size()
	print("CIRCUIT output ",size," max_fps ",Engine.max_fps," trial ",quick)
	var pass_no:=0
	for high in ([true,false] if quick else [false,true,true,false]):
		w.set_trial(high)
		pass_no+=1
		for label in SCENARIOS:await track(label,pass_no)
		await RenderingServer.frame_post_draw
		q.check(size==viewport.get_texture().get_image().get_size(),"circuit window changed size")
	RenderingServer.viewport_set_measure_render_time(rid,false)
	w.set_climate(1,false)
	w.set_event("")
	m.avatar.third=false
	m.travel(0)
