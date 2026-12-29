extends Node3D
## A four-beat walking cycle. Solve a pair of limb angles for each paw
## independently, including terrain and the lowered pelvis of a seated cat.
var actor
var route:=Curve2D.new()
var data:Dictionary
var world
var time:=0.
var speed:=.0
var phase:=.0
var gait:=.0
var seat:=.0
var pause:=.0
var mark:=.0
var companion:=.0
var station:=.0
var blink:=.0
var patrol_sign:=1.0
var approaching:=false
var rival:=Vector3.ZERO
var guard:=.0
var yowl:=.0

func setup(record:Dictionary,book,w,order:int):
	data=record
	world=w
	name=data.id
	actor=book.spawn("cat")
	actor.name="Animal"
	actor.set_meta("actor_id",data.id)
	var mat:=ShaderMaterial.new()
	mat.shader=preload("res://scripts/animal.gdshader")
	mat.set_shader_parameter("coat",Color(data.coat))
	mat.set_shader_parameter("markings",Color(data.mark))
	mat.set_shader_parameter("pattern",int(data.pattern))
	add_child(actor)
	actor.equip("Coat","cat",mat)
	actor.scale=Vector3.ONE*float(data.size)
	var points:Array=record.route
	route.bake_interval=.078
	for j in points.size()+1:
		var pt:Array=points[j%points.size()]
		var before:Array=points[posmod(j-1,points.size())]
		var after:Array=points[(j+1)%points.size()]
		var u:=(Vector2(after[0],after[1])-Vector2(before[0],before[1]))*.121
		route.add_point(Vector2(pt[0],pt[1]),-u,u)
	time=.89*order
	pause=1.76+(order%3)*1.436
	mark=4.69+order*.488
	seat=1. if order%2==0 else .19
	blink=.68+order*.382
	var p:=point(0.)
	position=Vector3(p.x,world.terrain_y(p.x,p.y),p.y)
	var d:=point(.17)-p
	rotation.y=atan2(-d.x,-d.y)
	animate(.01,0.,.0)

func point(s:float)->Vector2:
	return route.sample_baked(fposmod(s,route.get_baked_length()),true)

func answer():
	companion=4.05
	pause=maxf(pause,4.12)
	return data.name+"抬起头，朝你慢慢眨了眨眼。"

func confront(other:Vector3,weight:float,calling:float):
	rival=other
	guard=clampf(weight,0.,1.)
	yowl=guard*clampf(calling,0.,1.)

func tick(delta:float,player:Vector3,eye:Vector3):
	var range2:=position.distance_squared_to(eye)
	visible=range2<105.*105.
	var dt:=minf(.1,delta)
	time+=dt
	var near:=not approaching and player.distance_squared_to(position)<2.21*2.21
	if companion>0.:companion=maxf(.0,companion-dt)
	pause=maxf(0.,pause-dt)
	if time>mark:
		mark=time+8.74+2.79*sin(time*2.46)
		pause=2.711+1.713*sin(.748*time)
	var stroll:=.673+.122*sin(.67*time)+.085*cos(.37*time)
	var idle:=pause>.022 or companion>.02 or near
	speed=.0 if guard>0. else move_toward(speed,.0 if idle else stroll,1.696*dt)
	gait=clampf(speed/.56,0.,1.)
	var seated:=guard==0. and idle and speed<.051 and (pause>.531 or companion>.133 or near)
	seat=move_toward(seat,1. if seated else .0,1.95*dt)
	station=fposmod(station+dt*speed*patrol_sign,route.get_baked_length())
	phase=fposmod(phase+dt*speed/(.357*data.size),1.)
	var p:=point(station)
	position=Vector3(p.x,world.terrain_y(p.x,p.y),p.y)
	var v:=point(station+.234*patrol_sign)-point(station-.03*patrol_sign)
	var aim:=Vector2(player.x-position.x,player.z-position.z)
	if guard>0.:v=Vector2(rival.x-position.x,rival.z-position.z)
	elif (near or companion>.0) and aim.length_squared()>.074:v=aim
	var desired:=atan2(-v.x,-v.y)
	rotation.y=lerp_angle(rotation.y,desired,1.-exp(-dt*5.22))
	if not visible:return
	if range2>18.*18. and Engine.get_process_frames()%3!=0:return
	var interest:=.0 if not near and companion<=0. else clampf(wrapf(desired-rotation.y,-PI,PI),-.71,.71)
	var tip:=.313 if guard==0. and (near or companion>0.) else .0
	animate(dt,interest,tip)

