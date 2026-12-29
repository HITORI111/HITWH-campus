extends "res://scripts/verify_indoor.gd"
## Use the same door, floor, sight and key checks as the indoor walkthrough.
## No new use() call or direct UI open is needed to play a puzzle.
const Rules := preload("res://scripts/puzzle_board.gd")
const Catalog := preload("res://scripts/puzzle_catalog.gd")
const Store := preload("res://scripts/puzzle_store.gd")
const ROOTS := [
	["lib","service",Catalog.BOOKS],
	["lib","exhibit",Catalog.PHOTO],
	["m","M104.screen",Catalog.EIGHT],
	["d6e","A0.0.light",Catalog.LIGHTS],
	["d6w","A0.0.light",Catalog.LIGHTS]
]
var director
var file_path: String
var shots := false
var results := {}
var games_played := 0
var solved_moves := []

func _finish(effect_id: String, count: int):
	check(not results.has(effect_id) and count>0,"double settlement "+effect_id)
	var b = director.session.board
	var snapshot := Store.new(file_path)
	check(snapshot.resume(b.id,b.level).cells==b.cells and snapshot.level(b.id,b.level).moves==b.trace,"result emitted before checkpoint")
	results[effect_id] = count
	solved_moves.append(count)

func _click(point: Vector2, to:=Vector2.INF):
	var ui = director.panel
	for down in [true,false]:
		var ev := InputEventMouseButton.new()
		ev.position = ui._offset+(point if down or to==Vector2.INF else to)*ui._scale
		ev.button_index = MOUSE_BUTTON_LEFT
		ev.pressed = down
		m.handle_input(ev)

func _snapshot() -> Array:
	var doors := {}
	for id in r.active.doors:
		doors[id] = r.active.doors[id].open
	var screens := {}
	for id in r.active.screens:
		screens[id] = r.active.screens[id].visible
	return [m.walker.transform,m.walker.collision_mask,m.yaw,m.pitch,m.cam.transform,m.cam.fov,
		m.avatar.third,m.avatar.actor.visible,r.front_key,r.level,r.zone,r.active.root.get_instance_id(),
		r.state.duplicate(true),doors,screens,m.event_index,m.world.active_event,m.world.season,m.world.dark,
		m.story.stage,m.story.flags.duplicate(true),m.story.enabled,m.eggs.sessions.keys(),m.eggs.locks.keys(),
		m.hud.visible,m.hud.map_open,m.guide.opened,m.wardrobe.opened,m.captured,m.hud.get_parent().get_child_count()]

func _open(expected: String) -> bool:
	m.nearby()
	if not check(m.focus.shown.get("puzzle")==expected and m.hud.prompt_text.contains("G   "),"G prompt "+expected+" got "+m.hud.prompt_text): return false
	press(KEY_G)
	if not check(director.opened(),"did not open "+expected): return false
	director.session.completed.connect(_finish)
	return check(director.session.event_id==expected and not m.captured and not m.hud.visible,"modal "+expected)

func _shot(tag: String):
	if not shots:return
	for frame in 12: await m.get_tree().process_frame
	await q.shot("puzzle_"+tag)

func _hint_move() -> Vector2i:
	var h = director.session.hint
	press(KEY_H)
	for n in 500:
		if not h.pending: break
		await m.get_tree().process_frame
	return h.answer

func _play(move: Vector2i, drag: bool):
	var panel = director.panel
	var board = panel.board
	var a: Vector2 = panel.cell(move.x).get_center()
	var b: Vector2 = panel.cell(move.y).get_center()
	match board.id:
		Catalog.BOOKS:
			if drag: _click(a,b)
			else:
				var ix := Rules.DIRECTIONS.find(board.pos(move.y)-board.pos(move.x))
				press([KEY_LEFT,KEY_UP,KEY_DOWN,KEY_RIGHT][ix])
		Catalog.PHOTO:
			if drag: _click(a,b)
			else: _click(b)
		_: _click(a)

