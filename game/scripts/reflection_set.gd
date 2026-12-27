extends Node3D
## A second view of shared render resources. It contains no physics, lights
## with shadows, terrain under the camera, labels, or nested water surfaces.
var land:=ShaderMaterial.new()
var crowns:ShaderMaterial
var birds:=[]
var assets:={}
var site
var total:=0
var floating
var environment:=WorldEnvironment.new()

func setup(w):
	site=w
	environment.environment=w.env
	add_child(environment)
	land.shader=preload("res://scripts/mirror_geometry.gdshader")
	crowns=w.flora.far.duplicate()
	crowns.set_shader_parameter("reflection_view",true)
	for item in w.data.nodes:
		var key:String=item.id
		if item.kind not in ["building","event"] and not key.begins_with("bridge-") and key not in ["lilac","crabapple","swan-rest","flag-pine","moon_steps","lake_walk"]:continue
		var at=Vector2(item.pos[0],item.pos[2])
		var close:=false
		for zone in w.lakes.basins:
			var r:Rect2=zone.rect
			if r.grow(266.).has_point(at):
				close=true
				break
		if not close:continue
		var original:Node3D=w.registry[key]
		var view:=MeshInstance3D.new()
		view.mesh=original.get_child(0).mesh
		view.transform=original.transform
		view.material_override=land
		view.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		view.visibility_range_end=246. if key not in ["main","library"] else 319.
		view.visible=original.visible
		add_child(view)
		assets[key]=view
		total+=1
	for group in w.flora.far_batches:
		var tree:MultiMeshInstance3D=group
		var view:=MultiMeshInstance3D.new()
		view.multimesh=tree.multimesh
		view.material_override=crowns
		view.transform=tree.transform
		view.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		view.extra_cull_margin=13.
		view.visibility_range_end=257.
		add_child(view)
		total+=1
	for k in ["swan-rest"]:floating=assets.get(k)
	w.event_changed.connect(_events)
	w.building_changed.connect(_building)
	w.climate_changed.connect(_lighting)
	_lighting(w.season,w.dark)

func _lighting(season:int,dark:bool):
	land.set_shader_parameter("night",float(dark))
	land.set_shader_parameter("snow",1. if season==3 else 0.)
	land.set_shader_parameter("light_dir",site.sun.global_basis.z)
	crowns.set_shader_parameter("season",float(season))
	crowns.set_shader_parameter("dark",float(dark))

func _building(key:String,_state:Dictionary):
	if not assets.has(key):return
	assets[key].transform=site.registry[key].transform
	assets[key].visible=site.registry[key].visible

func _events(_active:String):
	for key in site.EVENTS:_building(key,{})

func register_swans(items:Array):
	for actor in items:
		var body:MeshInstance3D=actor.pieces["Plumage"]
		var view:=MeshInstance3D.new()
		add_child(view)
		# Refer to the actual live skeleton in the parent scene tree.
		view.skeleton=view.get_path_to(actor.armature)
		view.skin=body.skin
		view.mesh=body.mesh
		view.material_override=body.material_override
		view.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		view.extra_cull_margin=2.
		view.visible=false
		birds.append([actor,view])

func update(level:float):
	land.set_shader_parameter("water_height",level)
	if floating:floating.transform=site.registry["swan-rest"].transform
	for pair in birds:
		pair[1].visible=pair[0].visible and absf(pair[0].global_position.y-level)<.4
		if pair[1].visible:pair[1].global_transform=pair[0].global_transform
