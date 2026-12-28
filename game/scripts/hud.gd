extends Control
## Campus field guide. All map coordinates are in metres in the scene's XZ plane.
signal travel(index: int)
signal service_travel(index: int)
signal map_changed(open: bool)
signal quit_game
signal field_visit(card: Dictionary)
var field:=preload("res://scripts/field_atlas.gd").new()

const INK := Color("133d3e")
const DEEP := Color("0e3032ed")
const SAGE := Color("50736e")
const LINEN := Color("fffaf0")
const ORANGE := Color("d95428")
const GOLD := Color("ffb978")
const NORTH := Vector2(-0.43837, -0.89879)
const ATLAS := Rect2(170, 54, 1100, 792)
const PAPER := Rect2(188, 72, 544, 756)
const CLOSE := Rect2(1198, 80, 44, 44)
const EXIT := Rect2(1106, 778, 122, 42)
const MAP_PIVOT := Vector2(-205, -320)
const MAP_SCALE := 0.454
const RADAR_SCALE := 0.53
const RADAR_R := 81.0

var interior
var indoor_plan:=preload("res://scripts/indoor_plan.gd").new()
var map_open := false
func refresh_indoor():
	_mask.visible=interior==null and not map_open
	_ring.visible=interior==null and not map_open
	if interior!=null:indoor_plan.shown=interior.level
	queue_redraw()

var _face := SystemFont.new()
var _bold := SystemFont.new()
var _map_data: Dictionary
var _places: Array
var services: Array
var _markers: Array[Vector2] = []
var evidence:=false

func refresh_footprints():
	if field.active:field._layout(self)
	_chart.queue_redraw()
	queue_redraw()

var _near := 0
var _near_extra := -1
var _tour_list := []
var _tour_name := ""
var _player := Vector2.ZERO
var _heading := 0.0
var _fly := false
var water_mode:=""
var _season := ""
var _night := false
var _event := ""
var _hover := -1
var _ready_data := false
var _message := ""
var _timer := 0.0
var prompt_text:=""
var speaker:=""
var speech_text:=""
var speech_time:=.0
var _mask := Node2D.new()
var _chart := Node2D.new()
var _ring := Node2D.new()
var _hud_scale := 1.0
var _corner := Vector2.ZERO

func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	for font in [_face, _bold]:
		font.font_names = PackedStringArray(["PingFang SC", "Hiragino Sans GB", "STHeiti", "Microsoft YaHei UI", "Microsoft YaHei", "Noto Sans CJK SC"])
		font.antialiasing = TextServer.FONT_ANTIALIASING_GRAY
	_bold.font_weight = 650
	# Clip only the basemap. The outer rim and north indicator stay crisp.
	add_child(_mask)
	_mask.clip_children = CanvasItem.CLIP_CHILDREN_AND_DRAW
	_mask.draw.connect(func(): _mask.draw_circle(Vector2.ZERO, RADAR_R, Color("d4e0ce")))
	_mask.add_child(_chart)
	_chart.draw.connect(func(): _draw_chart(_chart, Vector2.ZERO, RADAR_SCALE, true))
	add_child(_ring)
	_ring.draw.connect(_draw_ring)
	resized.connect(_layout)
	_layout()

func _layout() -> void:
	_hud_scale = minf(size.x / 1440.0, size.y / 900.0)
	if _hud_scale <= 0.0:
		_hud_scale = 1.0
	_corner = (size - Vector2(1440, 900) * _hud_scale) * 0.5
	for node in [_mask, _ring]:
		node.position = Vector2(120 * _hud_scale, size.y - 122 * _hud_scale)
		node.scale = Vector2.ONE * _hud_scale
	queue_redraw()

func setup(data: Dictionary) -> void:
	_places = data.places
	services=data.map.service_views
	_tour_list=data.tour
	_map_data = data.map
	_ready_data = true
	# Nudge nearby map pins apart, but retain their original locations with leaders.
	for place in _places:
		var p := _paper_point(Vector2(place.x, place.z))
		var chosen := p
		for attempt in range(100):
			var can_place := PAPER.grow(-19).has_point(chosen)
			for marker in _markers:
				if chosen.distance_to(marker) < 37:
					can_place = false
					break
			if can_place:
				break
			chosen = p + Vector2.from_angle(attempt * 2.39996) * sqrt(attempt + 1.0) * 9.0
		_markers.append(chosen)
	_chart.queue_redraw()
	_ring.queue_redraw()
	queue_redraw()

