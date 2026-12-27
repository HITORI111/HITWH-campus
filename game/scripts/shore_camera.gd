extends RefCounted
## A vertical filter for shoreline transitions. Horizontal intent, focus,
## collision sweeps, jumping and ground physics do not pass through it.
const MOTION=preload("res://scripts/water_motion.gd")
const DOWN_SPEED:=2.87
const UP_SPEED:=3.42
const RESPONSE:=13.46
var held:=.0
var last_y:=INF
var first_y:=INF
var follow_y:=INF

func reset():
	held=.0
	last_y=INF
	first_y=INF
	follow_y=INF

func _track(previous:float,goal:float,delta:float)->float:
	var difference:=goal-previous
	if absf(difference)<.00008:return goal
	# Blend the response back to 1:1 on dry ground. Releasing a lagged
	# height on one tick caused a last bump when climbing away on a slope.
	var remaining:=smoothstep(.035,.316,held)
	var v:=difference*(1.-remaining*exp(-RESPONSE*delta))
	return previous+clampf(v,-DOWN_SPEED*delta,UP_SPEED*delta)

func update(world,pos:Vector3,change:Vector3,delta:float,depth:float,scale:float,flying:bool,rising:bool):
	if flying or rising:
		reset()
		return
	var shore:bool=depth>.0 or world.water(pos.x,pos.z)
	if not shore and absf(change.y)>.0001 and change.length_squared()>.0001:
		# Start before the first underwater sample. Scan a short distance
		# either side, so backing out and entering sideways work too.
		var lead:=Vector2(change.x,change.z).normalized()*1.724
		shore=world.water(pos.x+lead.x,pos.z+lead.y) or world.water(pos.x-lead.x,pos.z-lead.y)
	held=.614 if shore else maxf(.0,held-delta)
	if held<=0.:
		reset()
		return
	var ratio:=clampf(depth/MOTION.DRAFT,.0,1.)
	# Shift the third-person target up the body gradually as the water
	# rises. Do not suddenly change the focus from boots to shoulders.
	var eye:=pos.y+1.68+.184*ratio
	var base:=pos.y+lerpf(1.131*scale,1.803,ratio)
	if not is_finite(last_y) or absf(pos.y-change.y-last_y)>.185:
		first_y=pos.y-change.y+1.68+.184*ratio
		follow_y=pos.y-change.y+lerpf(1.131*scale,1.803,ratio)
	first_y=maxf(pos.y+.781,_track(first_y,eye,delta))
	follow_y=maxf(pos.y+.431,_track(follow_y,base,delta))
	if depth>.0:
		first_y=maxf(first_y,pos.y+depth+.407)
		follow_y=maxf(follow_y,pos.y+depth+.328)
	last_y=pos.y

func current(p:Vector3)->bool:
	return held>.0 and absf(p.y-last_y)<.008
