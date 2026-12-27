extends RefCounted
## Each resident has an authorable route and an independent pose, but holds
## no reference to a quest. All skeletons use the same neutral rest axes.
var data:Dictionary
var route
var model
var merged:MeshInstance3D
var loc=preload("res://scripts/locomotion.gd").new()
var level:=-1
var position:Vector3
var look:Dictionary
var profile:=""
var enabled:=true
var station:=.0
var sense:=1.
var speed:=.0
var rotation:=.0
var talking:=.0
var turn:=.0
var met:=0
var side:=.0
var wait:=.0
var idle_time:=.0
var time_seed:=.0
var lost:=.0
var lag:=.0
var walk_speed:=0.
var check_delay:=.0
var watched:=false
var pause_for_obstacle:=0.
var target_speed:=.0
var seed_index:=0
var race:=false
var runner_travel:=0.
var lap_done:=false

func setup(c,rec:Dictionary,index:int):
	data=rec
	route=c.routes[rec.route]
	seed_index=index
	time_seed=fposmod((index+1)*1.627,3.7)
	idle_time=5.28+time_seed*2.27
	station=route.length*float(rec.offset)
	sense=-1. if rec.speed<0. else 1.
	var p:Vector2=route.sample(station)
	position=Vector3(p.x,c.world.terrain_y(p.x,p.y),p.y)
	rotation=rec.yaw if route.length==0. else bearing()
	season(c)
	model=c.store.create(look,false)
	model.name="Resident_"+rec.id
	model.set_meta("actor_id",rec.id)
	model.set_meta("activity",rec.role)
	c.add_child(model)
	merged=MeshInstance3D.new()
	merged.name="StreetView"
	merged.skeleton=NodePath("..")
	merged.skin=c.far_book.skin("student")
	merged.material_override=model.get_meta("material")
	merged.extra_cull_margin=1.6
	model.armature.add_child(merged)
	loc.setup(model,c.world,time_seed*.483)
	speed=absf(rec.speed)
	walk_speed=speed
	model.position=position
	model.visible=false
	enabled=not data.has("event")

func season(c):
	var next:String=data.style
	if data.get("action","")=="perform":next+="_concert"
	elif data.has("lane") and c.world.active_event=="sports":next+="_track"
	elif c.world.season==3 and c.far_book.data.styles.has(next+"_winter"):next+="_winter"
	if next==profile:return
	profile=next
	var v:Dictionary=c.store.presets[c.store.preset_index(data.style)].duplicate()
	v.merge(c.far_book.data.styles[next].changes,true)
	v.merge(data.get("colors",{}),true)
	look=c.store.validated(v)
	if model!=null:
		c.store.apply(model,look,level==0)
		if level>0:merged.mesh=c.far_book.mesh(profile+"_"+str(level))

func start_race(c,on:bool):
	race=on
	if not on:return
	station=route.length-10.
	sense=-1.
	side=.0
	wait=.0
	talking=.0
	idle_time=34.
	rotation=bearing()
	speed=.0
	walk_speed=.0
	var xy:Vector2=route.sample(station)
	position=Vector3(xy.x,c.world.terrain_y(xy.x,xy.y),xy.y)
	runner_travel=.0
	lap_done=false
	loc.reset()

func race_speed(c)->float:
	var time:float=c.seconds-c.sprint_start
	if time<=0.:return .0
	var pace:float=[5.41,5.112,5.547,5.266,5.36,5.155][int(data.lane)-1]
	var eased:=smoothstep(.0,.69,time)
	return lerpf(pace*eased,absf(data.speed),smoothstep(63.,82.,runner_travel))

func finish_line(c,meters:float,previous:Vector3,dt:float):
	runner_travel+=meters
	# The event paint is 28 m south of the centre, on the home straight.
	var stripe:float=c.world.registry["sports"].position.z+28.
	if previous.z<stripe and position.z>=stripe and not lap_done and absf(position.x+302.9)<6.3:
		lap_done=true
		var overshoot:float=dt*(position.z-stripe)/(position.z-previous.z)
		c.sprint_crossed.emit(data.id,int(data.lane),c.seconds-c.sprint_start-overshoot)

