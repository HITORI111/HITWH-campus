extends RefCounted
## Permanent indoor space. It follows its host and occupies no outdoor
## physics layer. The only connection between the two is the open threshold.
const MODEL:=preload("res://scripts/indoor_model.gd")
const WINDOW:=preload("res://scripts/door_view.gd")
const GUIDE:={
	"m":"一至四层 · 20 间教室",
	"g":"一至二层 · G202 报告厅",
	"n":"一层和三层 · 4 间教室",
	"lib":"二层中庭 · 三层阅览区",
	"food":"一层 · 供餐窗口与侧厅",
	"d6e":"六层 · 东自习室与寝室",
	"d6w":"六层 · 西自习室与西厅",
	"d12":"六层 · 拱窗厅与两翼寝室",
	"d13":"首层 · 公共淋浴与洗衣房",
	"d14":"首层 · 寝室卫浴与健身区",
}
var app
var bays:=preload("res://scripts/window_sets.gd").new()
var seats:=preload("res://scripts/study_seat.gd").new()
var lift:=preload("res://scripts/lift.gd").new()
var entries:Dictionary={}
var markers:Dictionary={}
var layouts:Dictionary={}
var active
var prepared
var pending:=""
var interval:=.0
var slowest_slice:=0
var window
var inside:=false
var passage:=false
var level:=0
var local:=Vector3.ZERO
var zone:=""
var plan:Dictionary={}
var area_data:Array=[]
var state:Dictionary={}
var lobby:Dictionary={}
var last_room:=""
var surfaces:Dictionary={}
var front_key:=""
signal crossed(region_id:String,present:bool)
signal operated(target_id:String,action:String)

func _layer(node:Node):
	if node is VisualInstance3D:node.layers=MODEL.PLAYER
	for n in node.get_children():_layer(n)

func setup(main):
	app=main
	_layer(app.avatar.actor)
	WINDOW.warmup(app)
	app.cam.cull_mask=MODEL.OUTSIDE|MODEL.PLAYER|MODEL.TRANSOM
	var content=JSON.parse_string(FileAccess.get_file_as_string("res://data/interiors.json"))
	if not content is Dictionary or content.get("version")!=1:return
	var adapted:Dictionary={"sites":{},"entries":[]}
	if FileAccess.file_exists("res://data/studies.json") and FileAccess.file_exists("res://data/studies.bin"):
		var doc=JSON.parse_string(FileAccess.get_file_as_string("res://data/studies.json"))
		if doc is Dictionary and doc.get("version")==1 and doc.has("sites"):adapted=doc
	layouts=content.layouts
	for k in adapted.sites:
		var spec:Dictionary=adapted.sites[k]
		spec.images=adapted.textures
		layouts[{"apt13a":"d13","apt14a":"d14"}.get(k,k)]=spec
	bays.setup(app.world,content.get("windows",{}))
	var order:=["m","g","n","lib","food","d6e","d6w","d12","d13a","d13b","d14a","d14b","d14c"]
	for rec in content.entries:
		if rec.key not in order:order.append(rec.key)
	for rec in adapted.get("entries",[]):
		if rec.key not in order:
			order.append(rec.key)
			content.entries.append(rec)
	for id in order:
		var r:Dictionary={}
		for rec in content.entries:
			if rec.key==id:r=rec
		if r.is_empty() or not app.world.registry.has(r.host) or not layouts.has(r.layout):continue
		entries[r.key]=r
		if r.key.begins_with("d6"):
			lobby[r.key]=WINDOW.lobby_frame(app.world.registry[r.host],anchor(r),("东" if r.key=="d6e" else "西")+" 侧 走 廊",app.world.font)
		if r.key in ["n","d","f"] and (r.key!="n" or layouts.n.get("entry_level",0)==1):
			var span:Array=layouts[r.layout].entry
			var label:String={"n":"","d":"D 楼    教学入口","f":"F 楼    实验教室"}[r.key]
			lobby[r.key]=WINDOW.idle_portal(app.world.registry[r.host],anchor(r),span[0],span[1],label,app.world.font)
		var hint:String=GUIDE.get(r.layout,"")
		if r.key=="food" and layouts.food.floors.size()==4:hint="四层 · 扶梯、客梯和特色餐厅"
		if layouts[r.layout].has("titles"):
			hint=str(layouts[r.layout].floors.size())+" 层    ·    "+str(layouts[r.layout].titles[layouts[r.layout].entry_level])
			if r.key=="n":hint="五层 · 东门进二层，双庭、报告厅和客梯"
			if r.layout in ["d13","d14"]:hint="13 层    ·    自习区、寝室、客梯"
		elif r.layout in ["d6e","d6w","d12"] and layouts[r.layout].floors.size()==1:
			hint=hint.replace("六层","首层")
		var point:={"id":"entry_"+r.key,"group":8,"name":r.title,"target":r.key,
			"hint":hint,"pitch":-.135}
		refresh(point)
		markers[r.key]=app.world.data.tour.size()
		app.world.data.tour.append(point)
	app.world.building_changed.connect(_changed)

