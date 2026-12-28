extends Control
## Browsable destination index. Each marker describes an arrival viewpoint.
## The parent controls B/Escape and mouse capture, and performs the actual travel.
signal changed(open: bool)
signal visit(index: int)

const TITLES := ["北区生活", "花园水岸", "校门", "宿舍", "实景核对", "校园漫游", "影像机位", "教学区", "进楼"]
const INK := Color("143f40")
const PAPER := Color("fffaf0")
const DIM := Color("526f69")
const DIVIDER := Color("d7dece")
const BURNT := Color("ce502a")
const PALE := Color("e7ede0")
const GOLD := Color("ffca84")
const SHEET := Rect2(83, 46, 1274, 808)
const MAP := Rect2(102, 65, 516, 716)
const CROSS := Rect2(1276, 77, 47, 47)
const GO := Rect2(1181, 714, 137, 49)
const SCALE := 0.421
const PIVOT := Vector2(-205, -320)
const NORTH := Vector2(-0.43837, -0.89879)

var opened := false
var links:Dictionary={}
var _tour: Array = []
var _buckets := []
var _current := 0
var _index := 0
var _hover := -1
var _normal := SystemFont.new()
var _bold := SystemFont.new()
var _pins: Array[Vector2] = []
var _fit := 1.0
var _offset := Vector2.ZERO
var _source: Dictionary
var _chart: Array = []
var _rows := 0
var _cols := 2
var _pitch := 54.0

func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	z_index = 25
	hide()
	for face in [_normal, _bold]:
		face.font_names = PackedStringArray(["PingFang SC","Hiragino Sans GB","STHeiti","Microsoft YaHei UI", "Microsoft YaHei", "Noto Sans CJK SC"])
		face.antialiasing = TextServer.FONT_ANTIALIASING_GRAY
	_bold.font_weight = 660
	resized.connect(_layout)
	_layout()

func _layout() -> void:
	_fit = maxf(.01, minf(size.x/1440.0, size.y/900.0))
	_offset = (size - Vector2(1440,900)*_fit)*.5
	queue_redraw()

func setup(data: Dictionary) -> void:
	_source = data.map
	_tour = data.get("tour",[])
	_buckets.clear()
	for g in TITLES.size():_buckets.append([])
	for i in range(_tour.size()):
		var g := int(_tour[i].group)
		if g>=0 and g<TITLES.size():
			_buckets[g].append(i)
	select_group(0)
	if opened:
		_build_chart()

func toggle() -> void:
	opened = not opened
	_hover = -1
	if opened:
		_build_chart()
	visible = opened
	queue_redraw()
	changed.emit(opened)

func _count() -> int:
	return _buckets[_current].size()

func _entry(i: int) -> Dictionary:
	return _tour[_buckets[_current][i]]

func _at(p: Vector2) -> Vector2:
	return MAP.get_center() + (p-PIVOT)*SCALE

func _anchor(i: int) -> Vector2:
	var rec := _entry(i)
	return _at(Vector2(rec.x, rec.z))

func _heading(i: int) -> Vector2:
	return Vector2.UP.rotated(-float(_entry(i).get("yaw",0.0)))

func _octant(i: int) -> String:
	var angle := NORTH.angle_to(_heading(i))
	return ["北","东北","东","东南","南","西南","西","西北"][posmod(roundi(angle*4.0/PI),8)]

func select_group(idx: int) -> void:
	_current = posmod(idx, TITLES.size())
	_index = 0
	_hover = -1
	_cols = 1 if _count() <= 7 else 2
	_rows = ceili(float(_count())/_cols)
	_pitch = clampf(464.0/maxi(_rows,1),44,96)
	_pins.clear()
	for i in range(_count()):
		var p := _anchor(i)
		var best := p.clamp(MAP.position+Vector2(18,18), MAP.end-Vector2(18,18))
		# Deterministic spiral packing. Draw a leader back to the exact point.
		for q in range(400):
			var ok := true
			for prev in _pins:
				if best.distance_squared_to(prev)<33*33:
					ok = false
					break
			if ok:
				break
			best = (p+Vector2.from_angle(q*2.399963)*sqrt(q+1.0)*8).clamp(MAP.position+Vector2(18,18),MAP.end-Vector2(18,18))
		_pins.append(best)
	queue_redraw()

