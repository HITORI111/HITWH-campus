extends RefCounted
## A trip is owned by the one loaded interior. There are no proximity commands.
## Model coordinates are right, up, back, and the door faces the positive Z side.
const CARD:=Rect2(434,128,572,644)
const CLOSE:=Rect2(922,156,52,46)
const START:=3.6
var selecting:=false
var riding:=false
var prefix:=""
var cursor:=0
var lift:Dictionary={}
var src:=0
var dest:=0
var near:=0
var elapsed:=0.
var duration:=0.
var frame:Transform3D
var initial:Vector3
var start_yaw:float
var start_pitch:float
var follow:=false
var previous_hud:=true
var phase:=""
var target:=""
var stops:Array=[]
var labels:Array=[]
var safe_exit:Vector3
var belt:Dictionary={}
var belt_up:=false

func active()->bool:
	return selecting or riding

func _basis(spec:Dictionary)->Transform3D:
	return Transform3D(Basis(Vector3.UP,spec.a),Vector3(spec.x,0,-float(spec.y)))

func offer(r)->Dictionary:
	if active() or r.active==null or not r.inside:return {}
	var m=r.app
	for spec in r.plan.get("lifts",[]):
		if not spec.levels.any(func(j):return int(j)==r.level):continue
		var t:Transform3D=r.active.facing*_basis(spec)
		var p:Vector3=t.affine_inverse()*m.walker.position
		if absf(p.y-r.plan.floors[r.level][1])>.19 or absf(p.x)>1.19 or p.z<.145 or p.z>3.04:continue
		if t.basis.z.dot(Vector3(sin(m.yaw),0,cos(m.yaw)))<.43:continue
		var id:String=r.front_key+".lift."+spec.id+"."+str(r.level)
		var button:=t*Vector3(0,p.y+1.17,.13)
		if r._sight(button,3.32,"_lift")<0.:continue
		return r._offer("lift",id,spec,spec.title,p.z,"乘电梯 · 选楼层")
	for track in r.plan.get("escalators",[]):
		var up:bool=r.level==track.level
		if not up and r.level!=track.level+1:continue
		var direction:=1. if up else -1.
		var gap:float=track.start+r.local.z if up else -r.local.z-track.end
		if gap<-.07 or gap>1.81 or absf(r.local.x-track.x)>.612:continue
		if absf(r.local.y-r.plan.floors[r.level][1])>.099:continue
		if cos(m.yaw-r.active.facing.basis.get_euler().y)*direction<.56:continue
		var at:Vector3=r.active.facing*Vector3(track.x,r.local.y+1.,-float(track.start if up else track.end))
		if r._sight(at,2.1,"_belt")<0.:continue
		var stop:int=r.level+(1 if up else -1)
		var id:String=r.front_key+"."+track.id+"."+str(r.level)
		return r._offer("escalator",id,track,r.plan.floors[stop][0],gap,"乘扶梯到")
	return {}

func board(r,choice:Dictionary):
	if active() or offer(r).get("id")!=choice.id:return
	var m=r.app
	belt=choice.rec
	belt_up=r.level==belt.level
	src=r.level
	dest=src+(1 if belt_up else -1)
	near=src
	labels=r.plan.floors
	safe_exit=Vector3(belt.x,labels[dest][1],-float(belt.end)-1.13 if belt_up else -float(belt.start)+.946)
	if not is_finite(r.active.supported(r.active.facing*safe_exit)):
		belt={}
		m.hud.notify("扶梯出口暂时无法通行")
		return
	target=choice.id
	initial=r.local
	start_yaw=m.yaw
	start_pitch=m.pitch
	follow=m.avatar.third
	previous_hud=m.hud.visible
	m.hud.visible=true
	m.avatar.third=false
	m.avatar.actor.visible=false
	riding=true
	elapsed=0.
	duration=(belt.end-belt.start)/.798
	m.clear_interaction()
	_belt_pose(r,.0)
	r.operated.emit(target,"escalator.board")

