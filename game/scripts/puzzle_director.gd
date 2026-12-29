extends RefCounted
## These opt-in indoor activities share a single input lease. They neither
## switch the outdoor campus event nor add nodes to the 3D scene.
const Registry := preload("res://scripts/puzzle_catalog.gd")
const Session := preload("res://scripts/puzzle_session.gd")
const Store := preload("res://scripts/puzzle_store.gd")
const PuzzlePanel := preload("res://scripts/puzzle_panel.gd")
var registry := Registry.new()
var store: Store
var session: Session
var panel: PuzzlePanel
var art_dir := "res://data/cards"
var _campus
var _layer: CanvasLayer

func setup(m, layer: CanvasLayer):
	_campus = m
	_layer = layer
	registry.setup(m.indoor)
	store = Store.new("" if m.testing else Store.PATH)
	m.indoor.crossed.connect(func(_region,inside):
		if not inside: close()
	)
	m.world.event_changed.connect(func(_id): close())

func opened() -> bool:
	return session!=null

func request_transition(hit: Dictionary) -> bool:
	var id: String = hit.get("id","")
	var generation: int = hit.get("generation",-1)
	if not registry.targets.has(id): return false
	var target: Dictionary = registry.targets[id]
	if hit.get("puzzle")!=target.event_id: return false
	if session:
		return session.phase=="active" and session.target_id==id and session.generation==generation
	var m = _campus
	if m.guide.opened or m.hud.map_open or m.wardrobe.opened or m.evidence.visible: return false
	if m.flying or m.swimming or m.indoor.lift.active(): return false
	# Reuse the actual sight ray, floor and reach tests on every transition.
	var now := registry.offer(m,m.indoor.focus())
	if now.get("id")!=id or now.get("puzzle")!=target.event_id or now.get("generation")!=generation or now.get("action")!=hit.get("action"):
		return false
	session = Session.new(target,generation,store)
	if not session.prepare(art_dir):
		close()
		m.hud.notify("拼图暂时无法打开，请检查明信片资源")
		return false
	session.had_hud = m.hud.visible
	session.was_captured = m.captured
	panel = PuzzlePanel.new()
	panel.session = session
	_layer.add_child(panel)
	m.clear_interaction()
	m.hud.visible = false
	m._capture(false)
	session.phase = "active"
	return true

func handle(event: InputEvent):
	if session==null or session.phase!="active": return
	if panel.handle(event): close()

func close(exiting := false):
	if session==null or session.phase in ["cleaning","closed"]: return
	var restore := panel!=null and not exiting
	session.release()
	if panel!=null:
		if not exiting:
			_layer.remove_child(panel)
			panel.queue_free()
		panel = null
	if restore:
		_campus.clear_interaction()
		_campus.hud.visible = session.had_hud
		_campus._capture(session.was_captured)
		if store.write_failed: _campus.hud.notify("解谜进度仅保留在本次游戏中")
	session = null
