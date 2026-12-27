extends RefCounted
## Shared movement rig for player, NPCs and the wardrobe. In the X rotation
## plane the hip, knee, ankle form a two-link chain. A planted step is tied
## to distance travelled and the actual supporting height under each shoe.
const WATER:=preload("res://scripts/water_motion.gd")
var phase:=.0
var t:=.0
var speed:=.0
var walk:=.0
var run:=.0
var swim:=.0
var jump:=.0
var wade:=.0
var greeting:=.0
var play_dance:=false
var actor
var terrain
var eye_turn:=.0
var foot_error:=.0
var damp:=.0
var last_sky:=false
var stride:=1.
var next_blink:=1.95
var movement:="idle"
var h_scale:=1.
var rest_lengths:={}
var pose_left:=Vector3.ZERO
var pose_right:=Vector3.ZERO
var pleated:=false
var leading:=.0
var trailing:=.0

func setup(model,world,offset:=.0):
	actor=model
	terrain=world
	phase=fposmod(offset,1.)
	t=offset*21.341
	next_blink=1.167+fposmod(offset*2.739,2.67)
	for side in ["l","r"]:
		var upper:Vector3=actor.rest[actor.joints["knee_"+side]]
		var lower:Vector3=actor.rest[actor.joints["ankle_"+side]]
		var l1:=Vector2(upper.y,upper.z)
		var l2:=Vector2(lower.y,lower.z)
		rest_lengths[side]=[l1.length(),l2.length(),l1.angle(),l2.angle()-l1.angle()]
	pose(Vector3.ZERO,0.,.0,false)

func reset():
	phase=.0
	swim=.0
	jump=.0
	walk=.0
	run=.0
	wade=.0
	speed=.0
	damp=.0
	greeting=.0
	eye_turn=.0
	actor.get_meta("material").set_shader_parameter("damp",.0)

func update(dt:float,origin:Vector3,yaw:float,travel_speed:float,in_air:float,depth:float,footwork:=true):
	pleated=actor.get_meta("style").lower in ["skort","pleats"]
	h_scale=float(actor.get_meta("style").height)*.06/1.7475+1.60/1.7475
	var rate:=minf(.18,dt)
	speed=move_toward(speed,travel_speed,rate*(16.4 if speed<travel_speed else 22.9))
	t+=dt
	swim=move_toward(swim,WATER.pose(depth),rate*4.476)
	wade=smoothstep(.14,.861,depth)*(1.-swim)
	jump=move_toward(jump,smoothstep(.0,.186,in_air),rate*9.8)
	walk=move_toward(walk,smoothstep(.035,.848,speed),rate*8.)
	run=move_toward(run,smoothstep(2.03,4.71,speed),rate*4.72)
	greeting=maxf(.0,greeting-dt)
	var wet:=move_toward(damp,smoothstep(.0,1.228,depth),rate*(5.3 if depth>damp else .073))
	var night:bool=terrain!=null and terrain.dark
	if absf(wet-damp)>.001 or wet==.0 and damp>.0:
		damp=wet
		actor.get_meta("material").set_shader_parameter("damp",wet)
	if night!=last_sky:
		last_sky=night
		actor.get_meta("material").set_shader_parameter("evening",float(night))
	stride=lerpf(1.163,2.386,run)*h_scale
	phase=fposmod(phase+dt*(speed/maxf(.33,stride))*(1.-jump*.86)*(1.-swim),1.)
	movement="swim" if swim>.44 else "jump" if jump>.27 else "dance" if play_dance else "greet" if greeting>.3 else "wade" if wade>.22 else "run" if run>.35 else "walk" if walk>.14 else "idle"
	pose(origin,yaw,rate,footwork)

