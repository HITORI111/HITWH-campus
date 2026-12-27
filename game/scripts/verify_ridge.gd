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
	q.check(flights==4,"missing hill stairs")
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
