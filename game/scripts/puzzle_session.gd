extends RefCounted
## One fixed board at a time. Only a finished board can commit a result.
## Each level has its own attempt, undo log and best score.
const Board := preload("res://scripts/puzzle_board.gd")
const Catalog := preload("res://scripts/puzzle_catalog.gd")
const Store := preload("res://scripts/puzzle_store.gd")
const Hint := preload("res://scripts/puzzle_hint.gd")
signal completed(effect_id: String, steps: int)

var event_id: String
var target_id: String
var region_id: String
var generation: int
var phase := "preparing"
var store: Store
var board: Board
var hint: Hint
var run: int
var game: Dictionary
var art: Array[Texture2D] = []
var was_captured: bool
var had_hud: bool

func _init(target: Dictionary, instance: int, checkpoint: Store):
	event_id = target.event_id
	target_id = target.target_id
	region_id = target.region_id
	generation = instance
	store = checkpoint
	game = Catalog.GAMES[event_id]

func prepare(art_dir: String) -> bool:
	for key in game.get("art",[]):
		var path := art_dir.path_join("puzzle_"+key+".card")
		if not FileAccess.file_exists(path): return false
		var image := Image.new()
		if image.load_svg_from_string(FileAccess.get_file_as_string(path))!=OK: return false
		image.generate_mipmaps()
		var texture := ImageTexture.create_from_image(image)
		if texture==null: return false
		art.append(texture)
	_resume(store.selected(event_id))
	return true

func _resume(index: int):
	board = store.resume(event_id,index)
	hint = Hint.new(board)
	run = store.level(event_id,index).get("run",1)

func choose(index: int):
	if phase!="active" or index<0 or index>=game.levels.size() or board.level==index: return
	_resume(index)
	store.checkpoint(board,run)

func best(index: int) -> int:
	return store.level(event_id,index).get("best",0)

func reset():
	if phase!="active": return
	board = Board.new(event_id,board.level)
	hint = Hint.new(board)
	run += 1
	store.checkpoint(board,run)

func undo() -> bool:
	if phase!="active" or not board.undo(): return false
	hint.cancel()
	store.checkpoint(board,run)
	return true

func play(move: Vector2i) -> bool:
	if phase!="active" or not board.play(move): return false
	hint.cancel()
	if board.won(board.cells):
		phase = "resolving"
		# The checkpoint is committed before notifying anyone. Loading a
		# solved log or pressing again must not emit another completion.
		store.checkpoint(board,run)
		var effect := "%s.v%d.%d.%d.solved"%[event_id,game.version,board.level,run]
		completed.emit(effect,board.history.size())
		if phase=="resolving": phase = "active"
	else:
		store.checkpoint(board,run)
	return true

func release():
	if phase=="closed": return
	phase = "cleaning"
	if hint: hint.cancel()
	art.clear()
	if store.write_failed: store.flush()
	phase = "closed"