func anchor(rec:Dictionary)->Transform3D:
	var host:Node3D=app.world.registry[rec.host]
	var p:Array=rec.local
	return host.global_transform*Transform3D(Basis(Vector3.UP,rec.yaw),Vector3(p[0],p[1],p[2]))

func refresh(point:Dictionary)->bool:
	var r:Dictionary=entries[point.target]
	var frame:=anchor(r)
	var p:Vector3=frame*Vector3(0,0,r.extent)
	point.x=p.x
	point.z=p.z
	point.landing_y=p.y+.06
	point.yaw=atan2(frame.basis.z.x,frame.basis.z.z)
	return app.world.registry[r.host].visible

func _changed(id:String,now:Dictionary):
	for k in entries:
		if entries[k].host==id:refresh(app.world.data.tour[markers[k]])
	if prepared!=null and prepared.record.host==id:cancel()
	if active==null or active.record.host!=id:return
	if now.visible and active.root.global_transform.is_equal_approx(active.facing):return
	var rescue:=inside or passage
	reset()
	if rescue:
		app.travel(0)
		app.hud.notify("建筑位置或状态已变化，已返回"+app.world.data.places[0].name)

func _side(value:bool):
	if inside==value:return
	inside=value
	app.cam.cull_mask=(MODEL.ROOM if inside else MODEL.OUTSIDE)|MODEL.PLAYER|MODEL.TRANSOM
	app.avatar.query.collision_mask=MODEL.WALL|MODEL.STEP if inside else 3
	app.avatar.locomotion.terrain=null if inside else app.world
	app.avatar.shore.reset()
	app.clear_interaction()
	app.zones.set_indoor(active.record.region if inside else "")
	app.hud.interior=self if inside else null
	app.hud.refresh_indoor()
	if inside:
		level=int(plan.get("entry_level",0))
		var extra:="    ·    图中 G 为解谜点" if app.puzzles.registry.pins.has(front_key) else ""
		app.hud.notify(active.record.title+"    ·    F 交互    M 楼层图"+extra)
		app.story.tick(app.walker.position,app.cam,true)
	else:
		app.story.tick(app.walker.position,app.cam,app.guide.opened or app.hud.map_open)
	crossed.emit(active.record.region,inside)

func reset():
	lift.reset(self)
	seats.reset(self)
	cancel()
	interval=.0
	if active==null:return
	_side(false)
	passage=false
	app.walker.collision_mask=1
	if lobby.has(front_key):lobby[front_key].visible=true
	window.dispose()
	active.dispose()
	active=null
	window=null
	plan={}
	area_data.clear()
	surfaces.clear()
	state.clear()
	last_room=""
	front_key=""
	level=0
	zone=""

func cancel():
	if prepared!=null:prepared.dispose()
	prepared=null
	pending=""

