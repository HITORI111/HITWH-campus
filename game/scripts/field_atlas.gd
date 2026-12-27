extends RefCounted
## Optional map layer. No photograph, external URL or source folder needed.
## A grade describes the reference archive and never the player's progress.
const DATA:="res://data/field-notes.json"
const TONE:=[Color("707776"),Color("b42339"),Color("b55200"),Color("176461"),Color("43578c")]
const TITLE:=["外围参照","缺实拍","看不清","缺角度","核细节"]
const ORDER:=["暂不补拍","最需要","优先补拍","补缺面","顺路拍"]
const TERMS:=["外围","未见","模糊","可辨","较清"]
const ASPECT:=["楼体","入口","侧背面","楼前地面"]
const TOGGLE:=Rect2(1011,83,168,39)
const BACK:=Rect2(766,774,119,42)
const PREV:=Rect2(891,774,79,42)
const NEXT:=Rect2(976,774,79,42)
const VISIT:=Rect2(1061,774,173,42)
const SCOPE:=Rect2(766,226,465,31)
var active:=false
var cards:Array=[]
var by_uid:={}
var rows:Array[int]=[]
var pins:={}
var origins:={}
var current:=0
var aspect:=-1
var rank:=-1
var hover:=-1
var counts:PackedInt32Array
var field_total:=0
func grade(c:Dictionary)->int:
	if aspect<0 or c.grade==0:return int(c.grade)
	return 1+int(c.coverage[aspect])

func shade(uid:String,normal:Color)->Color:
	if not active or not by_uid.has(uid):return normal
	var g:=grade(cards[by_uid[uid]])
	return TONE[g] if rank<0 or rank==g else Color("aebcb0")

func enter(h):
	if cards.is_empty():
		if not FileAccess.file_exists(DATA):
			h.notify("补拍资料未安装")
			return
		cards=JSON.parse_string(FileAccess.get_file_as_string(DATA))
		for j in cards.size():
			var rec:Dictionary=cards[j]
			by_uid[rec.id]=j
			if rec.grade:field_total+=1
			if rec.num=="15":current=j
	active=true
	hover=-1
	rebuild(h)

func leave(h):
	active=false
	hover=-1
	h.queue_redraw()

func toggle(h):
	if active:leave(h)
	else:enter(h)

func rebuild(h):
	rows.clear()
	counts=PackedInt32Array([0,0,0,0,0])
	for idx in cards.size():
		var rec:Dictionary=cards[idx]
		var g:=grade(rec)
		counts[g]+=1
		if rank<0 or rank==g:rows.append(idx)
	rows.sort_custom(func(a:int,b:int):
		var x:=grade(cards[a]);var y:=grade(cards[b])
		if x==y:return int(cards[a].num)<int(cards[b].num)
		return (x if x>0 else 6)<(y if y>0 else 6))
	if rows.is_empty():
		rank=-1
		rebuild(h)
		return
	if not rows.has(current):current=rows.front()
	_layout(h)
	h.queue_redraw()

func _layout(h):
	pins.clear();origins.clear()
	var bounds:Rect2=h.PAPER.grow(-16)
	for i in rows:
		var q:Dictionary=cards[i]
		var point:=Vector2(q.dot[0],q.dot[1])
		var j:int=h._map_data.ids.find(q.id)
		if j<0:continue
		var pts:Array=h._map_data.buildings[j]
		if pts.is_empty():continue
		# Match displaced or overridden buildings to the current outline.
		var shape:=PackedVector2Array()
		for p in pts:shape.append(Vector2(p[0],p[1]))
		if not Geometry2D.is_point_in_polygon(point,shape):
			point=Vector2.ZERO
			for p in shape:point+=p/shape.size()
		var at:Vector2=h._paper_point(point)
		origins[i]=at
		var pin:=at
		for turn in 610:
			var fits:bool=bounds.has_point(pin)
			if fits:
				for marker in pins.values():
					if pin.distance_squared_to(marker)<25.1*25.1:
						fits=false
						break
			if fits:break
			pin=at+Vector2.from_angle(turn*2.399963)*sqrt(turn+1.)*5.24
		pins[i]=pin

