extends Control
## Standalone, opt-in campus narrative. The host owns input and the player.
signal progress_changed(stage: String, flags: Dictionary)
signal completed(ending: String)
signal visibility_toggled(active: bool)
signal save_failed(path: String)

var save_path := "user://story.json"
var definition_path := "res://data/story.json"
var enabled := false
var stage := ""
var flags := {}
var _story := {}
var _world
var _place_keys := {}
var _map := false
var _near := false
var _actions := true

func show_actions(value:bool):
	if _actions==value:return
	_actions=value
	queue_redraw()

var _distance := -1
var _turn := 0.0
var _save_problem := false
var _face := SystemFont.new()
var _bold := SystemFont.new()

const INK := Color("173c3cf5")
const PALE := Color("fffaf0")
const MINT := Color("c3dfd6")
const GOLD := Color("ffc084")

func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	for f in [_face, _bold]:
		f.font_names = PackedStringArray(["PingFang SC","Hiragino Sans GB","STHeiti","Microsoft YaHei UI", "Microsoft YaHei", "Noto Sans CJK SC"])
	_bold.font_weight = 650
	hide()

func setup(world) -> void:
	_world = world
	_place_keys.clear()
	for idx in range(world.data.places.size()):
		_place_keys[world.data.places[idx].name] = idx
	var parsed = JSON.parse_string(FileAccess.get_file_as_string(definition_path))
	if not (parsed is Dictionary and _valid_story(parsed)):
		push_warning("剧情配置无效，已跳过。")
		return
	_story = parsed
	stage = _story.start
	flags = {}
	if save_path != "" and FileAccess.file_exists(save_path):
		var saved = JSON.parse_string(FileAccess.get_file_as_string(save_path))
		if saved is Dictionary and saved.get("id") == _story.id and saved.get("version") == _story.version:
			if _story.stages.has(saved.get("stage","")) and saved.get("flags") is Dictionary:
				stage = saved.stage
				flags = saved.flags
	queue_redraw()

func _valid_story(story: Dictionary) -> bool:
	if not story.has_all(["id","version","title","start","stages"]) or not story.stages is Dictionary:
		return false
	if not story.stages.has(story.start):
		return false
	for step in story.stages.values():
		if not step is Dictionary or not step.has_all(["title","text"]):
			return false
		if step.has("ending"):
			continue
		if not _place_keys.has(step.get("place","")):
			return false
		var options = step.get("choices")
		if not options is Array or options.size() not in [1,2]:
			return false
		for option in options:
			if not option is Dictionary or not option.has("label") or not story.stages.has(option.get("next","")):
				return false
			if not option.get("set",{}) is Dictionary:
				return false
	return true

func is_complete() -> bool:
	return not _story.is_empty() and _story.stages[stage].has("ending")

func can_interact() -> bool:
	return enabled and not _map and _near and not is_complete()

func _save() -> void:
	if save_path == "":
		return
	var record := {"id": _story.id, "version": _story.version, "stage": stage, "flags": flags}
	var file := FileAccess.open(save_path+".tmp", FileAccess.WRITE)
	_save_problem = file == null
	if file != null:
		file.store_string(JSON.stringify(record))
		file.flush()
		_save_problem = file.get_error() != OK
		file.close()
		if not _save_problem:
			_save_problem = DirAccess.rename_absolute(ProjectSettings.globalize_path(save_path+".tmp"),ProjectSettings.globalize_path(save_path)) != OK
	if _save_problem:
		save_failed.emit(save_path)
		push_warning("剧情存档写入失败。")

func _advance(next: String) -> void:
	stage = next
	_near = false
	_distance = -1
	_save()
	progress_changed.emit(stage, flags.duplicate(true))
	if is_complete():
		completed.emit(_story.stages[stage].ending)
	queue_redraw()

