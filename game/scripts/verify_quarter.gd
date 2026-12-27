extends RefCounted
## Street access under the fifth dorm's outer bays and B75.
## A walk below a sloping or moving host catches stale collision proxies.
func run(q,m):
	var w=m.world
	var arches:=0
	var covered:=0
	for rec in w.data.nodes:
		if rec.id=="155225090":
			for axis in rec.arcade_checks:
				var foot:=Vector2(axis[0],axis[1])
				var normal:=Vector2(axis[2],axis[3])
				var start:=foot+normal*2.165
				m._place(start.x,start.y,atan2(normal.x,normal.y),0.)
				for k in 70:m._step(Vector3.FORWARD,false,1./90.)
				var end:Vector3=m.walker.position
				var d:float=(Vector2(end.x,end.z)-foot).dot(normal)
				q.check(d < -.912 and not w.inside_building(end),"five arcade blocked "+str(arches)+" at "+str(end)+" d="+str(d))
				for k in 32:m._step(Vector3.FORWARD,false,1./90.)
				end=m.walker.position
				d=(Vector2(end.x,end.z)-foot).dot(normal)
				q.check(d> -2.228 and d< -1.165,"five missing inner wall "+str(arches)+" d="+str(d))
				arches+=1
		elif rec.id=="1226934978":
			var a:=Vector2(rec.test_span[0][0],rec.test_span[0][1])
			var b:=Vector2(rec.test_span[1][0],rec.test_span[1][1])
			for side in [0.,-1.3,1.3]:
				var line:Vector2=(a-b).normalized()
				var start:Vector2=a+line*1.8+line.orthogonal()*side
				m._place(start.x,start.y,atan2(line.x,line.y),0.)
				var steps:=roundi((a.distance_to(b)+3.5)*60./12.)
				for k in steps:
					m._step(Vector3.FORWARD,true,1./60.)
					if k%60==0:q.check(not w.inside_building(m.walker.position),"B75 passage not cut from chart")
				var end:Vector3=m.walker.position
				q.check(Vector2(end.x,end.z).distance_to(b)<2.57,"B75 obstruction "+str(end))
				covered+=1
	print("Lower arcade walks ",arches," and shelter ",covered)
	q.check(arches==13 and covered==3,"outdoor arcade missing")
	m.travel(0)

