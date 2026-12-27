extends RefCounted
var peak:=.0
var stopped:=""
var m
var qa

func waypoint(pair,rec:Dictionary):
	if stopped!="":return false
	var target:=Vector2(pair[0],pair[1])
	var start:Vector3=m.walker.position
	var steps:=0
	# A 20.5 m court exceeds the former 360-tick / 17.4 m test budget.
	var budget:=maxi(360,ceili(target.distance_to(Vector2(start.x,start.z))*95./4.6)+12)
	while steps<budget:
		steps+=1
		var old:Vector3=m.walker.position
		var d:=target-Vector2(old.x,old.z)
		if d.length()<.027:return true
		m.yaw=atan2(-d.x,-d.y)
		m._step(Vector3.FORWARD,false,minf(1./95.,d.length()/4.6))
		var after:Vector3=m.walker.position
		peak=maxf(peak,absf(after.y-old.y))
		if old.distance_to(after)<.0003:break
	stopped=rec.id+" stair obstruction from "+str(start)+" to "+str(pair)+" at "+str(m.walker.position)
	qa.check(false,stopped)
	return false
func run(q,main):
	m=main
	qa=q
	var checks:=0
	for rec in m.world.data.nodes:
		if rec.has("upper_access"):
			for section in rec.upper_access.flights:
				stopped=""
				var a=section[0]
				m._place(a[0],a[1],0.,0.)
				var start:Vector3=m.walker.position
				if not waypoint(section[1],rec):continue
				var top:Vector3=m.walker.position
				q.check(absf(top.y-rec.upper_access.deck_y)<.07,"dining deck mismatch "+str(top))
				if not waypoint(a,rec):continue
				q.check(start.distance_to(m.walker.position)<.069,"dining ground return")
				print("Dining exterior flight ",start," summit ",top," return ",m.walker.position)
				checks+=1
		if rec.has("exterior_stair"):
			stopped=""
			var stair:Dictionary=rec.exterior_stair
			var p:Array=stair.loop
			m._place(p[0][0],p[0][1],0.,0.)
			var begin:Vector3=m.walker.position
			var route:=[p[0]]
			for k in range(int(stair.flights/2)):
				route.append_array([p[1],p[2],p[3],p[0]])
			for dest in route:
				if not waypoint(dest,rec):break
			if stopped!="":continue
			var high:Vector3=m.walker.position
			q.check(absf(high.y-begin.y-stair.height)<.094,"stair head elevation "+rec.id+" "+str(high))
			route.reverse()
			for dest in route:
				if not waypoint(dest,rec):break
			q.check(begin.distance_to(m.walker.position)<.083,"residence ground return "+rec.id)
			print("Gable stair ",rec.id," flights ",stair.flights," gain ",high.y-begin.y," back ",m.walker.position.distance_to(begin))
			if stopped=="":checks+=1
	# The approach is shared by front stairs and a sloping path. Test
	# the actual capsule with both the handrails and all parked cars live.
	var wing:Dictionary={}
	var lane:Array=[]
	for rec in m.world.data.nodes:
		if rec.id=="287735950":wing=rec
		if rec.id=="eastern_apron":lane=rec.walk_line
	if not wing.has("east_access") or lane.size()!=2:
		q.check(false,"missing east court")
	else:
		stopped=""
		var p:Vector2=Vector2(lane[0][0],lane[0][1])
		var end:Vector2=Vector2(lane[1][0],lane[1][1])
		m._place(p.x,p.y,0.,0.)
		for k in range(1,6):
			var target:=p.lerp(end,k*.2)
			if not waypoint([target.x,target.y],wing):break
		q.check(stopped=="","lost route through east court")
		print("East court clear to ",m.walker.position)
		var ramp:Array=wing.east_access.ramp
		m._place(ramp[0][0],ramp[0][1],0.,0.)
		var origin:Vector3=m.walker.position
		if waypoint(ramp[1],wing):
			var top:Vector3=m.walker.position
			q.check(absf(top.y-wing.east_access.top)<.035,"east landing "+str(top))
			waypoint(ramp[0],wing)
			q.check(origin.distance_to(m.walker.position)<.052,"east return")
			print("East court ramp ",origin," to ",top," back ",m.walker.position)
	var crossings:=0
	for rec in m.world.data.nodes:
		if rec.id!="ce_court":continue
		for line in [rec.walk_line,rec.walk_across]:
			stopped=""
			var a:=Vector2(line[0][0],line[0][1])
			var b:=Vector2(line[1][0],line[1][1])
			m._place(a.x,a.y,0.,0.)
			for k in range(1,8):
				var next:=a.lerp(b,k/7.)
				if not waypoint([next.x,next.y],rec):break
			if stopped=="":crossings+=1
			print("C-E court ",a," to ",m.walker.position)
	var service_walks:=0
	for rec in m.world.data.nodes:
		if rec.id!="east_yard_shelters":continue
		q.check(rec.shelters.size()==4,"yard canopy count")
		for s in rec.shelters:
			q.check(s.opening>3.2,"canopy entrance "+s.name)
		for j in range(2):
			stopped=""
			var a=rec.shelter_axis[j]
			var b=rec.shelter_axis[1-j]
			m._place(a[0],a[1],0.,0.)
			if not waypoint([(a[0]+b[0])*.5,(a[1]+b[1])*.5],rec):continue
			if waypoint(b,rec):service_walks+=1
	q.check(service_walks==2,"east auxiliary shelter passage")
	print("Yard canopy crossings ",service_walks)
	q.check(crossings==2,"missing C and E court passages")
	var museum_routes:=0
	for rec in m.world.data.nodes:
		if rec.id!="museum":continue
		for key in ["arcade_axis","gallery_axis","balcony_axis"]:
			for direction in 2:
				var course:Array=rec[key]
				var a:=Vector2(course[direction][0],course[direction][1])
				var b:=Vector2(course[1-direction][0],course[1-direction][1])
				m._place(a.x,a.y,0.,0.)
				stopped=""
				for k in range(1,6):
					var goal:=a.lerp(b,.2*k)
					if not waypoint([goal.x,goal.y],rec):break
					q.check(not m.world.inside_building(m.walker.position),"courtyard point ruled indoors "+key)
				if stopped=="":museum_routes+=1
		var steps:Dictionary=rec.stairs_main
		var begin=steps.line[0]
		m._place(begin[0],begin[1],0.,0.)
		stopped=""
		if waypoint(steps.line[1],rec):
			q.check(absf(m.walker.position.y-steps.top)<.033,"museum landing height")
			if waypoint(begin,rec):museum_routes+=1
	q.check(museum_routes==7,"museum walks "+str(museum_routes))
	print("Museum gallery and portico walks ",museum_routes)
	var loop_seen:=false
	for rec in m.world.data.nodes:
		if rec.id!="rear_courts":continue
		var a=rec.west_walk[0]
		var b=rec.west_walk[1]
		stopped=""
		m._place(a[0],a[1],0.,0.)
		for k in range(1,5):
			if not waypoint([lerpf(a[0],b[0],.25*k),a[1]],rec):break
		loop_seen=stopped==""
	q.check(loop_seen,"no west inner route behind H")
	var open_paths:=0
	var apron_steps:=0
	for rec in m.world.data.nodes:
		if rec.has("court_walks"):
			for track in rec.court_walks:
				stopped=""
				m._place(track[0][0],track[0][1],0.,0.)
				if waypoint(track[1],rec) and waypoint(track[0],rec):open_paths+=1
		if rec.id=="174335476":
			for flight in rec.get("auxiliary_pads",[]):
				stopped=""
				var toe=flight.route[0]
				m._place(toe[0],toe[1],0.,0.)
				var start:Vector3=m.walker.position
				if not waypoint(flight.route[1],rec):continue
				q.check(absf(m.walker.position.y-flight.landing_y)<.054,"dining threshold support")
				if waypoint(toe,rec) and m.walker.position.distance_to(start)<.065:apron_steps+=1
	q.check(open_paths==3 and apron_steps==2,"residential courts "+str(open_paths)+" service steps "+str(apron_steps))
	print("Residential court routes ",open_paths," and service stairs ",apron_steps)
	q.check(checks==4 and peak<.127,"stair checks "+str(checks)+" peak step "+str(peak))
	m.travel(0)
