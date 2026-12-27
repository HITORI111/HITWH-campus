extends Node3D
## View-local deterministic turf. Scene coordinates are metres; roots are registered
## against the rendered triangle plane, including at boundaries of the DEM cells.
const TILE := 6.0
const FAR := 29.0
const NEAR := 11.0
const SIDES := [9, 25]
const CUTS := [FAR, NEAR]
const SOURCE := preload("res://scripts/grass.gdshader")

var _world
var _land: PackedByteArray
var _shapes: Array[ArrayMesh] = []
var _materials: Array[ShaderMaterial] = []
var _live := {}
var _todo: Array[Vector3i] = []
var _last := Vector2.INF
var _asleep := false
var _winter := false
var _refresh := false
var _moved := {}
var _dense:=true
var _factor:=1.

func setup(world, _cam: Camera3D) -> void:
	_world = world
	_land = world.surfaces
	for band in range(2):
		var mat := ShaderMaterial.new()
		mat.shader = SOURCE
		mat.set_shader_parameter("limit", CUTS[band])
		_materials.append(mat)
		_shapes.append(_tuft(band, mat))
	world.climate_changed.connect(_climate)
	world.building_changed.connect(_on_building_change)
	world.quality_changed.connect(quality)
	quality(world.trial_on)
	_climate(world.season, world.dark)

func quality(enabled:bool) -> void:
	if _dense==enabled:return
	_dense=enabled
	_factor=1. if enabled else .721
	for j in _materials.size():_materials[j].set_shader_parameter("limit",CUTS[j]*_factor)
	invalidate()

func _on_building_change(id: String, state: Dictionary) -> void:
	# Ordinarily all footprints are already encoded in the cached land raster.
	# Only moved structures can put a new wall over an existing grass tile.
	if not _world.outlines.has(id):
		return
	var clear: bool = _moved.erase(id)
	if state.visible and state.transform != _world.original[id]:
		var polygon := PackedVector2Array()
		var idx: int = _world.data.map.ids.find(id)
		if idx >= 0:
			for vertex in _world.data.map.buildings[idx]:
				polygon.append(Vector2(vertex[0],vertex[1]))
		if polygon.size() >= 3:
			_moved[id] = polygon
			clear = true
	if clear:
		invalidate()

func _climate(index: int, is_night: bool) -> void:
	for mat in _materials:
		mat.set_shader_parameter("season", float(index))
		mat.set_shader_parameter("dark", 1.0 if is_night else 0.0)
	_winter = index == 3
	visible = not _winter and not _asleep

func _point(st: SurfaceTool, v: Vector3, normal: Vector3, tone: float, t: float) -> void:
	st.set_normal(normal)
	st.set_uv(Vector2(t, tone))
	st.add_vertex(v)

func _tuft(band: int, mat: ShaderMaterial) -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var rng := RandomNumberGenerator.new()
	rng.seed = 195312 + band
	# Spiral phyllotaxis with differing terminal heights, widths and degrees of bend.
	for i in range(10 if band == 0 else 16):
		var axis := Vector3.FORWARD.rotated(Vector3.UP, 2.39996*i)
		var normal := (Vector3.UP + axis*0.39).normalized()
		var width := axis.cross(Vector3.UP) * rng.randf_range(0.008,0.017)
		var bottom := axis*rng.randf_range(0.02,0.13)
		var lift := Vector3.UP*rng.randf_range(0.112,0.216)
		var lean := axis*rng.randf_range(0.028,0.105)
		var shade := rng.randf()
		if band == 0:
			bottom *= 1.37
			width *= 1.37
		var base := bottom - Vector3.UP*0.038
		var tip := bottom + lift + lean
		if band == 1 and i < 10:
			var mid := bottom + lift*0.57 + lean*0.26
			var left := mid - width*0.57
			var right := mid + width*0.57
			_point(st,base-width,normal,shade,0.0)
			_point(st,base+width,normal,shade,0.0)
			_point(st,right,normal,shade,0.54)
			_point(st,base-width,normal,shade,0.0)
			_point(st,right,normal,shade,0.54)
			_point(st,left,normal,shade,0.54)
			_point(st,left,normal,shade,0.54)
			_point(st,right,normal,shade,0.54)
		else:
			_point(st,base-width,normal,shade,0.0)
			_point(st,base+width,normal,shade,0.0)
		_point(st,tip,normal,shade,1.0)
	st.index()
	var mesh := st.commit()
	mesh.surface_set_material(0, mat)
	return mesh

