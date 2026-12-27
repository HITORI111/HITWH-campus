extends RefCounted
## Validate each physical route, not just the coarse DSM or camera shots.
var main
var q
func drive(a:Vector2,b:Vector2,title:String):
	var delta:=b-a
	main.yaw=atan2(-delta.x,-delta.y)
	var start:Vector3=main.walker.position
	var jump:=0.
	for j in roundi(delta.length()/.10):
		var h:float=main.walker.position.y
		main._step(Vector3.FORWARD,true,1./120.)
		jump=maxf(jump,abs(main.walker.position.y-h))
	var stop:Vector3=main.walker.position
	q.check(Vector2(stop.x-b.x,stop.z-b.y).length()<.24,title+" obstructed at "+str(stop))
	q.check(jump<.084,title+" terrain seam "+str(jump))
	return stop.y-start.y

func path(points:Array,title:String):
	for k in 2:
		var s:Vector2=points[0]
		main._place(s.x,s.y,0.,0.)
		var source:float=main.walker.position.y
		var completed:=0
		for j in range(1,points.size()):
			var from:=Vector2(main.walker.position.x,main.walker.position.z)
			var delta:Vector2=points[j]-from
			drive(from,points[j],title+" segment "+str(j)+" direction "+str(k))
			var at:=Vector2(main.walker.position.x,main.walker.position.z)
			if at.distance_to(points[j])>.18:break
			completed+=1
		print("Hill walk ",title," needed ",points.size()-1," traversed ",completed," delta ",main.walker.position.y-source)
		points.reverse()

func run(test,m):
	q=test
	main=m
	var flights:=0
	var w=m.world
	# The routine pass covers both sides; --ridge-width sweeps a further
	# set of tracks from the centre out to 65 cm from each cheek.
	var detailed:=OS.get_cmdline_user_args().has("--ridge-width")
	var portions:=[.125,.25,.375,.50,.625,.75,.875,.95,1.] if detailed else [1.]
	var margin:=.65 if detailed else .893
	var trips:=0
	for rec in w.data.nodes:
		if not rec.id.begins_with("ridge-flight-"):continue
		flights+=1
		var a:=Vector2(rec.entry[0],rec.entry[1])
		var b:=Vector2(rec.exit[0],rec.exit[1])
		var v:=(b-a).normalized()
		var start:=a-v*.75
		var end:=b+v*.7
		m._place(start.x,start.y,0,0)
		var rise:float=drive(start,end,rec.id)
		print(rec.id," walk ",m.walker.position," rise ",rise," plan ",rec.rise)
		q.check(abs(rise-rec.rise)<.46,rec.id+" elevation")
		drive(end,start,rec.id+" downhill")
		# The central path misses the seam at C's high retaining wall.
		# The stairs are tapered, so offset both ends independently.
		var nosing:Array=rec.nosings[-1]
		var u:=Vector2(nosing[1][0]-nosing[0][0],nosing[1][1]-nosing[0][1]).normalized()
		trips+=1
		for portion in portions:
			for side in [-1.,1.]:
				var track:float=side*portion
				var foot:Vector2=a+u*track*(rec.end_width*.5-margin)
				var head:Vector2=b+u*track*(rec.width*.5-margin)
				m._place(foot.x,foot.y,0,0)
				var side_rise:float=drive(foot,head,rec.id+" edge "+str(track))
				q.check(abs(side_rise-rec.rise)<.12,rec.id+" edge rise "+str(side_rise))
				drive(head,foot,rec.id+" edge return "+str(track))
				trips+=1
	q.check(flights==4,"missing hill stairs")
	print("Hill stair return trips ",trips)
	path([Vector2(142.6457,-606.4327),Vector2(147.5464,-592.786)],"14C above retaining wall")
	# Lower Hope Road. The long axis of the arcade runs between the
	# masonry piers and the wall, then the court circles the planted bed.
	path([Vector2(64.717,-474.825),Vector2(62.671,-490.693)],"Tianya arcade")
	path([Vector2(66.443,-401.056),Vector2(104.191,-391.256),Vector2(99.417,-372.866),
		Vector2(64.572,-381.912),Vector2(69.346,-400.302),Vector2(66.443,-401.056)],"12 court")
	# The inclined verge must meet the foyer steps from the kerb.
	path([Vector2(40.85,-520.671),Vector2(48.005,-522.135)],"Tianya approach")
	# 13-asbuilt shows two distinct roads either side of the bank.
	# Test both roads without taking a shortcut through the slope.
	path([Vector2(103.021,-352.016),Vector2(118.57,-393.818),Vector2(119.477,-434.785)],"12 lower loop")
	path([Vector2(122.956,-374.178),Vector2(194.377,-347.906),Vector2(203.965,-372.801),
		Vector2(131.534,-398.781),Vector2(122.956,-374.178)],"13 grass island")
	var bank:float=w.terrain_y(127.43,-386.91)-w.terrain_y(115.66,-385.99)
	q.check(bank>4.5 and bank<5.6,"12/13 separated terraces "+str(bank))
	path([Vector2(158.947,-511.415),Vector2(157.915,-528.002),Vector2(164.412,-529.163),
		Vector2(166.683,-526.658),Vector2(172.656,-527.236),Vector2(169.268,-545.282)],"A to B")
	path([Vector2(140.995,-591.485),Vector2(137.335,-607.065),Vector2(141.431,-608.944),
		Vector2(143.785,-603.304),Vector2(153.26,-605.325)],"west to C")
	path([Vector2(190.354,-473.9),Vector2(206.449,-479.501),Vector2(205.508,-487.326),
		Vector2(185.609,-483.854),Vector2(176.276,-482.075)],"road to A")
	# Cross the shared terrace in both directions. The garage and the
	# A/B entrance route can neither be clipped nor share a fictitious ramp.
	for pair in [[Vector2(165.38,-520.94),Vector2(173.204,-529.899)],
				 [Vector2(174.7,-474.7),Vector2(184.9,-476.5)],
				 [Vector2(172.8,-480.5),Vector2(187.2,-483.035)]]:
		var a:Vector2=pair[0]
		var b:Vector2=pair[1]
		m._place(a.x,a.y,0,0)
		var dy:float=drive(a,b,"14A podium")
		q.check(abs(dy)<.17,"14A landing gradient "+str(dy))
		drive(b,a,"14A podium return")
	for k in ["1301","1302","1401","1402","1403"]:
		var o:Node3D=w.registry[k]
		var at:Vector3=o.position
		var base:float={"1301":39.43,"1302":40.53,"1401":48.95,"1402":54.75,"1403":54.72}[k]
		q.check(abs(at.y-base)<.01,"wrong tower pad "+k)
	for pair in [[Vector2(39.,-457.72),Vector2(118.9,-435.0)],[Vector2(119.48,-434.78),Vector2(144.67,-432.50)]]:
		var a:Vector2=pair[0]
		var b:Vector2=pair[1]
		m._place(a.x,a.y,0,0)
		var rise:float=drive(a,b,"hope ascent")
		print("Hope Road / dorm approach ",a," to ",b," walk rise ",rise)
		drive(b,a,"hope return")
	m.travel(0)
