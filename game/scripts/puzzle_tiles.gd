extends RefCounted
## Board illustration in the panel's logical coordinates.
const Board := preload("res://scripts/puzzle_board.gd")
const Catalog := preload("res://scripts/puzzle_catalog.gd")
const INK := Color("103639")
const DARK := Color("092629")
const MINT := Color("c3dbcd")
const GOLD := Color("ffce79")
const LINEN := Color("fff6df")
const RED_INK := Color("a84230")
const COVERS := {"A":"校刊", "B":"文学", "C":"历史", "D":"地理", "E":"艺术", "F":"诗", "G":"科学", "H":"画", "I":"乐", "J":"书"}

static func draw(p):
	var b: Board = p.board
	var solved := b.won(b.cells)
	p.box(Rect2(110,76,690,748),INK,17)
	# Fine engraved border and a small open book.
	p.box(Rect2(123,89,664,722),Color.TRANSPARENT,12,Color("42625a"),1)
	_book(p,Vector2(176,132),.48,GOLD)
	p.text("山海之间    /    校园谜题",Vector2(206,139),18,MINT,true)
	p.text("%02d   /   03"%(b.level+1),Vector2(674,139),17,GOLD,true)
	var a: Rect2 = p.area()
	var paper := b.id==Catalog.PHOTO
	p.box(a.grow(10),DARK,12,Color("52736a"),2)
	var foot := ""
	if paper:
		_photo(p,solved)
		var button := "收起原图   P" if p.preview else "查看原图   P"
		if solved: button = "看正面   P" if p.preview else "翻到背面   P"
		p._button(p.PREVIEW,button)
		return
	for i in b.cells.length():
		p.box(p.cell(i).grow(-4),Color("153f3e"),10)
	match b.id:
		Catalog.BOOKS:
			_books(p)
			var at := Vector2(455,a.end.y+11.)
			p.draw_line(at-Vector2(98,0),at+Vector2(98,0),GOLD,5.)
			p.text("出     口",Vector2(343,747),18,GOLD,true,224)
			foot = "选中书箱后按方向键，或点相邻的空位"
		Catalog.EIGHT:
			_numbers(p)
			foot = "1  2  3      /      4  5  6      /      7  8  □"
		Catalog.LIGHTS:
			_lamps(p)
			foot = "还亮着   %d   盏灯"%b.cells.count("1")
	if solved: foot = "第 %d 关   ·   已完成"%(b.level+1)
	p.text(foot,Vector2(115,784 if b.id==Catalog.BOOKS else 772),19,MINT,true,680)

static func _book(p, at: Vector2, scale: float, col: Color):
	for side in [-1,1]:
		var path := PackedVector2Array()
		for v in [Vector2(0,-13),Vector2(12,-19),Vector2(31,-19),Vector2(31,14),Vector2(12,14),Vector2(0,20),Vector2(0,-13)]:
			path.append(at+v*Vector2(side,1)*scale)
		p.draw_polyline(path,col,2.6*scale+1,true)

static func _piece(p, idx: int, span := Vector2i.ONE) -> Rect2:
	var r: Rect2 = p.cell(idx,span)
	if p.motion>0.:
		var origin: int = p.before.find(p.board.cells[idx])
		r.position = r.position.lerp(p.cell(origin).position,p.motion*p.motion)
	return r

static func _outline(p, i: int, r: Rect2, radius: int, shade: Color):
	var tip: Vector2i = p.session.hint.answer
	var picked: bool = p.selected==i or i==tip.x or (p.board.id==Catalog.PHOTO and i==tip.y)
	if picked:
		p.box(r,Color.TRANSPARENT,radius,GOLD,5)
	elif r.has_point(p.hover) or i==p.cursor:
		p.box(r,Color.TRANSPARENT,radius,shade,3)

static func _books(p):
	var b: Board = p.board
	for token in COVERS:
		var i := b.cells.find(token)
		var span := Board.box_size(token)
		var r := _piece(p,i,span).grow(-4)
		var large: bool = token=="A"
		var horizontal := span.x>span.y
		var small := span==Vector2i.ONE
		var color := Color("be4e32") if large else Color("ecd3a1") if small else Color("3b7771") if horizontal else Color("456678")
		var ink := INK if small else LINEN
		if r.has_point(p.hover): color = color.lightened(.10)
		p.box(r,color.darkened(.32),9)
		var top := Rect2(r.position,r.size-Vector2(0,6))
		p.box(top,color,9)
		p.box(top.grow(-7),Color.TRANSPARENT,5,Color(ink,.39),1)
		var c := top.get_center()
		if large:
			_book(p,c-Vector2(0,24),1.05,LINEN)
			p.text("校  刊",Vector2(r.position.x,c.y+42),32,ink,true,r.size.x)
		elif horizontal:
			for x in [18.,24.]:
				p.draw_line(top.position+Vector2(x,8),top.position+Vector2(x,top.size.y-8),Color(GOLD,.72),2)
			p.text(COVERS[token],Vector2(r.position.x,c.y+9),26,ink,true,r.size.x)
		elif small:
			p.text(COVERS[token],Vector2(r.position.x,c.y+10),27,ink,true,r.size.x)
		else:
			for y in [18.,24.]:
				p.draw_line(top.position+Vector2(8,y),top.position+Vector2(top.size.x-8,y),Color(GOLD,.72),2)
			for j in 2: p.text(COVERS[token][j],Vector2(r.position.x,c.y-5+j*33),25,ink,true,r.size.x)
		_outline(p,i,r,9,LINEN)
		if p.cursor>=0 and b.cells[p.cursor]==token: p.box(r,Color.TRANSPARENT,9,GOLD,3)
	if p.selected<0: return
	var chosen := Board.box_size(b.cells[p.selected])
	for d in Board.DIRECTIONS:
		var to := b.offset(p.selected,d)
		if b.next(b.cells,Vector2i(p.selected,to))=="": continue
		var at: Vector2 = p.cell(p.selected,chosen).get_center()
		at += Vector2(d)*Vector2(chosen+Vector2i.ONE)*53.
		var shade := GOLD if p.session.hint.answer.y==to else MINT
		p.draw_circle(at,22,shade)
		var side := Vector2(d).orthogonal()
		p.draw_polyline(PackedVector2Array([at+side*9-Vector2(d)*4,at+Vector2(d)*5,at-side*9-Vector2(d)*4]),INK,3.5,true)