func _belt_pose(r,t:float):
	var board_time:=1.04
	var move:=clampf((t-board_time)/duration,0.,1.)
	var u:=move if belt_up else 1.-move
	var along:float=lerpf(belt.start,belt.end,u)
	var z:float=labels[int(belt.level)][1]+u*belt.rise
	var approach:=smoothstep(0.,board_time,t)
	var exit_time:=smoothstep(0.,.93,t-duration-board_time)
	r.local=initial.lerp(Vector3(belt.x,z,-along),approach).lerp(safe_exit,exit_time)
	var m=r.app
	var yaw:float=r.active.facing.basis.get_euler().y+(.0 if belt_up else PI)
	m.yaw=lerp_angle(start_yaw,yaw,approach)
	m.pitch=lerpf(lerpf(start_pitch,.089 if belt_up else -.281,approach),-.052,exit_time)
	m.walker.position=r.active.facing*r.local
	phase="扶梯上行" if belt_up else "扶梯下行"
	near=src if move<.5 else dest
	var stride:float=snappedf(along-belt.start,belt.step)
	var shift:float=along-belt.start-stride
	r.active.rooms[belt.id].position=Vector3(.0,shift*belt.rise/(belt.end-belt.start),-shift)
	m.hud.queue_redraw()

func _total()->float:
	return duration+(START+2.79 if belt.is_empty() else 1.97)

func show(r,choice:Dictionary):
	if active() or offer(r).get("id")!=choice.id:return
	var m=r.app
	lift=choice.rec
	src=r.level
	near=src
	target=choice.id
	frame=_basis(lift)
	stops=lift.levels.map(func(j):return int(j))
	labels=r.plan.floors
	cursor=posmod(stops.find(src)+1,stops.size())
	prefix=""
	selecting=true
	previous_hud=m.hud.visible
	m.hud.visible=true
	m.clear_interaction()
	m._capture(false)
	m.hud.queue_redraw()

func _cell(i:int)->Rect2:
	if stops.size()>7:
		if i==0:return Rect2(466,260,508,67)
		return Rect2(466+((i-1)%4)*129,338+floorf((i-1)/4.)*98,121,89)
	return Rect2(466,259+i*73,508,65)

func _close(r):
	r.app._capture(true)
	r.app.hud.visible=previous_hud
	r.app.hud.queue_redraw()
	r.app.clear_interaction()
	selecting=false
	prefix=""

func reset(r):
	if not active():return
	if not belt.is_empty():
		r.active.rooms[belt.id].position=Vector3.ZERO
		belt={}
	if riding:
		r.app.avatar.third=follow
		r.app.avatar.warp(r.app.walker.position,r.app.yaw,.0)
	_close(r)
	riding=false
	lift={}
	target=""

func handle(r,e:InputEvent):
	if riding:
		if e is InputEventKey and e.pressed and not e.echo and e.keycode==KEY_ESCAPE:
			# End at a confirmed landing, never mid-shaft.
			elapsed=_total()+.01
			advance(r,0.)
		return
	if e is InputEventMouse:
		var p:Vector2=(e.position-r.app.hud._corner)/r.app.hud._hud_scale
		var click:bool=e is InputEventMouseButton and e.button_index==MOUSE_BUTTON_LEFT and e.pressed
		if click and CLOSE.has_point(p):
			_close(r)
			return
		for i in stops.size():
			if _cell(i).has_point(p) and stops[i]!=src:
				cursor=i
				if click:_choose(r,i)
				break
	elif e is InputEventKey and e.pressed and not e.echo:
		var k:int=e.keycode
		if k==KEY_ESCAPE:
			_close(r)
			return
		if k==KEY_BACKSPACE:prefix=""
		if k in [KEY_UP,KEY_DOWN,KEY_LEFT,KEY_RIGHT]:
			prefix=""
			var stride:=-1 if k in [KEY_LEFT,KEY_UP] else 1
			if stops.size()>7 and k in [KEY_UP,KEY_DOWN]:stride*=4
			cursor=posmod(cursor+stride,stops.size())
			if stops[cursor]==src:cursor=posmod(cursor+stride,stops.size())
		if k in [KEY_ENTER,KEY_KP_ENTER]:
			if prefix=="1":_number(r,"1")
			else:_choose(r,cursor)
		elif (k>=KEY_0 and k<=KEY_9) or (k>=KEY_KP_0 and k<=KEY_KP_9):
			var digit:=str(k-KEY_0 if k<=KEY_9 else k-KEY_KP_0)
			if digit=="1" and prefix.is_empty() and stops.size()>=10:prefix="1"
			else:_number(r,prefix+digit)
	r.app.hud.queue_redraw()

