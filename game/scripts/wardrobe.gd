extends Control
## Changes live on a separate skeleton until the player accepts. All controls
## share a single rectangular hit map at any logical or window resolution.
signal changed(open:bool)
signal accepted(style:Dictionary,stored:bool)

const INK:=Color("143f40")
const SAGE:=Color("526f69")
const DEEP:=Color("0e3738")
const PAPER:=Color("fffaf0")
const PALE:=Color("e8ede2")
const LINE:=Color("d4dece")
const ORANGE:=Color("c6532b")
const MINT:=Color("dbe9dd")
const LABELS:={"form":"体型","face":"脸型","height":"身高","hair":"发型","shirt":"上装","lower":"下装","shoe":"鞋履","frames":"眼镜","extra":"头饰","bag":"背包","badge":"挂证","complexion":"肤色","dye":"发色","jacket":"上装","bottom":"下装","accent":"点缀","shoes":"鞋履","pack":"背包"}
const PAGES:=["搭配库","外形","衣服","配饰","配色"]
const SECTIONS:=[[],["form","face","height","hair"],["shirt","lower","shoe"],["frames","extra","bag","badge"],["complexion","dye","jacket","bottom","accent","shoes","pack"]]
const MODES:=["站立","招手","走路","跳舞"]
const CLOSE:=Rect2(1279,77,48,48)
const PANEL:=Rect2(83,46,1274,808)
const FITTING:=Rect2(102,65,506,770)
const DISPLAY:=Rect2(106,112,498,624)
const ZOOM:=Rect2(472,87,114,40)
const APPLY:=Rect2(1146,758,177,55)
const RESET:=Rect2(649,758,115,55)
const SHUFFLE:=Rect2(778,758,115,55)
const CANCEL:=Rect2(1030,758,103,55)
var store
var opened:=false
var _lens
var _previews:={}
var page:=0
var current:=0
var row:=0
var draft:Dictionary
var _face:=SystemFont.new()
var _bold:=SystemFont.new()
var _hover:=""
var _turning:=false
var _scale:=1.
var _offset:=Vector2.ZERO
var _rng:=RandomNumberGenerator.new()

func _ready():
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter=Control.MOUSE_FILTER_IGNORE
	z_index=27
	hide()
	for f in [_face,_bold]:
		f.font_names=PackedStringArray(["PingFang SC","Hiragino Sans GB","STHeiti","Microsoft YaHei UI", "Microsoft YaHei", "Noto Sans CJK SC"])
		f.antialiasing=TextServer.FONT_ANTIALIASING_GRAY
	_bold.font_weight=650
	resized.connect(_layout)
	_layout()

func _layout():
	_scale=maxf(.01,minf(size.x/1440.,size.y/900.))
	_offset=(size-Vector2(1440,900)*_scale)*.5
	queue_redraw()

func _load():
	_lens=preload("res://scripts/dressing_stage.gd").new()
	add_child(_lens)
	_lens.setup(store)
	for item in store.presets:
		var path:String="res://data/cards/"+item.id+".card"
		var image:=Image.new()
		if FileAccess.file_exists(path) and image.load_png_from_buffer(FileAccess.get_file_as_bytes(path))==OK:
			_previews[item.id]=ImageTexture.create_from_image(image)

func show_closet():
	if opened:return
	if _lens==null:_load()
	_lens.action=0
	_lens.angle=PI+.205
	_lens.close_up=false
	_lens.movement.reset()
	_lens.activate(true)
	draft=store.saved.duplicate()
	current=store.preset_index(draft.id)
	_hover=""
	_turning=false
	opened=true
	page=0
	row=0
	_refresh()
	show()
	changed.emit(true)

func finish(apply:bool):
	if not opened:return
	opened=false
	_turning=false
	_lens.activate(false)
	hide()
	changed.emit(false)
	if apply:
		var stored:bool=store.set_saved(draft)
		accepted.emit(store.saved.duplicate(),stored)
	draft.clear()

func _refresh():
	_lens.outfit(draft)
	queue_redraw()

func edited()->bool:
	var original:Dictionary=store.presets[current]
	for key in store.ORDER+store.palettes.keys():
		if draft[key]!=original[key]:return true
	return false

