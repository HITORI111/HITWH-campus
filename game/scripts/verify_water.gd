extends RefCounted
## These are deliberately actual capsule walks through the changing floor,
## not just checks of a point drawn inside a polygon.
const MOTION:=preload("res://scripts/water_motion.gd")
const ENTER:={
	"107492615":Vector2(68.895,117.465),
	"142930345":Vector2(-67.34,140.925),
	"657768304":Vector2(-300.462,-445.714),
	"1262432761":Vector2(-376.564,-478.261),
	"lilac_channel":Vector2(-101.448,-442.916),
	"lilac_pool":Vector2(-167.476,-524.214),
	"west_bowl":Vector2(-88.5,131.41)
}
var m
var q
var w
var liquid
func swim(a:Vector2,b:Vector2,tag:String,deep:bool):
	var direction:=b-a
	m.yaw=atan2(-direction.x,-direction.y)
	var peak:=0.
	var wading:=false
	var floating:=false
	var residual:=0.
	var walk_distance:=0.
	var on_water:=0.
	var full_float:=0
	var pace_error:=0.
	var guard:=0
	while guard<2200:
		guard+=1
		var p:Vector3=m.walker.position
		if Vector2(p.x,p.z).distance_to(b)<.078:break
		var before:float=m.immersion
		m._step(Vector3.FORWARD,true,1./120.)
		var next:Vector3=m.walker.position
		var step:=Vector2(p.x-next.x,p.z-next.z).length()
		if m.immersion>.16 and m.immersion<.87:wading=true
		if m.swimming:
			floating=true
			# At the shallow end of the exit band the feet have already
			# touched the ground. A full draft here would penetrate the bed.
			var depth:float=liquid.depth_at(next.x,next.z)
			var want:=minf(depth,MOTION.DRAFT)
			residual=maxf(residual,absf(liquid.level_at(next.x,next.z)-next.y-want))
			pace_error=maxf(pace_error,absf(step-MOTION.pace(false,true,before)/120.))
			if before>=MOTION.DRAFT-.001 and depth>MOTION.DRAFT:
				full_float+=1
				on_water=maxf(on_water,step)
		if m.immersion==0:walk_distance=maxf(walk_distance,step)
		peak=maxf(peak,absf(next.y-p.y))
		if guard>48 and step<.0007:break
	var end:Vector3=m.walker.position
	var delta:=Vector2(end.x-b.x,end.z-b.y)
	q.check(delta.length()<.091,tag+" obstruction "+str(end)+" goal "+str(b))
	q.check(peak<.127 and wading,tag+" shore step "+str(peak))
	q.check(floating==deep,tag+" swim threshold")
	if floating:
		# The test uses first person and the faster input at 120 Hz.
		var expected:=MOTION.pace(false,true,MOTION.DRAFT)/120.
		q.check(residual<.004,tag+" vertical offset from water or bottom "+str(residual))
		q.check(full_float>1 and absf(on_water-expected)<.00016 and pace_error<.00016,tag+" pace "+str(on_water)+" drift "+str(pace_error))
	q.check(walk_distance>.086,tag+" dry land speed")
	return peak

func lake_crossing():
	# Follow the bend between the two lake paths, including both sides of
	# each opening. A single straight line would cut across the grass.
	var route:=PackedVector2Array()
	for rec in w.data.nodes:
		if rec.id=="lake_walk":
			for p in rec.get("side_crossing",[]):route.append(Vector2(p[0],p[1]))
			break
	if route.size()<2 or route[0].x> -10. or route[-1].x<12.:
		q.check(false,"missing east/west approaches to the lake landing")
		return
	var peak:=0.
	for direction in 2:
		for shift in [-.85,0.,.85]:
			var offset:=Vector2(0.,shift)
			m._place(route[0].x,route[0].y+shift,0.,0.)
			for i in range(1,route.size()):
				var start:=route[i-1]+offset
				var delta:=route[i]-route[i-1]
				var count:=ceili(delta.length()*10.)
				m.yaw=atan2(-delta.x,-delta.y)
				for j in count:
					var y:float=m.walker.position.y
					m._step(Vector3.FORWARD,true,delta.length()/count/MOTION.pace(false,true,0.))
					var pos:Vector3=m.walker.position
					peak=maxf(peak,absf(pos.y-y))
					var expected:=start+delta*((j+1.)/count)
					var material:int=w.surfaces[floori((pos.z+1100.)*4)*4800+floori((pos.x+800.)*4)]
					if Vector2(pos.x,pos.z).distance_to(expected)>.08 or m.immersion>0. or material not in [11,17]:
						q.check(false,"lake crossing blocked or off paving at "+str(pos))
						return
		route.reverse()
	q.check(peak<.08,"lake crossing discontinuity "+str(peak))
	print("Lake crossing walked both ways on 3 lines, peak step ",peak)