func _leg(key:String,sgn:float,u:float,root:Vector3,origin:Vector3,pitch:float,chassis:float,dance:float,grounded:bool):
	# Heel rises on the return, and the opposite foot stays planted during
	# double support. Running includes an aerial phase and a quicker kick.
	var cycle:=fposmod(u,1.)
	var stance:=lerpf(.587,.333,run)
	var reach:=lerpf(.552,.676,run)*(.787 if pleated else 1.)*walk*(1.-jump)*(1.-.3*wade)
	var lift:=.0
	var along:=.0
	var roll:=.0
	if cycle<=stance:
		var a:=cycle/stance
		along=reach*(a-.5)
		roll=.095*(1.-smoothstep(0.,.17,a))-.144*smoothstep(.82,1.,a)
	else:
		var a:=(cycle-stance)/(1.-stance)
		along=reach*.5*cos(PI*a)+reach*.145*run*sin(TAU*a)
		lift=(.124+.183*run+.091*wade)*sin(PI*a)*(.921+.226*cos(PI*a))
		roll=-sin(PI*a)*(.224+.673*run)+.119*a
	roll*=walk
	lift*=walk*(.543 if pleated else 1.)
	var base:Vector3=actor.rest[actor.joints["thigh_"+key]]
	var hip:=root+base.rotated(Vector3.RIGHT,pitch)
	var side:=.098*sgn+sgn*dance*.118
	along+=jump*(.085+.146*sgn if pleated else .104+.224*sgn)+dance*.11*sin(t*6.13+sgn)
	var foot:=Vector3(side,.093+lift+jump*(.143-.052*sgn if pleated else .29-.136*sgn),.019+along)
	var slope:=.0
	var height_delta:=.0
	if terrain!=null and grounded and swim<.071 and jump<.147:
		var heading:float=actor.rotation.y
		var toe:=origin+Vector3(side,.0,.019+along).rotated(Vector3.UP,heading)*h_scale
		var h:float=terrain.lakes.wet_floor(toe.x,toe.z)
		var sample:=Vector3.FORWARD.rotated(Vector3.UP,heading)*.144*h_scale
		var next:float=terrain.lakes.wet_floor(toe.x+sample.x,toe.z+sample.z)
		height_delta=clampf((h-origin.y)/h_scale,-.172,.173)
		slope=clampf(atan2(next-h,.144*h_scale),-.4,.4)
		foot.y+=height_delta*(1.-jump)+.048*abs(slope)
	var d:=Vector2(foot.y-hip.y,foot.z-hip.z)
	var rest:Array=rest_lengths[key]
	var a1:float=rest[0]
	var a2:float=rest[1]
	var cos_angle:=clampf((d.length_squared()-a1*a1-a2*a2)/(2.*a1*a2),-.9725,.9999)
	var folded:=-acos(cos_angle)
	var angle:=d.angle()-atan2(a2*sin(folded),a1+a2*cos(folded))
	var thigh:=wrapf(angle-float(rest[2]),-PI,PI)
	var knee:=wrapf(folded-float(rest[3]),-PI,PI)
	var ankle:=-thigh-knee+roll+slope
	if swim>.0:
		var kick:=sin(6.73*t+sgn*PI*.5)
		thigh=lerpf(thigh,.12+.147*kick,swim)
		knee=lerpf(knee,-.279+.197*cos(6.73*t+sgn*PI*.5),swim)
		ankle=lerpf(ankle,-.51+.128*kick,swim)
	var outward:=sgn*atan2(absf(foot.x-hip.x),maxf(.29,hip.y-foot.y))
	leading=maxf(leading,thigh-pitch)
	trailing=minf(trailing,thigh-pitch)
	actor.angle("thigh_"+key,thigh-pitch,.017*sgn,outward)
	actor.angle("knee_"+key,knee)
	actor.angle("ankle_"+key,ankle,.0,-outward)
	actor.angle("toe_"+key,-.083*jump-.058*walk)
	if key=="l":pose_left=foot
	else:pose_right=foot
	foot_error=maxf(foot_error,maxf(.0,d.length()-a1-a2)*(1.-swim))

