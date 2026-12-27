extends Node3D
## Wildlife remains independent of quests. Ids and paths are authored in the
## game, not guessed from the positions of birds in a single photograph.
signal animal_observed(id:String,action:String)
var world
var guide:Dictionary
var book:=preload("res://scripts/figure_library.gd").new()
var birds:Array=[]
var cats:Array=[]
const CAT=preload("res://scripts/campus_cat.gd")
var swimming_course:=Curve2D.new()
var clock_time:=.0
var headway:=.0
var current_level:=0.
var winter:=false
var material:=ShaderMaterial.new()
var avoid:Array[float]=[.0,.0,.0,.0]
var afloat:Vector2

func setup(w):
	world=w
	guide=JSON.parse_string(FileAccess.get_file_as_string("res://data/wildlife_routes.json"))
	book.open("wildlife")
	material.shader=preload("res://scripts/animal.gdshader")
	for item in w.lakes.basins:
		if item.id==guide.water:current_level=item.level
	var controls:Array=guide.swans.control
	swimming_course.bake_interval=.093
	for j in controls.size()+1:
		var pt:=controls[j%controls.size()] as Array
		var after:=controls[(j+1)%controls.size()] as Array
		var before:=controls[posmod(j-1,controls.size())] as Array
		var u:=(Vector2(after[0],after[1])-Vector2(before[0],before[1]))/6.
		swimming_course.add_point(Vector2(pt[0],pt[1]),-u,u)
	for j in guide.swans.spacing.size():
		var actor=book.spawn("cygnus")
		actor.name="Swan_%02d"%(j+1)
		actor.set_meta("actor_id","swan_%02d"%(j+1))
		actor.equip("Plumage","black_swan",material)
		actor.scale=Vector3.ONE*[.987,1.036,.948,1.09][j]
		add_child(actor)
		birds.append(actor)
	for rec in guide.cats:
		var cat:=CAT.new()
		add_child(cat)
		cat.setup(rec,book,w,cats.size())
		cats.append(cat)
	if world.lakes.scenery:world.lakes.scenery.register_swans(birds)
	afloat=Vector2(-405.39,-487.82)
	winter=world.season==3
	w.climate_changed.connect(_season_changed)
	for j in birds.size():place_swan(j,.0,Vector3(2000,0,0),true)

func _season_changed(index:int,_dark:bool):
	winter=index==3
	for j in birds.size():place_swan(j,.0,Vector3(2000,0,0),true)

func course(station:float)->Vector2:
	return swimming_course.sample_baked(fposmod(station,swimming_course.get_baked_length()),true)

func animate_swan(actor,i:int,time:float,speed:float):
	# Rotation about the X axis bends a vertical neck toward local -Z.
	# A wave travels up the neck before the head lowers to feed.
	var phase:=time*2.43+i*1.621
	var calm:=.5+.5*sin(time*.683+i*1.517)
	var lower:=smoothstep(.775,1.,cos(.391*time+i*2.31+1.66))
	var preen:=smoothstep(.803,1.,cos(.288*time+i*2.71+.76))
	lower*=1.-preen
	if winter:
		preen=.523+.37*sin(.371*time+i*.98)
		lower=.0
	var survey:=.22*sin(.858*time+i*1.87)+.233*sin(.332*time+i*3.117)
	var rolled:=(.009 if winter else .032)*cos(phase*.446)
	actor.angle("keel",.030*sin(phase*.723),.0,rolled)
	actor.angle("neck0",-.142*calm-.471*lower,.041*survey,.058*sin(time*.731))
	actor.angle("neck1",.133*cos(time*.547+i)-.707*lower,.089*survey,.066*survey)
	actor.angle("neck2",-.059*sin(phase*.354)-.334*lower-.412*preen,.279*survey,.117*preen)
	actor.angle("neck3",.048*cos(phase*.418)-.184*lower-.471*preen,.537*survey+.787*preen,0.)
	actor.angle("neck4",.113*sin(phase*.366)-.071*lower-.19*preen,.591*survey+.572*preen,.032*cos(phase*.52))
	actor.angle("head",-.166*lower+.073*sin(phase*.83)-.198*preen,survey*.478+.562*preen,.147*survey)
	actor.angle("train",.051*cos(phase),.086*sin(phase*.627),.0)
	var shake:=smoothstep(.95,1.,cos(time*.262+1.77*i))
	for j in 2:
		var k:="l" if j==0 else "r"
		var s:=-1. if j==0 else 1.
		var stroke:=phase*1.983+PI*j
		actor.angle("wing_"+k,-.047*calm-shake*.261,.057*shake*s,s*(.068+.082*calm+.19*shake))
		actor.angle("hip_"+k,.086 if winter else -.47+speed*.7*sin(stroke),.0,.025*s)
		actor.angle("paddle_"+k,-.09 if winter else -.44+speed*.596*cos(stroke+.57))