func _accept() -> void:
	if _count() == 0:
		return
	var id: int = _buckets[_current][_index]
	toggle()
	visit.emit(id)

func _tab(index: int) -> Rect2:
	var interval:=675.0/TITLES.size()
	return Rect2(650+index*interval,159,interval-5,50)

func _card(i: int) -> Rect2:
	return Rect2(650+(i%_cols)*339,224+floorf(float(i)/_cols)*_pitch,669 if _cols==1 else 330,_pitch-5)

func _hit(pt: Vector2) -> int:
	if CROSS.has_point(pt):
		return -2
	if GO.has_point(pt):
		return -3
	for i in range(TITLES.size()):
		if _tab(i).has_point(pt):
			return -4-i
	for i in range(_count()):
		if _card(i).has_point(pt) or pt.distance_to(_pins[i])<=16.5:
			return i
	return -1

func _input(event: InputEvent) -> void:
	if not opened:
		return
	if event is InputEventKey:
		if not event.pressed:
			return
		var total := _count()
		var step := 0
		match event.keycode:
			KEY_1,KEY_2,KEY_3,KEY_4,KEY_5,KEY_6,KEY_7,KEY_8,KEY_9:select_group(event.keycode-KEY_1)
			KEY_TAB:select_group(_current+(-1 if event.shift_pressed else 1))
			KEY_PAGEUP: select_group(_current-1)
			KEY_PAGEDOWN: select_group(_current+1)
			KEY_LEFT: step=-1
			KEY_RIGHT: step=1
			KEY_UP: step=-_cols
			KEY_DOWN: step=_cols
			KEY_ENTER, KEY_KP_ENTER:
				if not event.echo:
					_accept()
			_: return
		if total>0 and step!=0:
			if step==2 and _index+2>=total:
				if _index+2==total and total%2==1:
					_index=total-1
				else:
					_index=mini(_index%2,total-1)
			elif step==-2 and _index<2:
				_index=mini((ceili(total*.5)-1)*2+_index,total-1)
			else:
				_index=posmod(_index+step,total)
			_hover=-1
			queue_redraw()
		get_viewport().set_input_as_handled()
	elif event is InputEventMouse:
		var hit := _hit((event.position-_offset)/_fit)
		if hit!=_hover:
			_hover=hit
			if hit>=0:
				_index=hit
			queue_redraw()
		if event is InputEventMouseButton and event.pressed:
			match event.button_index:
				MOUSE_BUTTON_LEFT:
					if hit==-2:
						toggle()
					elif hit<=-4:
						select_group(-4-hit)
					elif hit>=0 or hit==-3:
						_accept()
				_: return
			get_viewport().set_input_as_handled()

func _shape(raw: Array, color: Color, width := 0.0) -> void:
	var line := PackedVector2Array()
	for item in raw:
		var p := _at(Vector2(item[0],item[1])).clamp(MAP.position+Vector2.ONE*3,MAP.end-Vector2.ONE*3)
		if line.is_empty() or line[-1].distance_squared_to(p)>.0001:
			line.append(p)
	if width==0:
		if line.size()>2 and line[0].is_equal_approx(line[-1]):
			line.resize(line.size()-1)
		if line.size()<3 or Geometry2D.triangulate_polygon(line).is_empty():
			return
	elif line.size()<2:
		return
	_chart.append([line,color,width])

