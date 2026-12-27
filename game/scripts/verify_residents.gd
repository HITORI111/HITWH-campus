extends RefCounted
## Probe the complete course, including the protected space around a walker.
const ROUTE=preload("res://scripts/walking_route.gd")
var m
var q
var w
var total:=0
var density:=.173
var space:PhysicsDirectSpaceState3D
var body:=CapsuleShape3D.new()
var query:=PhysicsShapeQueryParameters3D.new()

func setup(owner_test,main):
	m=main
	q=owner_test
	w=m.world
	space=m.get_world_3d().direct_space_state
	body.height=1.84
	body.radius=.392
	query.collision_mask=1
	query.shape=body

func contact(p:Vector2)->String:
	var h:float=w.terrain_y(p.x,p.y)
	query.transform=Transform3D(Basis.IDENTITY,Vector3(p.x,h+.956,p.y))
	var hits:=space.intersect_shape(query,1)
	if not hits.is_empty():
		var obj:Node=hits[0].collider
		return str(obj.get_parent().name)+"/"+str(obj.name)
	return ""

func ground(p:Vector2)->int:
	return w.surfaces[floori((p.y+1100.)*4)*4800+floori((p.x+800.)*4)]

func check_route(path,verbose:bool):
	var steps:=ceili(path.length/density)
	var worst:=0.
	var before:=0.
	var blocked:=0
	var first:=""
	var last:=""
	var mat:={}
	var problem:=Vector2.ZERO
	var start:Vector2=path.start
	var steep:=Vector2.ZERO
	# Drive the same approach sensor that operates during real NPC walks.
	var active_doors:=false
	for door in w.doors.pairs:
		var p:Vector3=door.frame.global_position
		if path.bounds.grow(5.).has_point(Vector2(p.x,p.z)):active_doors=true
	for k in steps+1:
		var s:Vector2=path.sample(path.length*k/maxi(steps,1))
		var terrain:=ground(s)
		mat[terrain]=mat.get(terrain,0)+1
		if active_doors:
			w.doors.observe(Vector3(s.x,w.terrain_y(s.x,s.y),s.y))
			w.doors.tick(Vector3.ZERO,density/1.6,false,true)
		var reason:=contact(s)
		if terrain==4:reason="water"
		if not m._inside_boundary(Vector3(s.x,0,s.y)):reason="perimeter"
		if reason!="":
			if blocked==0:
				problem=s
				first=reason
			last=reason+" "+str(s)
			blocked+=1
		var h:float=w.terrain_y(s.x,s.y)
		if k>0 and absf(h-before)>worst:
			worst=absf(h-before)
			steep=s
		before=h
		total+=1
	if verbose:
		print(path.key,"  ",mat,"  length %.1f peak %.3f"%[path.length,worst]," at ",steep if worst>.056 else Vector2.ZERO," failures ",blocked," ",first," ",problem," to ",last)
	q.check(blocked==0 and worst<.114,"walk "+path.key+" contact "+first+" "+str(problem)+" total "+str(blocked)+" step "+str(worst))

func map_local(key:String,origin:Vector2,span:Vector2,stride:float):
	var marks:="g·a.~YWtr-+PsTDSbc"
	print("Route debug ",key," ",origin," "+str(span)+" "+str(stride))
	for iz in floori(span.y/stride)+1:
		var line:=""
		for ix in floori(span.x/stride)+1:
			var p:=origin+Vector2(ix,iz)*stride
			line+="#" if contact(p)!="" else marks[ground(p)]
		print("%7.1f  "%(origin.y+iz*stride),line)