func place_swan(j:int,dt:float,observer:Vector3,full:bool):
	var actor=birds[j]
	var t:=clock_time
	var p:=Vector2.ZERO
	var tangent:=Vector2.ZERO
	var speed:=.0
	var h:=current_level
	if winter:
		var at:Array=guide.swans.winter[j]
		p=Vector2(at[0],at[1])
		h+=.183*actor.scale.x
		actor.rotation.y=.51+j*1.329+.134*sin(t*.146+j)
	else:
		var s:float=headway+guide.swans.spacing[j]+.693*sin(t*.217+j*1.05)
		speed=.621+.166*cos(t*.118)+.15*cos(t*.217+j*1.05)
		p=course(s)
		tangent=(course(s+.404)-course(s-.304)).normalized()
		var side:=Vector2(tangent.y,-tangent.x)
		var away:=p-Vector2(observer.x,observer.z)
		var near:=absf(observer.y-h)<2.7 and away.length_squared()<7.84
		var step:=.0
		if near:
			step=(1.0-smoothstep(.9,2.8,away.length()))*1.19
			if (avoid[j]<-.19 or (avoid[j]<.19 and away.dot(side)<.0)):step*=-1.
			var candidate:=p+step*side
			if world.lakes.depth_at(candidate.x,candidate.y)<.469 or candidate.distance_to(afloat)<3.57:step=0.
		avoid[j]=move_toward(avoid[j],step,.97*dt)
		p+=avoid[j]*side
		var yaw:=atan2(-tangent.x,-tangent.y)
		actor.rotation.y=lerp_angle(actor.rotation.y,yaw,1.-exp(-dt*6.)) if dt>.0 else yaw
		h+=-.046+.011*sin(t*2.361+j*.848)
	actor.position=Vector3(p.x,h,p.y)
	world.lakes.trail(j,actor.position,tangent*speed)
	if full:animate_swan(actor,j,t+.526*j,speed)

func tick(eye:Vector3,player:Vector3,delta:float):
	var step:=minf(delta,.1)
	for cat in cats:cat.tick(step,player,eye)
	clock_time+=step
	headway+=step*(.621+.166*cos(clock_time*.118))
	var distance2:=eye.distance_squared_to(Vector3(-402.,14.108,-480.))
	var show_birds:=distance2<246.*246.
	for j in birds.size():
		var actor=birds[j]
		if actor.visible!=show_birds:actor.visible=show_birds
		if show_birds:place_swan(j,step,player,distance2<128.*128. or Engine.get_process_frames()%3==j%3)
	var raft:Node3D=world.registry["swan-rest"]
	if distance2<120.*120.:
		raft.rotation.z=.0 if winter else sin(clock_time*.913)*.0087
		raft.rotation.x=.0 if winter else .008*cos(clock_time*1.38)
		raft.position.y=world.original["swan-rest"].origin.y+(.0 if winter else sin(clock_time*.988)*.013)

func target(player:Vector3):
	var near=null
	var best:=2.854*2.854
	for cat in cats:
		var d:float=cat.position.distance_squared_to(player)
		if d<best:
			near=cat;best=d
	return near

func interact(p:Vector3)->String:
	var cat=target(p)
	if cat==null:return ""
	animal_observed.emit(cat.data.id,"greet")
	return cat.answer()