func _start(r:Dictionary)->bool:
	if prepared!=null and prepared.record.key==r.key:return true
	cancel()
	prepared=MODEL.new()
	if prepared.begin(app.world,r,layouts[r.layout]):return true
	cancel()
	return false

func service(delta:float):
	if app.hud.map_open or app.guide.opened or app.wardrobe.opened or app.evidence.visible or app.flying:
		pending=""
		if app.flying:cancel()
		return
	if active!=null:return
	if prepared!=null:
		var rel:Vector3=prepared.facing.affine_inverse()*app.walker.position
		if rel.length()>13.51 or rel.z<-.99:
			cancel()
	var now:=Time.get_ticks_usec()
	interval-=delta
	if interval<=0. and pending.is_empty():
		interval=.126
		var best:=12.
		var near:Dictionary={}
		for r in entries.values():
			if not app.world.registry[r.host].visible:continue
			var t:=anchor(r)
			var p:Vector3=t.affine_inverse()*app.walker.position
			if absf(p.y)>2.3 or p.z<-.36 or p.z>12. or absf(p.x)>5.1:continue
			var align:=t.basis.z.dot(Vector3(sin(app.yaw),0,cos(app.yaw)))
			if align<.04 and p.length()>4.16:continue
			var merit:=p.length()+2.33*(1.-align)
			if merit<best:
				near=r
				best=merit
		if not near.is_empty():_start(near)
	if prepared==null:return
	if not prepared.ready:
		var limit:=3850 if pending.is_empty() else 5660
		if not prepared.prepare(limit):
			cancel()
			app.hud.notify("室内文件不完整，大门保持关闭")
			return
		slowest_slice=maxi(slowest_slice,Time.get_ticks_usec()-now)
	if pending.is_empty() or not prepared.ready:return
	# Re-check the same side, exact door and unblocked sight line. A stale
	# F cannot open a different building, or fire behind a travel dialog.
	var expected:=pending
	pending=""
	if not app.captured and not app.testing:return
	app.focus.resolve(app)
	var pick:Dictionary=app.focus.shown
	if pick.get("kind")=="outside" and pick.id==expected:
		operate(pick)
		app.focus.resolve(app)

func _build(r:Dictionary)->bool:
	if active!=null and active.record.key==r.key:return true
	if inside or passage:return false
	if active!=null:reset()
	if pending==r.entrance:
		pending=""
		app.hud.notify("已取消开门")
		return false
	if not _start(r):
		app.hud.notify("室内数据未能载入，大门保持关闭")
		return false
	if not prepared.ready:
		pending=r.entrance
		return false
	active=prepared
	prepared=null
	plan=active.layout
	seats.setup(self)
	front_key=r.key
	if lobby.has(front_key):lobby[front_key].visible=false
	for group in active.rooms:
		if group.begins_with("fx."):active.rooms[group].visible=false
	for a in plan.areas:
		var polygon:=PackedVector2Array()
		for p in a.poly:polygon.append(Vector2(p[0],p[1]))
		area_data.append([a,polygon])
		if a.kind=="room":
			var group:String="class."+a.id
			if active.rooms.has(group):surfaces[a.id]=active.rooms[group]
	_update_visibility()
	active.attach()
	window=WINDOW.new()
	window.create(active)
	return true

func _reading_light():
	if active==null:return
	var point:=Vector3(0.,-100.,0.)
	for item in plan.items:
		if item.kind=="lamp" and item.data.has("bulb") and state.has(item.id) and item.id==zone+".light":
			point=MODEL.pos(item.data.bulb)
			break
	active.material.set_shader_parameter("reading",point)

