extends Control
## A rolling in-game frame-time view. The HUD is full resolution even when
## the 3D viewport is scaled. No logging, networking or user identifiers.
const INK:=Color("0a2e30ec")
const MINT:=Color("96d8bc")
const GOLD:=Color("fdd19b")
const IVORY:=Color("fff9e9")
var sequence:=PackedFloat32Array()
var last:=0
var p95:=.0
var mean_fps:=.0
var interval:=.0
var font:=SystemFont.new()
var world
var samples:=0

func setup(site):
	world=site
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter=Control.MOUSE_FILTER_IGNORE
	font.font_names=PackedStringArray(["PingFang SC","Hiragino Sans GB","STHeiti","Microsoft YaHei UI", "Microsoft YaHei", "Noto Sans CJK SC"])
	font.font_weight=560
	world.quality_changed.connect(func(_q:bool):reset())
	hide()
	set_process(false)

func reset():
	last=0
	interval=0.
	samples=0
	sequence.clear()
	p95=0.
	mean_fps=0.
	queue_redraw()

func toggle():
	visible=not visible
	reset()
	set_process(visible)

func _process(delta):
	var now:=Time.get_ticks_usec()
	if last>0 and is_visible_in_tree():
		var ms:float=(now-last)*.001
		if ms>.0:
			sequence.append(ms)
			if sequence.size()>180:sequence.remove_at(0)
			samples+=1
		interval+=delta
		if interval>.258:
			interval=.0
			var ordered:=sequence.duplicate()
			ordered.sort()
			var total:=.0
			for v in ordered:total+=v
			if total>.0:
				mean_fps=1000.*ordered.size()/total
				p95=ordered[ceili(.95*ordered.size())-1]
			queue_redraw()
	last=now if is_visible_in_tree() else 0

func _draw():
	if not visible:return
	var ratio:=clampf(minf(size.x/1440.,size.y/900.),.01,10.)
	draw_set_transform(Vector2(30,125)*ratio,0.,Vector2.ONE*ratio)
	var panel:=StyleBoxFlat.new()
	panel.bg_color=INK
	panel.set_corner_radius_all(12)
	draw_style_box(panel,Rect2(0.,0.,287.,143.))
	var text:="%.1f  FPS"%mean_fps if samples>20 else "采样中"
	draw_string(font,Vector2(17,32),text,HORIZONTAL_ALIGNMENT_LEFT,-1,21,IVORY)
	draw_string(font,Vector2(147,31),"P95   %.1f ms"%p95,HORIZONTAL_ALIGNMENT_LEFT,-1,16,GOLD)
	for t in [16.6667,33.33]:
		var y:float=102.-1.28*t
		draw_line(Vector2(16,y),Vector2(271,y),Color("fffaf052"),1.,true)
	var step:=253./180.
	for j in sequence.size():
		var x:=17.+(180-sequence.size()+j)*step
		var value:=sequence[j]
		draw_line(Vector2(x,102),Vector2(x,102-minf(57.,value*1.28)),MINT if value<25 else Color("f99964"),1.37)
	var px:=get_window().size
	var scale:=get_viewport().scaling_3d_scale
	var quality:="写实" if world.trial_on else "轻量"
	var note:="%s  ·  %d × %d    3D %d%%    F3"%[quality,px.x,px.y,roundi(scale*100.)]
	draw_string(font,Vector2(16,128),note,HORIZONTAL_ALIGNMENT_LEFT,-1,15,Color("ceded8"))

