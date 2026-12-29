extends Control
## Independent modal. All pointing and drawing share one logical canvas.
const Catalog := preload("res://scripts/puzzle_catalog.gd")
const Board := preload("res://scripts/puzzle_board.gd")
const Session := preload("res://scripts/puzzle_session.gd")
const Tiles := preload("res://scripts/puzzle_tiles.gd")
const INK := Color("143f40")
const TEAL := Color("336965")
const SAGE := Color("526f69")
const PAPER := Color("fffaf0")
const MINT := Color("e4eee6")
const RED := Color("b44b2d")
const CLOSE := Rect2(1260,100,52,52)
const PREVIEW := Rect2(350,718,210,52)
const HINT := Rect2(843,646,148,58)
const UNDO := Rect2(1000,646,148,58)
const RESET := Rect2(1157,646,148,58)
const EXIT := Rect2(1080,734,225,58)
const NEXT := Rect2(843,646,305,58)
const DIRS := {KEY_LEFT:Vector2i.LEFT, KEY_UP:Vector2i.UP, KEY_DOWN:Vector2i.DOWN, KEY_RIGHT:Vector2i.RIGHT}

var session: Session
var board: Board:
	get: return session.board
var selected := -1
var cursor := -1
var preview := false
var confirming := false
var message := ""
var hover := Vector2(-1,-1)
var _pressed := -1
var _at := Vector2.ZERO
var _scale := 1.
var _offset := Vector2.ZERO
var _face := preload("res://scripts/campus_font.gd").get_face(430)
var _bold := preload("res://scripts/campus_font.gd").get_face(660)
var before := ""
var motion := 0.

func _ready():
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	z_index = 32
	resized.connect(_layout)
	_layout()

func _layout():
	_scale = maxf(.01,minf(size.x/1440.,size.y/900.))
	_offset = (size-Vector2(1440,900)*_scale)*.5
	_pressed = -1
	queue_redraw()

func _process(dt: float):
	if session.hint.pending:
		session.hint.advance()
		if not session.hint.pending: _show_tip()
	if motion>0.:
		motion = maxf(0.,motion-dt/.15)
		queue_redraw()

func area() -> Rect2:
	match board.id:
		Catalog.BOOKS: return Rect2(243,176,424,530)
		Catalog.PHOTO: return Rect2(140,220,630,420)
	return Rect2(197,187,516,516)

func cell(index: int, span := Vector2i.ONE) -> Rect2:
	var a := area()
	var unit := a.size/Vector2(board.width,board.height)
	return Rect2(a.position+Vector2(board.pos(index))*unit, Vector2(span)*unit)

func _index(p: Vector2) -> int:
	var a := area()
	if not a.has_point(p): return -1
	var uv := (p-a.position)/a.size
	return floori(uv.x*board.width)+floori(uv.y*board.height)*board.width

func tab(i: int) -> Rect2:
	return Rect2(843+157*i,248,148,56)

func _clear_selection():
	selected = -1
	_pressed = -1
	cursor = -1
	confirming = false
	preview = false
	motion = 0.
	message = ""
	session.hint.cancel()
	queue_redraw()

func _play(move: Vector2i):
	var old := board.cells
	if session.play(move):
		before = old
		_clear_selection()
		motion = 1.
	else:
		message = "这个方向挪不动，先给它留出空位。" if board.id==Catalog.BOOKS else "只能移动紧邻空格的数字。"
	queue_redraw()

func _show_tip():
	var tip := session.hint.answer
	if tip==Board.NONE:
		message = "可以撤销上一步，或重置这一局。"
	else:
		var a := board.pos(tip.x)+Vector2i.ONE
		var b := board.pos(tip.y)+Vector2i.ONE
		match board.id:
			Catalog.BOOKS:
				var arrow := ["左","上","下","右"][Board.DIRECTIONS.find(b-a)] as String
				selected = tip.x
				message = "把框出的书箱向"+arrow+"移一格。"
			Catalog.EIGHT: message = "把数字 "+board.cells[tip.x]+" 滑进空格。"
			Catalog.LIGHTS: message = "按第 %d 行第 %d 列的灯。"%[a.y,a.x]
			Catalog.PHOTO:
				selected = tip.x
				message = "已选一片，再点第 %d 行第 %d 列。"%[b.y,b.x]
	queue_redraw()