func _update_visibility():
	if plan.has("escalators"):
		for j in plan.floors.size():
			active.rooms["canteen."+str(j)].visible=absi(level-j)<=1
	if not plan.get("lifts",[]).is_empty() or front_key.begins_with("apt"):
		for j in plan.floors.size():
			var name:="residence."+str(j)
			if active.rooms.has(name):active.rooms[name].visible=absi(j-level)<=1
	if plan.has("repeat"):
		for k in active.placards:active.placards[k].visible=absi(k-level)<=1
		for k in plan.floors.size():
			var storey:String="storey."+str(k)
			if active.rooms.has(storey):active.rooms[storey].visible=absi(k-level)<=1
		for door in active.doors.values():door.frame.visible=absi(int(door.spec.level)-level)<=1
	for id in surfaces:
		var obj:Node3D=surfaces[id]
		# A classroom includes its enclosing wall. Keep the envelope and
		# hide only the repeated furniture behind a closed door.
		var show:bool=zone==id or last_room==id
		if not show:
			for suffix in ["",".1",".2"]:
				var leaf:Dictionary=active.doors.get(id+suffix,{})
				if not leaf.is_empty() and leaf.progress>0.:
					show=true
					break
		for child in obj.get_children():
			if child is MultiMeshInstance3D:child.visible=show

func _locate():
	var point:=Vector2(local.x,-local.z)
	var index:=0
	var name:=""
	for i in plan.floors.size():
		if local.y>=float(plan.floors[i][1])-.24:index=i
	for pair in area_data:
		var a:Dictionary=pair[0]
		if a.level!=index or not Geometry2D.is_point_in_polygon(point,pair[1]):continue
		name=a.id
		if a.kind in ["room","stair","wash","study"]:break
	if zone!=name or index!=level:
		last_room=zone
		zone=name
		level=index
		if active.study!=null:active.study.show_floor(level)
		_reading_light()
		_update_visibility()
		app.hud.queue_redraw()

func tick(dt:float):
	if active==null or lift.active():return
	local=active.root.to_local(app.walker.position)
	if not inside and passage and not active.front.open and local.z>.546:
		passage=false
		app.walker.collision_mask=1
	if not inside and not passage and (app.flying or local.length()>9.5):
		reset()
		return
	if not active.moving.is_empty():
		active.advance(app.walker.position,dt)
		_update_visibility()
	if inside:_locate()

func lens():
	if active==null:return
	active.weather()
	window.update(app.cam,active,inside)

func camera_limit()->float:
	if active==null:return INF
	var p:Vector3=active.root.to_local(app.walker.position)
	if absf(p.x)>plan.entry[0]*.5+1.91 or p.y>3.19:return INF
	# Keep the eye on the capsule's side of the aperture and ease the
	# follow camera towards the head as the visitor crosses the door.
	return maxf(0.,absf(p.z)-.137)

func _transit(goal:Vector3)->bool:
	var q:Vector3=active.root.to_local(goal)
	return absf(q.x)<active.aperture-.321 and q.z> -1. and q.z<.86 and absf(q.y)<.54

func approach_velocity(velocity:Vector3,dt:float)->Vector3:
	# The capsule can brush an open jamb while the player looks around.
	# Slide at walking speed until the *whole* capsule fits. Preserve
	# intentional strafing, stationary poses and the closed-door sweep.
	if active==null or not active.front.open or active.front.progress<1.:return velocity
	if inside or passage or app.rise>.002 or dt<=0. or absf(local.y)>.51 or local.z<0. or local.z>1.26:return velocity
	var limit:float=active.aperture-.349
	var overlap:float=absf(local.x)-limit
	if overlap<=.0 or overlap>.169:return velocity
	var normal:Vector3=active.facing.basis.z
	var tangent:Vector3=active.facing.basis.x*signf(local.x)
	var forward:float=-velocity.dot(normal)
	if forward<=.0 or absf(velocity.dot(tangent))>forward*.16:return velocity
	var lateral:=minf(overlap/dt,forward*.34)
	return (-normal*forward-tangent*lateral).limit_length(velocity.length())