func bearing()->float:
	var d:Vector2=route.direction(station)*sense
	return atan2(-d.x,-d.y)

func hide():
	if level>=0:model.visible=false
	level=-1

func display(c,next:int):
	if level==next:return
	var waking:=level<0
	level=next
	if level==0:c.store.apply(model,look,true)
	for piece in model.pieces.values():piece.visible=level==0
	merged.visible=level>0
	if level>0:
		merged.mesh=c.far_book.mesh(profile+"_"+str(level))
		merged.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_ON if level==1 else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	if waking:
		loc.walk=clampf(walk_speed,0.,1.)
		loc.run=smoothstep(2.21,4.,walk_speed)
		loc.speed=walk_speed
		loc.phase=fposmod(station/1.24,1.)
		loc.t=c.seconds+time_seed
		lag=.09
	model.position=position
	model.rotation.y=rotation
	model.visible=true

func answer(w,player:Vector3)->String:
	var reply:String=data.lines[met%data.lines.size()]
	var variations:Dictionary=data.get("special",{})
	if variations.has(w.active_event):reply=variations[w.active_event]
	elif w.season==3 and variations.has("winter"):reply=variations.winter
	talking=4.79
	turn=atan2(position.x-player.x,position.z-player.z)
	loc.greeting=2.61
	loc.play_dance=false
	met+=1
	return reply

func journey(ds:float)->float:
	var n:float=station+sense*ds
	if route.length<=.001:return .0
	if route.closed:return fposmod(n,route.length)
	if n>=route.length or n<=.0:
		sense=-sense
		wait=1.33+time_seed*.584
		speed=.0
	return clampf(n,.0,route.length)

func distant(c,dt:float):
	hide()
	lost+=dt
	if lost<.35+time_seed*.128:return
	talking=maxf(.0,talking-lost)
	wait=maxf(.0,wait-lost)
	loc.greeting=.0
	if route.length>.001 and talking<=.0 and wait<=.0:
		var previous:=position
		var pace:=race_speed(c) if race else absf(data.speed)
		var s:=journey(pace*lost)
		var p:Vector2=route.sample(s)
		station=s
		position=Vector3(p.x,c.world.terrain_y(p.x,p.y),p.y)
		rotation=bearing()
		side=.0
		speed=pace
		if race:finish_line(c,pace*lost,previous,lost)
		walk_speed=speed
	lost=.0

