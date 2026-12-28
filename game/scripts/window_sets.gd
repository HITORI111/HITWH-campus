extends RefCounted
## Optical room cutaways only. They are children of the same facade as the pane,
## have no physics bodies and never create a second walkable building.
const MODEL:=preload("res://scripts/indoor_model.gd")
const SHADE:=preload("res://scripts/window_sets.gdshader")
var material:=ShaderMaterial.new()
var total:=0
var batches:=0

func setup(world,sets:Dictionary):
	if sets.is_empty():return
	var stream:=FileAccess.open("res://data/interiors.bin",FileAccess.READ)
	if not stream:return
	var reader:=MODEL.new()
	reader.source=world
	material.shader=SHADE
	var meshes:Dictionary={}
	for part in sets.parts:
		var mesh:ArrayMesh=reader.mesh_for(stream,part)
		if mesh==null:
			push_warning("宿舍窗景数据不完整")
			return
		mesh.surface_set_material(0,material)
		meshes[part.name]=mesh
	stream.close()
	_climate(world.season,world.dark)
	_quality(world.trial_on)
	world.climate_changed.connect(_climate)
	world.quality_changed.connect(_quality)
	for id in sets.sites:
		if not world.registry.has(id):continue
		var facade:Node3D=world.registry[id].get_child(0)
		for style in sets.sites[id]:
			var group:=MultiMesh.new()
			group.transform_format=MultiMesh.TRANSFORM_3D
			group.use_custom_data=true
			group.mesh=meshes[style]
			var slots:Array=sets.sites[id][style]
			group.instance_count=slots.size()
			for i in slots.size():
				var raw:Array=slots[i]
				var basis:=Basis(Vector3.UP,raw[3])*Basis.from_scale(Vector3(raw[4],raw[5],1.))
				group.set_instance_transform(i,Transform3D(basis,Vector3(raw[0],raw[1],raw[2])))
				var seed:float=raw[6]
				group.set_instance_custom_data(i,Color(seed,fposmod(seed*31.,1.),fposmod(seed*107.,1.),1.))
			var batch:=MultiMeshInstance3D.new()
			batch.multimesh=group
			batch.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			batch.extra_cull_margin=.18
			# A single dorm can have a long wing. Individual panes are also
			# culled in the vertex shader before any fragments are generated.
			batch.visibility_range_end=68.+group.get_aabb().size.length()*.5
			batch.set_meta("window_set",style)
			facade.add_child(batch)
			total+=slots.size()
			batches+=1

func _climate(season:int,night:bool):
	material.set_shader_parameter("dark",float(night))
	material.set_shader_parameter("season",float(season))

func _quality(full:bool):
	material.set_shader_parameter("far_limit",64. if full else 39.)