func walk(axis:Vector3,fast:bool,dt:float)->bool:
	if active==null or app.flying:return false
	var feet:Vector3=app.walker.position
	var v:=Vector3(axis.x,0,axis.z).limit_length().rotated(Vector3.UP,app.yaw)
	if not inside and not passage:
		if app.rise>.002 or not active.front.open or not _transit(feet+v*.099):return false
		if local.z>.42 and v.dot(active.facing.basis.z)>=0.:return false
		passage=true
		app.walker.collision_mask=MODEL.WALL
		app.jump_speed=.0
		app.rise=.0
	var pace:float=(5.12 if fast else 1.973) if app.avatar.third else (5.64 if fast else 2.89)
	var approach:float=app.WATER_MOTION.pace(app.avatar.third,fast,.0)
	if absf(local.x)<plan.entry[0] and absf(local.y)<.65:pace=lerpf(pace,approach,smoothstep(-1.4,.93,local.z))
	var step:=v*pace*dt
	var count:=maxi(1,ceili(step.length()/.077))
	step/=float(count)
	for i in count:
		var old:Vector3=app.walker.position
		var dest:=old+step
		var next:Vector3=active.root.to_local(dest)
		var exterior:bool=next.z>.0 and absf(next.y)<.51 and absf(next.x)<plan.entry[0]*.5+.21
		if exterior:
			if absf(next.x)>active.aperture-.306:
				next.x=clampf(next.x,-maxf(0.,active.aperture-.32),maxf(0.,active.aperture-.32))
				dest=active.root.to_global(next)
			# Reuse the exterior stair plane right up to the threshold.
			# The steepest approach (13B) has 44 cm of rise within this zone.
			var base:float=active.facing.origin.y
			var surface:float=app.floor_for(dest.x,dest.z,old.y)
			dest.y=lerpf(base,clampf(surface,base-.635,base+.22),smoothstep(.0,.412,next.z))
		else:
			dest.y=active.supported(dest)
			if not is_finite(dest.y):
				# Slide along the lip of a void. Never snap down an entire floor.
				dest=Vector3(old.x,old.y,old.z+step.z)
				dest.y=active.supported(dest)
				if not is_finite(dest.y):
					dest=Vector3(old.x+step.x,old.y,old.z)
					dest.y=active.supported(dest)
					if not is_finite(dest.y):break
		app._sweep(dest-old)
		local=active.root.to_local(app.walker.position)
		var in_gap:bool=absf(local.x)<plan.entry[0]*.5+.21 and absf(local.y)<.681
		# Some wings extend in front of the central doors. Do not mistake
		# their negative depths, or the storey above, for the main exit.
		if in_gap and (passage or inside and local.z>=-.56):
			if local.z<.0 and not inside:_side(true)
			if local.z>=.0 and inside:_side(false)
			passage=local.z>=-.42
			if local.z>=.85:
				app.walker.collision_mask=1
				passage=false
				var p:Vector3=app.walker.position
				app.walker.position.y=app.floor_for(p.x,p.z,p.y)
				break
		elif inside:passage=false
		if not exterior and inside:
			var y:float=active.supported(app.walker.position)
			if is_finite(y):app.walker.position.y=y
			else:app.walker.position=old
		if not inside and not passage:break
	if inside:_locate()
	app.avatar.tick(app.walker.position,app.walker.position-feet,dt,.0,.0,false)
	return true

func _sight(p:Vector3,range_m:float,object_id:String,outdoor:=false)->float:
	var feet:Vector3=app.walker.position
	var delta:=p-feet
	var length:=Vector2(delta.x,delta.z).length()
	if length>range_m or delta.y<-.72 or delta.y>2.65:return -1.
	var alignment:=Vector2(delta.x,delta.z).normalized().dot(Vector2(-sin(app.yaw),-cos(app.yaw)))
	if alignment<.29 and length>.48:return -1.
	var eye:=feet+Vector3.UP*1.47
	var mask:=1 if outdoor else MODEL.WALL|MODEL.STEP
	var query:=PhysicsRayQueryParameters3D.create(eye,p,mask)
	var hit:Dictionary=app.get_world_3d().direct_space_state.intersect_ray(query)
	if not hit.is_empty():
		var margin:float=p.distance_to(hit.position)
		if outdoor:
			if margin>.42 or hit.collider.get_parent().get_meta("id","")!=object_id:return -1.
		elif hit.collider.get_meta("leaf_id","")!=object_id and margin>.119:return -1.
	return length+(1.-alignment)*1.74

