extends RefCounted
## One independent, atomic checkpoint file. A legal move log restores both
## the board and undo history; a partial UI/session is never deserialized.
const Catalog := preload("res://scripts/puzzle_catalog.gd")
const Board := preload("res://scripts/puzzle_board.gd")
const PATH := "user://campus-puzzles-v1.json"
const FORMAT := 1
var path := ""
var records := {}
var write_failed := false
var _read_only := false

func _init(file_path: String):
	path = file_path
	if path.is_empty() or not FileAccess.file_exists(path): return
	var file := FileAccess.open(path, FileAccess.READ)
	if not file:
		_read_only = true # Never overwrite a file we could not inspect.
		write_failed = true
		return
	var data = JSON.parse_string(file.get_as_text())
	file.close()
	if not data is Dictionary: return
	if data.get("format")!=FORMAT:
		_read_only = true
		write_failed = true
		return
	if not data.get("games") is Dictionary: return
	# A different client may have saved puzzles or rule revisions that
	# this build does not know. Do not discard them when saving our own.
	for id in data.games:
		if not Catalog.GAMES.has(id):
			records[id] = data.games[id]
	for id in Catalog.GAMES:
		var entry = data.games.get(id)
		if not entry is Dictionary: continue
		if _integer(entry.get("version"),0)>Catalog.GAMES[id].version:
			_read_only = true
			write_failed = true
			continue
		if entry.get("version")!=Catalog.GAMES[id].version: continue
		if not entry.get("levels") is Dictionary: continue
		var selected := _integer(entry.get("selected"),0)
		if selected>=Catalog.GAMES[id].levels.size(): selected = 0
		var levels := {}
		for i in Catalog.GAMES[id].levels.size():
			var saved = entry.levels.get(str(i))
			if not saved is Dictionary or not saved.get("moves") is String: continue
			var b := Board.new(id,i)
			if not b.restore(saved.moves): continue
			var best := _integer(saved.get("best"),0)
			if b.won(b.cells) and (best==0 or b.history.size()<best): best = b.history.size()
			levels[str(i)] = {"moves":saved.moves,"best":best,"run":maxi(1,_integer(saved.get("run"),1))}
		records[id] = {"version":Catalog.GAMES[id].version,"selected":selected,"levels":levels}

static func _integer(value, fallback: int) -> int:
	if (value is float or value is int) and value>=0 and value<=2147483647 and value==int(value):
		return int(value)
	return fallback

func selected(id: String) -> int:
	return records.get(id,{}).get("selected",0)

func level(id: String, index: int) -> Dictionary:
	return records.get(id,{}).get("levels",{}).get(str(index),{})

func resume(id: String, index: int) -> Board:
	var b := Board.new(id,index)
	b.restore(level(id,index).get("moves",""))
	return b

func checkpoint(b: Board, run: int):
	var old := level(b.id,b.level)
	var best: int = old.get("best",0)
	if b.won(b.cells) and (best==0 or b.history.size()<best):
		best = b.history.size()
	if not records.has(b.id):
		records[b.id] = {"version":Catalog.GAMES[b.id].version,"levels":{}}
	records[b.id].selected = b.level
	records[b.id].levels[str(b.level)] = {"moves":b.trace, "run":run, "best":best}
	flush()

func flush():
	if path.is_empty() or _read_only: return
	write_failed = true
	var tmp := path+".tmp"
	var file := FileAccess.open(tmp,FileAccess.WRITE)
	if not file: return
	file.store_string(JSON.stringify({"format":FORMAT,"games":records}))
	file.flush()
	var error := file.get_error()
	file.close()
	if error==OK:
		error = DirAccess.rename_absolute(ProjectSettings.globalize_path(tmp), ProjectSettings.globalize_path(path))
	write_failed = error!=OK
	if write_failed: DirAccess.remove_absolute(ProjectSettings.globalize_path(tmp))