func _solve(index: int) -> bool:
	var ui = director.panel
	var state = director.session
	_click(ui.tab(index).get_center())
	var board = state.board
	if not check(board.level==index and not board.won(board.cells),"fresh puzzle level "+str(index)):return false
	var tag: String = state.event_id.get_slice(".",2)
	if index==0: await _shot(tag)
	if state.event_id==Catalog.PHOTO and index>0:
		press(KEY_P)
		_click(ui.cell(0).get_center(),ui.cell(1).get_center())
		check(board.history.is_empty() and ui.preview,"preview leaked an action")
		await _shot("postcard_original_"+str(index))
		press(KEY_P)
	for n in 60:
		if board.won(board.cells): break
		var tip := await _hint_move()
		if not check(tip!=Rules.NONE,"no move "+tag):return false
		if n==0 and index==0: await _shot(tag+"_hint")
		_play(tip,n%2==0)
		if not check(board.history.size()==n+1,"could not play "+tag+" "+str(tip)):return false
	var saved := Store.new(file_path)
	if not check(board.won(board.cells) and saved.resume(board.id,index).cells==board.cells,"saved result "+tag):return false
	check(saved.level(board.id,index).best==board.history.size(),"best steps "+tag)
	if index==0: await _shot(tag+"_complete")
	if board.id==Catalog.PHOTO and index==0:
		_click(ui.PREVIEW.get_center())
		check(ui.preview,"postcard did not flip")
		await _shot("postcard_back")
		press(KEY_P)
	# No interaction on the finished board may settle twice.
	var count := results.size()
	press(KEY_H)
	press(KEY_U)
	_click(ui.cell(0).get_center())
	check(board.won(board.cells) and count==results.size(),"completed board mutated")
	print("PUZZLE ",tag," #",index+1," solved in ",board.history.size()," moves")
	games_played += 1
	return true

func _stale_and_failure(id: String):
	var before := _snapshot()
	var old_yaw: float=m.yaw
	var ev:=InputEventKey.new()
	ev.keycode=KEY_G
	ev.pressed=true
	m.handle_input(ev)
	m.yaw+=PI
	m._view()
	m.inspect()
	check(not director.opened(),"queued G opened after turning away")
	m.yaw=old_yaw
	m._view()
	m.nearby()
	var token: Dictionary=m.focus.shown
	m.handle_input(ev)
	press(KEY_M)
	check(not m.inspection_pending and not director.request_transition(token),"map did not block puzzle")
	press(KEY_ESCAPE)
	if id==Catalog.PHOTO:
		var original: String=director.art_dir
		director.art_dir="res://data/no-such-cards"
		m.nearby()
		press(KEY_G)
		director.art_dir=original
		check(not director.opened() and director.panel==null,"art preparation leaked")
	check(_snapshot()==before,"cancel or preparation rollback changed campus")

func _without_hints(id: String):
	var ui=director.panel
	var board=ui.board
	var initial: String=board.cells
	match id:
		Catalog.BOOKS:
			_click(ui.cell(4).get_center())
			_click(ui.cell(6).get_center())
		Catalog.PHOTO:
			_click(ui.cell(0).get_center())
			_click(ui.cell(1).get_center())
		Catalog.EIGHT:
			press(KEY_UP)
		Catalog.LIGHTS:
			press(KEY_ENTER)
			press(KEY_ENTER)
	check(board.cells!=initial and board.history.size()==1,"normal move without hint")
	press(KEY_U)
	check(board.cells==initial and board.history.size()==0,"keyboard undo")

