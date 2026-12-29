extends RefCounted
## Pure rules shared by input, hints and saved-move validation. A move is
## (cell, destination), using row-major indices. A lamp targets itself.
const Catalog := preload("res://scripts/puzzle_catalog.gd")
const CELLS := "0123456789ABCDEFGHIJ"
const EIGHT_GOAL := "123456780"
const NONE := Vector2i(-1,-1)
const DIRECTIONS := [Vector2i.LEFT,Vector2i.UP,Vector2i.DOWN,Vector2i.RIGHT]

var id: String
var level: int
var width: int
var height: int
var cells: String
var history: Array[String] = []
var trace := ""

func _init(event_id: String, index: int):
	id = event_id
	level = index
	cells = Catalog.GAMES[id].starts[level]
	width = 4 if id==Catalog.BOOKS else 3+level if id==Catalog.PHOTO else 3
	height = cells.length()/width

func won(state: String) -> bool:
	match id:
		Catalog.BOOKS: return state.find("A")==13
		Catalog.PHOTO: return state==CELLS.left(cells.length())
		Catalog.EIGHT: return state==EIGHT_GOAL
		Catalog.LIGHTS: return state=="000000000"
	return false

func pos(index: int) -> Vector2i:
	return Vector2i(index%width, index/width)

func offset(index: int, delta: Vector2i) -> int:
	var point := pos(index)+delta
	if point.x<0 or point.x>=width or point.y<0 or point.y>=height: return -1
	return point.x+point.y*width

static func box_size(piece: String) -> Vector2i:
	match piece:
		"A": return Vector2i(2,2)
		"B","C","G": return Vector2i(2,1)
		"D","E": return Vector2i(1,2)
	return Vector2i.ONE

# A box moves by exactly one square. Its destination can overlap its
# previous footprint but never another box or the edge of the tray.
func _slide(state: String, a: int, b: int) -> String:
	var piece := state[a]
	if piece=="." or a!=state.find(piece): return ""
	var span := box_size(piece)
	var p := pos(b)+span
	if p.x>width or p.y>height: return ""
	var result := state.replace(piece,".")
	for y in span.y:
		for x in span.x:
			var at := b+x+y*width
			if result[at]!=".": return ""
			result[at] = piece
	return result

func next(state: String, move: Vector2i) -> String:
	var a := move.x
	var b := move.y
	if mini(a,b)<0 or maxi(a,b)>=state.length(): return ""
	var result := state
	match id:
		Catalog.LIGHTS:
			if a!=b: return ""
			for delta in [Vector2i.ZERO,Vector2i.LEFT,Vector2i.RIGHT,Vector2i.UP,Vector2i.DOWN]:
				var i := offset(a,delta)
				if i>=0: result[i] = "0" if state[i]=="1" else "1"
			return result
		Catalog.BOOKS, Catalog.EIGHT:
			if pos(a)-pos(b) not in DIRECTIONS: return ""
			if id==Catalog.BOOKS: return _slide(state,a,b)
			if state[b]!="0": return ""
		Catalog.PHOTO:
			if a==b: return ""
	result[a] = state[b]
	result[b] = state[a]
	return result

func play(move: Vector2i) -> bool:
	if won(cells): return false
	var result := next(cells,move)
	if result.is_empty(): return false
	history.append(cells)
	trace += CELLS[move.x]+CELLS[move.y]
	cells = result
	return true

func undo() -> bool:
	if history.is_empty() or won(cells): return false
	cells = history.pop_back()
	trace = trace.left(-2)
	return true

func restore(saved: String) -> bool:
	if saved.length()%2!=0: return false
	for i in range(0,saved.length(),2):
		var move := Vector2i(CELLS.find(saved[i]),CELLS.find(saved[i+1]))
		if not play(move): return false
	return true