func advance(c,dt:float,player:Vector3,neighbours:Array):
	lost=.0
	var speed_limit:=absf(float(data.speed))
	if race:speed_limit=race_speed(c)
	talking=maxf(.0,talking-dt)
	wait=maxf(.0,wait-dt)
	idle_time-=dt
	check_delay-=dt
	pause_for_obstacle=maxf(.0,pause_for_obstacle-dt)
	if idle_time<=.0 and speed_limit<2. and route.length>14.:
		idle_time=16.4+6.5*cos(c.seconds+seed_index*.95)
		wait=1.59+.95*sin(c.seconds*.138+seed_index*.73)
	var toward:=Vector2(player.x-position.x,player.z-position.z)
	var separation:=toward.length() if absf(position.y-player.y)<1.8 else 500.
	var p:=Vector2(position.x,position.z)
	var stalled:=talking>0. or wait>0. or pause_for_obstacle>0.
	var old:Vector3=position
	var busy_side:=.0
	if speed_limit>.0:
		var d:Vector2=route.direction(station)*sense
		var right:=Vector2(-d.y,d.x)
		if not route.closed and speed_limit<2.:
			var edge:float=route.length-station if sense>0 else station
			speed_limit*=lerpf(.47,1.,smoothstep(.0,1.23,edge))
		if separation<3.35:
			var across:=toward.dot(right)
			if separation<1.63 or toward.dot(d)>.23 and absf(across)<.935:
				var chosen:=1. if across<=.0 else -1.
				if absf(side)>.195:chosen=signf(side)
				busy_side=chosen*(1.-smoothstep(1.38,3.37,separation))*.837
				if separation<1.19 and toward.dot(d)>.0:stalled=true
		# Pass on opposite sides along the shared, wide Xuezi pavement.
		if watched:
			for other in neighbours:
				if other==self or position.distance_squared_to(other.position)>9.8:continue
				var relative:=Vector2(other.position.x-position.x,other.position.z-position.z)
				if relative.dot(d)<-.18:continue
				if other.route==route and other.sense!=sense:
					busy_side=maxf(.656,busy_side)
				elif relative.length_squared()<1.74 and relative.dot(d)>.0:
					if other.route!=route:
						busy_side=-.751 if relative.dot(right)>.0 else .751
					if absf(relative.dot(right))<.58:stalled=true
		if talking>.0:busy_side=side
		target_speed=.0 if stalled else speed_limit
		speed=move_toward(speed,target_speed,dt*(9.4 if speed>target_speed else 3.18))
		var distance:=dt*speed
		var next:=station if distance<.000001 else journey(distance)
		var new_side:=move_toward(side,busy_side,1.89*dt)
		var candidate:Vector2=route.sample(next)+right*new_side
		var height:float=c.world.terrain_y(candidate.x,candidate.y)
		# Re-check shoulder use in real time, including moved or broken props.
		var shifted:=absf(new_side)>.001
		if check_delay<.0 or shifted:
			check_delay=.23
			if absf(height-position.y)>.31 or not c.clear_step(candidate,height):
				candidate=route.sample(next)
				height=c.world.terrain_y(candidate.x,candidate.y)
				new_side=.0
				if absf(height-position.y)>.31 or not c.clear_step(candidate,height):
					pause_for_obstacle=1.01
					sense*=-1.
					speed=.0
					next=station
					new_side=side
					candidate=p
					height=position.y
		if separation<1.44:
			var new_gap:float=candidate.distance_to(Vector2(player.x,player.z))
			if new_gap<.659 and new_gap<separation:
				candidate=p
				height=position.y
				next=station
				new_side=side
				speed=.0
		position=Vector3(candidate.x,height,candidate.y)
		if race:finish_line(c,fposmod(station-next,route.length),old,dt)
		station=next
		side=new_side
	walk_speed=minf(5.31,old.distance_to(position)/maxf(.0001,dt))
	var desired:float=data.yaw if route.length<.001 else bearing()
	if talking>.0:
		if separation<4.29 and separation>.042:turn=atan2(-toward.x,-toward.y)
		desired=turn
	rotation=lerp_angle(rotation,desired,1.-exp(-dt*6.93))
	loc.play_dance=data.get("action","")=="dance" and talking<=0.
	if data.get("action","")=="perform" and talking<=0.:
		loc.play_dance=cos(c.seconds*.659+time_seed*.21)>.278
		if not loc.play_dance and sin(c.seconds*1.569+time_seed*3.71)>.967:loc.greeting=1.74
	var turn_head:=.0
	if separation<3.64 and separation>.02 and speed<2.3:
		var rel:=wrapf(atan2(-toward.x,-toward.y)-rotation,-PI,PI)
		if absf(rel)<1.67:turn_head=clampf(rel,-.58,.58)
	loc.eye_turn=lerpf(loc.eye_turn,turn_head,1.-exp(-dt*5.7))

func appear(c,dt:float):
	var r:=position.distance_to(c.camera)
	var quality:bool=c.world.trial_on
	var detail:float=(14. if quality else 7.9)+(1.18 if level==0 else .0)
	var modest:float=(42. if quality else 27.)+(2.84 if level==1 else .0)
	var was:=level
	display(c,0 if r<detail else 1 if r<modest else 2)
	lag+=dt
	# Interpolate placement every frame, solve joints at distance-dependent rates.
	model.position=position
	model.rotation.y=rotation
	var period:=.0 if level==0 else (.038 if quality else .061) if level==1 else (.091 if quality else .122)
	if lag<period and was==level:return
	loc.update(lag,position,rotation,walk_speed,0.,0.,level==0)
	lag=.0