func _resume_case(id: String):
	var previous=director.session
	var token: Dictionary=director.registry.offer(m,r.focus())
	check(director.request_transition(token) and director.session==previous,"duplicate overlay")
	check(not director.request_transition({"id":"missing"}),"unknown puzzle acquired input")
	var other: Dictionary=token.duplicate()
	other.generation+=1
	check(not director.request_transition(other),"stale room generation")
	var initial: String=previous.board.cells
	var first := await _hint_move()
	if not check(first!=Rules.NONE,"failed to start hint"):return
	_play(first,true)
	var changed: String=previous.board.cells
	check(changed!=initial,"first move ignored")
	press(KEY_2)
	check(director.session.board.history.is_empty(),"progress mixed across levels")
	press(KEY_1)
	var ui=director.panel
	check(ui.board.cells==changed,"level switch lost progress")
	_click(ui.CLOSE.get_center())
	director.close()
	check(not previous.play(first) and previous.phase=="closed" and not director.opened(),"expired session still accepts input")
	# Simulate an interrupted write after the last good rename.
	var tmp:=FileAccess.open(file_path+".tmp",FileAccess.WRITE)
	if tmp:
		tmp.store_string("{")
		tmp.close()
	director.store=Store.new(file_path)
	if not _open(id): return
	ui=director.panel
	check(ui.board.cells==changed and ui.board.history.size()==1,"resume after interruption")
	_click(ui.UNDO.get_center())
	check(ui.board.cells==initial and ui.board.history.is_empty(),"undo after load")
	_play(first,true)
	press(KEY_R)
	check(ui.confirming and ui.board.cells==changed,"destructive reset without confirmation")
	press(KEY_R)
	check(ui.board.cells==initial and ui.board.history.is_empty(),"reset did not restore start")
	check(not FileAccess.file_exists(file_path+".tmp"),"scratch file leaked")

func _check_catalog():
	var covered: Dictionary={}
	for target in director.registry.targets.values():
		var building: String=target.target_id.get_slice(".",0)
		check(target.region_id==r.entries[building].region and target.level>=0,"invalid region")
		check(Catalog.GAMES.has(target.event_id) and director.registry.pins[building].has(target.level),"unknown game or missing marker")
		covered[target.event_id]=true
	check(covered.size()==Catalog.GAMES.size(),"unreachable puzzle")
	for id in Catalog.GAMES:
		var game: Dictionary=Catalog.GAMES[id]
		check(game.version>0 and game.levels.size()==game.starts.size() and game.levels.size()==3,"level graph "+id)
		for i in game.starts.size():
			var b:=Rules.new(id,i)
			check(not b.won(b.cells) and b.cells.length()==b.width*b.height,"initial state "+id)
			check(not b.play(Vector2i(-1,0)) and not b.play(Vector2i(0,b.cells.length())) and b.trace.is_empty(),"bounds "+id)
	var tiles:=Rules.new(Catalog.EIGHT,0)
	check(not tiles.play(Vector2i(0,4)) and not tiles.play(Vector2i(2,3)),"diagonal or row wrap")
	var stack:=Rules.new(Catalog.BOOKS,0)
	check(not stack.play(Vector2i(9,13)) and not stack.play(Vector2i(6,7)),"overlap or empty piece")
	var lamps:=Rules.new(Catalog.LIGHTS,0)
	check(lamps.play(Vector2i(0,0)) and lamps.cells=="010011100","corner toggled non-neighbours")

func _bad_saves():
	var bad:=FileAccess.open(file_path,FileAccess.WRITE)
	if not check(bad!=null,"could not write isolated puzzle save"):return
	bad.store_string(JSON.stringify({"format":1,"games":{Catalog.EIGHT:{"version":1,"selected":99,"levels":{
		"0":{"moves":"04"},"1":{"moves":"!"},"2":{"moves":"JJ"}
	}}}}))
	bad.close()
	var clean:=Store.new(file_path)
	check(clean.selected(Catalog.EIGHT)==0 and clean.records[Catalog.EIGHT].levels.is_empty(),"bad checkpoint replayed")
	var unwritable:=Store.new(file_path+"/no-folder/save.json")
	var b:=Rules.new(Catalog.EIGHT,0)
	unwritable.checkpoint(b,1)
	check(unwritable.write_failed and unwritable.resume(b.id,0).cells==b.cells,"failed write not recoverable")

