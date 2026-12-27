extends SubViewport
## A quiet second world for live dressing and deterministic portrait cards.
## The game camera, clock and season cannot change the key light in this view.
var actor
var movement:=preload("res://scripts/locomotion.gd").new()
var lens:=Camera3D.new()
var closet
var angle:=PI+.205
var close_up:=false
var action:=0
var is_card:=false
var showing:=false
var timer:=.0

func setup(store,cards:=false):
	closet=store
	is_card=cards
	size=Vector2i(264,169) if cards else Vector2i(804,1008)
	gui_disable_input=true
	transparent_bg=true
	own_world_3d=true
	msaa_3d=Viewport.MSAA_4X if cards else Viewport.MSAA_2X
	render_target_update_mode=SubViewport.UPDATE_DISABLED
	var env:=Environment.new()
	env.background_mode=Environment.BG_COLOR
	env.background_color=Color(0,0,0,0)
	env.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color=Color("fff7ee")
	env.ambient_light_energy=.385
	env.tonemap_mode=Environment.TONE_MAPPER_FILMIC
	env.tonemap_white=2.25
	var space:=WorldEnvironment.new()
	space.environment=env
	add_child(space)
	for item in [[Vector3(2.66,4.776,3.762),"fff6ec",.932],
				[Vector3(-3.568,1.672,2.69),"c4e4ff",.239],
				[Vector3(-1.03,3.56,-3.21),"ffebcc",.686]]:
		var key:=DirectionalLight3D.new()
		key.light_color=Color(item[1])
		key.light_energy=item[2]
		key.shadow_enabled=false
		add_child(key)
		key.position=item[0]
		key.look_at(Vector3(0.,1.054,0.))
	lens.near=.031
	lens.far=8.27
	add_child(lens)
	lens.current=true
	actor=store.create(store.saved)
	add_child(actor)
	movement.setup(actor,null)
	pose(.0)

func activate(enabled:bool):
	showing=enabled
	render_target_update_mode=SubViewport.UPDATE_ALWAYS if enabled else SubViewport.UPDATE_DISABLED

func outfit(model:Dictionary):
	closet.apply(actor,model)
	pose(.0)

func pose(dt:float):
	if actor==null:return
	timer+=dt
	if action==1 and movement.greeting<.06:movement.greeting=2.618
	if action!=1:movement.greeting=.0
	movement.play_dance=action==3
	var speed:=1.672 if action==2 else .0
	if is_card:
		movement.next_blink=2.467
		movement.t=.204
	movement.update(.0 if is_card else dt,Vector3.ZERO,angle,speed,.0,.0,false)
	var h:float=actor.scale.y
	if is_card:
		lens.fov=28.68
		lens.position=Vector3(.0,1.61*h,1.342*h)
		lens.look_at(Vector3(.0,1.493*h,0.))
	elif close_up:
		lens.fov=28.
		lens.position=Vector3(.0,1.654*h,1.574*h)
		lens.look_at(Vector3(.0,1.493*h,0.))
	else:
		lens.fov=35.29
		lens.position=Vector3(.0,1.049,3.614)
		lens.look_at(Vector3(.0,.953,0.))

func _process(delta:float):
	if showing and not is_card:pose(minf(delta,.1))