func grade_rect(i:int)->Rect2:
	return Rect2(766+94*i,165,89,52)
func part_rect(i:int)->Rect2:
	return Rect2(766+117*i,460,112,63)
func hit(h,v:Vector2)->int:
	if h.CLOSE.has_point(v):return -2
	if TOGGLE.has_point(v) or BACK.has_point(v):return -3
	if PREV.has_point(v):return -4
	if NEXT.has_point(v):return -5
	if VISIT.has_point(v):return -6
	if SCOPE.has_point(v):return -7
	for j in 5:
		if grade_rect(j).has_point(v):return 100+j
	for j in 4:
		if part_rect(j).has_point(v):return 110+j
	if h.PAPER.has_point(v):
		for j in pins:
			if pins[j].distance_squared_to(v)<13.3*13.3:return j
		var pos:Vector2=(v-h.PAPER.get_center())/h.MAP_SCALE+h.MAP_PIVOT
		for j in pins:
			var poly:=PackedVector2Array()
			for p in h._map_data.buildings[h._map_data.ids.find(cards[j].id)]:poly.append(Vector2(p[0],p[1]))
			if Geometry2D.is_point_in_polygon(pos,poly):return j
	return -1

func choose(h,k:int):
	hover=-1
	match k:
		-2:
			h.toggle_map()
			return
		-3:
			leave(h)
			return
		-4,-5:current=rows[posmod(rows.find(current)+(1 if k==-5 else -1),rows.size())]
		-6:
			if cards[current].has("view") and pins.has(current):h.field_visit.emit(cards[current])
			return
		-7:
			aspect=-1;rank=-1
			rebuild(h)
		_:
			if k>=110:
				aspect=-1 if k-110==aspect else k-110
				rank=-1
				rebuild(h)
			elif k>=100:
				var g:=k-100
				if g!=0 and counts[g]==0:return
				rank=-1 if not g or rank==g else g
				rebuild(h)
			elif k>=0 and rows.has(k):current=k
	h.queue_redraw()

func mouse(h,event,v:Vector2):
	var index:=hit(h,v)
	if hover!=index:
		hover=index
		h.queue_redraw()
	if event is InputEventMouseButton and event.pressed and event.button_index==MOUSE_BUTTON_LEFT:
		h.get_viewport().set_input_as_handled()
		if index!=-1:choose(h,index)

func key(h,code:int):
	match code:
		KEY_LEFT,KEY_UP:choose(h,-4)
		KEY_RIGHT,KEY_DOWN:choose(h,-5)
		KEY_ENTER,KEY_KP_ENTER:choose(h,-6)
		KEY_TAB:
			aspect=posmod(aspect+2,5)-1;rank=-1
			rebuild(h)

func _button(h,area:Rect2,txt:String,on:bool,blocked:=false):
	h._panel(area,Color("e1e4dd") if blocked else h.INK if on else Color("e5ece5"),9)
	h._label(txt,area.position+Vector2(0.,area.size.y*.5+6),17,h.SAGE if blocked else h.LINEN if on else h.INK,true,area.size.x,HORIZONTAL_ALIGNMENT_CENTER)

func text_block(h,txt:String,top:float,font_size:int,limit:int):
	var root:=Vector2(773.,top)
	var line:=""
	var count:=1
	for c in txt:
		if h._face.get_string_size(line+c,HORIZONTAL_ALIGNMENT_LEFT,-1,font_size).x>445:
			h._label(line,root,font_size,h.INK)
			root.y+=font_size+8
			line="";count+=1
		line+=c
		if count>limit:break
	if count<=limit:h._label(line,root,font_size,h.INK)

