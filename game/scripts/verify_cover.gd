extends RefCounted
## ABBA test with identical eye poses before/after. No framebuffer readback
## during the timed frames. Record both pictures for silhouette comparison.
func run(q,m):
	var tree=m.get_tree()
	var vp=m.get_viewport()
	var rid=vp.get_viewport_rid()
	var w=m.world
	var model:Node3D=w.registry["636443696"]
	var shell:Node3D=model.get_node("Occlusion")
	q.check(shell.is_visible_in_tree(),"initial proxy")
	w.set_building_pose("636443696",Vector2(-346.1,-122.),.368)
	q.check(shell.global_transform==model.global_transform,"detached proxy")
	w.damage("636443696",100.)
	q.check(not shell.is_visible_in_tree(),"stale hidden proxy")
	w.reset_building("636443696")
	q.check(shell.is_visible_in_tree() and shell.global_transform==model.global_transform,"proxy reset")
	var v:=["xuezi_check","door_nine","service_through","n_entry","six_tunnel","seven_link","ref_park","ref_h_south","step14","ref_gate07","ref_258","lib_flights","bath_sun"]
	m.students.set_enabled(false)
	m.hud.visible=false
	var results:=[]
	RenderingServer.viewport_set_measure_render_time(rid,true)
	for key in v:
		var idx:int=m.world.data.tour.find_custom(func(a):return a.id==key)
		q.check(idx>=0,"unknown check "+key)
		m.visit(idx)
		m.grass.warm_up(m.cam.position)
		for j in 14:await tree.process_frame
		var passes:=[false,true,true,false]
		var summary:=[0.,0.,0.,0.,0.,0.,0.,0.]
		for j in 4:
			var opt:bool=passes[j]
			var offset:=4 if opt else 0
			w.rooms.change(w,opt)
			for i in 6:await tree.process_frame
			var n:=15
			for i in n:
				await tree.process_frame
				summary[offset]+=RenderingServer.viewport_get_measured_render_time_cpu(rid)*.5/n
				summary[offset+1]+=RenderingServer.viewport_get_measured_render_time_gpu(rid)*.5/n
				summary[offset+2]+=Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME)*.5/n
				summary[offset+3]+=Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)*.5/n
			if j<2:await q.shot(key+("_on" if opt else "_off"))
		print("CULL ",key," %0.1f/%0.1f to %0.1f/%0.1f ms CPU/GPU, %.2f to %.2f M triangles, %.0f to %.0f calls"%[summary[0],summary[1],summary[4],summary[5],summary[2]*1.e-6,summary[6]*1.e-6,summary[3],summary[7]])
		results.append({"id":key,"values":summary})
	var path:=OS.get_environment("CAMPUS_QA")+"/cover.json"
	FileAccess.open(path,FileAccess.WRITE).store_string(JSON.stringify(results))
	w.rooms.change(w,true)
	RenderingServer.viewport_set_measure_render_time(rid,false)