func _offer(kind:String,key:String,r:Dictionary,title:String,score:float,action:String)->Dictionary:
	return {"kind":kind,"id":key,"title":title,"rec":r,"score":score,"action":action,
		"prompt":"F    "+action+"    ·    "+title}

func _verb(it:Dictionary)->String:
	match it.kind:
		"lecture":
			var on:bool=active.screens[it.id].visible==it.data.get("projection",false)
			return "关闭放映" if on else "打开放映"
		"meal":return "查看窗口" if state.has("meal") or state.has("empty") else "取餐"
		"dine":
			if state.has("table"):return "用餐" if state.table==it.id else "查看餐位"
			return "放下餐盘" if state.has("meal") else "查看餐位"
		"return_tray":return "归还餐盘"
		"catalog":return "查询馆藏"
		"return":return "还书"
		"book":return "归还" if state.has("book") else "借阅"
		"read":return "阅读" if state.has("book") else "查看阅览席"
		"tap":return "关水" if state.has(it.id) else "开水"
		"lamp":return "关灯" if state.has(it.id) else "开灯"
		"washer":return "停止" if state.has(it.id) else "启动"
		"water":return "接水"
		"study":return "查看自习席"
	return "查看"

func focus()->Dictionary:
	if lift.active():return {}
	if not seats.current.is_empty():return seats.offer(self)
	var result:Dictionary=lift.offer(self)
	if not result.is_empty():return result
	if not inside:
		for pair in app.world.doors.pairs:
			if not pair.frame.is_visible_in_tree():continue
			var near:Vector3=pair.frame.to_local(app.walker.position)
			if absf(near.x)>1.59 or absf(near.y)>.53 or absf(near.z)>2.68:continue
			var reach:=_sight(pair.frame.to_global(Vector3.UP*1.19),2.68,pair.owner,true)
			if reach>=0. and reach<result.get("score",INF):
				result=_offer("lobby",pair.id,pair,"六公寓中厅",reach,"关闭玻璃门" if pair.open else "打开玻璃门")
		for k in entries:
			var r:Dictionary=entries[k]
			if not app.world.registry[r.host].visible:continue
			var t:=anchor(r)
			var q:Vector3=t.affine_inverse()*app.walker.position
			if q.z<-.42 or q.z>3.38 or absf(q.y)>.931 or absf(q.x)>2.3:continue
			var score:=_sight(t*Vector3(0,1.32,.018),3.4,r.host,true)
			if score<.0 or score>=result.get("score",INF):continue
			var action:="关门" if active!=null and front_key==k and active.front.open else "开门"
			if pending==r.entrance:action="取消开门"
			result=_offer("outside",r.entrance,r,r.title,score,action)
		return result
	if active==null:return {}
	for id in active.doors:
		var d:Dictionary=active.doors[id]
		var spec:Dictionary=d.spec
		if spec.level!=level:continue
		var at:Vector3=d.frame.to_global(Vector3(0,1.235,0))
		var score:=_sight(at,2.79,id)
		if score<.0 or score>=result.get("score",INF):continue
		var verb:="未开放" if spec.locked else "关门" if d.open else "开门"
		var label:String=spec.title if not d.entry else "返回校园" if not front_key.begins_with("d6") else "返回六公寓中厅"
		result=_offer("leaf",active.record.entrance if d.entry else front_key+".door."+id,d,label,score,verb)
	for it in plan.items:
		if it.level!=level:continue
		var at:Vector3=active.root.to_global(MODEL.pos(it.p))
		var score:=_sight(at,it.reach,"_fixture")
		if score<.0 or score>=result.get("score",INF):continue
		result=_offer("fixture",front_key+".item."+it.id,it,it.title,score,_verb(it))
	return result if not result.is_empty() else seats.offer(self)

