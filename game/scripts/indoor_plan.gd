extends RefCounted
## Schematic operating plan. Uses the exact same geometry and identities
## as the room, with the main approach at the bottom of the sheet.
const SHEET:=Rect2(66,42,1308,816)
const PLOT:=Rect2(94,151,973,635)
const RETURN:=Rect2(1102,690,216,55)
const LEAVE:=Rect2(1102,759,216,49)
const CLOSE:=Rect2(1298,69,46,44)
const INK:=Color("143f40")
const PALE:=Color("e8ede5")
const STEPS:=Color("eac295")
const WALL:=Color("456464")
const TEAL:=Color("44847d")
var offset:Vector2
var factor:float
var shown:=0

func _p(v:Array)->Vector2:
	return offset+Vector2(v[0],-v[1])*factor

func _polygon(verts:Array)->PackedVector2Array:
	var points:=PackedVector2Array()
	for xy in verts:points.append(_p(xy))
	return points

func _tab(i:int)->Rect2:
	return Rect2(1103+(i%4)*56,185+floori(i/4.0)*42,49,37)

func mouse(h,m,p):
	if not m is InputEventMouseButton or not m.pressed or m.button_index!=MOUSE_BUTTON_LEFT:return
	h.get_viewport().set_input_as_handled()
	var visit=h.interior
	for i in visit.plan.floors.size():
		if _tab(i).has_point(p):
			shown=i
			h.queue_redraw()
			return
	if CLOSE.has_point(p):h.toggle_map()
	elif LEAVE.has_point(p):h.quit_game.emit()
	elif RETURN.has_point(p):
		h.toggle_map()
		visit.app.visit(visit.markers[visit.front_key])