func draw(h):
	for j in pins:
		if pins[j].distance_to(origins[j])>11.:
			h.draw_line(pins[j],origins[j],Color("f7faf2"),3.4,true)
			h.draw_line(pins[j],origins[j],h.INK,1.57,true)
	for j in pins:
		var pos:Vector2=pins[j]
		var tone:Color=TONE[grade(cards[j])]
		var hot:bool=j==current or j==hover
		if hot:h.draw_circle(pos,16.6,h.INK,true,-1,true)
		h.draw_circle(pos,15 if hot else 12.37,h.GOLD if hot else h.LINEN,true,-1,true)
		h.draw_circle(pos,12.137 if hot else 10.75,tone,true,-1,true)
		h._label(cards[j].num,pos+Vector2(-12.,4.98),13,h.LINEN,true,24,HORIZONTAL_ALIGNMENT_CENTER)
	var q:Dictionary=cards[current]
	var g:=grade(q)
	h._label("HITWH   /   实拍资料",Vector2(770,109),16,h.SAGE,true)
	h._label("补拍地图",Vector2(766,149),29,h.INK,true)
	h._label("点编号看缺口　·　按颜色筛选",Vector2(943,146),16,h.SAGE)
	_button(h,TOGGLE,"F    回到导览",hover==-3)
	h._panel(h.CLOSE,Color("f0dfd0")if hover==-2 else Color("e7ede4"),22)
	for k in [-1,1]:
		h.draw_line(h.CLOSE.get_center()+Vector2(-7,k*7),h.CLOSE.get_center()+Vector2(7,-k*7),h.INK,2,true)
	for k in 5:
		var area:=grade_rect(k)
		var on:=rank==(-1 if k==0 else k)
		var fg:Color=h.INK if k==0 else TONE[k]
		var word:String="全部" if k==0 else TITLE[k] if aspect<0 else TERMS[k]
		h._panel(area,fg if on else Color("ebeee8") if hover!=100+k else Color("dedfd6"),8)
		h._label(word,area.position+Vector2(0,22),16,h.LINEN if on else fg,true,area.size.x,HORIZONTAL_ALIGNMENT_CENTER)
		h._label(str(cards.size() if k==0 else counts[k])+" 处",area.position+Vector2(0,42),14,h.LINEN if on else fg,false,area.size.x,HORIZONTAL_ALIGNMENT_CENTER)
	h._label("整栋分级" if aspect<0 else "单项 · "+ASPECT[aspect]+"    /    点此恢复整栋",Vector2(770,246),15,h.SAGE,true)
	h._label("Tab    切换部位",Vector2(1111,246),15,h.SAGE)
	h.draw_line(Vector2(766,257),Vector2(1231,257),Color("c4d1c5"),1.)
	h._panel(Rect2(767,275,71,35),TONE[g],9)
	h._label("B"+q.num,Vector2(767,300),20,h.LINEN,true,71,HORIZONTAL_ALIGNMENT_CENTER)
	h._label(q.label,Vector2(851,300),21,h.INK,true,385)
	h._label(q.area+"    /    "+(TITLE[g]if aspect<0 else TERMS[g])+"    /    "+ORDER[g],Vector2(771,340),18,TONE[g],true)
	text_block(h,q.why,372.,17,3)
	for k in 4:
		var area:=part_rect(k)
		var l:=int(q.coverage[k])+1 if q.grade else 0
		var on:=aspect==k
		h._panel(area,TONE[l] if on else Color("e6ede5") if hover!=110+k else Color("d3e3d9"),8)
		h._label(ASPECT[k],area.position+Vector2(0,24),16,h.LINEN if on else h.INK,true,area.size.x,HORIZONTAL_ALIGNMENT_CENTER)
		h._label(TERMS[l],area.position+Vector2(0,49),17,h.LINEN if on else TONE[l],true,area.size.x,HORIZONTAL_ALIGNMENT_CENTER)
	h._label("这次拍什么" if q.grade else "仅用于定位",Vector2(770,558),19,h.INK,true)
	text_block(h,q.need,591.,18,5)
	h._label("灰色为外围参照。编号与项目补拍图一致。",Vector2(772,729),15,h.SAGE)
	h._label("室外观察点按模型估计，现场以可通行处为准。",Vector2(772,753),15,h.SAGE)
	_button(h,BACK,"F  导览",hover==-3)
	_button(h,PREV,"←",hover==-4)
	_button(h,NEXT,"→",hover==-5)
	var blocked:=not q.has("view") or not pins.has(current)
	_button(h,VISIT,"暂不前往" if blocked else "回车  看模型",hover==-6 or not blocked,blocked)
	h._label("© OpenStreetMap contributors (ODbL)",Vector2(205,813),13,h.INK)

