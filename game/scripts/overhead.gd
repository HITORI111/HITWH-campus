extends RefCounted
## Map texture from a true orthographic camera, not a tilted game lens.
## World square is [-800,400] × [-1100,500]. Each tile has the same
## scale. x points right and negative z points up. No UI or private photos.
func run(q,m):
	var w=m.world
	m.hud.visible=false
	m.students.set_enabled(false)
	m.wildlife.visible=false
	m.avatar.third=false
	m.flying=true
	w.set_event("")
	w.set_climate(1,false)
	w.set_trial(true)
	w.lakes.quality(false)
	w.env.fog_enabled=false
	w.sun.rotation_degrees=Vector3(-55.,32.,0.)
	w.sun.light_energy=1.236
	w.sun.directional_shadow_max_distance=888.
	w.sun.directional_shadow_split_1=.52
	w.sun.shadow_opacity=.81
	for layer in w.flora.near_batches:layer.visible=false
	for layer in w.flora.far_batches:layer.visibility_range_end=.0
	w.flora.far.set_shader_parameter("plan",true)
	var vp:=SubViewport.new()
	vp.size=Vector2i(1500,2000)
	vp.gui_disable_input=true
	vp.msaa_3d=Viewport.MSAA_2X
	vp.render_target_update_mode=SubViewport.UPDATE_DISABLED
	m.add_child(vp)
	var c:=Camera3D.new()
	vp.add_child(c)
	c.current=true
	c.rotation=Vector3(-PI*.5,0.,0.)
	c.set_orthogonal(800.,1.,1140.)
	var target:=Image.create_empty(3000,4000,false,Image.FORMAT_RGB8)
	for i in range(4):
		var a:=i%2
		var b:=1 if i>=2 else 0
		c.position=Vector3(-500.+a*600.,293.,-700.+b*800.)
		m.walker.position=Vector3(c.position.x,270.,c.position.z)
		for step in range(3):
			vp.render_target_update_mode=SubViewport.UPDATE_ONCE
			await m.get_tree().process_frame
			await RenderingServer.frame_post_draw
		var part:=vp.get_texture().get_image()
		q.check(part.get_size()==vp.size,"map tile resolution")
		part.convert(Image.FORMAT_RGB8)
		target.blit_rect(part,Rect2i(Vector2i.ZERO,vp.size),Vector2i(a*1500,b*2000))
		print("Overhead tile ",i," ",c.position)
	var out:=OS.get_environment("CAMPUS_QA")+"/overhead.jpg"
	q.check(target.save_jpg(out,.962)==OK,"cannot save "+out)
	var p:=target.get_pixel(1347,3152)
	q.check(p.r+p.g+p.b>.13,"blank map")
	vp.render_target_update_mode=SubViewport.UPDATE_DISABLED
	vp.queue_free()
	print("Orthographic plan ",target.get_size())