func draw(h,visit):
	var plan:Dictionary=visit.plan
	var fields:Array=plan.floors
	shown=clampi(shown,0,fields.size()-1)
	h._panel(SHEET,h.LINEN,21)
	h._panel(PLOT,PALE,12)
	h._label(visit.active.record.title,Vector2(104,99),31,INK,true)
	h._label("楼层示意    /    "+str(fields[shown][0]),Vector2(105,132),16,TEAL,true)
	h._label("楼层仅供漫游参考    ·    未经实地测绘",Vector2(635,117),16,h.SAGE)
	h._panel(CLOSE,PALE,21)
	h._label("×",Vector2(1298,101),30,INK,false,46,HORIZONTAL_ALIGNMENT_CENTER)
	var rect:=Rect2(Vector2.ZERO,Vector2.ONE*.01)
	for spec in plan.plan:
		for v in spec[1]:rect=rect.expand(Vector2(v[0],-v[1]))
	factor=minf((PLOT.size.x-74.)/rect.size.x,(PLOT.size.y-90.)/rect.size.y)
	offset=PLOT.get_center()-rect.get_center()*factor
	for spec in plan.plan:
		if spec[0]!=shown:continue
		var poly:=_polygon(spec[1])
		if Geometry2D.triangulate_polygon(poly).is_empty():continue
		h.draw_colored_polygon(poly,Color("c1d9ce") if spec.size()<3 else PALE)
	var labels:=[]
	for a in plan.areas:
		var stair:bool=a.kind=="stair"
		if a.level!=shown and not (stair and a.level+1==shown):continue
		var poly:=_polygon(a.poly)
		var bounds:=Rect2(poly[0],Vector2.ZERO)
		for v in poly:bounds=bounds.expand(v)
		var area:Color=STEPS if stair else Color("e4ede8") if a.kind in ["lobby","hall"] else Color("fdfbf3")
		if a.id==visit.zone and shown==visit.level:area=Color("9ad1be")
		h.draw_colored_polygon(poly,area)
		var title:String=a.title
		if title=="寝室" and factor<9.:continue
		if a.id.begins_with("bank."):continue
		if title=="扶梯中庭":title="中庭"
		if stair:title="楼梯"
		if visit.front_key=="food" and bounds.size.x<53.:
			if a.id.begins_with("queue."):title="取餐"
			if a.id.begins_with("wing."):title=["西餐","饺子","清真","团圆"][shown]
			if a.id=="bread.store":title="面包"
		if a.has("aisle"):title=a.id
		if bounds.size.x>27 and bounds.size.y>15:
			labels.append([bounds,title])
	var altitude:float=fields[shown][1]
	for row in plan.walls:
		if row[2]-row[5]*.5>altitude+1.5 or row[2]+row[5]*.5<=altitude+1.5:continue
		if row[5]<1.95 or (minf(row[3],row[4])>.46 and row[5]<2.75):continue
		var at:=_p(row)
		var span:Vector2=Vector2.from_angle(-row[6])*row[3]*factor*.5
		h.draw_line(at-span,at+span,WALL,maxf(1.31,row[4]*factor),true)
	for pair in labels:
		var bounds:Rect2=pair[0]
		var px:=clampi(floori((bounds.size.x-4.)/maxi(1,pair[1].length())),11,17)
		h._label(pair[1],bounds.get_center()+Vector2(-bounds.size.x*.5,px*.33),px,INK,true,bounds.size.x,HORIZONTAL_ALIGNMENT_CENTER)
	for d in visit.active.doors.values():
		if d.spec.level!=shown:continue
		var at:=_p(d.spec.p)
		var v:Vector2=Vector2.from_angle(-d.spec.angle)*d.spec.width*factor*.485
		h.draw_line(at-v,at+v,Color("b25137") if d.spec.locked else TEAL if not d.open else Color("fcfcfa"),3.,true)
	if shown==int(plan.get("entry_level",0)):
		h._label("出口",offset+Vector2(-36,29),16,INK,true,72,HORIZONTAL_ALIGNMENT_CENTER)
	for belt in plan.get("escalators",[]):
		if int(belt.level)!=shown and int(belt.level)+1!=shown:continue
		var start:=_p([belt.x,belt.start])
		var end:=_p([belt.x,belt.end])
		h.draw_line(start,end,STEPS,7.,true)
		h.draw_line(start,end,INK,1.,true)
	for lift in plan.get("lifts",[]):
		if not lift.levels.any(func(i):return int(i)==shown):continue
		var at:=_p([lift.x,lift.y])
		h._panel(Rect2(at-Vector2(10,10),Vector2(20,20)),TEAL,4)
		h._label("梯",at+Vector2(-10,5),13,h.LINEN,true,20,HORIZONTAL_ALIGNMENT_CENTER)
	var pins: Array=visit.app.puzzles.registry.pins.get(visit.front_key,{}).get(shown,[])
	for pin in pins:
		var at:=_p(pin.p)
		var title:String=visit.app.puzzles.registry.GAMES[pin.event_id].title
		var dx:= -166. if visit.front_key.begins_with("d6") else -124. if at.x>PLOT.end.x-125 else 20.
		var dy:= -57. if at.y>PLOT.position.y+60 else 32.
		var badge:=Rect2(at+Vector2(dx,dy),Vector2(108,30))
		h.draw_line(at,badge.get_center(),Color("ae452a"),2.,true)
		h.draw_circle(at,5,Color("ae452a"))
		h._panel(badge,Color("ae452a"),9)
		h._label("G  "+title,badge.position+Vector2(0,20),15,h.LINEN,true,108,HORIZONTAL_ALIGNMENT_CENTER)
	if not pins.is_empty():
		h._label("G  靠近标记处的设施解谜",Vector2(377,826),16,Color("ae452a"),true)
	if shown==visit.level:
		var at:=offset+Vector2(visit.local.x,visit.local.z)*factor
		h.draw_circle(at,16,INK)
		h._arrow(h,at,visit.active.facing.basis.get_euler().y-visit.app.yaw,9.)
	h._label("开放楼层",Vector2(1102,170),19,INK,true)
	for i in fields.size():
		var tab:=_tab(i)
		h._panel(tab,INK if shown==i else PALE,9)
		h._label(fields[i][0],tab.position+Vector2(0,25),17,h.LINEN if shown==i else INK,true,tab.size.x,HORIZONTAL_ALIGNMENT_CENTER)
	h._label("当前在 "+str(fields[visit.level][0]),Vector2(1103,377),16,TEAL,true)
	h._label("↑ ↓   切换楼层",Vector2(1102,403),16,h.SAGE)
	for j in 5:
		var p:=Vector2(1104,435+34*j)
		h._panel(Rect2(p,Vector2(22,16)),[h.ORANGE,STEPS,TEAL,Color("c1d9ce"),Color("b25137")][j],4)
		h._label(["当前位置","上下楼梯","可开关的门","走廊与门厅","未开放"][j],p+Vector2(34,14),16,INK,false)
	h._label("F   开关门与交互",Vector2(1102,629),17,INK,true)
	h._label("B   校园地点",Vector2(1102,659),17,INK,true)
	h._panel(RETURN,INK,11)
	h._label("回到本楼门外",Vector2(1102,724),18,h.LINEN,true,216,HORIZONTAL_ALIGNMENT_CENTER)
	h._panel(LEAVE,PALE,11)
	h._label("退出漫游",Vector2(1102,791),16,INK,true,216,HORIZONTAL_ALIGNMENT_CENTER)
	h._label("M  /  Esc    返回漫游",Vector2(108,826),16,h.SAGE)