func _walk(site: Array):
	var id: String = site[2]
	if not await enter(site[0]): return
	if not route(site[1]): return
	var target: String = key+".item."+site[1]
	if not check(m.focus.shown.id==target and r.inside,"real fixture reach"):return
	if key=="lib" and site[1]=="service":
		m.hud.notify("")
		await _shot("prompt")
	if shots and key!="d6w" and site[1]!="exhibit":
		press(KEY_M)
		await _shot("floor_"+key)
		press(KEY_M)
	var previous := actions.size()
	press(KEY_F)
	check(actions.size()==previous+1 and actions.back()[0]==target and not director.opened(),"original F")
	m.hud.speech("","")
	m.nearby()
	_stale_and_failure(id)
	var baseline := _snapshot()
	if not _open(id): return
	for code in [KEY_G,KEY_F,KEY_E,KEY_V,KEY_M,KEY_C,KEY_B,KEY_J,KEY_T,KEY_N,KEY_4,KEY_TAB,KEY_SPACE]:
		press(code)
	press(KEY_1)
	step(Vector3.FORWARD)
	if not check(director.opened(),"campus shortcuts escaped modal"):return
	if key!="d6w":
		_without_hints(id)
		await _resume_case(id)
		if not director.opened(): return
		for i in 3:
			if not await _solve(i): break
	else:
		check(director.session.best(0)>0,"other wing lost shared progress")
		var prior_best: int=director.session.best(0)
		press(KEY_R)
		check(director.session.best(0)==prior_best and director.session.board.history.is_empty(),"lost record on replay")
	press(KEY_ESCAPE)
	check(not director.opened() and director.panel==null and _snapshot()==baseline,"scene changed on return")
	m.nearby()
	press(KEY_F)
	check(actions.size()==previous+2 and actions.back()[0]==target,"F lost after return")
	if key=="m" or key=="d6w":
		m.hud.speech("","")
		if not _open(id):return
		var previous_session=director.session
		if key=="m":
			m.change_event(1)
			m.change_event(0)
		else: m.travel(0)
		check(previous_session.phase=="closed" and not director.opened() and not r.inside and m.captured,"interrupted session leaked")

func run(qa,main):
	m=main
	q=qa
	r=m.indoor
	args=OS.get_cmdline_user_args()
	shots="--puzzle-shots" in args and DisplayServer.get_name()!="headless"
	director=m.puzzles
	var old_store=director.store
	file_path = "user://test-puzzles-%d-%d.json"%[OS.get_process_id(),Time.get_ticks_usec()]
	director.store = Store.new(file_path)
	_check_catalog()
	_bad_saves()
	r.operated.connect(_observed)
	m._capture(true)
	if m.avatar.third:press(KEY_V)
	if m.story.enabled:press(KEY_J)
	if shots:
		press(KEY_B)
		var guide_key:=InputEventKey.new()
		guide_key.keycode=KEY_9
		guide_key.pressed=true
		m.guide._input(guide_key)
		m.guide._index=m.guide._buckets[8].find(r.markers.lib)
		await _shot("guide")
		press(KEY_B)
	for site in ROOTS:
		m.travel(0)
		await _walk(site)
		director.close()
		await m.get_tree().physics_frame
	m.travel(0)
	r.operated.disconnect(_observed)
	director.store = old_store
	check(DirAccess.remove_absolute(ProjectSettings.globalize_path(file_path))==OK,"test checkpoint cleanup")
	check(games_played==12 and results.size()==12,"completion coverage")
	check(solved_moves==[8,15,24,5,9,14,6,12,18,3,5,7],"hint solutions "+str(solved_moves))
	print("PUZZLES: ",games_played," boards, ",results.size()," results, ",ticks," steps")