func update_state(pos: Vector3, yaw: float, flying: bool, season: String, night: bool, event_name: String) -> void:
	var pt := Vector2(pos.x, pos.z)
	var nearest := _near
	for i in range(_places.size()):
		if pt.distance_squared_to(_point(i)) < pt.distance_squared_to(_point(nearest)):
			nearest = i
	var nearest_service:=-1
	var min_dist:=23.0
	for i in services.size():
		var at:=Vector2(services[i][1],services[i][2])
		if pt.distance_to(at)<min_dist:
			min_dist=pt.distance_to(at)
			nearest_service=i
	var best:float=23.0
	var seen:=""
	for e in _tour_list:
		var dist:float=pt.distance_to(Vector2(e.x,e.z))
		if dist<best and dist<pt.distance_to(_point(nearest)):
			best=dist
			seen=e.name
	var changed := seen!=_tour_name or nearest != _near or _fly != flying or season != _season or night != _night or event_name != _event
	var shifted := pt != _player or yaw != _heading
	_player = pt
	_heading = yaw
	_tour_name=seen
	_near = nearest
	if _near_extra!=nearest_service:
		_near_extra=nearest_service
		changed=true
	_fly = flying
	_season = season
	_night = night
	_event = event_name
	_chart.position = -_player * RADAR_SCALE
	if shifted or changed:
		_ring.queue_redraw()
	if changed or (map_open and shifted):
		queue_redraw()

func notify(message: String) -> void:
	_message = message
	_timer = 0.0 if message.is_empty() else 2.25
	queue_redraw()

func prompt(line:String):
	if line==prompt_text:return
	prompt_text=line
	queue_redraw()

func speech(who:String,line:String):
	speaker=who
	speech_text=line
	speech_time=.0 if line.is_empty() else 4.39
	queue_redraw()

func _process(delta: float) -> void:
	if speech_time>.0:
		speech_time-=delta
		if speech_time<=.0:queue_redraw()
	if _timer > 0.0:
		_timer -= delta
		if _timer < 0.35:
			queue_redraw()

func toggle_map() -> void:
	map_open = not map_open
	if not map_open:field.active=false
	_hover = -1
	refresh_indoor()
	queue_redraw()
	map_changed.emit(map_open)

func _row(i: int) -> Rect2:
	return Rect2(766, 170 + i * 46, 468, 43)

func _hit(p: Vector2) -> int:
	if field.TOGGLE.has_point(p):return -4
	for i in range(3):
		if Rect2(769+154*i,593,149,40).has_point(p):return 10+i
	if CLOSE.has_point(p):
		return -2
	if EXIT.has_point(p):
		return -3
	for i in range(_places.size()):
		if _row(i).has_point(p) or p.distance_to(_markers[i]) <= 18:
			return i
	return -1

func _input(event: InputEvent) -> void:
	if not map_open or not (event is InputEventMouseMotion or event is InputEventMouseButton):
		return
	var m := event as InputEventMouse
	if interior!=null:
		indoor_plan.mouse(self,m,(m.position-_corner)/_hud_scale)
		return
	if field.active:
		field.mouse(self,event,(m.position - _corner) / _hud_scale)
		return
	var hit := _hit((m.position - _corner) / _hud_scale)
	if _hover != hit:
		_hover = hit
		queue_redraw()
	if event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT and event.pressed:
		get_viewport().set_input_as_handled()
		if hit == -4:
			field.enter(self)
		elif hit == -3:
			quit_game.emit()
		elif hit == -2:
			toggle_map()
		elif hit >= 10:
			service_travel.emit(hit-10)
		elif hit >= 0:
			toggle_map()
			travel.emit(hit)

func _point(i: int) -> Vector2:
	return Vector2(_places[i].x, _places[i].z)

func _paper_point(p: Vector2) -> Vector2:
	return PAPER.get_center() + (p - MAP_PIVOT) * MAP_SCALE