func run(test,main,verbose:=false):
	setup(test,main)
	var src:Dictionary=JSON.parse_string(FileAccess.get_file_as_string("res://data/residents.json"))
	var paths:={}
	for k in src.paths:
		paths[k]=ROUTE.new().setup(k,src.paths[k])
	var special:={}
	for rec in src.people:
		special[rec.route]=rec.get("event","")
	for event in ["","concert","market","sports"]:
		w.set_event(event)
		for k in paths:
			if special[k]!="" and special[k]!=event:continue
			var path=paths[k]
			if event!="":
				var a:Vector3=w.registry[event].position
				if not path.bounds.intersects(Rect2(Vector2(a.x,a.z),Vector2.ZERO).grow(96.)):continue
			check_route(path,verbose)
	w.set_event("")
	print("Residents full height capsule sweep ",total," points on ",paths.size()," routes. 3 event layouts.")
	var args:=OS.get_cmdline_user_args()
	if "--local" in args:
		for input in args.slice(args.find("--local")+1):
			var fields:=input.split(",")
			map_local(fields[0],Vector2(float(fields[1]),float(fields[2])),Vector2(float(fields[3]),float(fields[4])),float(fields[5]))

func roster(test,main):
	setup(test,main)
	var c=m.students
	var user=preload("res://scripts/verify_avatar.gd").new()
	user.setup(q,m)
	c.set_enabled(true)
	w.set_event("")
	w.set_climate(1,false)
	var ticks:=0
	var classes:={}
	var names:={}
	var ids:={}
	for npc in c.people.values():
		q.check(not names.has(npc.data.name) and not ids.has(npc.data.id),"resident id")
		names[npc.data.name]=true
		ids[npc.data.id]=true
		classes[npc.data.style]=true
		q.check(npc.data.id==npc.model.get_meta("actor_id"),"actor id")
		q.check(npc.enabled==(not npc.data.has("event")),"initial people")
		for weather in [1,3]:
			w.season=weather
			npc.season(c)
			var matched:Dictionary=c.far_book.data.styles[npc.profile]
			var keys:Array=m.closet.outfit(npc.look).values()
			keys.erase("")
			q.check(matched.pieces.all(func(k):return keys.has(k)) and keys.all(func(k):return k=="" or matched.pieces.has(k)),"lod disagreement "+npc.data.id)
			var last:=100000
			for level in [0,1,2]:
				npc.display(c,level)
				if level==0:
					q.check(not npc.merged.visible and npc.model.pieces["face"].visible,"close student missing face")
					continue
				var shape=npc.merged.mesh
				var triangles:int=shape.surface_get_array_index_len(0)/3
				q.check(npc.merged.visible and not npc.model.pieces["face"].visible and triangles>1500 and triangles<last,"detail steps "+str(triangles))
				last=triangles
				ticks+=1
		npc.hide()
	q.check(classes.size()==m.closet.presets.size() and ids.size()==93,"resident assortment")
	w.set_climate(1,false)
	for e in w.EVENTS:
		w.set_event(e)
		var n:=0
		for npc in c.people.values():
			if npc.enabled:n+=1
			q.check(npc.enabled==(not npc.data.has("event") or npc.data.event==e),"resident event")
		q.check(n=={"":39,"concert":47,"market":68,"sports":56}[e],"visible people "+e+" "+str(n))
		if e in ["concert","sports"]:
			var count:int=w.audience.visible_count
			q.check(count>=(48 if e=="concert" else 340) and w.audience.loaded==e,"audience absent "+e)
			w.set_trial(false)
			q.check(w.audience.visible_count<=count and w.audience.visible_count>=.56*count,"audience low")
			w.set_trial(true)
			q.check(w.audience.visible_count==count,"audience restore")
			print("Audience ",e," ",count," seats, ",w.audience.groups.size()," draws")
		else:q.check(w.audience.visible_count==0,"audience remained visible")
	var at:=Vector3(-302.07,9.1,211.8)
	var timing:={}
	var finish:=func(id:String,lane:int,seconds:float):
		var pos:Vector3=c.people[id].position
		q.check(not timing.has(lane) and pos.z>=189. and pos.z<189.32 and absf(pos.x+297.5+(lane-.5)*1.22)<.31,"race finish position "+str(pos))
		timing[lane]=[id,seconds]
	c.sprint_crossed.connect(finish)
	for j in 362:c.tick(at,at+Vector3.UP*6.,.05)
	c.sprint_crossed.disconnect(finish)
	q.check(timing.size()==6 and timing.values().all(func(v):return v[1]>11.3 and v[1]<12.8),"six runners finish "+str(timing))
	print("Sprint timing ",timing)
	w.set_event("")
	w.set_climate(3,true)
	var night_count:int=c.people.values().filter(func(k):return k.enabled).size()
	q.check(night_count>10 and night_count<38,"night rota")
	w.set_climate(1,false)
	m._place(-306.9,-299.35,.0,-.15)
	for j in 12:c.tick(m.cam.position,m.walker.position,1./60.)
	m.nearby()
	q.check(m.contact!=null and m.contact.data.id=="tian_an","primary contact with speaker")
	var original:Dictionary=m.closet.saved.duplicate()
	var role=c.people["tian_an"]
	user.key(KEY_F)
	m.inspect()
	q.check(c.picked==role.data.id and m.hud.speaker.contains(role.data.name) and role.talking>4.,"speaker interaction")
	var elbow:Vector3=role.model.point("elbow_r")
	for j in 37:c.tick(m.cam.position,m.walker.position,1./60.)
	q.check(elbow.distance_to(role.model.point("elbow_r"))>.176,"student did not wave")
	user.key(KEY_G)
	m.inspect()
	q.check(m.wardrobe.opened and m.wardrobe.draft==role.look and original==m.closet.saved,"try on friend's outfit")
	user.key(KEY_ESCAPE)
	q.check(m.closet.saved==original,"borrow without applying")
	var contacts:int=role.met
	user.key(KEY_J)
	user.key(KEY_F)
	m.inspect()
	q.check(role.met==contacts+1 and not m.inspection_pending,"distant tracking swallowed nearby contact")
	user.key(KEY_J)
	user.key(KEY_Z)
	user.step(17,Vector3.ZERO)
	q.check(m.avatar.locomotion.movement=="greet","player greeting")
	user.key(KEY_X)
	user.step(20,Vector3.ZERO)
	q.check(m.avatar.locomotion.movement=="dance","player dance")
	user.step(140,Vector3.FORWARD)
	var gap:float=m.walker.position.distance_to(role.position)
	q.check(not m.avatar.locomotion.play_dance and gap>.62 and gap<1.5,"player contact "+str(gap))
	user.key(KEY_V)
	var where:Vector3=Vector3(-305.2,w.terrain_y(-305.2,-252.),-252.)
	var p1=c.people["zhao_ming"]
	var p2=c.people["jing_yue"]
	for pair in [[p1,1.],[p2,-1.]]:
		var npc=pair[0]
		npc.sense=pair[1]
		npc.station=105.-4.*pair[1]
		var xz:Vector2=npc.route.sample(npc.station)
		npc.position=Vector3(xz.x,w.terrain_y(xz.x,xz.y),xz.y)
		npc.speed=absf(npc.data.speed)
		npc.idle_time=22.
		npc.wait=.0
		npc.talking=.0
		npc.side=.0
	var closest:=10.
	for j in 252:
		c.tick(where,where+Vector3(5.,0.,0.),1./30.)
		closest=minf(closest,p1.position.distance_to(p2.position))
	q.check(closest>.676 and p1.station>p2.station,"facing pedestrians "+str(closest))
	var p=c.people["an_yan"]
	p.idle_time=9.
	p.wait=.0
	var prev:Vector3=p.position
	for j in 87:c.tick(prev,prev+Vector3(0,4,0),1./60.)
	q.check(prev.distance_to(p.position)>3.7 and p.loc.movement=="run","400m lap")
	var snapshot:Dictionary=m.closet.saved.duplicate()
	m._place(-311.41,-302.63,PI,-.54)
	c.tick(m.cam.position,m.walker.position,.033)
	m.nearby()
	q.check(m.cat_near!=null and m.hud.prompt_text.contains("橘子"),"cat greeting hint")
	user.key(KEY_F)
	m.inspect()
	q.check(m.hud.speech_text.contains("橘子") and m.closet.saved==snapshot,"cat greeting")
	user.key(KEY_I)
	q.check(not c.live and c.people.values().all(func(a):return not a.model.visible) and c.near.is_empty(),"optional residents")
	print("People ",ids.size()," winter and daily outfits, ",ticks," reduced meshes, night ",night_count,". Opposing pair min ",closest," m, player ",gap," m")
	m.travel(0)
