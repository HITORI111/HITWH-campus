extends RefCounted
## Attribution only. No timing from these diagnostic configurations is
## treated as a player-visible quality preset benchmark.
func run(q,m):
	var tree=m.get_tree()
	var root=m.get_viewport()
	var rid=root.get_viewport_rid()
	var raw:=OS.get_cmdline_user_args()
	RenderingServer.viewport_set_measure_render_time(rid,true)
	m._place(-310.41,-293.8,.041,-.12)
	m.hud.visible=true
	m.hud.notify("")
	print("DIAG metadata max_fps ",Engine.max_fps," active ",DisplayServer.window_is_focused()," testing ",m.testing," low_cpu ",OS.low_processor_usage_mode," size ",m.get_window().size)
	var cases:=["current","light","people_off","plants_off","shadows_off","screen_only","again"]
	if "--cap" in raw:cases=["current","light"]
	for label in cases:
		match label:
			"light":m.world.set_trial(false)
			"people_off":m.students.set_enabled(false)
			"plants_off":m.world.flora.visible=false
			"shadows_off":m.world.sun.shadow_enabled=false
			"screen_only":m.world.visible=false
			"again":
				m.world.visible=true
				m.world.flora.visible=true
				m.world.sun.shadow_enabled=true
				m.students.set_enabled(true)
				m.world.set_trial(true)
		m.grass.warm_up(m.cam.position)
		for j in 15:await tree.process_frame
		var n:=42
		var values:=PackedInt64Array()
		var draw:=.0
		var gpu:=.0
		var cpu:=.0
		var clock:=Time.get_ticks_usec()
		var was:=clock
		for j in n:
			await tree.process_frame
			var t:=Time.get_ticks_usec()
			values.append(t-was)
			was=t
			draw+=Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)
			gpu+=RenderingServer.viewport_get_measured_render_time_gpu(rid)
			cpu+=RenderingServer.viewport_get_measured_render_time_cpu(rid)
		values.sort()
		var fps:=n*1.e6/(was-clock)
		print("DIAG %s fps %.2f, p50 %.2f p95 %.2f cpu %.3f gpu %.3f ms draws %d triangles %d active %s limit %d scale %.3f mem %.2f MiB" %
		    [label,fps,values[21]/1000.,values[39]/1000.,cpu/n,gpu/n,draw/n,Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME),str(DisplayServer.window_is_focused()),Engine.max_fps,root.scaling_3d_scale,Performance.get_monitor(Performance.MEMORY_STATIC)/1048576.])
		q.check(fps>0.,"no samples")
	RenderingServer.viewport_set_measure_render_time(rid,false)