func _action(action: String):
	_pressed = -1
	if action!="reset": confirming = false
	var solved := board.won(board.cells)
	match action:
		"hint":
			if solved or session.hint.pending: return
			_clear_selection()
			session.hint.request()
			if not session.hint.pending: _show_tip()
		"undo":
			if session.undo(): _clear_selection()
		"reset":
			if not confirming and not solved and not board.history.is_empty():
				_clear_selection()
				confirming = true
				message = "再按一次重置，将从本关开局重玩。"
			else:
				session.reset()
				_clear_selection()
		"preview":
			preview = not preview
			selected = -1
			message = ""
			session.hint.cancel()
		"next":
			if not solved: return
			session.choose((board.level+1)%session.game.levels.size())
			_clear_selection()
	queue_redraw()

func _choose(index: int):
	session.choose(index)
	_clear_selection()

func _tap(i: int):
	if i<0 or preview or board.won(board.cells): return
	confirming = false
	message = ""
	if session.hint.pending: session.hint.cancel()
	var state := board.cells
	match board.id:
		Catalog.EIGHT:
			if state[i]!="0": _play(Vector2i(i,state.find("0")))
		Catalog.LIGHTS: _play(Vector2i(i,i))
		Catalog.PHOTO:
			if selected<0 or i==selected: selected = -1 if selected==i else i
			else: _play(Vector2i(selected,i))
		Catalog.BOOKS:
			if state[i]!=".":
				var anchor := state.find(state[i])
				selected = -1 if anchor==selected else anchor
			elif selected>=0:
				# An empty square along the selected edge means one step.
				var rect := Rect2i(board.pos(selected),Board.box_size(state[selected]))
				for delta in Board.DIRECTIONS:
					if rect.has_point(board.pos(i)-delta):
						_play(Vector2i(selected,board.offset(selected,delta)))
						return
				message = "先选书箱，再点击紧靠它的空位。"
	if session.hint.answer!=Board.NONE and selected!=session.hint.answer.x: session.hint.cancel()
	queue_redraw()

func _arrow(delta: Vector2i):
	if preview or board.won(board.cells): return
	if board.id==Catalog.EIGHT:
		var hole := board.cells.find("0")
		var from := board.offset(hole,delta)
		if from!=-1: _play(Vector2i(from,hole))
	elif board.id==Catalog.BOOKS and selected>=0:
		var to := board.offset(selected,delta)
		var previous := board.cells
		_play(Vector2i(selected,to))
		if previous!=board.cells and not board.won(board.cells):
			selected = to
			cursor = to
	else:
		if cursor<0: cursor = 0
		else:
			var next := board.offset(cursor,delta)
			if next>=0: cursor = next
	queue_redraw()

func _key(key: int):
	_pressed = -1
	if key!=KEY_R and confirming:
		confirming = false
		message = ""
	if key in DIRS:
		_arrow(DIRS[key])
	elif key>=KEY_1 and key<=KEY_3:
		_choose(key-KEY_1)
	elif key in [KEY_ENTER,KEY_KP_ENTER,KEY_SPACE]:
		if board.won(board.cells): _action("next")
		elif preview: _action("preview")
		elif cursor>=0: _tap(cursor)
		elif selected>=0: _tap(selected)
		else: cursor = 0
	elif key==KEY_H: _action("hint")
	elif key==KEY_U: _action("undo")
	elif key==KEY_R: _action("reset")
	elif key==KEY_P and board.id==Catalog.PHOTO: _action("preview")
	elif key==KEY_TAB: _choose((board.level+1)%session.game.levels.size())
	queue_redraw()

func _press(p: Vector2) -> bool:
	_pressed = -1
	if CLOSE.has_point(p) or EXIT.has_point(p): return true
	for i in session.game.levels.size():
		if tab(i).has_point(p):
			_choose(i)
			return false
	if board.id==Catalog.PHOTO and PREVIEW.has_point(p):
		_action("preview")
	elif RESET.has_point(p):
		_action("reset")
	elif board.won(board.cells):
		if NEXT.has_point(p): _action("next")
	elif HINT.has_point(p): _action("hint")
	elif UNDO.has_point(p): _action("undo")
	elif not preview:
		_pressed = _index(p)
		_at = p
	return false

func _release(p: Vector2):
	var start := _pressed
	_pressed = -1
	if start<0: return
	confirming = false
	var end := _index(p)
	var diff := p-_at
	if board.id==Catalog.BOOKS and diff.length()>23. and board.cells[start]!=".":
		var delta := Vector2i(signi(int(diff.x)),0) if absf(diff.x)>absf(diff.y) else Vector2i(0,signi(int(diff.y)))
		var anchor := board.cells.find(board.cells[start])
		selected = anchor
		_play(Vector2i(anchor,board.offset(anchor,delta)))
	elif board.id==Catalog.PHOTO and end>=0 and start!=end:
		_play(Vector2i(start,end))
	elif start==end: _tap(start)