func run(test,main):
	m=main
	w=m.world
	q=test
	liquid=w.lakes
	q.check(not MOTION.afloat(1.071,true) and MOTION.pose(1.071)<.001,"shallow pond triggered a swim")
	q.check(MOTION.afloat(1.189,true) and not MOTION.afloat(1.189,false),"shore hysteresis")
	q.check(MOTION.afloat(MOTION.DRAFT,false) and MOTION.pose(MOTION.DRAFT)>.999,"draft cannot sustain a swim")
	w.set_climate(1,false)
	lake_crossing()
	q.check(liquid.basins.size()==ENTER.size(),"missing physical basin")
	var space:PhysicsDirectSpaceState3D=m.get_world_3d().direct_space_state
	for item in liquid.basins:
		var id:String=item.id
		var deep:Vector2=item.deep
		var start:Vector2=ENTER[id]
		var y:float=item.level
		var want:bool=item.max_depth>1.28
		q.check(want==(id not in ["lilac_channel","west_bowl"]),"unexpected basin class "+id)
		m._place(start.x,start.y,0.,0.)
		q.check(m.immersion<.001,"underwater spawn "+id)
		var dh:float=swim(start,deep,id+" in",want)
		var p:Vector3=m.walker.position
		var depth:float=liquid.depth_at(deep.x,deep.y)
		q.check(absf(depth-item.max_depth)<.01,id+" physics vs depth atlas "+str(depth))
		q.check(m.swimming==want and m.in_basin==id,id+" incorrect swim state")
		var ray:=PhysicsRayQueryParameters3D.create(Vector3(deep.x,y+3.,deep.y),Vector3(deep.x,y-5.,deep.y),2)
		var contact:=space.intersect_ray(ray)
		q.check(not contact.is_empty() and absf(y-contact.position.y-depth)<.004,id+" bottom contact")
		m.flying=true
		m.walker.position=Vector3(deep.x,y+5.,deep.y)
		m._try_ground()
		q.check(not m.flying and m.swimming==want and m.immersion>.7,id+" air landing")
		var out:float=swim(deep,start,id+" out",want)
		q.check(m.immersion<.006 and not m.swimming,id+" missed dry exit")
		print("Basin ",id," measured game depth ",depth," swimmer ",want," shore peak per step ",dh,"/",out)
		var dir:=(start-deep).normalized()
		# Close to the margin, verify that the winter support reaches the
		# ice surface without changing the real ground data beneath it.
		var spot:=start
		for j in 400:
			spot-=dir*.12
			if liquid.depth_at(spot.x,spot.y)>.43:break
		var bed:float=w.terrain_y(spot.x,spot.y)
		w.set_climate(3,false)
		m._place(spot.x,spot.y,0.,0.)
		q.check(absf(m.walker.position.y-y)<.026 and bed<y-.42 and not m.swimming,id+" ice")
		if id in ["107492615","142930345"]:
			q.check(absf(liquid.floor_level(deep.x,deep.y)-y-.016)<.002,"winter lake centre "+id)
		elif id=="1262432761":
			q.check(liquid.depth_at(deep.x,deep.y)>1.46,"winter open lead")
		w.set_climate(1,false)
		m._step(Vector3.ZERO,false,.016)
		q.check(absf(m.walker.position.y-bed)<.027 and m.immersion>.41,id+" thaw")
	var bridges:=0
	for rec in w.data.nodes:
		if not rec.has("crossing"):continue
		bridges+=1
		for j in 2:
			var aa:Array=rec.crossing[j];var bb:Array=rec.crossing[1-j]
			var a:=Vector2(aa[0],aa[1])
			var b:=Vector2(bb[0],bb[1])
			var dir:=(b-a).normalized()
			a-=dir*.37;b+=dir*.37
			m._place(a.x,a.y,atan2(-dir.x,-dir.y),0.)
			var wet:=0.
			var peak:=0.
			for k in roundi(a.distance_to(b)*10.):
				var prev:float=m.walker.position.y
				m._step(Vector3.FORWARD,true,1./120.)
				wet=maxf(wet,m.immersion)
				peak=maxf(peak,absf(prev-m.walker.position.y))
			var pos:Vector3=m.walker.position
			var residual:=Vector2(pos.x,pos.z).distance_to(b)
			q.check(wet==0 and peak<.162 and residual<.153,rec.id+" cross "+str(pos)+" miss "+str(residual)+" high "+str(peak))
	q.check(bridges==4,"garden bridge inventory")
	print("Bridge walks ",bridges*2)
	m.travel(0)