func _build_chart() -> void:
	_chart.clear()
	_shape(_source.get("border",[]),Color("bfd3ad"))
	for lake in _source.get("lakes",[]):
		_shape(lake,Color("68a8b7"))
	var track: Array = _source.get("track",[])
	if track.size()==2:
		_shape(track[0],Color("c57d5e"))
		_shape(track[1],Color("93b57f"))
	for road in _source.get("roads",[]):
		_shape(road[1],PAPER,clampf(float(road[0])*SCALE,1.2,6.2))
	for f in _source.get("perimeter",[]):
		_shape(f,Color("72907a"),1.2)
	for building in _source.get("buildings",[]):
		_shape(building,Color("608681"))
	for parts in _source.get("voids",{}).values():
		for poly in parts:_shape(poly,PAPER)

func _panel(rect: Rect2, color: Color, radius := 8) -> void:
	var panel := StyleBoxFlat.new()
	panel.set_corner_radius_all(radius)
	panel.bg_color=color
	draw_style_box(panel,rect)

func _text(s: String, p: Vector2, px: int, color: Color, bold := false, w := -1.0, align := HORIZONTAL_ALIGNMENT_LEFT) -> void:
	var font := _bold if bold else _normal
	if w>0 and font.get_string_size(s,HORIZONTAL_ALIGNMENT_LEFT,-1,px).x>w:
		while s.length()>1 and font.get_string_size(s+"…",HORIZONTAL_ALIGNMENT_LEFT,-1,px).x>w:
			s = s.left(s.length()-1)
		s += "…"
	draw_string(font,p,s,align,w,px,color)

func _pin(n: int, p: Vector2, fill: Color, active: bool) -> void:
	if active:
		draw_circle(p,19,PAPER,true,-1,true)
	draw_circle(p,16 if active else 14,fill,true,-1,true)
	_text("%02d"%(n+1),p+Vector2(-13,5),14,PAPER,true,26,HORIZONTAL_ALIGNMENT_CENTER)

func _atlas() -> void:
	_panel(MAP, Color("e8ecde"),11)
	for i in range(1,13):
		var x := MAP.position.x+i*100*SCALE
		draw_line(Vector2(x,69),Vector2(x,777),DIVIDER,1.)
	for i in range(1,17):
		var y := MAP.position.y+i*100*SCALE
		draw_line(Vector2(106,y),Vector2(614,y),DIVIDER,1.)
	for piece in _chart:
		if piece[2]>0:
			draw_polyline(piece[0],piece[1],piece[2],true)
		else:
			draw_colored_polygon(piece[0],piece[1])
	var scale_at := Vector2(128,128)
	draw_line(scale_at,scale_at+Vector2(200*SCALE,0),INK,4)
	draw_line(scale_at,scale_at+Vector2(100*SCALE,0),DIM,4)
	_text("200 m",scale_at+Vector2(0,-10),14,INK,true)
	var center := Vector2(567,131)
	draw_circle(center,24,PAPER,true,-1,true)
	draw_line(center-NORTH*16,center+NORTH*16,INK,2,true)
	draw_line(center,center+NORTH*16,BURNT,4,true)
	_text("N",center+NORTH*32+Vector2(-6,5),14,INK,true)
	for i in _count():
		var pt := _anchor(i)
		if pt.distance_to(_pins[i])>14:
			draw_line(pt,_pins[i],BURNT if i==_index else INK,1.4,true)
			draw_circle(pt,3,BURNT if i==_index else INK,true,-1,true)
	for i in _count():
		if i!=_index:
			draw_circle(_pins[i],16,PAPER,true,-1,true)
			_pin(i,_pins[i],INK,false)
	if _count()>0:
		var at := _anchor(_index)
		var forward := _heading(_index)
		var cone := PackedVector2Array([at])
		for j in 15:
			var v := at+forward.rotated((j-7)*.070)*48.
			cone.append(v.clamp(MAP.position+Vector2.ONE*3,MAP.end-Vector2.ONE*3))
		draw_colored_polygon(cone,Color("d954284e"))
		draw_line(at,(at+forward*36).clamp(MAP.position,MAP.end),BURNT,1.9,true)
		_pin(_index,_pins[_index],BURNT,true)
	_text("© OpenStreetMap contributors (ODbL)",Vector2(113,817),13,DIM)
	draw_circle(Vector2(512,812),6,BURNT,true,-1,true)
	_text("抵达位置",Vector2(528,817),14,DIM)

