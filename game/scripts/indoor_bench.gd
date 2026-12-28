extends RefCounted
## Movement, turning and transition timings on the current Metal viewport.
## Times include engine pacing. No UI screenshots are captured in timed loops.
const VIEWS:={"m":"M204.rear","g":"G202.rear","n":"N335.rear","lib":"atrium","food":"seats",
	"d6w":"study.study","d12":"beds.La1","d14a":"gym"}
var m
var test
var manager
const STUDIES:={"m":"m104","g":"g202","n":"n335","b":"b301","a":"row","h":"hall","d13a":"sample0","d14a":"sample013"}
var report:=[]
var path:=""
var samples:=108

func stats()->Dictionary:
	return {"static_mib":snappedf(Performance.get_monitor(Performance.MEMORY_STATIC)/1048576.,.1),
		"video_mib":snappedf(Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED)/1048576.,.1),
		"draws":int(Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)),
		"triangles":int(Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME)),
		"nodes":int(Performance.get_monitor(Performance.OBJECT_NODE_COUNT))}

func sample(label:String,walk:bool=false):
	var tree=m.get_tree()
	var yaw:float=m.yaw
	for j in 18:await tree.process_frame
	var us:=Time.get_ticks_usec()
	var deltas:=[]
	for i in samples:
		m.yaw=yaw+sin(float(i)*TAU/samples)*(.13 if walk else .768)
		if walk:
			m._step(Vector3.FORWARD if i<samples*.5 else Vector3.BACK,false,1./60.)
		else:m._step(Vector3.ZERO,false,1./60.)
		await tree.process_frame
		var now:=Time.get_ticks_usec()
		deltas.append(now-us)
		us=now
	m.yaw=yaw
	var result:=stats()
	var total:int=deltas.reduce(func(a,b):return a+b,0)
	result.fps=snappedf(samples*1.e6/total,.01)
	result.high=m.world.trial_on
	result.viewport=[m.get_window().size.x,m.get_window().size.y]
	result.scale=m.get_viewport().scaling_3d_scale
	result.id=label
	result.us=deltas
	var sorted:=deltas.duplicate()
	sorted.sort()
	result.p95=snappedf(sorted[floori((samples-1)*.95)]*.001,.01)
	result.worst=snappedf(sorted[-1]*.001,.01)
	print("TIMING ",label," high=",result.high," fps ",result.fps," p95 ",result.p95," worst ",result.worst," draws ",result.draws," triangles ",result.triangles," cpu ",result.static_mib," vram ",result.video_mib)
	report.append(result)
	var file:=FileAccess.open(path,FileAccess.WRITE)
	file.store_string(JSON.stringify(report))
	file.close()

func run(q,main):
	test=q
	m=main
	manager=m.indoor
	var tree=m.get_tree()
	var args:=OS.get_cmdline_user_args()
	var selected:Dictionary=VIEWS.duplicate()
	for k in selected:
		if manager.layouts[manager.entries[k].layout].has("chunk") and k in STUDIES:selected[k]=STUDIES[k]
	for arg in args:
		if arg.begins_with("--indoors="):
			selected.clear()
			for k in arg.trim_prefix("--indoors=").split(","):
				if not manager.entries.has(k):
					test.check(false,"unknown benchmark entrance "+k)
					continue
				var adapted:bool=manager.layouts[manager.entries[k].layout].has("chunk")
				selected[k]=STUDIES.get(k,"") if adapted else VIEWS.get(k,"")
		if arg.begins_with("--samples="):samples=clampi(int(arg.trim_prefix("--samples=")),24,1200)
	path=OS.get_environment("CAMPUS_QA")+"/interior-timing.json"
	test.check(DisplayServer.get_name()!="headless" and Engine.max_fps==60,"requires a rendered 60 Hz viewport")
	m.hud.visible=true
	for j in 16:await tree.process_frame
	await RenderingServer.frame_post_draw
	print("Drawable size ",m.get_viewport().get_texture().get_image().get_size()," baseline ",stats())
	for quality in [true,false]:
		m.world.set_trial(quality)
		for k in selected:
			m.visit(manager.markers[k])
			m._view()
			if "--immediate" not in args:
				for j in 8:await tree.process_frame
				if k=="m":await sample("m-front")
			m.nearby()
			var before:=Time.get_ticks_usec()
			m.focus.request(m,KEY_F)
			m.inspect()
			var load_us:=Time.get_ticks_usec()-before
			var stamp:=before
			var transition:=[]
			var began:=Time.get_ticks_usec() if manager.active!=null else 0
			for j in 300:
				if j>=30 and manager.pending.is_empty():break
				m._step(Vector3.ZERO,false,1./60.)
				await tree.process_frame
				var now:=Time.get_ticks_usec()
				if began==0 and manager.active!=null:began=now
				transition.append(now-stamp)
				stamp=now
			if manager.active==null:
				test.check(false,"bench activation "+str(k))
				continue
			print("LOAD ",k," high=",quality," F ms ",snappedf(load_us*.001,.1)," start ",snappedf((began-before)*.001,.1)," longest frame ",snappedf(transition.max()*.001,.1))
			report.append({"id":"open-"+k,"high":quality,"load_us":load_us,"transition":transition,"delay_us":began-before})
			if k=="m" and "--immediate" not in args:
				await sample("m-through",true)
				m.yaw=manager.active.facing.basis.get_euler().y
			for j in 160:
				if manager.inside and manager.local.z< -1.783:break
				m._step(Vector3.FORWARD,false,1./60.)
			test.check(manager.inside,"benchmark crossed the portal "+str(k))
			if not manager.inside:continue
			var found:=false
			for v in manager.plan.views:
				if selected[k]!="" and v[0]!=selected[k]:continue
				var a:Vector3=manager.active.facing*manager.MODEL.pos(v[1])
				var delta:Vector3=manager.active.facing*manager.MODEL.pos(v[2])-a
				m.walker.position=a-Vector3.UP*1.68
				m.yaw=atan2(-delta.x,-delta.z)
				m.pitch=asin(delta.normalized().y)
				m.cam.fov=v[3]
				manager.tick(0.)
				m._view()
				found=true
				await sample(k+"-"+v[0])
				break
			test.check(found,"missing timed view "+str(k))
			m.cam.fov=68.
			m.travel(0)
			for j in 6:await tree.process_frame
		print("AFTER ",quality," ",stats())
	m.world.set_trial(true)
	print("Longest indoor preparation batch (ms) ",manager.slowest_slice*.001)