func _number(r,number:String):
	prefix=""
	for i in stops.size():
		if labels[stops[i]][0]==number+"F":
			_choose(r,i)
			return

func _choose(r,index:int):
	if not selecting or index<0 or index>=stops.size() or stops[index]==src:return
	var m=r.app
	_close(r)
	if not r.inside or r.level!=src or offer(r).get("id")!=target:return
	dest=int(stops[index])
	initial=r.active.facing.affine_inverse()*m.walker.position
	safe_exit=frame*Vector3(0,labels[dest][1],1.59)
	var ground:float=r.active.supported(r.active.facing*safe_exit)
	if not is_finite(ground):
		m.hud.notify("目的层出口暂时无法通行")
		return
	safe_exit.y=ground-r.active.facing.origin.y
	start_yaw=m.yaw
	start_pitch=m.pitch
	elapsed=0.
	duration=1.12+absf(labels[dest][1]-labels[src][1])*.314
	follow=m.avatar.third
	m.avatar.third=false
	m.avatar.actor.visible=false
	m.hud.visible=true
	riding=true
	phase="候梯"
	_tick_pose(r,0.)
	r.operated.emit(target,"lift.call")

func _travel(t:float)->float:
	# Half-cosine velocity ramp into a constant-speed cruise. Integrating the
	# velocity keeps both position and speed continuous at the ramp boundaries.
	if t<=0.:return 0.
	if t>=duration:return 1.
	if t>duration*.5:return 1.-_travel(duration-t)
	var a:=minf(1.12,duration*.5)
	return (.5*(t-a*sin(PI*t/a)/PI) if t<a else t-.5*a)/(duration-a)

func _tick_pose(r,t:float):
	var m=r.app
	var z0:float=labels[src][1]
	var z1:float=labels[dest][1]
	var finish:=START+duration
	var height:=lerpf(z0,z1,_travel(t-START))
	near=src
	for index in stops:
		if absf(labels[index][1]-height)<absf(labels[near][1]-height):near=int(index)
	var opening:=smoothstep(.23,.897,t)-smoothstep(2.83,3.483,t)+smoothstep(.069,.778,t-finish)-smoothstep(2.13,2.782,t-finish)
	var service:Dictionary=r.active.study.rig if r.active.study!=null else r.active.lift_rig
	for slot in service.get(lift.id,[]):
		var item:Node3D=slot[0]
		var landing:bool=slot[1]=="landing"
		var active_door:bool=not landing or near==slot[2]
		var shift:float=slot[3]*.791*opening if active_door else 0.
		item.position=slot[4]+frame.basis.x*shift
		if not landing:item.position.y+=height-float(labels[stops[0]][1])
		if slot[1]=="digit":item.visible=near==slot[2]
	var approach:=smoothstep(.0,.745,t)
	var inside:=smoothstep(.864,2.676,t)-smoothstep(.84,2.091,t-finish)
	var walk_to:=frame*Vector3(0,height,lerpf(1.59,-1.43,inside))
	r.local=initial.lerp(walk_to,approach)
	var face:Basis=r.active.facing.basis*frame.basis
	var yaw:=atan2(face.z.x,face.z.z)
	var turn:=smoothstep(1.936,3.392,t)
	m.yaw=lerp_angle(start_yaw,yaw,approach)+PI*turn
	m.pitch=lerpf(start_pitch,-.032,approach)+.16*(smoothstep(2.71,3.49,t)-smoothstep(.0,1.26,t-finish))
	m.walker.position=r.active.facing*r.local
	r.level=near
	if r.active.study!=null:r.active.study.show_floor(near)
	if t<.864:phase="候梯"
	elif t<2.676:phase="进入轿厢"
	elif t<START:phase="关门"
	elif t<finish:phase="上行" if z1>z0 else "下行"
	elif t<finish+.84:phase="到达"
	else:phase="走出电梯"
	m.hud.queue_redraw()

