extends RefCounted
## Separate walking checks for the curved approaches and their return paths.
func point(side:float,t:float)->Vector2:
	return Vector2(9.+side*(14.81+10.56*t),27.73+9.22*t-1.19*sin(PI*t))

func run(q,m):
	var w=m.world
	for s in [-1.,1.]:
		var start:=point(s,1.)
		var old:Vector2
		m._place(start.x,start.y,0.,.0)
		var level:float=m.walker.position.y
		var peak:=0.
		var first:=0.
		var deviation:=0.
		for pass_index in 2:
			for i in range(1,121):
				var pos:=point(s,float(i)/120. if pass_index else 1.-float(i)/120.)
				var p:Vector3=m.walker.position
				old=Vector2(p.x,p.z)
				var v:=pos-old
				m.yaw=atan2(-v.x,-v.y)
				m._step(Vector3.FORWARD,true,minf(.013,v.length()/12.))
				if pos.distance_to(Vector2(m.walker.position.x,m.walker.position.z))>.087 and deviation<.087:print("Ramp loss: ",pos," ",m.walker.position)
				deviation=maxf(deviation,pos.distance_to(Vector2(m.walker.position.x,m.walker.position.z)))
				peak=maxf(peak,absf(m.walker.position.y-p.y))
			if pass_index==0:first=m.walker.position.y-level
		print("H ramp ",s," rise ",first," deviation ",deviation," peak delta ",peak)
		q.check(first>.93 and first<1.14 and peak<.057 and deviation<.087,"H ramp traversal "+str(s))
		q.check(absf(m.walker.position.y-level)<.033,"H ramp return "+str(s))
	m._place(9.,40.6,0.,.05)
	var before:float=m.walker.position.y
	for i in 108:m._step(Vector3.FORWARD,true,1./120.)
	print("H stair from ",before," ends ",m.walker.position)
	q.check(m.walker.position.y-before>.93 and m.walker.position.z<30.1,"H front steps")
	m.zones.tick(m.walker.position)
	q.check(m.zones.dispatch("hall.front","inspect"),"hall front zone")
	# The mast and the three separate flag poles must also block in flight.
	for test in [[9.,91.,11.47],[6.596,19.,55.24],[8.89,19.,55.24],[11.184,19.,55.24]]:
		m._place(test[0],test[2]+6.,0.,0.)
		m.flying=true
		m.walker.position.y=test[1]
		m._step(Vector3.FORWARD,true,.15)
		var z:float=m.walker.position.z
		q.check(z>test[2] and z<test[2]+1.,"H spire / pole sweep "+str(test)+" ends "+str(z))
	m.travel(0)
