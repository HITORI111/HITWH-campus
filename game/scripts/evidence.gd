extends Control
## On-demand, local-only reference reader. The build carries relative lookup
## keys, never the archive. A photograph is held only while the overlay is up.
const PAPER:=Color("fffaf0")
const INK:=Color("143f40")
const ACCENT:=Color("d4562d")
const MIST:=Color("daebe0")
const SHADE:=Color("082429df")
const NOFILE:="本地影像未找到。请保留项目中的 references 目录，漫游不受影响。"
var host
var links:Dictionary
var available:Array[int]=[]
var source_root:=""
var current:=-1
var card:Dictionary
var label:=""
var photo:ImageTexture
var divider:=.5
var aligned:=false
var full:=false
var drag:=false
var bars:=true
var frame:=Rect2()
var normal:=SystemFont.new()
var bold:=SystemFont.new()
var _had_hud:=true
var _mouse:=true
var _third:=false
var _prev:=Rect2()
var _next:=Rect2()
var _close:=Rect2()
var _zoom:=Rect2()
var _layout_size:=Vector2.ZERO

func _ready():
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter=Control.MOUSE_FILTER_IGNORE
	z_index=65
	hide()
	for face in [normal,bold]:
		face.font_names=PackedStringArray(["PingFang SC","Hiragino Sans GB","Microsoft YaHei UI", "Microsoft YaHei", "Noto Sans CJK SC"])
		face.antialiasing=TextServer.FONT_ANTIALIASING_GRAY
	bold.font_weight=670
	resized.connect(_resize)

func setup(main):
	host=main
	var p:=ProjectSettings.globalize_path("res://").trim_suffix("/")
	var manifest:="res://data/evidence.json"
	if FileAccess.file_exists(manifest):
		links=JSON.parse_string(FileAccess.get_file_as_string(manifest))
	# Source tree and a .app under dist/. No implicit search of Photos,
	# Downloads, the network or the user's home if someone copies the app.
	var routes:=[p.get_base_dir().path_join("references")]
	if p.ends_with(".app/Contents/Resources/game"):
		var parent:=p
		for i in 5:parent=parent.get_base_dir()
		routes.append(parent.path_join("references"))
	for folder in routes:
		if FileAccess.file_exists(folder.path_join("catalog.json")):
			source_root=folder
			break
	for i in host.world.data.tour.size():
		if links.has(host.world.data.tour[i].id):available.append(i)

func can_use(index:int)->bool:
	return index>=0 and index<host.world.data.tour.size() and links.has(host.world.data.tour[index].id)

func _read(rec:Dictionary)->ImageTexture:
	if source_root.is_empty():return null
	var sub:String=rec.file
	if sub.is_absolute_path() or sub.contains("..") or sub.contains("\\") or sub.contains(":"):return null
	if sub.get_extension().to_lower() not in ["jpg","png","webp"]:return null
	if not (sub.begins_with("hitwh-aerial/photos/") or sub.begins_with("campus-fieldwork/") or sub.begins_with("survey/") or sub.begins_with("parallel/views/")):return null
	var path:=source_root.path_join(sub)
	if not FileAccess.file_exists(path):return null
	var img:=Image.new()
	if img.load(path)!=OK or img.is_empty():return null
	if rec.has("crop"):
		var r:Array=rec.crop
		var region:=Rect2i(r[0],r[1],r[2],r[3])
		if not Rect2i(Vector2i.ZERO,img.get_size()).encloses(region):return null
		img=img.get_region(region)
	if img.get_width()>2560 or img.get_height()>2880:
		var scale0:=minf(2560./img.get_width(),2880./img.get_height())
		img.resize(roundi(img.get_width()*scale0),roundi(img.get_height()*scale0),Image.INTERPOLATE_LANCZOS)
	img.generate_mipmaps()
	return ImageTexture.create_from_image(img)