func handle_key(key: int) -> bool:
	if _story.is_empty() or _map:
		return false
	if key == KEY_J:
		enabled = not enabled
		_near = false
		_distance = -1
		visible = enabled
		visibility_toggled.emit(enabled)
		queue_redraw()
		return true
	if not enabled:
		return false
	if key == KEY_Y and is_complete():
		flags.clear()
		_advance(_story.start)
		return true
	if not can_interact() or key not in [KEY_F,KEY_G]:
		return false
	var step: Dictionary = _story.stages[stage]
	var index := 0 if key == KEY_F else 1
	if index >= step.choices.size():
		return false
	var selected: Dictionary = step.choices[index]
	flags.merge(selected.get("set", {}), true)
	_advance(selected.next)
	return true

func tick(player_pos: Vector3, cam: Camera3D, map_open: bool) -> void:
	if _map != map_open:
		_map = map_open
		_near = false
		visible = enabled and not _map
		queue_redraw()
	if _map or not enabled or is_complete():
		return
	var step: Dictionary = _story.stages[stage]
	var place: Dictionary = _world.data.places[_place_keys[step.place]]
	var dx := Vector2(float(place.x)-player_pos.x, float(place.z)-player_pos.z)
	var altitude: float = absf(player_pos.y - _world.terrain_y(place.x, place.z))
	var close := dx.length() <= float(step.get("radius",8)) and altitude <= 3.0
	var metres := roundi(dx.length())
	var turn := wrapf(atan2(dx.x,-dx.y) + cam.rotation.y, -PI, PI) if cam != null else 0.0
	if close != _near or metres != _distance or absf(_turn-turn) > 0.02:
		_turn = turn
		_distance = metres
		_near = close
		queue_redraw()

func _line(text: String, x: int, y: int, px: int, tint: Color, bold := false) -> void:
	draw_string(_bold if bold else _face, Vector2(x,y), text, HORIZONTAL_ALIGNMENT_LEFT, -1, px, tint)

func _key(key: String, label: String, x: int, y: int) -> void:
	draw_rect(Rect2(x,y-17,23,23), GOLD)
	_line(key,x+7,y,15,INK,true)
	_line(label,x+31,y,16,PALE,true)

func _draw() -> void:
	if not enabled or _map or _story.is_empty():
		return
	var k := minf(size.x/1440.0,size.y/900.0)
	draw_set_transform(Vector2(30,118)*k,0,Vector2.ONE*k)
	var step: Dictionary = _story.stages[stage]
	var ending := is_complete()
	var expanded := ending or (can_interact() and _actions)
	var h := 206 if expanded else 100
	var style := StyleBoxFlat.new()
	style.bg_color = INK
	style.set_corner_radius_all(12)
	draw_style_box(style,Rect2(0,0,376,h))
	_line(_story.title + ("  /  结局" if ending else "  /  支线"),19,27,14,GOLD,true)
	_line("J  收起",305,27,14,MINT)
	_line(step.title,19,56,20,PALE,true)
	if not ending:
		var idx: int = _place_keys[step.place]
		var metres := "  ·  %d m" % _distance if _distance >= 0 else ""
		var note := "已到达" if _near else "按 %d 前往" % (idx+1)
		if _distance >= 0 and _distance <= float(step.get("radius",8)) and not _near:
			note = "请降至地面"
		_line(step.place + metres + "  ·  " + note,19,83,15,MINT)
		if not _near and _distance > 0:
			var points := PackedVector2Array()
			for p in [Vector2(0,-12),Vector2(9,10),Vector2(0,6),Vector2(-9,10)]:
				points.append(Vector2(342,70)+p.rotated(_turn))
			draw_colored_polygon(points,GOLD)
	if expanded:
		draw_multiline_string(_face,Vector2(19,87 if ending else 111),step.text,HORIZONTAL_ALIGNMENT_LEFT,338,16,3,PALE,TextServer.BREAK_MANDATORY|TextServer.BREAK_WORD_BOUND|TextServer.BREAK_ADAPTIVE)
		if ending:
			_key("Y","重新开始",19,186)
		else:
			_key("F",step.choices[0].label,19,186)
			if step.choices.size()>1:
				_key("G",step.choices[1].label,187,186)
	if _save_problem:
		draw_rect(Rect2(8,h,355,30),INK)
		_line("进度未保存，本次漫游可继续。",18,h+21,14,GOLD)