func _leg(key:String,front:bool,cycle:float,shift:Vector3,tilt:float,arch:float):
	var hip:Vector3=actor.rest[actor.joints.body]
	var joint:Vector3=actor.rest[actor.joints[key]]
	var bend:Vector3=actor.rest[actor.joints[key+"_k"]]
	var lower:Vector3=actor.rest[actor.joints[key+"_p"]]
	var foot:=hip+joint+bend+lower
	# The arch tips the chest independently. Keep the paws planted.
	if front:
		var chest:Vector3=actor.rest[actor.joints.thorax]
		foot+=chest
		hip+=chest.rotated(Vector3.RIGHT,tilt)
		tilt+=arch
	var base:=hip+shift+joint.rotated(Vector3.RIGHT,tilt)
	var t:=fposmod(cycle,1.)
	var stride:float
	var lift:=.0
	if t<.594:
		stride=(t/.594-.5)*.212
	else:
		var u:=(t-.594)/.406
		stride=.106*cos(PI*u)
		lift=.061*sin(PI*u)
	foot.z+=gait*stride
	foot.z+=(-.042 if front else -.077)*seat
	var ground:Vector3=actor.to_global(foot)
	var h:float=world.terrain_y(ground.x,ground.z)
	foot.y+=lift*gait+clampf((h-position.y)/float(data.size),-.028,.026)
	var dest:=foot-base
	var b:=Vector2(bend.y,bend.z)
	var c:=Vector2(lower.y,lower.z)
	var d:=Vector2(dest.y,dest.z)
	var a0:=b.angle()
	var bend0:=c.angle()-a0
	var a:=b.length();var leg:=c.length()
	var inside:=clampf((d.length_squared()-a*a-leg*leg)/(2.*a*leg),-.996,.9999)
	var theta:=acos(inside)*(1. if front else -1.)
	var joint_angle:=d.angle()-atan2(leg*sin(theta),a+leg*cos(theta))
	var first:=joint_angle-a0
	var second:=theta-bend0
	actor.angle(key,first-tilt)
	actor.angle(key+"_k",second)
	actor.angle(key+"_p",-first-second-.22*gait*lift/.061)

func animate(dt:float,interest:float,tip:float):
	var tense:=guard*(1.-seat)
	var arch:=-.45*tense
	var rise:=sin(TAU*(phase*2.+.44))*.009*gait+.014*tense
	var pitch:=.344*seat+.027*sin(TAU*phase)*gait+.13*tense
	var offset:=Vector3(0.,rise-.096*seat-.013*gait,.017*seat)
	actor.offset("body",offset)
	actor.angle("body",pitch)
	actor.angle("thorax",arch)
	var sniff:=smoothstep(.71,1.,sin(time*.87+.48))*(1.-seat)*(1.-tip*3.)*(1.-guard)
	var alert:float=clampf(1.-companion*.24,.0,1.)
	var yaw:=interest+.1*sin(time*.673)+.1*cos(.335*time)
	actor.angle("neck",-.23*sniff+.041*sin(1.56*time)-.46*(pitch+arch)+.15*yowl,.38*yaw,.043*sin(.673*time))
	actor.angle("face",tip-.368*sniff-.53*(pitch+arch)+.21*yowl+.031*sin(3.432*time),.65*yaw,.063*sin(time*.876)+.116*sin(alert*PI))
	blink-=dt
	if blink<-.196:blink=2.4+.637*cos(time*1.69)
	var close:float=maxf(1.-smoothstep(.0,.116,absf(blink)),1.-smoothstep(.071,.313,absf(companion-3.025)))
	for s in [-1.,1.]:
		var tag:="l" if s<0 else "r"
		actor.armature.set_bone_pose_scale(actor.joints["eye_"+tag],Vector3(1.,1.-.953*close,1.))
		var flick:=smoothstep(.81,1.,cos(time*1.813+1.475*s))
		actor.angle("ear_"+tag,-.122+.187*flick+.52*guard,s*(.145+.153*flick),-(.052+.66*guard)*s)
	_leg("fl",true,phase,offset,pitch,arch)
	_leg("fr",true,phase+.5,offset,pitch,arch)
	_leg("bl",false,phase+.616,offset,pitch,arch)
	_leg("br",false,phase+.116,offset,pitch,arch)
	# The tail starts behind the pelvis. Curl progressively to one side
	# as the haunches lower; the root does not translate through the floor.
	actor.armature.set_bone_pose_scale(actor.joints.tail0,Vector3.ONE*(1.+.17*tense))
	for j in 8:
		var wave:=sin(time*1.677-.377*j)+tense*.92*sin(time*6.1-.6*j)
		var x:=.054*cos(time*1.197-j*.336)+.052*seat
		if j==0:x+=.236-.184*gait-.27*seat-.62*tense
		if j>=5:x-=.149*seat
		actor.angle("tail"+str(j),x,.099*wave+.237*seat,.058*cos(.885*time-j*.286))