func advance(r,dt:float):
	if not riding:return
	elapsed+=dt
	var stairs:=not belt.is_empty()
	if stairs:_belt_pose(r,elapsed)
	else:_tick_pose(r,elapsed)
	if elapsed<_total():return
	r.local=safe_exit
	r.app.walker.position=r.active.facing*r.local
	var id:=target
	reset(r)
	r._locate()
	r.app.hud.notify("已到达 "+str(labels[dest][0])+"    ·    "+r.plan.titles[dest])
	r.operated.emit(id,"escalator.arrive" if stairs else "lift.arrive")
	r.app.nearby()

func draw(h,r):
	h.draw_set_transform(h._corner,0,Vector2.ONE*h._hud_scale)
	if riding:
		var bar:=Rect2(512,775,416,80)
		h._label("Esc   跳过乘梯过程",Vector2(512,879),15,h.LINEN,true,416,HORIZONTAL_ALIGNMENT_CENTER)
		h._panel(bar,h.DEEP,15)
		h._label(phase+"    "+labels[near][0]+"   →   "+labels[dest][0],Vector2(512,814),23,h.LINEN,true,416,HORIZONTAL_ALIGNMENT_CENTER)
		h._panel(Rect2(538,833,364,4),h.SAGE,2)
		h._panel(Rect2(538,833,364*clampf(elapsed/_total(),.01,1.),4),h.GOLD,2)
		return
	h.draw_rect(Rect2(-720,-450,2880,1800),Color("051d2399"))
	h._panel(CARD,h.LINEN,23)
	h._label(lift.title,Vector2(466,184),26,h.INK,true,438)
	h._panel(CLOSE,Color("e2ece2"),18)
	h._label("×",CLOSE.position+Vector2(0,34),28,h.INK,false,52,HORIZONTAL_ALIGNMENT_CENTER)
	h._label("选择楼层     ·     当前在 "+labels[src][0],Vector2(468,226),18,h.SAGE,true)
	for i in stops.size():
		var j:int=stops[i]
		var box:=_cell(i)
		var picked:=cursor==i
		var ink:Color=h.LINEN if picked else h.SAGE if src==j else h.INK
		h._panel(box,h.INK if picked else Color("e6e5db") if src==j else Color("e3eee7"),12)
		var label:String=r.plan.titles[j].split(" · ")[0]
		if src==j:label="当前楼层"
		if stops.size()>7 and i>0:
			h._label(labels[j][0],box.position+Vector2(0,36),24,ink,true,box.size.x,HORIZONTAL_ALIGNMENT_CENTER)
			h._label(label,box.position+Vector2(0,68),15,ink,false,box.size.x,HORIZONTAL_ALIGNMENT_CENTER)
		else:
			h._label(labels[j][0],box.position+Vector2(19,42),23,ink,true,64)
			h._label(label,box.position+Vector2(99,41),18,ink,true,389)
	var help:="点击楼层、按数字键或用方向键选中后回车。Esc 返回"
	if stops.size()>7:help="键入第二位，或按回车去 1 楼。退格清空" if prefix=="1" else "按数字选层。去 1 楼按 1 后回车。Esc 返回"
	h._label(help,Vector2(468,729),16,h.SAGE)