func switch(i:int):
	page=posmod(i,PAGES.size())
	row=0
	_hover=""
	queue_redraw()

func pick(i:int):
	current=posmod(i,store.presets.size())
	draft=store.presets[current].duplicate()
	_refresh()

func try_on(style:Dictionary):
	if not opened:return
	draft=store.validated(style)
	current=store.preset_index(draft.id)
	_refresh()

func cycle(which:int,step:int):
	if page==0:return
	row=posmod(which,SECTIONS[page].size())
	var key:String=SECTIONS[page][row]
	var idx:int=store.index_of(key,draft[key])
	draft[key]=store.choice(key,posmod(idx+step,store.duration(key)))
	_refresh()

func shuffle():
	# Deliberately preserve the other categories when shuffling one page.
	var keys:Array=store.ORDER+store.palettes.keys() if page==0 else SECTIONS[page]
	for key in keys:
		draft[key]=store.choice(key,_rng.randi_range(0,store.duration(key)-1))
	_refresh()

func _tab(i:int)->Rect2:
	return Rect2(647+i*137,150,128,48)

func _card(i:int)->Rect2:
	return Rect2(647+(i%4)*172,217+floorf(i*.25)*129,161,119)

func _slot(i:int)->Rect2:
	var pitch:=69 if page==4 else 114 if page==2 else 98
	return Rect2(647,218+i*pitch,677,pitch-(6 if page==4 else 9))

func _arrow(i:int,side:int)->Rect2:
	var r:=_slot(i)
	return Rect2(841 if side<0 else 1251,r.get_center().y-27,55,54)

func _swatch(i:int,k:int)->Vector2:
	return Vector2(788+45.5*k,_slot(i).get_center().y)

func _mode(i:int)->Rect2:
	return Rect2(122+i*118,772,111,43)

func _hit(p:Vector2)->String:
	if CLOSE.has_point(p) or CANCEL.has_point(p):return "close"
	if APPLY.has_point(p):return "apply"
	if RESET.has_point(p):return "reset"
	if SHUFFLE.has_point(p):return "random"
	if ZOOM.has_point(p):return "zoom"
	if DISPLAY.has_point(p):return "rotate"
	for i in MODES.size():
		if _mode(i).has_point(p):return "pose %d"%i
	for i in PAGES.size():
		if _tab(i).has_point(p):return "page %d"%i
	if page==0:
		for i in store.presets.size():
			if _card(i).has_point(p):return "pick %d"%i
	else:
		for i in SECTIONS[page].size():
			if not _slot(i).has_point(p):continue
			if page==4:
				for k in store.duration(SECTIONS[page][i]):
					if p.distance_to(_swatch(i,k))<=22.:return "color %d %d"%[i,k]
			elif _arrow(i,-1).has_point(p):return "prev %d"%i
			elif _arrow(i,1).has_point(p):return "next %d"%i
			else:return "row %d"%i
	return ""

func _click(hit:String):
	if hit.is_empty():return
	var parts:=hit.split(" ")
	var i:=int(parts[1]) if parts.size()>1 else 0
	match parts[0]:
		"close": finish(false)
		"apply": finish(true)
		"page": switch(i)
		"pick": pick(i)
		"pose": _lens.action=i
		"reset": pick(current)
		"random": shuffle()
		"rotate": _turning=true
		"zoom": _lens.close_up=not _lens.close_up
		"row": row=i
		"prev": cycle(i,-1)
		"next": cycle(i,1)
		"color":
			row=i
			draft[SECTIONS[page][i]]=int(parts[2])
			_refresh()
	queue_redraw()

