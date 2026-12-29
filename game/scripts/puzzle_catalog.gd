extends RefCounted
## Puzzle targets are additional actions on real fixtures, never new colliders.
## IDs and level order are stable across saves. Bump version if rules change.
const BOOKS := "puzzle.library.stack"
const PHOTO := "puzzle.library.postcard"
const EIGHT := "puzzle.lecture.tiles"
const LIGHTS := "puzzle.dorm.lights"

const GAMES := {
	BOOKS: {
		"title":"书箱华容道", "site":"图书馆   /   总服务台", "version":1,
		"goal":"把红色校刊箱移到底部中央出口。",
		"help":"拖动书箱，或选中后按方向键。\n箱子只能平移，每次挪一格。",
		"levels":["借阅室", "旧刊库", "典藏室"],
		"starts":["BBCCGG..IAAFDAAEDHJE", "FBBEDCCEDIAA..AAGGHJ", "BBCCAAGGAAEDFHEDJI.."]
	},
	PHOTO: {
		"title":"明信片拼图", "site":"图书馆   /   中庭展陈", "version":1,
		"goal":"拼回完整的校园明信片。",
		"help":"依次点选两片交换位置，也可以拖动。\n按 P 对照原图，再按一次收起。",
		"levels":["湖畔", "书香", "南门"],
		"starts":["504213", "5B940A387162", "HG0AFJ1543EID9C862B7"],
		"art":["lake", "library", "gate"]
	},
	EIGHT: {
		"title":"八数码", "site":"明学楼   /   M104 讲台", "version":1,
		"goal":"从左到右排好 1 至 8，右下留空。",
		"help":"点击空格旁的数字，滑进空格。\n方向键控制空格移动，不能走对角线。",
		"levels":["课前", "小测", "加试"],
		"starts":["243105786", "162508437", "531608427"]
	},
	LIGHTS: {
		"title":"熄灯游戏", "site":"六公寓   /   床下阅读灯", "version":1,
		"goal":"熄灭灯板上的全部九盏灯。",
		"help":"点击一盏灯，同时切换它和上下左右\n的邻灯。寝室的灯光保持不变。",
		"levels":["晚读", "夜深", "星落"],
		"starts":["100111100", "100010100", "100100111"]
	}
}

# The anchor must match both the baked ID and its type. Every reading lamp
# in either wing shares one puzzle, but not the queued key of another lamp.
const FIXTURES := {
	"lib.item.service":["service", BOOKS],
	"lib.item.exhibit":["exhibit", PHOTO],
	"m.item.M104.screen":["lecture", EIGHT]
}
var targets := {}
var pins := {}

func setup(indoor):
	for key in ["lib","m","d6e","d6w"]:
		if not indoor.entries.has(key): continue
		var entry: Dictionary = indoor.entries[key]
		var plan: Dictionary = indoor.layouts[entry.layout]
		pins[key] = {}
		for item in plan.items:
			var id: String = key+".item."+item.id
			var event := ""
			if FIXTURES.has(id) and FIXTURES[id][0]==item.kind:
				event = FIXTURES[id][1]
			elif key in ["d6e","d6w"] and item.kind=="lamp":
				event = LIGHTS
			if event.is_empty(): continue
			var level := int(item.level)
			targets[id] = {"target_id":id, "region_id":entry.region, "event_id":event,
				"level":level, "kind":item.kind, "p":item.p}
			if not pins[key].has(level): pins[key][level] = []
			# A single example per floor keeps the small dorm map legible.
			if event!=LIGHTS or pins[key][level].is_empty():
				pins[key][level].append(targets[id])
		if pins[key].is_empty(): continue
		var point: Dictionary = indoor.app.world.data.tour[indoor.markers[key]]
		var locations := { "lib":"总服务台、展陈", "m":"M104 讲台", "d6e":"阅读灯", "d6w":"阅读灯" }
		point.hint += "  ·  G 解谜  "+locations[key]

func offer(m, focus: Dictionary) -> Dictionary:
	if focus.get("kind")!="fixture" or not targets.has(focus.id): return focus
	var target: Dictionary = targets[focus.id]
	var indoor = m.indoor
	if not indoor.inside or indoor.active==null or indoor.passage: return focus
	if target.region_id!=m.zones.indoor_region or target.level!=indoor.level: return focus
	if target.kind!=focus.rec.kind or not indoor.active.root.is_visible_in_tree(): return focus
	focus.puzzle = target.event_id
	focus.generation = indoor.active.root.get_instance_id()
	focus.prompt += "      ·      G   "+GAMES[focus.puzzle].title
	return focus
