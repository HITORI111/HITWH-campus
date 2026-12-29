extends Node3D
## One die-cut print. Its silhouette also defines the unprinted back and thin edge.
## Local +Z faces the viewer. The fold-out support extends towards -Z.
const ART := "res://data/cards/milk_frog.card"
const HEIGHT := 1.55
const BACK := Vector3(0, 0, -.012)

static var printed: ArrayMesh

func _ready():
	if not printed: printed = _load_art()
	if not printed: return
	var panel := MeshInstance3D.new()
	panel.name = "Cutout"
	panel.mesh = printed
	add_child(panel)

func _load_art() -> ArrayMesh:
	var print_image := Image.new()
	if print_image.load_svg_from_string(FileAccess.get_file_as_string(ART)) != OK:
		return null
	var mask := BitMap.new()
	mask.create_from_image_alpha(print_image)
	var shapes := mask.opaque_to_polygons(Rect2i(Vector2i.ZERO, print_image.get_size()), 1.4)
	if shapes.size() != 1: return null
	return _cutout(print_image, shapes[0])

func _cutout(image: Image, outline: PackedVector2Array) -> ArrayMesh:
	var bounds := image.get_used_rect()
	var origin := Vector2(bounds.get_center().x, bounds.end.y)
	var surface := SurfaceTool.new()
	surface.begin(Mesh.PRIMITIVE_TRIANGLES)
	var art := StandardMaterial3D.new()
	image.fix_alpha_edges()
	image.convert(Image.FORMAT_RGB8)
	image.generate_mipmaps()
	art.albedo_texture = ImageTexture.create_from_image(image)
	art.roughness = .93
	surface.set_material(art)
	var vertices := PackedVector3Array()
	for pt in outline:
		vertices.append(Vector3(pt.x - origin.x, origin.y - pt.y, 0) * (HEIGHT / bounds.size.y))
	# Triangulation is counterclockwise before flipping the image's Y axis.
	var indices := Geometry2D.triangulate_polygon(outline)
	for i in indices:
		surface.set_normal(Vector3.BACK)
		surface.set_uv(outline[i] / Vector2(image.get_size()))
		surface.add_vertex(vertices[i])
	surface.index()
	var result := surface.commit()

	var board := StandardMaterial3D.new()
	board.albedo_color = Color("f6f3e9")
	board.roughness = .96
	surface.begin(Mesh.PRIMITIVE_TRIANGLES)
	surface.set_material(board)
	indices.reverse()
	for i in indices:
		surface.set_normal(Vector3.FORWARD)
		surface.add_vertex(vertices[i] + BACK)
	if not Geometry2D.is_polygon_clockwise(outline):
		vertices.reverse()
	for i in vertices.size():
		var a := vertices[i-1]
		var b := vertices[i]
		_face(surface, a, b, b + BACK, a + BACK)
	# Folded card easel, two triangular cheeks joined along the sloping edge.
	var foot := Vector3(0, 0, -.36)
	var hinge := BACK + Vector3.UP * .84
	var side := Vector3.RIGHT * .055
	_face(surface, BACK + side, hinge + side, foot + side)
	_face(surface, BACK - side, foot - side, hinge - side)
	_face(surface, hinge + side, hinge - side, foot - side, foot + side)
	_face(surface, BACK - side, BACK + side, foot + side, foot - side)
	surface.index()
	return surface.commit(result)

func _face(surface: SurfaceTool, a: Vector3, b: Vector3, c: Vector3, d := Vector3.INF):
	surface.set_normal((c - a).cross(b - a).normalized())
	for p in [a, b, c]:
		surface.add_vertex(p)
	if d != Vector3.INF:
		for p in [a, c, d]:
			surface.add_vertex(p)
