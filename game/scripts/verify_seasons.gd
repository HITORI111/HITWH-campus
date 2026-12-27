extends RefCounted
## Three intensities, two rendering profiles and the difference between
## frozen basins and open channels. Hold a pose for a true seasonal comparison.
func run(q,m):
	var w=m.world
	var weather=m.flakes
	var tour:Array=w.data.tour
	m.hud.visible=false
	var before:int=weather.amount
	var quality:bool=w.trial_on
	w.set_trial(true)
	weather.amount=1
	w.set_climate(3,false)
	q.check(weather.visible and weather.multimesh.visible_instance_count>900,"snow not visible")
	var test:=[
		["ref_library44","library",1,false],["fly_library","apron",1,false],
		["ref_h_snow","axis",0,false],["ref_h_14","main",1,false],["ref_causeway","lakes",0,false],
		["watch_swans","birds",2,false],["ref_pool","bowl",1,false],["tennis_e","tennis",0,false],
		["ref_gate07","gate",1,false],["step14s","stair",2,false],["ref_258","cross",1,false],
		["promenade","promenade",0,false],["promenade","fall",2,true],["door_nine","gate_nine",2,true],
		["service_through","hall",2,true]]
	var e:=InputEventKey.new()
	e.keycode=KEY_F4
	e.pressed=true
	for pair in test:
		var idx:=tour.find_custom(func(r):return r.id==pair[0])
		m.visit(idx)
		w.set_climate(3,pair[3])
		for j in range(3):
			if weather.amount!=pair[2]:m.handle_input(e)
		q.check(weather.amount==pair[2] and weather.visible==(pair[2]!=0),"snowfall toggle")
		m.hud.visible=false
		await q.shot("winter_"+pair[1])
	# Probe beneath the arch ceiling and in the exterior garden.
	m._place(.0,390.,0.,.0)
	for j in 18:weather.tick(m.walker.position+Vector3.UP*1.68,.06)
	q.check(not weather.clear_sky and weather.shelter<.012,"snow under solid arch")
	m._place(.0,415.,.0,.169)
	weather.tick(m.walker.position+Vector3.UP*1.68,.03)
	q.check(weather.clear_sky and weather.shelter>.99,"missing snowfall in the open")
	var dense:=int(weather.multimesh.visible_instance_count)
	w.set_trial(false)
	q.check(weather.multimesh.visible_instance_count<dense,"light snow budget")
	w.set_trial(quality)
	weather.amount=before
	w.set_climate(1,false)
	q.check(not weather.visible and weather.multimesh.visible_instance_count==0,"snow persists into summer")
	m.visit(tour.find_custom(func(r):return r.id=="ref_library29"))
	await q.shot("book_roof")
	for key in ["ref_258","ref_park","ref_causeway","ref_h_south","promenade","red_walk","hill_green","library","dial"]:
		var i=tour.find_custom(func(r):return r.id==key)
		m.visit(i)
		for season in [0,1,2,3]:
			m.world.set_climate(season,false)
			await q.shot("season_"+key+"_"+str(season))
	w.set_climate(1,false)
	print("Snow states, canopy clearance and seasonal views verified")