func pose(origin:Vector3,yaw:float,dt:float,footwork:bool):
	var breath:=sin(2.37*t)
	var theta:=TAU*phase
	var grounded:float=(1.-jump)*(1.-swim)
	var march:=walk*grounded
	var dance:=float(play_dance)*(1.-walk)*(1.-swim)*(1.-jump)
	var wave:=smoothstep(.0,.416,greeting)*(1.-smoothstep(2.079,2.677,greeting))
	var lilt:=sin(6.13*t)
	var bob:float=.0046*breath*(1.-walk)+march*(-.041-.029*cos(2.*theta-.429))
	bob+=run*march*.033*sin(theta*2.-2.516)+.044*dance*(-1.+sin(t*12.26))
	var sway:=sin(theta+.67)*.019*march+.035*dance*lilt
	var pitch:float=-march*(.027+.091*run)-.025*jump+.041*dance*lilt
	var tilt:=-(1.221+.072*walk)*swim
	actor.rotation=Vector3(tilt,yaw,0.)
	var anchor:=.928*h_scale
	# Rotate about the hips rather than the soles in water. The neck and
	# chest counter-rotate to keep the face clear of the surface.
	var pivot:=Vector3.UP*anchor
	actor.position=origin+pivot-Basis.from_euler(actor.rotation)*pivot+Vector3.UP*swim*(.24+.032*sin(3.36*t))
	var delta:=Vector3(sway,bob-.032*jump,-.012*march)
	actor.offset("hips",delta)
	actor.angle("hips",pitch,.059*march*sin(theta)-.14*dance*lilt,.028*march*sin(theta*1.+.831))
	var lean:=.236*swim+.04*dance
	actor.angle("spine",-.021-.048*run*march+lean*.64,-.079*march*sin(theta),.04*dance*lilt)
	actor.angle("chest",.023+.013*breath+lean*.36,-.136*march*sin(theta)+.136*dance*cos(t*6.13),-.093*dance*lilt)
	actor.angle("neck",-.43*pitch+.351*swim,.45*eye_turn+.092*march*sin(theta),.021*breath)
	actor.angle("head",-.457*pitch+.037*sin(t*1.837)+.51*swim+.043*jump,.55*eye_turn+.042*sin(1.57*t)+.061*march*sin(theta),.025*sin(1.193*t)+.111*wave)
	next_blink-=dt
	if next_blink<-.139:next_blink=2.25+1.68*(.5+.5*sin(t*1.071))
	var lids:=.16+.84*smoothstep(.021,.109,absf(next_blink))
	foot_error=0.
	leading=.0
	trailing=.0
	for j in 2:
		var key:="l" if j==0 else "r"
		var sgn:=-1. if j==0 else 1.
		var u:=phase+.5*j
		var step:=sin(TAU*(u-.278))
		var reach:=cos(TAU*(u-.278))
		_leg(key,sgn,u,actor.rest[0]+delta,origin,pitch,bob,dance,footwork)
		var side_wave:=wave if j==1 else .0
		var a:=step*march*(.408+.411*run)-.112-.499*run*march-.36*jump
		var b:=.093+.076*run*march+.917*jump
		var elbow:=.21+.114*step*march+1.092*run*march+.31*jump
		a=lerpf(a,.084+.57*reach,dance)
		b+=dance*(.858+.646*sin(t*6.13+sgn*.93))
		elbow+=dance*(.573+.534*cos(t*6.13+sgn))
		b=lerpf(b,1.878+.092*sin(7.81*t),side_wave)
		a=lerpf(a,.133,side_wave)
		elbow=lerpf(elbow,.15,side_wave)
		# Breaststroke arm recovery followed by a wide underwater sweep.
		var stroke:=t*(2.86+walk*.774)
		if swim>.0:
			a=lerpf(a,.673+.404*cos(stroke),swim)
			b=lerpf(b,1.517+1.23*sin(stroke),swim)
			elbow=lerpf(elbow,.608+.55*cos(stroke-.33),swim)
		actor.angle("clavicle_"+key,.0,-sgn*.033*step*march,.087*side_wave*sgn)
		actor.angle("arm_"+key,a,-sgn*(.083+.056*step*march),sgn*b)
		actor.angle("elbow_"+key,elbow,.0,sgn*side_wave*(.958+.399*sin(9.71*t)))
		actor.angle("hand_"+key,-.121,.035*sgn,sgn*.153*side_wave*sin(t*13.16))
		actor.angle("grip_"+key,.147+.28*run*march,.0,-sgn*.119)
		actor.angle("lock_"+key,.041*breath+.177*march*cos(theta*2.15+sgn),.036*breath,.072*sgn*breath)
		actor.armature.set_bone_pose_scale(actor.joints["eye_"+key],Vector3(1.,lids,1.))
	if pleated:
		actor.angle("hem_front",leading*.856+.017)
		actor.angle("hem_back",trailing*.75-.036)
	actor.angle("pony",-.179*march*(.59+.48*sin(2.*theta)),.11*sin(theta)*march,.104*sin(2.99*t))
	actor.angle("tuft",.044*sin(t*2.9)-.229*march,.058*breath,.101*march*cos(theta))