# Return true only when requesting closure. The host consumes every event.
func handle(ev: InputEvent) -> bool:
	if ev is InputEventKey and ev.pressed and not ev.echo:
		if ev.keycode==KEY_ESCAPE: return true
		_key(ev.keycode)
	if ev is InputEventMouse:
		hover = (ev.position-_offset)/_scale
		cursor = -1
		queue_redraw()
		if ev is InputEventMouseButton and ev.button_index==MOUSE_BUTTON_LEFT:
			if ev.pressed: return _press(hover)
			_release(hover)
	return false

func box(r: Rect2, fill: Color, radius: int = 10, edge := Color.TRANSPARENT, line := 2):
	var style := StyleBoxFlat.new()
	style.bg_color = fill
	style.set_corner_radius_all(radius)
	if edge.a>0:
		style.border_color = edge
		style.set_border_width_all(line)
	draw_style_box(style,r)

func text(label: String, at: Vector2, px: int, ink: Color, strong := false, w := -1.):
	draw_string(_bold if strong else _face,at,label,HORIZONTAL_ALIGNMENT_CENTER if w>0 else HORIZONTAL_ALIGNMENT_LEFT,w,px,ink)

func _button(rect: Rect2, label: String, primary := false, disabled := false):
	var hot := rect.has_point(hover) and not disabled
	var fill := TEAL if hot and primary else INK if primary else Color("ceded3") if hot else MINT
	box(rect,fill,10)
	text(label,rect.position+Vector2(0,rect.size.y*.5+7),20,Color("8e9e94") if disabled else PAPER if primary else INK,true,rect.size.x)

func _draw():
	draw_rect(Rect2(Vector2.ZERO,size),Color("051c22ba"))
	draw_set_transform(_offset,0.,Vector2.ONE*_scale)
	box(Rect2(94,70,1252,780),Color("061f22ab"),24)
	box(Rect2(94,60,1252,780),PAPER,24)
	Tiles.draw(self)
	var game := session.game
	var solved := board.won(board.cells)
	_button(CLOSE,"×")
	text(game.site,Vector2(843,135),19,TEAL,true)
	text(game.title,Vector2(841,208),47,INK,true)
	for i in game.levels.size():
		var rect := tab(i)
		var active: bool = i==board.level
		box(rect,INK if active else MINT if rect.has_point(hover) else PAPER,10,INK if active else Color("bccfc2"))
		var mark := "%02d"%(i+1)
		if session.best(i)>0: mark = "✓"
		text(mark+"   "+game.levels[i],rect.position+Vector2(0,35),19,PAPER if active else INK,true,rect.size.x)
	text(game.goal,Vector2(843,366),23,INK,true)
	var lines: PackedStringArray = game.help.split("\n")
	for i in lines.size(): text(lines[i],Vector2(843,409+i*32),20,SAGE)
	draw_line(Vector2(843,471),Vector2(1305,471),Color("cdd7c9"),1.5,true)
	text("步数",Vector2(843,516),18,SAGE)
	text(str(board.history.size()),Vector2(909,518),28,INK,true)
	text("最佳",Vector2(1090,516),18,SAGE)
	var record := session.best(board.level)
	text(str(record) if record else "—",Vector2(1156,518),28,INK,true)
	var msg := message
	if session.hint.pending: msg = "正在找下一步…"
	if preview and not solved: msg = "原图对照中，再按 P 返回拼图。"
	if msg.is_empty():
		if board.id==Catalog.BOOKS and selected>=0: msg = "点箭头或按方向键。再选一次可松开。"
		elif board.id==Catalog.PHOTO and selected>=0: msg = "再选一片，交换这两片的位置。"
		else: msg = "卡住了？按 H 看下一步。"
	if solved: msg = "已完成！本关共用 %d 步。"%board.history.size()
	box(Rect2(843,552,462,72),Color("f7e7c9") if solved or confirming else Color("f1efe4"),12)
	text(msg,Vector2(843,596),19,RED if solved or confirming else TEAL,true,462)
	if solved:
		_button(NEXT,"下一关    Enter" if board.level<game.levels.size()-1 else "回到首关    Enter",true)
		_button(RESET,"重玩   R")
	else:
		_button(HINT,"提示   H",true)
		_button(UNDO,"撤销   U",false,board.history.is_empty())
		_button(RESET,"确认重置" if confirming else "重置   R")
	draw_circle(Vector2(852,763),5,RED if session.store.write_failed else TEAL)
	text("仅本次有效" if session.store.write_failed else "进度自动保存",Vector2(868,770),17,SAGE)
	_button(EXIT,"返回漫游    Esc",true)