static func _numbers(p):
	var b: Board = p.board
	for i in 9:
		var value := b.cells[i]
		if value=="0": continue
		var r := _piece(p,i).grow(-5)
		var at := r.get_center()
		var correct := i==int(value)-1
		var fill := Color("b8d7c4") if correct else Color("fae3b8")
		p.box(r,fill.darkened(.36),12)
		p.box(Rect2(r.position,r.size-Vector2(0,7)),fill,12)
		p.text(value,Vector2(r.position.x,at.y+23),76,INK,true,r.size.x)
		if correct:
			p.draw_circle(r.position+Vector2(21,21),5,Color("407d6e"))
		_outline(p,i,r,12,Color("cb6739"))
	if p.session.hint.answer!=Board.NONE:
		var hole: Vector2 = p.cell(b.cells.find("0")).get_center()
		p.draw_circle(hole,9,GOLD)

static func _lamps(p):
	var b: Board = p.board
	var hot: int = p.cursor if p.cursor>=0 else p._index(p.hover)
	for i in 9:
		var on := b.cells[i]=="1"
		var r: Rect2 = p.cell(i).grow(-5)
		var c := r.get_center()
		var near: bool = hot>=0 and (b.pos(i)-b.pos(hot)).length_squared()<=1
		p.box(r,Color("3a6461") if near else Color("254c4c"),15)
		p.draw_circle(c,55,DARK,true,-1,true)
		if on:
			for j in 8: p.draw_circle(c,72.-j*4.,Color("ffbf4910"),true,-1,true)
		p.draw_circle(c,46,Color("f5b363") if on else Color("34605e"),true,-1,true)
		p.draw_circle(c,39,Color("fff2b9") if on else Color("133738"),true,-1,true)
		if on:
			p.draw_circle(c,13,Color("b66a2f"),true,-1,true)
			for j in 8:
				var unit := Vector2.from_angle(j*PI/4.)
				p.draw_line(c+unit*18,c+unit*25,Color("b66a2f"),3.6,true)
		else:
			p.draw_circle(c-Vector2(3,0),17,Color("7caaa0"),true,-1,true)
			p.draw_circle(c+Vector2(4,-6),16,Color("133738"),true,-1,true)
		_outline(p,i,r,15,MINT)

static func _photo(p, solved: bool):
	var b: Board = p.board
	var tex: Texture2D = p.session.art[b.level]
	var a: Rect2 = p.area()
	p.box(a.grow(9),LINEN,5)
	if solved and p.preview:
		_back(p,a,tex,b.level)
	elif p.preview or solved:
		p.draw_texture_rect(tex,a,false)
	else:
		var ratio := tex.get_size()/a.size
		for i in b.cells.length():
			var r := _piece(p,i).grow(-2.)
			var src: Rect2 = p.cell(Board.CELLS.find(b.cells[i]))
			p.draw_texture_rect_region(tex,r,Rect2((src.position-a.position)*ratio,src.size*ratio))
			_outline(p,i,r,1,LINEN)
	p.text(["日月湖  ·  秋日","图书馆  ·  晴午","南校门  ·  初雪"][b.level],Vector2(135,692),22,LINEN,true,640)

static func _back(p, r: Rect2, tex: Texture2D, level: int):
	var lines := [
		["那年秋天，沿湖绕了一圈。","走到桥头的时候，","两只天鹅还在等我们。"],
		["窗边的座位留给你。","下午三点，阳光刚好","从书脊爬到笔记本上。"],
		["初雪那天我们走出南门，","又回头看了一眼。","这一次，雪落在了校名上。"]
	]
	p.draw_rect(r,Color("f6ead0"))
	p.draw_line(Vector2(492,256),Vector2(492,607),Color("bcad90"),2.)
	p.text("山 海 之 间",Vector2(173,301),24,RED_INK,true)
	for j in 3:
		p.text(lines[level][j],Vector2(173,382+j*46),21,INK)
		p.draw_line(Vector2(529,473+j*45),Vector2(733,473+j*45),Color("bcad90"),1.5)
	p.text("致留在这里的时光",Vector2(529,459),19,INK)
	p.draw_rect(Rect2(597,256,136,95),LINEN)
	p.draw_texture_rect(tex,Rect2(604,263,122,81),false)
	var at := Vector2(588,339)
	for rad in [46.,52.]: p.draw_circle(at,rad,RED_INK,false,1.8,true)
	p.text("威  海",at+Vector2(-40,-5),17,RED_INK,true,80)
	p.text("0%d / 03"%(level+1),at+Vector2(-40,19),15,RED_INK,true,80)
	p.text("H I T W H     /     明 信 片",Vector2(173,592),15,Color("847157"),true)