func _points(raw: Array, off: Vector2, factor: float, bound: Rect2) -> PackedVector2Array:
	var pts := PackedVector2Array()
	for entry in raw:
		var pt := off + Vector2(entry[0], entry[1]) * factor
		if bound.size.x > 0:
			pt = pt.clamp(bound.position, bound.end)
		if pts.is_empty() or pts[-1].distance_squared_to(pt) > 0.001:
			pts.append(pt)
	if pts.size() > 2 and pts[0].is_equal_approx(pts[-1]):
		pts.resize(pts.size()-1)
	return pts

func _poly(canvas: CanvasItem, raw: Array, off: Vector2, factor: float, fill: Color) -> void:
	var line := _points(raw, off, factor, Rect2())
	if line.size() >= 3 and not Geometry2D.triangulate_polygon(line).is_empty():
		canvas.draw_colored_polygon(line, fill)

func _draw_chart(canvas: CanvasItem, off: Vector2, factor: float, mini: bool) -> void:
	if not _ready_data:
		return
	_poly(canvas, _map_data.border, off, factor, Color("c5d7b7"))
	for water in _map_data.lakes:
		_poly(canvas, water, off, factor, Color("6aabb6"))
	var stadium: Array = _map_data.get("track", [])
	if stadium.size() == 2:
		_poly(canvas, stadium[0], off, factor, Color("ce805c"))
		_poly(canvas, stadium[1], off, factor, Color("93b284"))
	for rd in _map_data.roads:
		var line := _points(rd[1], off, factor, Rect2() if mini else PAPER.grow(-5))
		if line.size() > 1:
			canvas.draw_polyline(line, LINEN, clampf(rd[0] * factor, 1.2, 6.4), true)
	for line_data in _map_data.perimeter:
		var line:=_points(line_data,off,factor,Rect2())
		if line.size()>1:canvas.draw_polyline(line,Color("67746d"),1.2,true)
	for gate in _map_data.gates:
		var xy:=off+Vector2(gate[1],gate[2])*factor
		canvas.draw_circle(xy,3,LINEN)
		canvas.draw_circle(xy,2,ORANGE)
	for i in _map_data.buildings.size():
		var footprint:Array=_map_data.buildings[i]
		if footprint.is_empty():continue
		var tint:=Color("59817a")
		if evidence and not mini:tint=[Color("94999a"),Color("347987"),Color("cc521e")][int(_map_data.survey[i])]
		if field.active and not mini:tint=field.shade(_map_data.ids[i],tint)
		_poly(canvas, footprint, off, factor, tint)
	for parts in _map_data.get("voids",{}).values():
		for poly in parts:_poly(canvas,poly,off,factor,LINEN)

func _label(txt: String, at: Vector2, px: int, tint: Color, strong := false, width := -1.0, alignment := HORIZONTAL_ALIGNMENT_LEFT) -> void:
	draw_string(_bold if strong else _face, at, txt, alignment, width, px, tint)

func _panel(rect: Rect2, fill: Color, radius := 10) -> void:
	var style := StyleBoxFlat.new()
	style.bg_color = fill
	style.set_corner_radius_all(radius)
	draw_style_box(style, rect)

func _arrow(canvas: CanvasItem, origin: Vector2, angle: float, radius: float) -> void:
	for j in [0,1]:
		var points := PackedVector2Array()
		for delta in [Vector2(0,-1.12), Vector2(0.77,0.83), Vector2(0,0.52), Vector2(-0.77,0.83)]:
			points.append(origin + delta.rotated(angle) * (radius + 3 if j == 0 else radius))
		canvas.draw_colored_polygon(points, LINEN if j == 0 else ORANGE)

func _draw_ring() -> void:
	if not _ready_data:
		return
	var r := RADAR_R
	_ring.draw_arc(Vector2.ZERO, r+2, 0, TAU, 108, DEEP, 7, true)
	_ring.draw_arc(Vector2.ZERO, r-1, 0, TAU, 108, LINEN, 2.5, true)
	for i in range(_places.size()):
		var p := (_point(i) - _player) * RADAR_SCALE
		if p.length() > r-8 or p.length() < 15:
			continue
		_ring.draw_circle(p, 6, LINEN, true, -1, true)
		_ring.draw_circle(p, 4, INK, true, -1, true)
	_ring.draw_circle(NORTH*r, 13, DEEP, true, -1, true)
	_ring.draw_string(_bold, NORTH*r+Vector2(-5,5), "N", HORIZONTAL_ALIGNMENT_LEFT, -1, 14, LINEN)
	_arrow(_ring, Vector2.ZERO, -_heading, 11)