func operate(choice:Dictionary):
	var r:Dictionary=choice.rec
	var door:Dictionary={}
	match choice.kind:
		"seat":
			seats.operate(self,choice)
			return
		"escalator":
			lift.board(self,choice)
			return
		"lift":
			lift.show(self,choice)
			return
		"lobby":
			if app.world.doors.manual(r,app.walker.position):operated.emit(choice.id,"open" if r.open else "close")
			else:app.hud.notify("请先让开玻璃门")
			return
		"outside":
			if not _build(r):return
			door=active.front
		"leaf":door=r
		"fixture":
			var action:=use(r)
			if not action.is_empty():operated.emit(choice.id,action)
			return
		_:return
	if door.spec.locked:
		app.hud.notify("这部分暂不开放")
		return
	if not active.toggle(door,app.walker.position):
		app.hud.notify("请先离开门扇范围")
		return
	if door.entry and door.open:app.hud.notify("门已打开    ·    向前走穿过门厅")
	operated.emit(choice.id,"open" if door.open else "close")

func use(it:Dictionary)->String:
	var action:=""
	var line:String=it.data.get("line",it.title)
	match it.kind:
		"lecture":
			var screen:MeshInstance3D=active.screens[it.id]
			screen.visible=not screen.visible
			var on:bool=screen.visible==it.data.get("projection",false)
			action="projector.on" if on else "projector.off"
			line="正在放映课程" if on else "投影已关闭"
		"meal":
			if state.has("empty"):line="请先把餐盘送到回收台"
			elif state.has("meal"):line="已取餐    "+state.meal
			else:
				action="meal.collect"
				state.meal=it.data.menu
				line="已取餐    "+state.meal+"    ·    找一个餐位用餐"
		"dine":
			if state.has("table"):
				if state.table!=it.id:
					line="请回到刚才的餐位用餐"
				else:
					line="已用餐    "+state.meal+"    ·    请到入口旁归还餐盘"
					state.erase("meal")
					state.erase("table")
					action="meal.finish"
					state.empty=true
					active.rooms["fx."+it.id].visible=false
			elif state.has("meal"):
				action="meal.place"
				state.table=it.id
				active.rooms["fx."+it.id].visible=true
				line="餐盘已放好    ·    再按 F 用餐"
			elif state.has("empty"):line="请先归还餐盘"
			else:line="空座    ·    请先到供餐窗口取餐"
		"return_tray":
			if state.has("table"):line="餐盘还在餐桌上"
			elif state.has("empty") or state.has("meal"):
				state.erase("empty")
				state.erase("meal")
				action="meal.return_tray"
				line="餐盘已归还"
			else:line="这里可以归还餐盘"
		"book":
			if state.has("book"):
				line="已归还    "+state.book
				action="book.return"
				state.erase("book")
			else:
				action="book.borrow"
				state.book=it.data.book
				line="已借阅    "+state.book+"    ·    在阅览桌前按 F 阅读"
		"return":
			if state.has("book"):
				line="已归还    "+state.book
				action="book.return"
				state.erase("book")
			else:line="尚未借书    ·    在书架端部按 F 选择图书"
		"read":
			if state.has("book"):
				action="book.read"
				line="正在阅读    "+state.book
			else:line="这里有空位    ·    从旁边的书架选一本书"
		"lamp","tap","washer":
			var on:=not state.has(it.id)
			action=it.kind+(".on" if on else ".off")
			if on:state[it.id]=true
			else:state.erase(it.id)
			if it.kind=="lamp":_reading_light()
			if active.rooms.has("fx."+it.id):active.rooms["fx."+it.id].visible=on
			line=it.data.get("on","已开启") if on else it.data.get("off","已关闭")
		"water":action="water.fill"
		"catalog":action="catalog.search"
		_:action="inspect"
	app.hud.speech(it.title,line)
	app.hud.queue_redraw()
	return action