func keypress(code:int,shift:=false,echo:=false):
	if echo and code not in [KEY_LEFT,KEY_RIGHT,KEY_UP,KEY_DOWN,KEY_Q,KEY_E]:return
	match code:
		KEY_ESCAPE,KEY_C:finish(false)
		KEY_ENTER,KEY_KP_ENTER:finish(true)
		KEY_TAB:switch(page+(-1 if shift else 1))
		KEY_Z:_lens.close_up=not _lens.close_up
		KEY_Q,KEY_E:_lens.angle+=.132 if code==KEY_Q else -.132
		KEY_SPACE:_lens.action=(_lens.action+1)%4
		KEY_R:pick(current)
		KEY_LEFT,KEY_RIGHT,KEY_UP,KEY_DOWN:
			var step:=-1 if code in [KEY_LEFT,KEY_UP] else 1
			var vertical:=code in [KEY_UP,KEY_DOWN]
			if page==0:pick(current+step*(4 if vertical else 1))
			elif vertical:row=posmod(row+step,SECTIONS[page].size())
			else:cycle(row,step)
	queue_redraw()

# The host routes all input here while modal, before its own world shortcuts.
func handle(event:InputEvent):
	if not opened:return
	if event is InputEventKey and event.pressed:
		keypress(event.keycode,event.shift_pressed,event.echo)
	elif event is InputEventMouseMotion:
		if _turning:_lens.angle+=event.relative.x*.0104/_scale
		var hit:=_hit((event.position-_offset)/_scale)
		if hit!=_hover:
			_hover=hit
			queue_redraw()
	elif event is InputEventMouseButton:
		if event.button_index==MOUSE_BUTTON_LEFT:
			if event.pressed:_click(_hit((event.position-_offset)/_scale))
			else:_turning=false
		if event.pressed and event.button_index in [MOUSE_BUTTON_WHEEL_UP,MOUSE_BUTTON_WHEEL_DOWN]:
			var pt:Vector2=(event.position-_offset)/_scale
			if DISPLAY.has_point(pt):
				_lens.close_up=event.button_index==MOUSE_BUTTON_WHEEL_UP
				queue_redraw()

func _panel(rect:Rect2,fill:Color,radius:=8):
	var style:=StyleBoxFlat.new()
	style.bg_color=fill
	style.set_corner_radius_all(radius)
	draw_style_box(style,rect)

func _txt(txt:String,x:float,y:float,px:int,col:Color,strong:=false,w:=-1.):
	draw_string(_bold if strong else _face,Vector2(x,y),txt,HORIZONTAL_ALIGNMENT_CENTER if w>0 else HORIZONTAL_ALIGNMENT_LEFT,w,px,col)

func _button(r:Rect2,title:String,hit:String,active:=false):
	var hover:=_hover==hit
	_panel(r,ORANGE if hover and active else INK if active else LINE if hover else PALE,10)
	_txt(title,r.position.x,r.get_center().y+6,18,PAPER if active else INK,true,r.size.x)

func _check(p:Vector2,col:Color):
	draw_polyline(PackedVector2Array([p+Vector2(-5,0),p+Vector2(-1,4),p+Vector2(6,-4)]),col,2.15,true)

func _preview():
	_panel(FITTING,Color("dfebdf"),13)
	draw_circle(Vector2(355,375),220,Color("f6f5dc"),true,-1,true)
	draw_circle(Vector2(355,375),228,Color("f8f6e98c"),false,1.6,true)
	for side in [-1.,1.]:
		var x:float=355+221.*side
		for i in 30:
			draw_line(Vector2(x,243+i*13),Vector2(x-side*(10 if i%5==0 else 4),243+i*13),Color("8aa59b9f"),1.25,true)
	if not _lens.close_up:
		var sy:float=DISPLAY.get_center().y+DISPLAY.size.y*.417
		for k in 15:
			var loop:=PackedVector2Array()
			for j in 50:loop.append(Vector2(354,sy)+Vector2.from_angle(TAU*j/50.)*Vector2(59+k*3.4,6.5+k*1.1))
			draw_colored_polygon(loop,Color("23433806"))
	draw_texture_rect(_lens.get_texture(),DISPLAY,false)
	_txt("LOOK   /   %02d"%(current+1),129,104,15,SAGE,true)
	_txt("自选搭配" if edited() else draft.name,127,143,28,INK,true)
	_button(ZOOM,"看全身" if _lens.close_up else "看面部","zoom")
	_txt("左右拖动旋转     ·     滚轮切换远近",121,747,16,SAGE,false,468)
	for i in MODES.size():_button(_mode(i),MODES[i],"pose %d"%i,_lens.action==i)

