extends RefCounted
## Game metres, measured up from the feet. Enter slightly before the
## nominal draft. Leave a wider band on the way out to avoid chattering
## near a sloped shelf. Animate bobbing on the skeleton only.
const DRAFT:=1.256
const ENTER:=1.212
const LEAVE:=1.154
const LEAN:=1.086
static func pace(third:bool,boost:bool,depth:float)->float:
	var walking:float=(5.21 if boost else 1.831) if third else (12. if boost else 4.6)
	var water:float=(5.03 if boost else 2.89) if third else (7.18 if boost else 4.073)
	return lerpf(walking,water,smoothstep(.127,1.201,depth))

static func afloat(depth:float,swimming:bool)->bool:
	return depth>=(LEAVE if swimming else ENTER)
static func pose(depth:float)->float:
	return smoothstep(LEAN,DRAFT,depth)
