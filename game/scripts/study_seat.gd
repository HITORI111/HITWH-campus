extends RefCounted
## Seats store the eye pose in entrance-local coordinates. Keep the visitor's
## collision capsule at the walkable aisle anchor, including while changing seats.
const TILE:=3.
var rows:Array=[]
var index:Dictionary={}
var current:Dictionary={}
var follow:=false
var original_yaw:=0.
var original_pitch:=0.

func reset(r):
	if not current.is_empty():stand(r,false)
	index.clear()
	rows=[]

func _cell(p:Array,level:int)->Vector3i:
	return Vector3i(floori(p[0]/TILE),level,floori(p[1]/TILE))

func setup(r):
	reset(r)
	rows=r.plan.get("seats",[])
	for level in rows.size():
		var deck:Array=rows[level]
		for k in deck.size():
			var seat:Array=deck[k]
			var cell:=_cell(seat,level)
			if not index.has(cell):index[cell]=[]
			index[cell].append(k)

func _around(cell:Vector3i)->Array:
	var ids:=[]
	for x in range(-1,2):
		for z in range(-1,2):
			var key:=cell+Vector3i(x,0,z)
			if index.has(key):ids.append_array(index[key])
	return ids

func _id(r,k:int)->String:
	return r.front_key+".seat."+str(r.level)+"."+str(k)

func offer(r)->Dictionary:
	if not current.is_empty():
		if r.state.has("table"):return r._offer("seat",current.id,current,r.state.meal,.0,"用餐")
		return r._offer("seat",current.id,current,"← → 换座",.0,"起身")
	if rows.is_empty() or not r.inside:return {}
	var origin:=Vector2(r.local.x,-r.local.z)
	var cell:=_cell([origin.x,origin.y],r.level)
	var yaw:float=r.app.yaw-r.active.facing.basis.get_euler().y
	var dir:=Vector2(-sin(yaw),cos(yaw))
	var best:=2.17
	var pick:={}
	for k in _around(cell):
		var p:Array=rows[r.level][k]
		var d:=Vector2(p[0],p[1])-origin
		var dist:=d.length()
		if dist>1.52 or absf(r.local.y-p[2])>.323:continue
		var alignment:=d.normalized().dot(dir)
		if alignment<.12 and dist>.48:continue
		var score:=dist+.637*(1.-alignment)
		if score>=best:continue
		var here:Vector3=r.active.facing*Vector3(p[0],p[2]+1.14,-float(p[1]))
		if r._sight(here,1.54,"_seat")<0.:continue
		best=score
		var verb:="入座听课" if r.zone.left(1) in ["N","M","G","B","H"] else "坐下"
		var meal:bool=p.size()>5 and r.state.has("meal")
		pick=r._offer("seat",_id(r,k),{"index":k},r.state.meal if meal else "按方向键换座",score,"入座并放下餐盘" if meal else verb)
	return pick

func _pose(r,k:int):
	var p:Array=rows[r.level][k]
	current={"id":_id(r,k),"index":k,"pos":r.active.facing*Vector3(p[0],p[2]+1.191,-float(p[1]))}
	r.app.avatar.third=false
	r.app.avatar.actor.visible=false
	r.app.yaw=r.active.facing.basis.get_euler().y-p[3]
	r.app.pitch=p[4]
	if p.size()>5 and r.state.has("meal"):
		var tray:Node3D=r.active.rooms["fx.tray"]
		tray.rotation.y=-float(p[3])
		tray.position=Vector3(p[0],p[2]+.791,-float(p[1]))-tray.basis.z*float(p[5])
		tray.visible=true
		if not r.state.has("table"):r.operated.emit(current.id,"meal.place")
		r.state.table=current.id
	else:r.operated.emit(current.id,"seat.sit")
	r.app._view()

func operate(r,choice:Dictionary):
	if not current.is_empty() and r.state.get("table","")==current.id:
		r.active.rooms["fx.tray"].visible=false
		r.state.erase("meal")
		r.state.erase("table")
		r.state.empty=true
		r.operated.emit(current.id,"meal.finish")
		r.app.hud.notify("用餐完毕   ·   起身后请到窗口旁归还餐盘")
		return
	if not current.is_empty():
		stand(r)
		return
	follow=r.app.avatar.third
	original_yaw=r.app.yaw
	original_pitch=r.app.pitch
	_pose(r,choice.rec.index)

func change(r,side:int):
	if current.is_empty():return
	var p:Array=rows[r.level][current.index]
	var right:=Vector2(cos(p[3]),-sin(p[3]))*float(side)
	var pick:=-1
	var minimum:=1.349
	for k in _around(_cell(p,r.level)):
		var q:Array=rows[r.level][k]
		if absf(q[2]-p[2])>.026 or cos(q[3]-p[3])<.996:continue
		var delta:=Vector2(q[0]-p[0],q[1]-p[1])
		var distance:=right.dot(delta)
		if distance<.225 or distance>minimum or absf(right.cross(delta))>.145:continue
		minimum=distance
		pick=k
	if pick>=0:
		_pose(r,pick)
		r.app.nearby()
	else:r.app.hud.notify("这一侧没有相邻座位")

func stand(r,signal_user:=true):
	if current.is_empty():return
	var target:String=current.id
	if r.state.has("table"):
		r.active.rooms["fx.tray"].visible=false
		r.state.erase("table")
		if signal_user:r.app.hud.notify("已带上餐盘，可重新选座")
	current={}
	r.app.avatar.third=follow
	r.app.yaw=original_yaw
	r.app.pitch=original_pitch
	r.app.avatar.warp(r.app.walker.position,r.app.yaw,.0)
	if signal_user:r.operated.emit(target,"seat.stand")
	r.app.clear_interaction()