func _glyph(at: Vector2) -> void:
	# Stepped silhouette of the main building.
	draw_circle(at, 24, INK, true, -1, true)
	draw_line(at+Vector2(0,-17), at+Vector2(0,0), GOLD, 2, true)
	var line := PackedVector2Array()
	for pt in [Vector2(-17,9),Vector2(-17,0),Vector2(-7,0),Vector2(-7,-7),Vector2(-4,-7),Vector2(-4,-11),Vector2(4,-11),Vector2(4,-7),Vector2(7,-7),Vector2(7,0),Vector2(17,0),Vector2(17,9)]:
		line.append(at+pt)
	draw_polyline(line, LINEN, 2, true)
	for n in range(-3,4):
		draw_line(at+Vector2(n*4,3),at+Vector2(n*4,9),LINEN,1.6,true)
	draw_line(at+Vector2(-18,11),at+Vector2(18,11),GOLD,2,true)

func _sun(center: Vector2) -> void:
	if _night:
		draw_circle(center,9,GOLD,true,-1,true)
		draw_circle(center+Vector2(4,-4),8,INK,true,-1,true)
	else:
		draw_circle(center,6,GOLD,true,-1,true)
		for i in range(8):
			var dr := Vector2.from_angle(i*PI/4)
			draw_line(center+dr*9,center+dr*13,GOLD,2,true)

func _key(at: Vector2, k: String, label: String, wide: float = 31.0, dark := false) -> void:
	_panel(Rect2(at,Vector2(wide,26)), Color("ffffff26") if dark else Color("e0e9de"),5)
	_label(k,at+Vector2(0,19),15,LINEN if dark else INK,true,wide,HORIZONTAL_ALIGNMENT_CENTER)
	_label(label,at+Vector2(wide+8,19),15,LINEN if dark else INK)