func open_at(index:int,travel:bool=false)->bool:
	if not can_use(index):return false
	var spot:Dictionary=host.world.data.tour[index]
	var record:Dictionary=links[spot.id]
	var tex:=_read(record)
	if not tex:
		if not visible:
			host.hud.visible=true
			host.hud.notify(NOFILE)
		return false
	if not visible:
		_mouse=host.captured
		_had_hud=host.hud.visible
		_third=host.avatar.third
		divider=.5
		bars=true
		host._capture(false)
		host.hud.visible=false
		host.inspection_pending=false
		host.story.tick(host.walker.position,host.cam,true)
	current=index
	card=record
	photo=tex
	full=false
	drag=false
	label=spot.name
	host.avatar.third=false
	if travel:host.visit(index)
	var here:Vector3=host.walker.position
	var planar:=Vector2(here.x,here.z).distance_to(Vector2(spot.x,spot.z))
	aligned=record.mode!="inset" and planar<.025 and absf(angle_difference(host.yaw,spot.yaw))<.00025 and absf(host.pitch-spot.pitch)<.00025
	if spot.has("height"):aligned=aligned and host.flying and absf(here.y-spot.height)<.01
	else:aligned=aligned and not host.flying
	show()
	_resize()
	return true

func _resize():
	if visible and photo:
		if aligned:host.frame_lens(host.world.data.tour[current])
		queue_redraw()

func close():
	if not visible:return
	hide()
	drag=false
	photo=null
	host.avatar.third=_third
	host.avatar.warp(host.walker.position,host.yaw,host.immersion)
	if _third and not host.flying:
		host.cam.fov=68.
		host.framing=false
	host._view()
	host.hud.visible=_had_hud
	host.hud.notify("")
	host._capture(_mouse)
	host.story.tick(host.walker.position,host.cam,false)

func browse(step:int):
	var at:=available.find(current)
	for j in range(1,available.size()+1):
		var i:int=available[posmod(at+step*j,available.size())]
		if open_at(i,true):return

func _guide():
	var spot:Dictionary=host.world.data.tour[current]
	close()
	host.guide.toggle()
	host.guide.select_group(int(spot.group))
	host.guide._index=host.guide._buckets[int(spot.group)].find(current)
	host.guide.queue_redraw()

func move_line(x:float):
	divider=clampf((x-frame.position.x)/maxf(frame.size.x,1.),.0,1.)
	queue_redraw()

func handle(ev:InputEvent):
	if ev is InputEventKey and ev.pressed:
		if ev.echo and ev.keycode not in [KEY_LEFT,KEY_RIGHT]:return
		match ev.keycode:
			KEY_K,KEY_ESCAPE:close()
			KEY_B:_guide()
			KEY_H:bars=not bars
			KEY_LEFT:divider=maxf(.0,divider-.035)
			KEY_RIGHT:divider=minf(1.,divider+.035)
			KEY_TAB:browse(-1 if ev.shift_pressed else 1)
			KEY_R:open_at(current,true)
			KEY_SPACE:full=not full
			KEY_T:host.world.set_climate(host.world.season+1,host.world.dark)
			KEY_F4:
				if host.world.season!=3:host.world.set_climate(3,host.world.dark)
				else:host.flakes.choose()
			KEY_N:host.world.set_climate(host.world.season,not host.world.dark)
			KEY_F11:
				var win=get_window()
				win.mode=Window.MODE_WINDOWED if win.mode==Window.MODE_FULLSCREEN else Window.MODE_FULLSCREEN
		queue_redraw()
	elif ev is InputEventMouseButton:
		if ev.button_index==MOUSE_BUTTON_LEFT:
			drag=false
			if not ev.pressed:return
			if bars and _close.has_point(ev.position):close();return
			if bars and _prev.has_point(ev.position):browse(-1);return
			if bars and _next.has_point(ev.position):browse(1);return
			if bars and _zoom.has_point(ev.position):full=not full;queue_redraw();return
			if full:full=false;queue_redraw();return
			if not aligned:
				full=true
				queue_redraw()
			elif frame.has_point(ev.position):
				drag=true
				move_line(ev.position.x)
		if ev.pressed and ev.button_index==MOUSE_BUTTON_RIGHT:close()
	elif ev is InputEventMouseMotion and drag:move_line(ev.position.x)

func block(r:Rect2,tone:Color,radius:int=8):
	var theme_box:=StyleBoxFlat.new()
	theme_box.bg_color=tone
	theme_box.set_corner_radius_all(radius)
	draw_style_box(theme_box,r)

func line(s:String,x:float,y:float,sz:int,tone:Color,emphasis:=false,w:float=-1.):
	draw_string(bold if emphasis else normal,Vector2(x,y),s,HORIZONTAL_ALIGNMENT_LEFT,w,sz,tone)

