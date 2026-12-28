extends RefCounted
## See the neighbouring buildings and the treeline through the real openings.
## Share the campus meshes; omit outdoor collision, the visitor's host and
## landscaping that would enter the fitted interior. All nodes die with it.
static func attach(model):
	if DisplayServer.get_name()=="headless":return
	var site=model.source
	var inv:Transform3D=model.facing.affine_inverse()
	var bounds:=Rect2(Vector2.ZERO,Vector2.ONE*.01)
	for shape in model.layout.plan:
		if shape.size()>2:continue
		for v in shape[1]:bounds=bounds.expand(Vector2(v[0],-float(v[1])))
	var keep:=bounds.grow(3.36)
	var deck:float=model.layout.floors[0][1]
	var ground:=PlaneMesh.new()
	ground.size=Vector2(650.,650.)
	var mat:=StandardMaterial3D.new()
	mat.albedo_color=Color("73845c")
	mat.roughness=1.
	ground.material=mat
	var field:=MeshInstance3D.new()
	field.mesh=ground
	field.position.y=deck-.73
	model._finish(model.root,field,model.ROOM)
	for id in site.outlines:
		if id==model.record.host or not site.registry.has(id):continue
		var host:Node3D=site.registry[id]
		if not host.visible or not host.get_child(0) is MeshInstance3D:continue
		var t:=inv*host.global_transform
		var p:=Vector2(t.origin.x,t.origin.z)
		if p.distance_to(bounds.get_center())>184.:continue
		var mesh:Mesh=host.get_child(0).mesh
		var world_box:AABB=t*mesh.get_aabb()
		var footprint:=Rect2(Vector2(world_box.position.x,world_box.position.z),Vector2(world_box.size.x,world_box.size.z))
		if footprint.intersects(keep):continue
		var building:MeshInstance3D=model._draw(model.root,mesh)
		# Avoid a floating plinth when the next building is uphill.
		t.origin.y=clampf(t.origin.y,deck-3.,deck+1.2)
		building.transform=t
		building.visibility_range_end=158.
	# Near-campus low LODs include bark and branch silhouettes. A full
	# circular belt only costs a few batches and is stable under camera turns.
	var trees:Array[Transform3D]=[]
	var inner:=bounds.grow(6.3)
	for k in 58:
		var a:=float(k)*TAU/58.
		var u:=Vector2.from_angle(a)
		var radius:=minf(inner.size.x/maxf(.001,absf(u.x)),inner.size.y/maxf(.001,absf(u.y)))*.5
		var q:=inner.get_center()+u*(radius+3.1+3.1*sin(k*37.45))
		var h:=.831+.264*cos(k*1.88)
		trees.append(Transform3D(Basis(Vector3.UP,1.437*k).scaled(Vector3.ONE*h),Vector3(q.x,deck-.741,q.y)))
	var trees_mesh:=MultiMesh.new()
	trees_mesh.transform_format=MultiMesh.TRANSFORM_3D
	trees_mesh.use_custom_data=true
	trees_mesh.mesh=site.flora.meshes[1]
	trees_mesh.instance_count=trees.size()
	var info:Dictionary=site.flora.list[1]
	for j in trees.size():
		trees_mesh.set_instance_transform(j,trees[j])
		trees_mesh.set_instance_custom_data(j,Color(1.,info.family,info.center,info.span))
	var branch:=MultiMeshInstance3D.new()
	branch.multimesh=trees_mesh
	model._finish(model.root,branch,model.ROOM)