func _draw() -> void:
	if not _ready_data or _places.is_empty():
		return
	var wh := size / _hud_scale
	if map_open:
		draw_rect(Rect2(Vector2.ZERO, size), Color("051f23a8"))
		draw_set_transform(_corner,0,Vector2.ONE*_hud_scale)
		if interior==null:_draw_atlas()
		else:indoor_plan.draw(self,interior)
		return
	draw_set_transform(Vector2.ZERO,0,Vector2.ONE*_hud_scale)
	_panel(Rect2(30,28,218,74), LINEN, 12)
	_glyph(Vector2(69,65))
	_label("HITWH   /   威海校区", Vector2(105,55),13,SAGE,true)
	var loc:String=["学子餐厅","快递前站","菜鸟驿站"][_near_extra] if _near_extra>=0 and _tour_name=="" else (_tour_name if _tour_name!="" else _places[_near].name)
	if interior!=null:
		loc=interior.active.record.title.split(" · ")[0]+"   "+interior.plan.floors[interior.level][0]
		_label(loc,Vector2(105,83),16,INK,true,136)
		var title:String="走廊"
		for rec in interior.plan.areas:
			if rec.id==interior.zone:title=rec.title
		var holding:String=interior.state.get("meal",interior.state.get("book","空餐盘" if interior.state.has("empty") else ""))
		if interior.state.has("table"):holding="餐盘已放在桌上"
		if not holding.is_empty():
			_panel(Rect2(30,wh.y-137,245,48),INK,10)
			_label(holding,Vector2(48,wh.y-106),16,GOLD,true,212)
		_panel(Rect2(30,wh.y-82,245,54),DEEP,10)
		_label(title,Vector2(48,wh.y-48),18,LINEN,true,208)
	else:_label(loc+("附近" if loc.length()<6 else ""),Vector2(105,83),14 if loc.length()>7 else 18,INK,true)
	_panel(Rect2(wh.x-228,28,198,49),INK,12)
	_sun(Vector2(wh.x-200,52))
	_label(_season,Vector2(wh.x-178,59),17,LINEN,true)
	draw_line(Vector2(wh.x-123,42),Vector2(wh.x-123,63),Color("ffffff55"),1)
	_label("飞行" if _fly else water_mode if not water_mode.is_empty() else "步行",Vector2(wh.x-104,59),17,LINEN,true)
	if _event != "" and _event != "日常":
		_panel(Rect2(wh.x-166,85,136,36), ORANGE, 10)
		_label(_event,Vector2(wh.x-166,109),16,LINEN,true,136,HORIZONTAL_ALIGNMENT_CENTER)
	var hints := Vector2(wh.x-636,wh.y-72)
	_panel(Rect2(hints,Vector2(606,46)),DEEP,10)
	_key(hints+Vector2(12,10),"WASD","移动",62,true)
	if interior!=null:_key(hints+Vector2(135,10),"F","交互",32,true)
	else:_key(hints+Vector2(135,10),"Tab","步行" if _fly else "飞行",41,true)
	_key(hints+Vector2(236,10),"V","视角",30,true)
	_key(hints+Vector2(322,10),"C","换装",30,true)
	_key(hints+Vector2(408,10),"B","地点",30,true)
	_key(hints+Vector2(494,10),"M","地图",30,true)
	draw_circle(wh*0.5,3.8,Color("112c3366"),true,-1,true)
	draw_circle(wh*0.5,2.3,Color("ffffffdd"),true,-1,true)
	if speech_time>.0:
		var wide:=_face.get_string_size(speech_text,HORIZONTAL_ALIGNMENT_LEFT,-1,20).x+60.
		var at:=Vector2((wh.x-wide)*.5,wh.y-193)
		var high:=not speaker.is_empty()
		_panel(Rect2(at,Vector2(wide,84 if high else 56)),DEEP,13)
		if high:_label(speaker,at+Vector2(29,29),16,GOLD,true)
		_label(speech_text,at+Vector2(29,61 if high else 35),20,LINEN)
	elif not prompt_text.is_empty():
		var wide:=_bold.get_string_size(prompt_text,HORIZONTAL_ALIGNMENT_LEFT,-1,17).x+43.
		var at:=Vector2((wh.x-wide)*.5,wh.y-154)
		_panel(Rect2(at,Vector2(wide,43)),DEEP,19)
		_label(prompt_text,at+Vector2(0,28),17,LINEN,true,wide,HORIZONTAL_ALIGNMENT_CENTER)
	if _timer > 0 and not _message.is_empty():
		var t := clampf(_timer/0.35,0,1)
		var width := _bold.get_string_size(_message,HORIZONTAL_ALIGNMENT_LEFT,-1,18).x+54
		var off := Vector2((wh.x-width)/2,55-12*t)
		_panel(Rect2(off,Vector2(width,46)),Color(INK,t*0.95),18)
		_label(_message,off+Vector2(0,29),18,Color(LINEN,t),true,width,HORIZONTAL_ALIGNMENT_CENTER)

