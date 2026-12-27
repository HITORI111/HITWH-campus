extends Node3D
## Seated background audience. Mesh data comes from the student rig in
## pre-posed form. Only the event being visited owns a live crowd batch.
var book=preload("res://scripts/figure_library.gd").new()
var material:=ShaderMaterial.new()
var entries:={}
var groups:Array=[]
var high:=true
var site
var visible_count:=0
var seats:=0
var enabled:=true
var loaded:=""
var last_eye:=Vector3.INF
const SHIRTS:=["e4dccc","dfdedc","b73d2b","304e7b","eac567","90b1c6","e29598","333344","f3e9e7","e3e3e2","636453","6e303e"]

func setup(world):
	site=world
	material.shader=preload("res://scripts/audience.gdshader")
	for item in site.data.nodes:
		if item.get("seats",[]).size()>0:entries[item.id]=item.seats
	world.event_changed.connect(visit)
	world.climate_changed.connect(func(_season:int,dark:bool):material.set_shader_parameter("night",float(dark)))
	world.quality_changed.connect(quality)
	quality(site.trial_on)

func quality(runtime_high:bool):
	high=runtime_high
	last_eye=Vector3.INF
	visible_count=0
	for group in groups:
		var amount:int=group.multimesh.instance_count
		var n:int=amount if high or loaded=="concert" else ceili(amount*.593)
		group.multimesh.visible_instance_count=n
		group.visibility_range_end=187. if high else 128.
		if enabled:visible_count+=n

func show_people(flag:bool):
	enabled=flag
	visit(site.active_event)

func update_view(eye:Vector3):
	if groups.is_empty() or eye.distance_squared_to(last_eye)<.67:return
	last_eye=eye
	for batch in groups:
		var target:Vector3=batch.get_meta("center")
		var close:bool=batch.get_meta("near")
		var radius:float=(30. if high else 16.)+(3.2 if close else .0)
		var next:bool=eye.distance_squared_to(target)<radius*radius
		if close==next:continue
		batch.set_meta("near",next)
		batch.multimesh.mesh=book.mesh(batch.get_meta("style")+("_near" if next else ""))

func visit(key:String):
	if not entries.has(key) or not enabled:key=""
	if key==loaded:return
	for group in groups:
		group.hide()
		group.queue_free()
	groups.clear()
	visible_count=0
	seats=0
	loaded=key
	if key.is_empty():return
	if book.stream==null:book.open("spectators")
	var generator:=RandomNumberGenerator.new()
	generator.seed=951036
	var buckets:={}
	var root:Node3D=site.registry[key]
	for rec in entries[key]:
		var style:=int(rec[4])
		var id:=Vector2i(style,int(floor(rec[2]/23.0)) if key=="sports" else 0)
		if not buckets.has(id):buckets[id]=[]
		buckets[id].append(rec)
		seats+=1
	for k in buckets:
		var batch:=MultiMeshInstance3D.new()
		var multi:=MultiMesh.new()
		multi.transform_format=MultiMesh.TRANSFORM_3D
		multi.use_custom_data=true
		multi.mesh=book.mesh("audience_"+str(k.x))
		batch.set_meta("style","audience_"+str(k.x))
		batch.set_meta("near",false)
		var rows:Array=buckets[k]
		multi.instance_count=rows.size()
		# A stable mixed order allows density changes without emptying
		# an entire seating row on the cheaper rendering preset.
		for j in range(rows.size()-1,0,-1):
			var a:=generator.randi_range(0,j)
			var prior=rows[a]
			rows[a]=rows[j];rows[j]=prior
		var center:=Vector3.ZERO
		for j in rows.size():
			var p:Array=rows[j]
			var at:=Vector3(p[0],p[1],p[2])
			center+=at
			var yaw:float=p[3]+generator.randf_range(-.13,.13)
			var size:=generator.randf_range(.922,1.035)
			multi.set_instance_transform(j,Transform3D(Basis(Vector3.UP,yaw).scaled(Vector3.ONE*size),at))
			var top:=Color(SHIRTS[generator.randi_range(0,SHIRTS.size()-1)]).srgb_to_linear()
			top.a=generator.randf()
			multi.set_instance_custom_data(j,top)
		batch.multimesh=multi
		batch.set_meta("center",root.position+center/float(rows.size()))
		batch.material_override=material
		batch.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		root.add_child(batch)
		groups.append(batch)
	quality(high)

