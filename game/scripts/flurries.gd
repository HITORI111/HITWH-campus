extends MultiMeshInstance3D
## One unshadowed draw in winter. Depth testing hides snow behind objects.
## A sky probe attenuates the emitter when walking beneath a solid roof.
const PRESETS:=["停雪","小雪","大雪"]
const LIMIT:=5981
var material:=ShaderMaterial.new()
var enabled:=false
var amount:=1
var dense:=true
var next:=.0
var shelter:=1.
var clear_sky:=true
var last:=Vector3.INF

func setup(terrain):
	name="Snowfall"
	multimesh=MultiMesh.new()
	multimesh.transform_format=MultiMesh.TRANSFORM_3D
	var quad:=QuadMesh.new()
	quad.size=Vector2(2.,2.)
	material.shader=preload("res://scripts/flurries.gdshader")
	quad.material=material
	multimesh.mesh=quad
	multimesh.instance_count=LIMIT
	var stream:=PackedFloat32Array()
	stream.resize(LIMIT*12)
	for i in LIMIT:
		for v in [0,5,10]:stream[i*12+v]=1.
	multimesh.buffer=stream
	custom_aabb=AABB(Vector3.ONE*-14.,Vector3.ONE*28.)
	cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	layers=2
	terrain.climate_changed.connect(climate)
	terrain.quality_changed.connect(quality)
	quality(terrain.trial_on)
	climate(terrain.season,terrain.dark)

func choose():
	amount=(amount+1)%3
	refresh()
	return PRESETS[amount]

func refresh():
	visible=enabled and amount>0
	material.set_shader_parameter("intensity",[.0,.317,.959][amount])
	multimesh.visible_instance_count=0 if not visible else roundi((LIMIT if dense else 2537)*(.362 if amount==1 else 1.))
	next=.0

func quality(high:bool):
	dense=high
	refresh()

func climate(season:int,dark:bool):
	enabled=season==3
	material.set_shader_parameter("dusk",float(dark))
	refresh()

func tick(eye:Vector3,delta:float):
	if not visible:return
	global_position=eye
	next-=delta
	var moved:=last.distance_squared_to(eye)
	if next<=.0 or moved>3.56:
		next=.246
		last=eye
		var ray:=PhysicsRayQueryParameters3D.create(eye,eye+Vector3.UP*54.,1)
		clear_sky=get_world_3d().direct_space_state.intersect_ray(ray).is_empty()
		if moved>81.:shelter=1. if clear_sky else .0
	var prev:=shelter
	shelter=move_toward(shelter,1. if clear_sky else .0,delta*3.539)
	if moved>81. or prev!=shelter:material.set_shader_parameter("shelter",shelter)