func _draw_atlas() -> void:
	_panel(ATLAS,LINEN,18)
	_panel(PAPER,Color("e8ecdf"),12)
	for i in range(1,12):
		var x := PAPER.position.x+i*MAP_SCALE*100
		draw_line(Vector2(x,79),Vector2(x,820),Color("a2bdaa60"),1)
	for i in range(1,17):
		var y := PAPER.position.y+i*MAP_SCALE*100
		draw_line(Vector2(194,y),Vector2(726,y),Color("a2bdaa60"),1)
	_draw_chart(self,PAPER.get_center()-MAP_PIVOT*MAP_SCALE,MAP_SCALE,false)
	var north := Vector2(683,128)
	draw_circle(north,24,LINEN,true,-1,true)
	draw_line(north-NORTH*15,north+NORTH*17,INK,2,true)
	draw_line(north,north+NORTH*17,ORANGE,4,true)
	_label("N",north+NORTH*30+Vector2(-6,5),15,INK,true)
	var scale_at := Vector2(215,141)
	draw_line(scale_at,scale_at+Vector2(200*MAP_SCALE,0),INK,4)
	draw_line(scale_at,scale_at+Vector2(100*MAP_SCALE,0),SAGE,4)
	_label("200 m",scale_at+Vector2(0,-10),14,INK,true)
	if field.active:
		field.draw(self)
		return
	field._button(self,field.TOGGLE,"F    实拍缺口",_hover==-4)
	if evidence:
		_panel(Rect2(199,163,183,101),LINEN,8)
		for i in range(3):
			draw_circle(Vector2(219,184+29*i),6,[Color("cc521e"),Color("347987"),Color("94999a")][i])
			_label(["影像重点建模","轮廓与简化立面","仅作体量参考"][i],Vector2(236,190+29*i),16,INK,true)
	
	_label("© OpenStreetMap contributors (ODbL)",Vector2(205,813),13,INK)
	var player := _paper_point(_player).clamp(PAPER.position+Vector2(12,12),PAPER.end-Vector2(12,12))
	var occupied := false
	for i in range(_places.size()):
		var pin := _markers[i]
		var active := i == _hover
		var exact := _paper_point(_point(i))
		if exact.distance_to(pin) > 15:
			draw_line(exact,pin,INK,2,true)
		var here := player.distance_to(pin) < 22.0
		occupied = occupied or here
		draw_circle(pin,17 if active else 15,LINEN,true,-1,true)
		draw_circle(pin,15 if active else 13,ORANGE if active or here else INK,true,-1,true)
		if here:
			var direction := Vector2.UP.rotated(-_heading)
			var tangent := direction.orthogonal()
			draw_colored_polygon(PackedVector2Array([pin + direction*26, pin + direction*15 + tangent*6, pin + direction*15 - tangent*6]), ORANGE)
		_label(str(i+1),pin+Vector2(-12,5),15,LINEN,true,24,HORIZONTAL_ALIGNMENT_CENTER)
	if not occupied:
		_arrow(self,player,-_heading,10)
	_label("HITWH    /    校园导览",Vector2(770,105),15,SAGE,true)
	_label("快速前往",Vector2(768,148),29,INK,true)
	_label("点击地点或按 1–9",Vector2(938,145),15,SAGE)
	_label("直线距离",Vector2(1158,145),15,SAGE)
	_panel(CLOSE, Color("f0dfd0") if _hover==-2 else Color("e7ede4"),22)
	for k in [-1,1]:
		draw_line(CLOSE.get_center()+Vector2(-7,k*7),CLOSE.get_center()+Vector2(7,-k*7),INK,2,true)
	for i in range(_places.size()):
		var row := _row(i)
		var v := row.position
		var active := _hover == i
		if active or _near == i:
			_panel(row,INK if active else Color("e1ebdf"),8)
		draw_circle(v+Vector2(23,21),13,ORANGE if active else INK,true,-1,true)
		_label(str(i+1),v+Vector2(12,26),15,LINEN,true,22,HORIZONTAL_ALIGNMENT_CENTER)
		_label(_places[i].name,v+Vector2(53,28),18,LINEN if active else INK,true)
		var metres := roundi(_point(i).distance_to(_player))
		_label("%d m" % metres,v+Vector2(333,27),16,LINEN if active else SAGE,false,116,HORIZONTAL_ALIGNMENT_RIGHT)
	draw_line(Vector2(768,592),Vector2(1232,592),Color("c8d7cd"),1)
	for i in range(3):
		var hot:=_hover==10+i
		var at:=Vector2(769+154*i,596)
		_panel(Rect2(at,Vector2(148,36)),INK if hot else Color("e0e9de"),7)
		_label(["0  学子餐厅","P  邮政与京东","P  菜鸟驿站"][i],at+Vector2(0,24),16,LINEN if hot else INK,true,148,HORIZONTAL_ALIGNMENT_CENTER)
	_key(Vector2(770,643),"WASD","移动",60)
	_key(Vector2(933,643),"Tab","飞行切换",40)
	_key(Vector2(1095,643),"Shift","加速",49)
	_key(Vector2(770,682),"Space","跳跃 / 升高",54)
	_key(Vector2(933,682),"Q","下降")
	_key(Vector2(1095,682),"R","回到起点")
	_key(Vector2(770,721),"T","切换季节")
	_key(Vector2(933,721),"N","昼夜切换")
	_key(Vector2(1095,721),"E","活动布置")
	_label("C 换装   V 视角   L 画质   H 界面   I 同学   Z 招手   X 跳舞",Vector2(770,770),14,SAGE)
	_label("J 故事   F / G 互动   K 资料   F3 帧时间   F4 降雪   O 远景",Vector2(770,793),14,SAGE)
	_label("B  地点     M  关闭地图     地图中按 V 查看依据",Vector2(770,816),14,SAGE)
	_panel(EXIT, ORANGE if _hover == -3 else Color("eee5d9"),8)
	_label("退出漫游",Vector2(1106,805),16,LINEN if _hover == -3 else INK,true,122,HORIZONTAL_ALIGNMENT_CENTER)