func _tile(key: Vector3i) -> void:
	var band := key.y
	var rng := RandomNumberGenerator.new()
	rng.seed = hash(key)
	var side: int = SIDES[band] if _dense else (6 if band==0 else 17)
	var stride := TILE / float(side)
	var poses: Array[Transform3D] = []
	var moved := _moved.values()
	var x0 := float(key.x)*TILE
	var z0 := float(key.z)*TILE
	for i in range(side*side):
		var x := x0 + stride * (float(i % side) + rng.randf())
		var z := z0 + stride * (floorf(i / float(side)) + rng.randf())
		var u := floori((x + 800.0)*4.0)
		var v := floori((z + 1100.0)*4.0)
		if u < 1 or u >= 4799 or v < 1 or v >= 6399:
			continue
		var sample := u + v*4800
		if _land[sample] != 0:
			continue
		# Leave a narrow buffer for blade tips over paths and shorelines.
		if _land[sample+1] | _land[sample-1] | _land[sample+4800] | _land[sample-4800]:
			continue
		if not moved.is_empty():
			var blocked := false
			for polygon in moved:
				if Geometry2D.is_point_in_polygon(Vector2(x,z),polygon):
					blocked = true
					break
			if blocked:
				continue
		var y:float = _world.terrain_y(x,z)
		if x < -520.0 and y < 2.7:
			continue
		var height := rng.randf_range(.51,1.09) * (1.0+.13*sin(x*1.8+z)+.18*sin(z*.89-x*.94))
		var pose := Basis(Vector3.UP,rng.randf()*TAU).scaled(Vector3(1.0,height,1.0))
		poses.append(Transform3D(pose,Vector3(x,y,z)))
	# An empty tile is still cached, avoiding repeated queries over the main plaza.
	_live[key] = null
	if poses.is_empty():
		return
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = _shapes[band]
	mm.instance_count = poses.size()
	for j in range(poses.size()):
		mm.set_instance_transform(j,poses[j])
	var chunk := MultiMeshInstance3D.new()
	chunk.multimesh = mm
	chunk.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	chunk.extra_cull_margin = .1
	add_child(chunk)
	_live[key] = chunk

func _refresh_tiles(center: Vector2) -> void:
	_last = center
	_refresh = false
	_todo.clear()
	var wanted := {}
	var rank := {}
	for band in range(2):
		var radius: float = CUTS[band]*_factor + TILE*.71 + 1.25
		for x in range(floori((center.x-radius)/TILE),floori((center.x+radius)/TILE)+1):
			for z in range(floori((center.y-radius)/TILE),floori((center.y+radius)/TILE)+1):
				var diff := (Vector2(x,z)+Vector2(.5,.5))*TILE-center
				if diff.length_squared() > radius*radius:
					continue
				var key := Vector3i(x,band,z)
				wanted[key] = true
				if not _live.has(key):
					_todo.append(key)
					rank[key] = diff.length_squared()
	_todo.sort_custom(func(a,b): return rank[a] > rank[b])
	for key in _live.keys():
		if not wanted.has(key):
			if _live[key] != null:
				_live[key].queue_free()
			_live.erase(key)

func tick(camera_pos: Vector3, _delta: float) -> void:
	_asleep = camera_pos.y - _world.terrain_y(camera_pos.x,camera_pos.z) > 36.0
	visible = not _winter and not _asleep
	if not visible:
		return
	var center := Vector2(camera_pos.x,camera_pos.z)
	if _refresh or center.distance_squared_to(_last) > 1.5:
		_refresh_tiles(center)
	var start := Time.get_ticks_usec()
	for i in range(mini(9,_todo.size())):
		_tile(_todo.pop_back())
		if Time.get_ticks_usec()-start >= 1150:
			break

func warm_up(camera_pos: Vector3) -> void:
	tick(camera_pos,0.0)
	if visible:
		while not _todo.is_empty():
			_tile(_todo.pop_back())

func invalidate() -> void:
	# Call after replacing the semantic raster or re-baking terrain in the editor.
	for chunk in _live.values():
		if chunk != null:
			chunk.queue_free()
	_live.clear()
	_land = _world.surfaces
	_refresh = true
