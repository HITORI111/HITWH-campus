extends RefCounted
# 6.6 m setback and 1.91 m total rise are model hypotheses. This script
# tests only continuity, the registered sightline and real in-game clearance.
func run(q,m):
	var entrance:Dictionary
	var sign0:Vector3
	var direction:Vector3
	var door9:Vector3
	for rec in m.world.data.nodes:
		if rec.id=="food_yard":entrance=rec
		if rec.id not in ["425467442","174334433"]:continue
		for label in rec.signs:
			var loc:Vector3=m.world.registry[rec.id].position+Vector3(label[1],label[2],label[3])
			match label[0].replace(" ",""):
				"九公寓":door9=loc
				"学子餐厅":
					sign0=loc
					direction=Vector3(-sin(label[6]),0,cos(label[6]))
	q.check(entrance.flights.size()==3 and entrance.post_count==2,"three level changes or globe lights")
	var line:=sign0-door9
	line.y=.0
	line=line.normalized()
	q.check(line.dot(direction)<-.99999,"dining and dorm axes")
	var start:=door9+line*2.89
	m._place(start.x,start.z,atan2(-line.x,-line.z),.084)
	var initial:Vector3=m.walker.position
	var peak:=.0
	var travel:=.0
	var top:=.0
	var offset:=.0
	for j in 366:
		var p:Vector3=m.walker.position
		m._step(Vector3.FORWARD,true,1./120.)
		var now:Vector3=m.walker.position
		travel=(now-initial).dot(line)
		peak=maxf(peak,absf(now.y-p.y))
		offset=maxf(offset,absf((now-initial).dot(line.cross(Vector3.UP))))
		top=now.y-initial.y
	q.check(travel>35.8 and offset<.052 and peak<.076 and top>1.7 and top<2.1,"dining approach blocked at "+str(m.walker.position)+" dist "+str(travel)+" rise "+str(top)+" deviation "+str(offset))
	m.yaw+=PI
	for j in 366:m._step(Vector3.FORWARD,true,1./120.)
	var loop:float=m.walker.position.distance_to(initial)
	q.check(loop<.06,"dining return "+str(loop))
	print("Nine to restaurant centre: ",travel," m elevation change ",top," m max step ",peak," m reverse miss ",loop)
	m.travel(0)
