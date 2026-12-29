extends RefCounted
## A search belongs to one board. No callbacks, scene references or workers
## survive a closed panel. The caller advances it in small frame budgets.
const Board := preload("res://scripts/puzzle_board.gd")
const Catalog := preload("res://scripts/puzzle_catalog.gd")

var board: Board
var route := {}
var pending := false
var answer := Board.NONE
var _queue: Array[String] = []
var _head := 0
var _seen := {}
var _previous := {}
var _start := ""

func _init(model: Board):
	board = model

func cancel():
	pending = false
	_queue.clear()
	_previous.clear()
	_seen.clear()
	_head = 0
	answer = Board.NONE

func request():
	cancel()
	_start = board.cells
	if board.won(_start): return
	if route.has(_start):
		answer = route[_start]
		return
	if board.id==Catalog.PHOTO:
		for i in _start.length():
			if _start[i]!=Board.CELLS[i]:
				answer = Vector2i(i,_start.find(Board.CELLS[i]))
				return
	pending = true
	_queue.append(_start)
	_seen[_key(_start)] = true
	# Eight-puzzle moves are reversible and there is exactly one goal.
	# Grow both fronts together so even a 31-step position stays cheap.
	if board.id==Catalog.EIGHT:
		_queue.append(Board.EIGHT_GOAL)
		_seen[Board.EIGHT_GOAL] = false
	advance()

func _key(state: String) -> String:
	if board.id!=Catalog.BOOKS: return state
	# Equal-sized boxes are interchangeable. Keep the original labels in
	# the route, collapse only the visited keys.
	return state.replace("C","B").replace("G","B").replace("E","D").replace("H","F").replace("I","F").replace("J","F")

func _visit(state: String, move: Vector2i) -> bool:
	var result := board.next(state,move)
	if result.is_empty(): return false
	var key := _key(result)
	var forward: bool = board.id!=Catalog.EIGHT or _seen[state]
	if _seen.has(key):
		if board.id!=Catalog.EIGHT or _seen[key]==forward: return false
		var left := state if forward else result
		var right := result if forward else state
		route[left] = move if forward else Vector2i(move.y,move.x)
		while right!=Board.EIGHT_GOAL:
			var edge: Array = _previous[right]
			route[right] = Vector2i(edge[1].y,edge[1].x)
			right = edge[0]
		return _finish(left)
	_seen[key] = forward
	_previous[result] = [state,move]
	if not board.won(result):
		_queue.append(result)
		return false
	return _finish(result)

func _finish(result: String) -> bool:
	while result!=_start:
		var edge: Array = _previous[result]
		result = edge[0]
		route[result] = edge[1]
	cancel()
	answer = route[_start]
	return true

func advance():
	if not pending: return
	if board.cells!=_start:
		cancel()
		return
	var deadline := Time.get_ticks_usec()+3000
	while _head<_queue.size():
		var state := _queue[_head]
		_head += 1
		if board.id==Catalog.LIGHTS:
			for i in 9:
				if _visit(state,Vector2i(i,i)): return
		else:
			# Only pieces facing a free cell can move. Store the top-left
			# cell of a box, even when the free cell faces its other end.
			var hole := "0" if board.id==Catalog.EIGHT else "."
			var empty := state.find(hole)
			while empty!=-1:
				for delta in Board.DIRECTIONS:
					var cell := board.offset(empty,delta)
					if cell<0 or state[cell]==hole: continue
					var a := state.find(state[cell])
					if _visit(state,Vector2i(a,a+empty-cell)): return
				empty = state.find(hole,empty+1)
		if Time.get_ticks_usec()>=deadline: return
	cancel()