func _draw() -> void:
	if not opened:
		return
	draw_rect(Rect2(Vector2.ZERO,size),Color("09272ae0"))
	draw_set_transform(_offset,0,Vector2.ONE*_fit)
	_panel(SHEET,PAPER,17)
	_atlas()
	_text("HITWH   /   威海校区",Vector2(651,94),15,DIM,true)
	_text("校园地点索引",Vector2(649,137),32,INK,true)
	var help:="本组 %d 处    /    全部 %d 处"%[_count(),_tour.size()]
	if _current==6:help="K 取景对照    ·    机位为估计值"
	if _current==8:help="到达门外后按 F 开门，步行进入。M 查看楼层图"
	_text(help,Vector2(876,134),16,DIM)
	_panel(CROSS,Color("f2decd") if _hover==-2 else PALE,24)
	for side in [-1,1]:
		draw_line(CROSS.get_center()+Vector2(-7,7*side),CROSS.get_center()+Vector2(7,-7*side),INK,2.,true)
	for i in range(TITLES.size()):
		var tab := _tab(i)
		var here := i==_current
		var tint := PAPER if here else INK
		_panel(tab,INK if here else (Color("dce7d8") if _hover==-4-i else PALE))
		_text(str(i+1),tab.position+Vector2(1,30),13,GOLD if here else DIM,true,15,HORIZONTAL_ALIGNMENT_CENTER)
		_text(TITLES[i],tab.position+Vector2(14,30),13,tint,true,tab.size.x-14,HORIZONTAL_ALIGNMENT_CENTER)
	for i in _count():
		var rect := _card(i)
		var at := rect.position
		var y := rect.size.y*.5
		var selected := i==_index
		if selected:
			_panel(rect,Color("f7e6d4"))
		else:
			draw_line(at+Vector2(3,rect.size.y+1),rect.end+Vector2(-3,1),DIVIDER,1)
		_pin(i,at+Vector2(23,y),BURNT if selected else INK,false)
		var item := _entry(i)
		if _cols == 1:
			_text(item.name,at+Vector2(50,y+6),19,INK,true,186)
			_text(item.hint,at+Vector2(245,y+6),16,DIM,false,411)
		elif _pitch >= 57:
			_text(item.name,at+Vector2(50,y-3),18,INK,true,267)
			_text(item.hint,at+Vector2(50,y+18),14,DIM,false,267)
		else:
			_text(item.name,at+Vector2(50,y+6),17,INK,true,265)
	if _count()==0:
		_text("这个分组还没有地点。",Vector2(654,263),19,DIM)
	else:
		_panel(Rect2(650,699,669,77),PALE,9)
		_text(_entry(_index).name,Vector2(666,728),19,INK,true,354)
		var badge:="K  看资料" if links.has(_entry(_index).id) else "面向"+_octant(_index)
		_text(badge,Vector2(1044,728),16,BURNT if links.has(_entry(_index).id) else DIM,true,104,HORIZONTAL_ALIGNMENT_RIGHT)
		_text(_entry(_index).hint,Vector2(666,755),16,DIM,false,490)
		_panel(GO,BURNT if _hover==-3 else INK,8)
		_text("前往  ↗",GO.position+Vector2(0,31),19,PAPER,true,137,HORIZONTAL_ALIGNMENT_CENTER)
	_text("方向键   选择       回车   前往       1–9 / Tab   切换分类       B / Esc   返回",Vector2(651,816),16,DIM)