func button(rect:Rect2,s:String,primary:=false):
	block(rect,PAPER if primary else INK,8)
	draw_string(bold,rect.position+Vector2(0,rect.size.y*.5+5.9),s,HORIZONTAL_ALIGNMENT_CENTER,rect.size.x,17,INK if primary else PAPER)

func _draw():
	if not visible or not photo or size.x<1:return
	var source:=photo.get_size()
	var s:=minf(size.x/source.x,size.y/source.y)
	var side:=size.x
	var bottom:=size.y
	var top:=24.
	var tag:="资料参照  ·  视角不同"
	if full:
		draw_rect(Rect2(Vector2.ZERO,size),Color("0b1c1c"))
		var dims:=source*s
		frame=Rect2((size-dims)*.5,dims)
		draw_texture_rect(photo,frame,false)
		tag="平行哈威 · 他人模型" if card.file.begins_with("parallel/") else "资料原图" if not card.has("crop") else "图纸局部"
	elif aligned:
		# Fixed width when the fit was obtained from a horizontal focal
		# length. The 14 photo instead uses fixed vertical FOV. On an Air
		# these usually leave small symmetric top/bottom or side mattes.
		var factor:float=size.x/source.x if card.mode=="width" else size.y/source.y
		var extent:Vector2=source*factor
		frame=Rect2((size-extent)*.5,extent)
		if frame.position.y>.0:
			draw_rect(Rect2(0,0,side,frame.position.y),SHADE)
			draw_rect(Rect2(0,frame.end.y,side,frame.position.y),SHADE)
		if frame.position.x>.0:
			draw_rect(Rect2(0,0,frame.position.x,bottom),SHADE)
			draw_rect(Rect2(frame.end.x,0,frame.position.x,bottom),SHADE)
		var cut:=frame.position.x+divider*extent.x
		if divider>.0001:
			draw_texture_rect_region(photo,Rect2(frame.position,extent*Vector2(divider,1.)),Rect2(Vector2.ZERO,source*Vector2(divider,1.)))
		draw_line(Vector2(cut,maxf(0.,frame.position.y)),Vector2(cut,minf(bottom,frame.end.y)),PAPER,2.5,true)
		if bars:
			var center:=Vector2(cut,bottom*.5)
			draw_circle(center,25.,SHADE,true,-1,true)
			draw_circle(center,21.,PAPER,true,-1,true)
			for a in [-1.,1.]:
				for b in [-1.,1.]:
					draw_line(center+Vector2(11*a,0),center+Vector2(5*a,6*b),INK,2.5,true)
		tag="左 实拍    /    右 游戏    ·    机位估算"
	else:
		var span:=Vector2(side*.409,bottom*.57)
		var dims:=source*minf(span.x/source.x,span.y/source.y)
		frame=Rect2(Vector2(35.,bottom-dims.y-102.),dims)
		block(frame.grow(7.),PAPER,8)
		draw_texture_rect(photo,frame,false)
		tag="平行哈威 · 模型参考" if card.file.begins_with("parallel/") else "规划图局部  ·  视角不同" if card.has("crop") else "参考画面  ·  视角不同"
	if not bars:return
	var title_box:=Rect2(25.,top,clampf(side*.39,445.,657.),79.)
	block(title_box,SHADE,12)
	line(label,43.,top+31.,22,PAPER,true,title_box.size.x-34.)
	line(card.label+"    ·    "+tag,43.,top+60.,16,MIST,false,title_box.size.x-28.)
	_close=Rect2(side-147.,top,120.,45.)
	button(_close,"K   关闭",true)
	var x:=(side-1180.)*.5
	var y:=bottom-74.
	block(Rect2(x,y,1180.,53.),SHADE,12)
	_prev=Rect2(x+9,y+6,52.,41.)
	_next=Rect2(x+69,y+6,52.,41.)
	_zoom=Rect2(x+990,y+6,181.,41.)
	button(_prev,"←")
	button(_next,"→")
	button(_zoom,"空格   返回对照" if full else "空格   单看资料",true)
	var usage:="拖动或 ← → 滑动" if aligned and not full else "点击画面返回" if full else "点击参考图放大"
	line("Tab  换地点       "+usage+"       R  回机位       T  四季       N  昼夜       B  目录       H  隐藏",x+144.,y+33.,17,PAPER,true,833.)