func _gallery():
	for i in store.presets.size():
		var item:Dictionary=store.presets[i]
		var r:=_card(i)
		var active:bool=i==current
		var hot:=_hover=="pick %d"%i
		if active or hot:_panel(r.grow(2.5),ORANGE if active else SAGE,11)
		_panel(r,Color("ffe9d0") if active else Color(["e2eade","f3e9d6","e5eae8","ece6de"][posmod(i+floori(i*.25),4)]),9)
		if _previews.has(item.id):
			draw_texture_rect(_previews[item.id],Rect2(r.position+Vector2(14,2),Vector2(133,85)),false)
		_panel(Rect2(r.position+Vector2(0,86),Vector2(161,33)),INK if active else Color("f2f1e8"),7)
		_txt(item.name,r.position.x,r.end.y-10,16,PAPER if active else INK,true,r.size.x)
		if active:
			var p:=r.position+Vector2(142,18)
			draw_circle(p,12,ORANGE,true,-1,true)
			_check(p,PAPER)

func _edit_page():
	for i in SECTIONS[page].size():
		var key:String=SECTIONS[page][i]
		var r:=_slot(i)
		var at:=r.position
		var y:=r.get_center().y
		_panel(r,MINT if row==i else Color("f0f1e9"),11)
		_txt(LABELS[key],at.x+22,y+6,19,INK,true)
		var index:int=store.index_of(key,draft[key])
		if page==4:
			for k in store.duration(key):
				var pt:=_swatch(i,k)
				var selected:bool=k==index
				var target:Color=Color(store.palettes[key][k])
				if selected or _hover=="color %d %d"%[i,k]:
					draw_circle(pt,20.5,INK if selected else SAGE,false,2.1,true)
				draw_circle(pt,16,target,true,-1,true)
				draw_circle(pt,16,Color("173c431f"),false,.8,true)
				if selected:_check(pt,INK if target.get_luminance()>.5 else PAPER)
		else:
			_txt("%02d / %02d"%[index+1,store.duration(key)],at.x+94,y+5,15,SAGE)
			_txt(store.caption(key,draft[key]),906,y+8,23,INK,true,335)
			for sign_dir in [-1,1]:
				var arrow:=_arrow(i,sign_dir)
				var hot:=_hover==("prev %d" if sign_dir<0 else "next %d")%i
				_panel(arrow,INK if hot else PAPER,11)
				var p:=arrow.get_center()
				var delta:=Vector2(4.2*sign_dir,0)
				draw_polyline(PackedVector2Array([p-delta+Vector2(0,-8),p+delta,p-delta+Vector2(0,8)]),PAPER if hot else INK,2.35,true)
	if page<4:
		var y:float=_slot(SECTIONS[page].size()-1).end.y+50
		_txt("上下键选择项目，左右键切换款式。",650,y,17,SAGE)
		_txt("两种体型都能穿所有款式。",650,y+30,16,SAGE)

func _draw():
	if not opened:return
	draw_rect(Rect2(Vector2.ZERO,size),Color("082c2ee3"))
	draw_set_transform(_offset,0,Vector2.ONE*_scale)
	_panel(PANEL,PAPER,17)
	_preview()
	_txt("角色与穿搭",647,121,32,INK,true)
	_txt("Tab  分类     ·     方向键  选择     ·     空格  动作",873,118,16,SAGE)
	_panel(CLOSE,Color("f6ddcc") if _hover=="close" else PALE,24)
	for side in [-1,1]:
		draw_line(CLOSE.get_center()+Vector2(-7,7*side),CLOSE.get_center()+Vector2(7,-7*side),INK,2.,true)
	for i in PAGES.size():_button(_tab(i),PAGES[i],"page %d"%i,page==i)
	if page==0:_gallery()
	else:_edit_page()
	draw_line(Vector2(649,736),Vector2(1322,736),LINE,1.5)
	_button(RESET,"还原套装","reset")
	_button(SHUFFLE,"随机搭配" if page==0 else "随机本页","random")
	_button(CANCEL,"取消","close")
	_button(APPLY,"穿上   ↵","apply",true)
