extends RefCounted
## A gate is an opening through the frame only. Along the remaining runs
## solid panels must overlap right through both endpoints and every T joint.
func run(q,m):
	var w=m.world
	var space:PhysicsDirectSpaceState3D=m.get_world_3d().direct_space_state
	var passed:=0
	var closed:=0
	var joins:=0
	for rec in w.data.nodes:
		if rec.id not in ["fence-east","fence-west"]:continue
		var counts:={}
		for run in rec.runs:
			for j in run.size():
				var k=Vector2(run[j][0],run[j][2])
				counts[k]=counts.get(k,0)+(1 if (j==0 or j==run.size()-1) else 2)
		for k in counts:
			q.check(counts[k]>=2,"loose rail post on "+rec.id+" "+str(k))
			joins+=1
		for span in rec.spans:
			var a:=Vector2(span[0][0],span[0][1])
			var b:=Vector2(span[1][0],span[1][1])
			var normal:=(b-a).normalized().orthogonal()
			if rec.id=="fence-east":normal=Vector2.LEFT
			if rec.id=="fence-west":normal=Vector2.DOWN if a.y<240 else Vector2.UP
			if span[2]:
				var mid:Vector2=(a+b)*.5
				var start:=mid-normal*1.82
				m._place(start.x,start.y,atan2(-normal.x,-normal.y),0.)
				for i in 22:m._step(Vector3.FORWARD,true,1./60.)
				var pos:Vector3=m.walker.position
				q.check((Vector2(pos.x,pos.z)-mid).dot(normal)>2.23,"court door blocked "+str(mid))
				m.yaw+=PI
				for i in 22:m._step(Vector3.FORWARD,true,1./60.)
				q.check(Vector2(m.walker.position.x,m.walker.position.z).distance_to(start)<.13,"cannot exit court "+str(mid))
				passed+=1
			else:
				var n:=ceili(a.distance_to(b)*2.)
				for i in n+1:
					var uv:=a.lerp(b,float(i)/n)
					var pt:=Vector3(uv.x,w.terrain_y(uv.x,uv.y)+1.,uv.y)
					var cross:=(b-a).normalized().orthogonal()
					var v:=Vector3(cross.x,0,cross.y)*.5
					var hit:=space.intersect_ray(PhysicsRayQueryParameters3D.create(pt+v,pt-v,1))
					q.check(not hit.is_empty() and hit.collider.get_parent().get_meta("id","")==rec.id,"fence gap "+str(uv))
					closed+=1
	q.check(passed==6 and closed>1100,"missing court gate or screen")
	print("Ball courts: ",passed," gates walked both ways, ",closed," barrier probes, ",joins," connected posts")
	m.travel(0)
